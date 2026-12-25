"""Read-only comparison of the processed snapshot and original daily candles."""
from datetime import date, timedelta
from statistics import mean
from build_dashboard import ROOT, read
from normalize_data import candles
from calculate_stage import weekly
from calculate_rs import relative


def compare():
    snapshot = read(ROOT/'data/processed/latest.json')
    prefix = ROOT/'data/raw'/snapshot['source']
    day = snapshot['day']
    benchmark = candles(prefix.with_name(prefix.name+'-benchmark.txt'),day)
    cutoff = (date.fromisoformat(day)-timedelta(weeks=52)).isoformat()
    def change(bars,n):
        return (bars[-1]['close']/bars[-1-n]['close']-1)*100

    def pair(a,b):
        return ('—' if a is None else f'{a:.2f}') + f' / {b:.2f}'

    calendar = []
    for symbol in read(ROOT/'config/settings.json')['validationSymbols']:
        s = next(x for x in snapshot['stocks'] if x['symbol']==symbol)
        bars = candles(prefix.with_name(prefix.name+'-'+symbol+'.txt'),day)
        p = [b['close'] for b in bars]
        calendar.append((symbol, change(bars,62), s['r3']))
        high = max(b['high'] for b in bars if b['date'][:10]>cutoff)
        w = [b['close'] for b in weekly(bars)]
        metrics = dict(close=p[-1],r3=change(bars,63),r6=change(bars,126),
                       gap=100*(1-p[-1]/high),rel3=relative(change(bars,63),change(benchmark,63)),
                       rel6=relative(change(bars,126),change(benchmark,126)),
                       ma50=mean(p[-50:]),ma200=mean(p[-200:]),ma30=mean(w[-30:]))
        print('|',symbol,'|',' | '.join(pair(s[k],v) for k,v in metrics.items()),
              '|',s['stage'] or 'Unclassified','|')
    print('62-session sensitivity', calendar)
    for n in (62,63,126):
        print(n,benchmark[-1-n]['date'][:10],change(benchmark,n))


if __name__ == '__main__':
    compare()
