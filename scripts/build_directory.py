"""Generate readable GitHub pages and CSV; optionally preserve a curated snapshot."""
import argparse
import csv
import json
from datetime import date
from common import ROOT, SITE, REPOSITORY, load_data, markdown as md, fingerprint, write_json


def build(snapshot=False):
    data = load_data()
    journals = sorted(data['journals'], key=lambda j: (j['deadline']['date'] or '9999-12-31', j['name']))
    rows = []
    for j in journals:
        deadline = j['deadline']['text']
        if j['deadline']['type'] == 'fixed' and date.fromisoformat(j['deadline']['date']) < date.today():
            deadline = 'Past call: ' + deadline
        rows.append('| [' + md(j['name']) + '](' + SITE + '#' + j['id'] + ') | ' + md(', '.join(j['publication_types'])) + ' | ' + md(deadline) + ' | ' + ('Yes; see conditions' if j['graduates_allowed'] else 'Not confirmed') + ' |')
    readme = f'''# UGLaw Undergraduate Publishing

## [Browse the searchable journal finder →]({SITE})

**Use the [website]({SITE}) for search, subject and deadline filters, after-graduation eligibility, and downloadable results.**

This repository mirrors the undergraduate-journal resource for Drexel UGLaw seniors.
It preserves the list and its research history so students and faculty can share it,
suggest corrections, and see what changed over time.

- **{len(journals)} publications** in law, public policy, ethics, humanities, and related research.
- Directory updated **{data['checked_at']}**. Each record carries its own source-verification date.
- Publication-type filters distinguish academic journals, law reviews, essay competitions with publication, and short-form legal commentary. Minimum-grade restrictions appear in the full notes, data, and website.
- [Full journal notes](JOURNALS.md) · [All records as CSV](data/journals.csv) · [Structured JSON](data/journals.json)
- [Dated directory snapshots](snapshots/) · [Automated check history](tracking/reports/) · [Review alerts](https://github.com/{REPOSITORY}/issues?q=is%3Aissue+label%3Ajournal-review)
- [Suggest a correction](https://github.com/{REPOSITORY}/issues/new/choose)

## Publication list

Names below link directly to each journal's entry in the searchable website. A past
deadline is a lead for a future issue, not an open call. Post-graduation eligibility
is conditional; read the complete record and current official guidelines.

| Publication | Publication type(s) | Main-route deadline / window | Work submitted after graduation? |
| --- | --- | --- | --- |
''' + '\n'.join(rows) + f'''

## Keeping it current

A GitHub Actions workflow runs **every Monday at 13:23 UTC** and can also be run
manually. It pulls the [published website data]({SITE}journals.json), preserves
changed directory snapshots, checks the cited source pages, and records a dated report.
It opens a review issue when it finds changed or unavailable pages, deadlines within
30 days, expired dated calls, or research older than 60 days.

**An automated fetch is not editorial verification.** Source fingerprints and HTTP
results do not prove a journal is accepting submissions. The workflow does not guess
new deadlines or advance any journal's `checked_at` date. Full source articles are not
archived; the tracker stores fingerprints and basic response metadata.

The 1jd.org website is the published source of truth. Verified corrections are applied
there first and then mirrored here. GitHub issues are the review queue; the workflow
does not automatically close them. See [CONTRIBUTING.md](CONTRIBUTING.md).

## Reproduce locally

Python 3.11 or later; no third-party packages required.

```sh
python3 -m unittest discover -s tests
python3 scripts/build_directory.py --snapshot
python3 scripts/check_sources.py
```

CSV exports contain one row per submission route, so a publication can appear more
than once with different deadlines and manuscript requirements.

The first command tests monitoring and validation. The second rebuilds this README,
the full notes, CSV, and a dated snapshot. The third checks public submission pages;
add `--sync` to refresh the mirrored data from the website first. Publishing review
issues is a separate step used by the GitHub workflow.
'''
    (ROOT / 'README.md').write_text(readme)
    full = ['# Publication details', '', f'[Search and filter the live directory]({SITE})', '',
            'These are editorial summaries of the linked official rules. Verify the current call before submitting.', '']
    for j in journals:
        full.extend(['## ' + j['name'], '', j['institution'], '', j['fit'], '',
                     '**Deadline / window:** ' + j['deadline']['text'], '', j['deadline']['notes'], '',
                     '**Eligibility:** ' + j['eligibility'], '', '**After graduation:** ' + j['after_graduation'], '',
                     '**Publication types:** ' + ', '.join(j['publication_types']), '', '**Minimum grade required:** ' + j['minimum_grade']['text'], '', '**Review:** ' + j['review'], ''])
        for route in j['routes']:
            full.extend(['### ' + route['name'], '', '**Type:** ' + route['type'], '', '**Deadline:** ' + route['deadline']['text'], '', route['deadline']['notes'], '', '**Manuscript:** ' + route['length'], '', route['note'], '', '[Route guidelines](' + route['url'] + ')', ''])
        full.extend('- ' + note for note in j['notes'])
        full.extend(['', '**Official sources:**'])
        full.extend('- [' + md(source['label']) + '](' + source['url'] + ')' for source in j['sources'])
        full.extend(['', 'Editorially checked: ' + j['checked_at'], ''])
    (ROOT / 'JOURNALS.md').write_text('\n'.join(full))
    def cell(value):
        value = str(value)
        return "'" + value if value.startswith(('=', '+', '-', '@')) else value
    with (ROOT / 'data/journals.csv').open('w', newline='', encoding='utf-8-sig') as f:
        writer = csv.writer(f)
        writer.writerow(['Publication', 'Publication type', 'Submission route', 'Institution', 'Subjects', 'Deadline / window', 'Deadline notes', 'Eligibility', 'After graduation', 'Minimum grade required', 'Manuscript', 'Route notes', 'Important notes', 'Official sources', 'Editorially checked', 'Searchable entry'])
        for j in journals:
            for route in j['routes']:
                writer.writerow(map(cell, [j['name'], route['type'], route['name'], j['institution'], '; '.join(j['subjects']), route['deadline']['text'], route['deadline']['notes'], j['eligibility'], j['after_graduation'], j['minimum_grade']['text'], route['length'], route['note'], ' '.join(j['notes']), ' | '.join(s['url'] for s in j['sources']), j['checked_at'], SITE + '#' + j['id']]))
    if snapshot:
        canonical = json.dumps(data, ensure_ascii=False, sort_keys=True)
        ident = fingerprint(canonical)[:12]
        existing = list((ROOT / 'snapshots').glob('*-' + ident + '.json'))
        if not existing:
            write_json(ROOT / 'snapshots' / (date.today().isoformat() + '-' + ident + '.json'), data)
    print('Built GitHub directory, full notes, and CSV for', len(journals), 'journals.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--snapshot', action='store_true')
    build(parser.parse_args().snapshot)
