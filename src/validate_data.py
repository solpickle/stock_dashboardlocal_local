from datetime import date
import json


def validate(d):
    date.fromisoformat(d['day'])
    stocks = d['stocks']
    if not stocks or len({s['id'] for s in stocks}) != len(stocks):
        raise ValueError('Empty or duplicate companies')
    if len({(s.get('exchange'),s['symbol']) for s in stocks}) != len(stocks):
        raise ValueError('Duplicate instrument')
    if not any(s['rs'] is not None for s in stocks):
        raise ValueError('Missing RS batch')
    for s in stocks:
        if not s['symbol'] or not s['name'] or (s['rs'] is not None and not 0<=s['rs']<=100):
            raise ValueError(s['id'])
        if any(s[k] is not None and s[k]<0 for k in ('cap','close','gap')):
            raise ValueError(s['symbol'])
    for g in d['groups']:
        if sum(g[k] for k in ('out','acc','con','under'))!=g['count']:
            raise ValueError(g['industry'])
    json.dumps(d,allow_nan=False)
