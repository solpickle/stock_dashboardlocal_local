"""Build one offline snapshot from a public MCP batch."""
import argparse
import json
import re
from datetime import date, datetime
from statistics import mean
from pathlib import Path

from calculate_stage import weekly
from calculate_rs import relative
from normalize_data import candles, number, table, FIELDS, KEYS
from report import ROOT, IST, read, save_pair


def growth(value, prior, floor):
    if value is None or prior is None or prior <= floor:
        return None
    return round(100*(value/prior-1), 2)


def statements(path, basis, quarterly):
    text = path.read_text(encoding='utf8')
    if basis.lower()+' '+('quarterly' if quarterly else 'annual') not in text.lower():
        raise ValueError('Check statement basis and frequency')
    data = {}
    for label, *values in table(path):
        if label == '₹ Cr':
            periods = values
            continue
        if label in ('Revenue','Operating Profit','OPM %','PAT','EPS (₹)',
                     'Total Borrowings','Operating Cash Flow','Free Cash Flow'):
            for period, value in zip(periods,values,strict=True):
                if period != 'TTM':
                    data.setdefault(period,{})[label] = number(value)
    def ordinal(p):
        if not re.fullmatch(r'Q[1-4] FY\d\d' if quarterly else r'FY\d\d',p):
            raise ValueError(p)
        return int(p[-2:])*4 + (int(p[1]) if quarterly else 0)
    if not data or list(data)!=sorted(data,key=ordinal):
        raise ValueError('Missing or out-of-order financial periods')
    if quarterly:
        by_id = {ordinal(p):r for p,r in data.items()}
        for p,row in data.items():
            for mode,lag in [('YoY',4),('QoQ',1)]:
                prev = by_id.get(ordinal(p)-lag,{})
                row[mode] = {k:growth(row.get(k),prev.get(k),floor) for k,floor in
                             [('Revenue',1),('PAT',1),('EPS (₹)',.1)]}
    return data


def ema(values,n):
    result = [None]*len(values)
    if len(values)>=n:
        result[n-1] = mean(values[:n])
        for i in range(n,len(values)):
            result[i] = result[i-1]+2/(n+1)*(values[i]-result[i-1])
    return result


def series(bars, benchmark, weekly_mode=False):
    source = weekly(bars) if weekly_mode else bars
    if weekly_mode:
        ends = {date.fromisoformat(b['date'][:10]).isocalendar()[:2]:b['date'][:10] for b in bars}
        dates = list(ends.values())
    else:
        dates = [b['date'][:10] for b in bars]
    closes = [b['close'] for b in source]
    volumes = [b['volume'] for b in source]
    e9,e21 = ema(closes,9),ema(closes,21)
    result, weeks = [], {}
    for i,(b,day) in enumerate(zip(source,dates,strict=True)):
        weeks[date.fromisoformat(day).isocalendar()[:2]] = b['close']
        result.append(dict(time=day, **{k:b[k] for k in ('open','high','low','close','volume')},
                           benchmark=benchmark.get(day),ema9=e9[i],ema21=e21[i],
                           sma30=mean(list(weeks.values())[-30:]) if len(weeks)>=30 else None,
                           vma=mean(volumes[i-19:i+1]) if i>=19 else None))
    return result


def prepare(folder,cutoff,years,frame,count):
    d = read(folder/'profile.json')
    day = d['day']
    if date.fromisoformat(day)>date.fromisoformat(cutoff) or min(years,count)<1:
        raise ValueError('Check cutoff, years and quarters')
    def raw(key):
        return folder/(key+'.txt')
    symbol = d['symbol']
    key,name,_,_,sector,industry,*_ = next(r for r in table(raw('find')) if r[2]==symbol)
    def token(file,identifier):
        return next(r['instrument_token'] for r in read(raw(file))['data'] if r['id']==identifier)
    d.update(name=name,sector=sector,industry=industry,companyKey=key,
             token=token('instrument',d['exchange']+':'+symbol),
             benchmarkToken=token('benchmark_search','NSE:NIFTY 500'),
             cutoff=cutoff,years=years,frame=frame,count=count,batch=folder.name)
    ratios = iter(table(raw('ratios')))
    if '('+key+')' not in next(ratios)[1]:
        raise ValueError('Wrong ratio company')
    names = dict(zip(FIELDS,KEYS))
    d['metrics'] = m = {names.get(k,k):number(v) for k,v in ratios}
    bars = candles(raw('prices'),day)
    index = candles(raw('index'),day)
    if not bars or not index:
        raise ValueError('Missing historical data')
    warnings = []
    for b in bars+index:
        if not (0<b['low']<=min(b['open'],b['close'])<=max(b['open'],b['close'])<=b['high']
                and b['volume']>=0):
            raise ValueError('Invalid OHLCV '+b['date'])
    if any(b['volume']==0 for b in bars):
        warnings.append('Zero-volume stock sessions present.')
    for a,b in zip(bars,bars[1:]):
        if abs(b['close']/a['close']-1)>.25:
            warnings.append('Possible corporate action on '+b['date'][:10]+'.')
    if m.get('close') is None or abs(m['close']-bars[-1]['close'])>.01:
        warnings.append('StockScan close unavailable or different. Header uses Zerodha.')
    benchmark = {b['date'][:10]:b['close'] for b in index}
    d['daily'] = daily = series(bars,benchmark)
    d['weekly'] = series(bars,benchmark,True)
    if [r['time'] for r in daily]!=list(benchmark):
        warnings.append('Session calendars differ. Unmatched comparisons are unavailable.')
    prices = {r['time']:r['close'] for r in daily}
    d['relative'] = {}
    for period,n in [('1M',21),('3M',63),('6M',126),('12M',252)]:
        window = list(benchmark)[-n-1:]
        value = None
        if len(window)==n+1 and all(t in prices for t in window):
            start = window[0]
            value = relative(100*(prices[day]/prices[start]-1),100*(benchmark[day]/benchmark[start]-1))
        d['relative'][period] = value
    q = statements(raw('quarterly'),d['basis'],True)
    a = statements(raw('annual'),d['basis'],False)
    if len(q)<count+4:
        warnings.append('Quarterly history limits growth comparisons.')
    if raw('fy').exists():
        for row in table(raw('fy')):
            if row[0] in a and len(row)==10 and number(row[3])==a[row[0]].get('Total Borrowings'):
                a[row[0]].update(ROCE=number(row[8]),ROE=number(row[9]))
    if raw('qcheck').exists():
        for row in table(raw('qcheck')):
            if row[0] in q and len(row)==8:
                for key,i,tol in [('Revenue',1,1),('Operating Profit',3,1),('OPM %',4,.11),('PAT',5,1),('EPS (₹)',7,.02)]:
                    x,y = q[row[0]].get(key),number(row[i])
                    if x is not None and y is not None and abs(x-y)>tol:
                        warnings.append(f'Check {key} for {row[0]} against summary.')
    d.update(quarters=q,annual=dict(list(a.items())[-5:]),warnings=warnings)
    return d


def render(d):
    template = (ROOT/'templates/company_snapshot.html').read_text(encoding='utf8')
    vendor = ROOT/'templates/vendor'
    library = (vendor/'lightweight-charts.js').read_text(encoding='utf8')
    license_text = '\n'.join((vendor/f).read_text(encoding='utf8') for f in ['NOTICE.txt','LICENSE.txt'])
    return (template.replace('@@LIB@@',library).replace('@@LICENSE@@',license_text)
            .replace('@@DATA@@',json.dumps(d,allow_nan=False).replace('<',r'\u003c')))


if __name__=='__main__':
    now = datetime.now(IST)
    p = argparse.ArgumentParser()
    p.add_argument('folder',type=Path)
    p.add_argument('--name')
    p.add_argument('--date',default=now.date().isoformat())
    p.add_argument('--years',type=int,default=3)
    p.add_argument('--frame',choices=['daily','weekly'],default='weekly')
    p.add_argument('--quarters',type=int,default=8)
    args = p.parse_args()
    data = prepare(args.folder,args.date,args.years,args.frame,args.quarters)
    data['execution'] = now.isoformat(timespec='seconds')
    print(data['day'],len(data['daily']),len(data['weekly']),data['warnings'])
    for path in save_pair(ROOT/'reports'/now.date().isoformat(),args.name or 'company_snapshot_'+data['symbol'],
                          render(data),data,data_suffix=True):
        print(path)
