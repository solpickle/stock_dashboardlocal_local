from datetime import date
from statistics import mean


def weekly(candles):
    weeks = {}
    for c in candles:
        key = date.fromisoformat(c['date'][:10]).isocalendar()[:2]
        w = weeks.setdefault(key, dict(c, volume=0))
        w.update(high=max(w['high'], c['high']), low=min(w['low'], c['low']),
                 close=c['close'], volume=w['volume']+c['volume'])
    return list(weeks.values())


def stage(bars, cfg):
    if len(bars) < 34:
        return None
    p = [w['close'] for w in bars]
    ma = mean(p[-30:])
    slope = 100*(ma/mean(p[-34:-4])-1)
    gap = 100*(p[-1]/ma-1)
    def bounds(group):
        return max(w['high'] for w in group), min(w['low'] for w in group)
    changes = [a-b for a,b in zip(bounds(bars[-4:]), bounds(bars[-8:-4]))]
    threshold = cfg['stageSlope']
    if slope >= threshold and gap > 0 and min(changes) > 0:
        return 2
    if slope <= -threshold and gap < 0 and max(changes) < 0:
        return 4
    if abs(slope) < threshold and abs(gap) <= cfg['band']:
        prior = 100*(p[-9]/p[-21]-1)
        if prior < -10 and changes[1] >= 0:
            return 1
        if prior > 10 and changes[0] <= 0:
            return 3
    return None
