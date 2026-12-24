import copy
from datetime import date
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
import urllib.error

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import common
import check_sources
import publish_review_issue


class MonitorTests(unittest.TestCase):
    def setUp(self):
        self.data = common.load_data()

    def test_existing_directory_is_valid(self):
        self.assertGreater(len(common.validate(self.data)['journals']), 0)

    def test_dated_call_requires_a_year(self):
        data = copy.deepcopy(self.data)
        record = next(j for j in data['journals'] if j['deadline']['type'] == 'fixed')
        record['deadline']['date'] = None
        with self.assertRaises(ValueError):
            common.validate(data)

    def test_non_https_source_rejected(self):
        data = copy.deepcopy(self.data)
        data['journals'][0]['sources'][0]['url'] = 'file:///etc/passwd'
        with self.assertRaises(ValueError):
            common.validate(data)

    def test_duplicate_journal_rejected(self):
        data = copy.deepcopy(self.data)
        data['journals'].append(copy.deepcopy(data['journals'][0]))
        with self.assertRaises(ValueError):
            common.validate(data)

    def test_visible_text_ignores_dynamic_scripts_and_navigation(self):
        first = check_sources.VisibleText()
        first.feed('<html><head><title>Submissions</title><script>nonce=1</script></head><body><nav>Menu A</nav><main>Deadline: January 2, 2027 &amp; original work.</main><footer>Copyright 2026</footer></body></html>')
        second = check_sources.VisibleText()
        second.feed('<html><head><title>Submissions</title><script>nonce=987</script></head><body><nav>Menu B</nav><main>Deadline: January 2, 2027 &amp; original work.</main><footer>Copyright 2027</footer></body></html>')
        self.assertEqual(first.text(), second.text())
        self.assertEqual(first.text(), 'Deadline: January 2, 2027 & original work.')

    def test_first_fetch_is_baseline_not_changed(self):
        current = {'status': 'ok', 'fingerprint': 'new'}
        self.assertEqual('baseline', check_sources.compare_observation(current, None))
        self.assertEqual('unchanged', check_sources.compare_observation(current, {'fingerprint': 'new'}))
        self.assertEqual('changed', check_sources.compare_observation(current, {'fingerprint': 'old'}))

    def test_failed_fetch_is_not_a_change(self):
        self.assertEqual('unavailable', check_sources.compare_observation({'status': 'error'}, {'fingerprint': 'known-good'}))

    def test_bot_challenge_is_not_accepted_as_guideline_text(self):
        content = ('<html><head><title>Just a moment</title></head><body>' + 'Verify you are human. ' * 20 + '</body></html>').encode()
        with patch.object(check_sources, 'request_bytes', return_value=(content, 200, 'text/html', 'https://example.edu')):
            self.assertEqual('blocked', check_sources.fetch_source('https://example.edu')['status'])

    def test_deadline_warnings_are_not_new_facts(self):
        record = copy.deepcopy(self.data['journals'][0]); record['deadline'] = {'type':'fixed','date':'2026-12-31','text':'December 31, 2026'}; record['checked_at']='2026-12-23'; record.pop('routes', None)
        original = copy.deepcopy(record)
        reasons = check_sources.timing_reasons(record, date(2026, 12, 24))
        self.assertTrue(any('7 days' in r for r in reasons))
        self.assertEqual(record, original)
        self.assertTrue(any('expired' in r for r in check_sources.timing_reasons(record, date(2027, 1, 1))))

    def test_recurring_cutoff_does_not_become_a_dated_deadline(self):
        record = copy.deepcopy(self.data['journals'][0]); record['deadline'] = {'type':'rolling','date':None,'text':'Rolling; March 5 spring cutoff'}; record['checked_at']='2026-12-23'; record.pop('routes', None)
        self.assertEqual([], check_sources.timing_reasons(record, date(2026, 12, 24)))
        self.assertIsNone(record['deadline']['date'])

    def test_failed_check_preserves_good_fingerprint_and_editorial_date(self):
        data = copy.deepcopy(self.data)
        data['journals'] = [data['journals'][0]]
        url = data['journals'][0]['sources'][0]['url']
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            common.write_json(root / 'tracking/source-state.json', {'sources': {url: {'fingerprint': 'known-good', 'first_seen_at': '2026-12-23T00:00:00+00:00'}}})
            failed = {'url': url, 'status': 'error', 'http_status': 503, 'detail': 'HTTP 503'}
            with patch.object(check_sources, 'ROOT', root), patch.object(check_sources, 'load_data', return_value=data), patch.object(check_sources, 'build'), patch.object(check_sources, 'fetch_source', return_value=failed), patch.object(check_sources, 'utc_now', return_value='2026-12-24T12:00:00+00:00'):
                report = check_sources.check()
            state = json.loads((root / 'tracking/source-state.json').read_text())
            self.assertEqual('known-good', state['sources'][url]['fingerprint'])
            self.assertEqual(data['checked_at'], report['editorial_snapshot_checked_at'])
            self.assertEqual('unavailable', report['observations'][0]['change'])

    def test_route_deadlines_do_not_share_the_main_call_cutoff(self):
        record = copy.deepcopy(self.data['journals'][0])
        record['checked_at'] = '2026-12-23'
        record['routes'] = [
            {'name': 'Journal', 'deadline': {'type':'fixed', 'date':'2027-01-10', 'text':'January 10, 2027'}},
            {'name': 'Commentary', 'deadline': {'type':'rolling', 'date':None, 'text':'Rolling'}}]
        reasons = check_sources.timing_reasons(record, date(2026, 12, 24))
        self.assertEqual(1, len(reasons))
        self.assertIn('Journal:', reasons[0])
        self.assertNotIn('Commentary', reasons[0])

    def test_unknown_grade_is_not_a_claim_of_no_restriction(self):
        record = copy.deepcopy(self.data['journals'][0])
        record['minimum_grade'] = {'status':'not_recorded', 'grade':None, 'text':'Check the current rules.'}
        data = copy.deepcopy(self.data)
        data['journals'] = [record]
        self.assertIsNone(common.validate(data)['journals'][0]['minimum_grade']['grade'])

    def test_stated_grade_cannot_omit_its_threshold(self):
        data = copy.deepcopy(self.data)
        data['journals'][0]['minimum_grade'] = {'status':'required', 'grade':None, 'text':'A grade is required.'}
        with self.assertRaises(ValueError):
            common.validate(data)

    def test_closed_review_issue_is_not_reopened(self):
        report = {'run_at': '2026-12-24T12:00:00+00:00', 'review_alerts': [{}], 'website_sync': {'status': 'ok'}}
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            common.write_json(root / 'tracking/latest.json', report)
            closed = json.dumps([{'title': 'Journal review - 2026-12-24', 'number': 1, 'state': 'CLOSED'}])
            with patch.object(publish_review_issue, 'ROOT', root), patch.object(publish_review_issue, 'run', return_value=closed) as gh:
                publish_review_issue.publish('owner/test')
            self.assertEqual(1, gh.call_count)


if __name__ == '__main__':
    unittest.main()
