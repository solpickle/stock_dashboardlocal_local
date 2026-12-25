import json
import re
from pathlib import Path
from statistics import mean

from calculate_rs import relative, line, ranks, momentum
from calculate_stage import stage, weekly

FIELDS = """RS Score|RS Score Change 1M|RS Score Change 3M|RS Score Change 1W|RS Score Change 6M|Close Price|Price To Earnings|Forensic Score|Returns 1M|Returns 3M|Returns 6M|Returns 1Y|52WH Distance|SMA 50D|SMA 200D|SMA 30W|Industry Returns 3M|Nifty 500 Returns 1M|Nifty 500 Returns 3M|Nifty 500 Returns 6M|Nifty 500 Returns 1Y|Market Capitalization (₹ Cr)|ROCE|OPM|Debt To Equity""".split('|')
KEYS = 'rs d1 d3 dw d6 close pe forensic r1 r3 r6 r12 gap ma50 ma200 ma30 industry3 b1 b3 b6 b12 cap roce opm debt'.split()


def number(value):
    return None if value in ('—','-','N/A','','NA') else float(value.replace(',','').rstrip('%'))


def table(path):
    for row in path.read_text(encoding='utf8').splitlines():
        if row.startswith('| '):
            yield [v.strip() for v in row.strip('|').split('|')]


def candles(path, end):
    if not path.exists():
        return []
    bars = json.loads(path.read_text(encoding='utf8'))['data']
    days = [b['date'][:10] for b in bars]
    if days != sorted(set(days)) or days[-1:] != [end] or any(b['close'] <= 0 for b in bars):
        raise ValueError(f'Check candle dates/prices in {path}')
    return bars


def screen_rows(prefix, groups, day=None):
    seen = set()
    for path in sorted(prefix.parent.glob(prefix.name+'-screen*.txt')):
        rows = list(table(path))[1:]
        count = re.search(r'\*\*([\d,]+) stocks? match', path.read_text(encoding='utf8'))
        if not count or not rows or len(rows) != int(count[1].replace(',', '')):
            raise ValueError(f'Incomplete screen {path}')
        industry = rows[0][2]
        if industry in seen or any(row[2] != industry for row in rows):
            raise ValueError(f'Expected one screen per industry in {path}')
        members = path.with_name(path.name.replace('-screen','-members'))
        heading = members.read_text(encoding='utf8').splitlines()[0]
        ids = [row[2] for row in list(table(members))[1:]]
        if (not heading.startswith('## '+industry+' —') or f'as of {day}' not in heading
                or len(set(ids)) != groups[industry]['count']
                or not set(ids).issubset(row[0] for row in rows)):
            raise ValueError(f'Check strength membership for {industry}')
        seen.add(industry)
        yield from rows
    if seen != set(groups):
        raise ValueError('Missing industry screen')


def normalize(prefix, cfg, themes):
    def raw(key):
        return Path(f'{prefix}-{key}.txt')
    day = re.search(r'as of (\d{4}-\d\d-\d\d)',raw('groups').read_text(encoding='utf8'))[1]
    groups = {}
    for rank, name, sector, score, status, delta, count, breadth in list(table(raw('groups')))[1:]:
        if not any(name in names for names in themes.values()):
            continue
        groups[name] = dict(rank=int(rank), industry=name, sector=sector, strength=number(score),
                            status=status, d1=number(delta), count=int(count),
                            **dict(zip(['out','acc','con','under'], map(int,breadth.split('/')))))
    if set(groups) != {i for names in themes.values() for i in names}:
        raise ValueError('Missing strength data')
    metrics = {}
    for path in prefix.parent.glob(prefix.name+'-ratio*.txt'):
        rows = iter(table(path))
        ids = [re.search(r'\((\d+)\)$', c)[1] for c in next(rows)[1:]]
        if len(set(ids)) != len(ids) or set(ids).intersection(metrics):
            raise ValueError('Duplicate ratio column')
        for label, *values in rows:
            if label in FIELDS:
                for key, v in zip(ids,values,strict=True):
                    metrics.setdefault(key,{})[KEYS[FIELDS.index(label)]] = number(v)
    bench = {b['date'][:10]:b['close'] for b in candles(raw('benchmark'),day)}
    if len(bench) < 253 and (bench or not cfg.get('optionalBenchmark')):
        raise ValueError('Incomplete benchmark')
    stocks, issues, scores = [], [], {}
    for key,name,industry,cap,pe,annual,url in screen_rows(prefix, groups, day):
        group = groups[industry]
        exchange,symbol = url.split('/')[-1].split(':')
        if not re.fullmatch(r'[\w&.-]+',symbol):
            raise ValueError(symbol)
        if key not in metrics or set(metrics[key]) != set(KEYS):
            raise ValueError(f'Missing ratio batch for {key}')
        s = dict.fromkeys(KEYS)
        s.update(metrics.get(key,{}))
        s.update(id=key,name=name,industry=industry,sector=group['sector'],exchange=exchange,
                 symbol=symbol,cap=number(cap),url=url,stage=None,
                 themes=[t for t,names in themes.items() if industry in names],
                 research=dict.fromkeys('revenueGrowth opmTrend roceTrend patGrowth ocf fcf management valuation'.split()))
        s['peer'] = relative(s['r3'],s['industry3'])
        for n in ('1','3','6','12'):
            s['rel'+n] = relative(s['r'+n],s['b'+n])
        bars = candles(raw(symbol),day)
        if bars:
            prices = {b['date'][:10]:b['close'] for b in bars}
            if symbol in cfg['validationSymbols'] and list(prices)[-253:] != list(bench)[-253:]:
                raise ValueError(f'Incomplete daily alignment for {symbol}')
            p = list(prices.values())
            s['kiteClose'] = p[-1]
            if s['close'] is not None and abs(s['close']-p[-1]) > .01:
                issues.append(f"{symbol} close differs. StockScan {s['close']}, Zerodha {p[-1]}")
            s['lines'] = {n:line(prices,bench,n) for n in (21,63,126,252)}
            if any(abs(a/b-1)>.25 for a,b in zip(p[1:],p)):
                issues.append(symbol+' possible corporate action. Review candles.')
            else:
                s['stage'] = stage(weekly(bars), cfg)
                if s['lines'][252]:
                    scores[key] = momentum([prices[d] for d in sorted(bench)[-253:]])
            if len(p)>=200:
                s['kite200'] = mean(p[-200:])
            if len(p)>20 and (vol:=mean(b['volume'] for b in bars[-21:-1])):
                s['volumeRatio'] = bars[-1]['volume']/vol
        stocks.append(s)
    missing = set(cfg['validationSymbols']) - {s['symbol'] for s in stocks if s.get('lines')}
    if missing:
        raise ValueError(f'Missing validation candles {sorted(missing)}')
    if len(scores) < cfg['minUniverse'] or not cfg.get('broadMarket'):
        issues.append('MarketRadar rating withheld. Limited universe.')
    ratings = ranks(scores,cfg['minUniverse']) if cfg.get('broadMarket') else {}
    for s in stocks:
        s['rating'] = ratings.get(s['id'])
    for group in groups.values():
        group['covered'] = sum(s['industry']==group['industry'] for s in stocks)
    return dict(day=day, benchmarkDate=max(bench,default=None), universe=len(scores),
                stocks=stocks, groups=[g for g in groups.values() if g['covered']],
                issues=issues, source=prefix.name, kind='Historical snapshot')
