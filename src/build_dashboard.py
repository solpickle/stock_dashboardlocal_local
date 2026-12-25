import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile

from normalize_data import normalize, KEYS
from validate_data import validate

ROOT = Path(__file__).resolve().parents[1]


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def publish(outputs):
    staged = []
    backups = {path:path.read_bytes() if path.exists() else None for path in outputs}
    replaced = []
    try:
        for path,text in outputs.items():
            path.parent.mkdir(parents=True, exist_ok=True)
            with NamedTemporaryFile('w',encoding='utf8',dir=path.parent,delete=False) as f:
                staged.append((Path(f.name),path))
                f.write(text)
        for tmp,path in staged:
            tmp.replace(path)
            replaced.append(path)
    except OSError:
        for path in reversed(replaced):
            if backups[path] is None:
                path.unlink(missing_ok=True)
            else:
                path.write_bytes(backups[path])
        raise
    finally:
        for tmp,_ in staged:
            tmp.unlink(missing_ok=True)


def build(prefix=None, root=ROOT):
    cfg = read(root/'config/settings.json')
    latest = root/'data/processed/latest.json'
    history = root/'data/history'
    old = read(latest) if latest.exists() else {}
    if prefix:
        d = normalize(Path(prefix),cfg,read(root/'config/sectors.json'))
        d['refresh'] = datetime.now(timezone.utc).isoformat(timespec='seconds')
        if old.get('day','')>d['day']:
            raise ValueError('Older than latest')
    else:
        d = old
    validate(d)
    if prefix and old.get('day') == d['day']:
        current = {s['id']:s for s in d['stocks']}
        for previous in old['stocks']:
            row = current.get(previous['id'])
            if not row or (previous.get('lines') and not row.get('lines')):
                raise ValueError('Same-day coverage loss for '+previous['id'])
    d['missing'] = {k:n for k in KEYS+['stage','rating','rel3'] if
                    (n:=sum(s.get(k) is None for s in d['stocks']))}
    past = []
    for path in sorted(history.glob('*.json')):
        if path.stem < d['day']:
            snap = read(path)
            past.append([snap['day'],{s['id']:[s.get(k) for k in ('rs','close','rel3','peer')]
                                     for s in snap['stocks']},
                         {g['industry']:g['strength'] for g in snap['groups']}])
    template = (root/'dashboard/template.html').read_text(encoding='utf8')
    payload = json.dumps(dict(d,config=cfg,past=past),allow_nan=False).replace('<',r'\u003c')
    html = template.replace('@@DATA@@',payload)
    if payload not in html:
        raise ValueError('Missing embed')
    data = json.dumps(d,indent=2,allow_nan=False)
    outputs = {root/'dashboard/index.html':html}
    if prefix:
        outputs[history/(d['day']+'.json')] = data
        outputs[latest] = data
    publish(outputs)
    if root == ROOT:
        print(d['day'],len(d['stocks']),len(d['groups']),d['missing'],d['issues'])


if __name__=='__main__':
    build(*sys.argv[1:])
