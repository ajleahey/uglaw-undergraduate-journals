"""Monitor published facts and public source pages; never invent updated journal rules."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from html.parser import HTMLParser
import json
from pathlib import Path
import urllib.error
import urllib.request
from common import ROOT, SITE, PUBLISHED_DATA, REPOSITORY, load_data, validate, write_json, utc_now, fingerprint
from build_directory import build

MAX_BYTES = 2_000_000
USER_AGENT = 'UGLawJournalDirectory/1.0 (+https://github.com/' + REPOSITORY + ')'


class VisibleText(HTMLParser):
    ignored = {'script', 'style', 'noscript', 'head', 'header', 'footer', 'nav', 'svg', 'template'}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.skip = 0
        self.parts = []
        self.title = []
        self.in_title = False

    def handle_starttag(self, tag, attrs):
        if tag in self.ignored:
            self.skip += 1
        if tag == 'title':
            self.in_title = True

    def handle_endtag(self, tag):
        if tag in self.ignored:
            self.skip = max(0, self.skip - 1)
        if tag == 'title':
            self.in_title = False

    def handle_data(self, text):
        if self.in_title:
            self.title.append(text)
        if not self.skip:
            self.parts.append(text)

    def text(self):
        return ' '.join(' '.join(self.parts).split())


def request_bytes(url, timeout=20):
    request = urllib.request.Request(url, headers={'User-Agent': USER_AGENT, 'Accept': 'text/html,application/json;q=0.9'})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        content = response.read(MAX_BYTES + 1)
        if len(content) > MAX_BYTES:
            raise ValueError('Response exceeds 2 MB monitoring limit.')
        return content, response.status, response.headers.get('Content-Type', ''), response.geturl()


def fetch_source(url, timeout=20):
    try:
        content, status, content_type, final_url = request_bytes(url, timeout)
        if 'html' not in content_type.lower():
            return {'url': url, 'status': 'unsupported', 'http_status': status, 'detail': 'Expected an HTML guideline page.'}
        parser = VisibleText()
        parser.feed(content.decode('utf-8', errors='replace'))
        text = parser.text()
        title = ' '.join(' '.join(parser.title).split())[:160]
        challenge = any(term in (title + ' ' + text[:300]).lower() for term in ('just a moment', 'verify you are human', 'access denied', 'checking your browser'))
        if len(text) < 100 or challenge:
            return {'url': url, 'status': 'blocked', 'http_status': status, 'detail': 'Could not read usable submission text; review in a browser.'}
        return {'url': url, 'status': 'ok', 'http_status': status, 'final_url': final_url,
                'title': title, 'text_characters': len(text), 'fingerprint': fingerprint(text)}
    except urllib.error.HTTPError as exc:
        return {'url': url, 'status': 'error', 'http_status': exc.code, 'detail': 'HTTP ' + str(exc.code) + '; manual browser check needed.'}
    except Exception as exc:
        return {'url': url, 'status': 'error', 'http_status': None, 'detail': str(exc)[:240]}


def compare_observation(observation, previous):
    if observation['status'] != 'ok':
        return 'unavailable'
    if not previous or not previous.get('fingerprint'):
        return 'baseline'
    return 'changed' if observation['fingerprint'] != previous['fingerprint'] else 'unchanged'


def timing_reasons(journal, today):
    reasons = []
    routes = journal.get('routes') or [{'name': 'Main submission', 'deadline': journal['deadline']}]
    for route in routes:
        deadline = route['deadline']
        if deadline['type'] == 'fixed':
            days = (date.fromisoformat(deadline['date']) - today).days
            if days < 0:
                reasons.append(route['name'] + ': previously dated call has expired: ' + deadline['text'])
            elif days <= 30:
                reasons.append(route['name'] + ': deadline in ' + str(days) + ' days: ' + deadline['text'])
    age = (today - date.fromisoformat(journal['checked_at'])).days
    if age >= 60:
        reasons.append('Editorial verification is ' + str(age) + ' days old.')
    return reasons


def check(sync=False, timeout=20):
    checked = utc_now()
    today = date.fromisoformat(checked[:10])
    sync_result = {'requested': sync, 'status': 'not_requested'}
    if sync:
        try:
            content, status, _, _ = request_bytes(PUBLISHED_DATA, timeout)
            published = validate(json.loads(content))
            previous = load_data()
            changed = json.dumps(published, sort_keys=True) != json.dumps(previous, sort_keys=True)
            if changed:
                write_json(ROOT / 'data/journals.json', published)
            sync_result = {'requested': True, 'status': 'ok', 'http_status': status, 'directory_changed': changed}
        except Exception as exc:
            sync_result = {'requested': True, 'status': 'error', 'detail': str(exc)[:240]}
    data = load_data()
    build(snapshot=True)
    state_path = ROOT / 'tracking/source-state.json'
    previous_state = json.loads(state_path.read_text()) if state_path.exists() else {'sources': {}}
    state = previous_state.get('sources', {})
    urls = sorted({s['url'] for j in data['journals'] for s in j['sources']})
    with ThreadPoolExecutor(max_workers=4) as pool:
        observations = list(pool.map(lambda url: fetch_source(url, timeout), urls))
    for observation in observations:
        url = observation['url']
        old = state.get(url)
        observation['change'] = compare_observation(observation, old)
        if observation['status'] == 'ok':
            state[url] = {**observation, 'first_seen_at': (old or {}).get('first_seen_at', checked), 'last_success_at': checked}
        elif old:
            state[url] = {**old, 'last_error_at': checked, 'last_error': observation['detail']}
    state = {url: state[url] for url in urls if url in state}
    write_json(state_path, {'updated_at': checked, 'sources': state})
    by_url = {o['url']: o for o in observations}
    alerts = []
    for journal in data['journals']:
        reasons = timing_reasons(journal, today)
        for source in journal['sources']:
            result = by_url[source['url']]
            if result['change'] == 'changed':
                reasons.append('Source page text changed: ' + source['url'])
            elif result['change'] == 'unavailable':
                reasons.append('Source check unavailable: ' + source['url'] + ' (' + result['detail'] + ')')
        if reasons:
            alerts.append({'id': journal['id'], 'name': journal['name'], 'editorially_checked': journal['checked_at'], 'reasons': reasons})
    report = {'run_at': checked, 'published_data_url': PUBLISHED_DATA, 'website_sync': sync_result,
              'editorial_snapshot_checked_at': data['checked_at'], 'editorial_check_dates': {'earliest': min(j['checked_at'] for j in data['journals']), 'latest': max(j['checked_at'] for j in data['journals'])}, 'journals': len(data['journals']),
              'sources_checked': len(urls), 'observations': observations, 'review_alerts': alerts,
              'notice': 'Automated fetches and fingerprints are not editorial verification. No eligibility or deadline facts were inferred.'}
    write_json(ROOT / 'tracking/latest.json', report)
    write_json(ROOT / 'tracking/reports' / (today.isoformat() + '.json'), report)
    lines = ['# Journal review - ' + today.isoformat(), '', '[Browse the searchable directory](' + SITE + ')', '',
             report['notice'], '', 'Individual editorial check dates range from ' + report['editorial_check_dates']['earliest'] + ' to ' + report['editorial_check_dates']['latest'] + '.', '',
             'Source checks: ' + str(len(urls)) + '. New baselines are not claimed as source changes.', '']
    if sync_result['status'] == 'error':
        lines.extend(['## Website mirror check', '', '- [ ] Website data could not be refreshed: ' + sync_result['detail'], ''])
    lines.extend(['## Items needing editorial review', ''])
    for alert in alerts:
        lines.append('- [ ] **[' + alert['name'] + '](' + SITE + '#' + alert['id'] + ')** (editorially checked ' + alert['editorially_checked'] + ')')
        lines.extend('  - ' + reason for reason in alert['reasons'])
    if not alerts:
        lines.append('No changes or deadline-review flags detected in this run.')
    lines.extend(['', 'After checking the official pages, publish verified corrections on the website, then rerun the mirror. Close this issue when its items have been reviewed.', '',
                  '[Dated machine-readable report](https://github.com/' + REPOSITORY + '/blob/main/tracking/reports/' + today.isoformat() + '.json)'])
    (ROOT / 'tracking/review.md').write_text('\n'.join(lines) + '\n')
    print(json.dumps({'run_at': checked, 'website_sync': sync_result, 'sources': len(urls),
                      'changed': sum(o['change'] == 'changed' for o in observations),
                      'unavailable': sum(o['change'] == 'unavailable' for o in observations), 'journals_to_review': len(alerts)}))
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--sync', action='store_true')
    parser.add_argument('--timeout', type=int, default=20)
    args = parser.parse_args()
    check(sync=args.sync, timeout=args.timeout)
