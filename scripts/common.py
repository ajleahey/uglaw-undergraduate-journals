"""Shared, dependency-free data and publication helpers."""
from datetime import date, datetime, timezone
from pathlib import Path
from urllib.parse import urlparse
import hashlib
import json

ROOT = Path(__file__).resolve().parents[1]
SITE = 'https://uglaw.1jd.org/ugjournals/'
PUBLISHED_DATA = SITE + 'journals.json'
REPOSITORY = 'ajleahey/uglaw-undergraduate-journals'


def utc_now():
    return datetime.now(timezone.utc).isoformat(timespec='seconds')


def fingerprint(value):
    return hashlib.sha256(value.encode('utf-8')).hexdigest()


def validate(data):
    date.fromisoformat(data['checked_at'])
    if not isinstance(data['journals'], list) or not data['journals']:
        raise ValueError('Expected a nonempty journal directory.')
    ids = set()
    for journal in data['journals']:
        ident = journal['id']
        if not ident or ident in ids or not all(c in 'abcdefghijklmnopqrstuvwxyz0123456789-' for c in ident):
            raise ValueError('Invalid or repeated journal id: ' + ident)
        ids.add(ident)
        for key in ('name', 'institution', 'fit', 'eligibility', 'after_graduation', 'length', 'review'):
            if not isinstance(journal[key], str) or not journal[key].strip():
                raise ValueError(ident + ': missing ' + key)
        date.fromisoformat(journal['checked_at'])
        if not all(isinstance(journal[key], bool) for key in ('graduates_allowed', 'external_confirmed')):
            raise ValueError(ident + ': eligibility flags must be explicit booleans.')
        deadline = journal['deadline']
        if deadline['type'] not in ('fixed', 'past', 'rolling', 'unknown'):
            raise ValueError(ident + ': invalid deadline classification.')
        if deadline['type'] in ('fixed', 'past') and not deadline['date']:
            raise ValueError(ident + ': dated calls need an explicit year.')
        if deadline['date']:
            date.fromisoformat(deadline['date'])
        if not journal['subjects'] or not journal['sources']:
            raise ValueError(ident + ': subjects and official sources are required.')
        for source in journal['sources']:
            url = urlparse(source['url'])
            if url.scheme != 'https' or not url.hostname or url.username or url.password:
                raise ValueError(ident + ': sources must be public HTTPS URLs.')
    return data


def load_data(path=None):
    return validate(json.loads(Path(path or ROOT / 'data/journals.json').read_text()))


def write_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n')


def effective_type(journal, today):
    deadline = journal['deadline']
    if deadline['type'] == 'fixed' and date.fromisoformat(deadline['date']) < today:
        return 'past'
    return deadline['type']


def markdown(value):
    return str(value).replace('|', '\\|').replace('\n', ' ').replace('[', '\\[').replace(']', '\\]')
