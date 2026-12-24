"""Publish at most one review issue for a UTC date, using the workflow's token."""
import argparse
import json
import subprocess
from common import ROOT, REPOSITORY


def run(args):
    return subprocess.run(['gh', *args], check=True, text=True, capture_output=True).stdout


def publish(repo):
    report = json.loads((ROOT / 'tracking/latest.json').read_text())
    if not report['review_alerts'] and report['website_sync']['status'] != 'error':
        print('No review issue needed.')
        return
    title = 'Journal review - ' + report['run_at'][:10]
    found = json.loads(run(['issue', 'list', '--repo', repo, '--state', 'all', '--search', title + ' in:title', '--json', 'number,title,state', '--limit', '100']))
    issue = next((item for item in found if item['title'] == title), None)
    body = str(ROOT / 'tracking/review.md')
    if issue:
        if issue['state'] == 'CLOSED':
            print('This date\'s issue was already closed; preserving the editorial decision.')
            return
        print(run(['issue', 'edit', str(issue['number']), '--repo', repo, '--body-file', body]).strip())
    else:
        print(run(['issue', 'create', '--repo', repo, '--title', title, '--body-file', body, '--label', 'journal-review']).strip())


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--repo', default=REPOSITORY)
    publish(parser.parse_args().repo)
