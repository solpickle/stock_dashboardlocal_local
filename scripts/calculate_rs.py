from statistics import mean
from bisect import bisect_left, bisect_right


def relative(stock, benchmark):
    if stock is None or benchmark is None or benchmark <= -100:
        return None
    return round(100 * ((100 + stock) / (100 + benchmark) - 1), 3)


def momentum(prices):
    if len(prices) < 253 or any(not p or p < 0 for p in prices[-253:]):
        return None
    p = prices[::-63][:5]
    return sum(w * (a/b - 1) for w, a, b in zip([40, 20, 20, 20], p, p[1:]))


def ranks(scores, minimum=500):
    values = sorted(s for s in scores.values() if s is not None)
    if len(values) < max(2, minimum):
        return {}
    def percentile(s):
        mid = (bisect_left(values, s) + bisect_right(values, s) - 1) / 2
        return round(1 + 98 * mid / (len(values) - 1))
    return {k: percentile(s) for k, s in scores.items() if s is not None}


def line(stock, index, sessions):
    dates = sorted(index)[-sessions-1:]
    if len(dates) <= sessions or any(not stock.get(d) or not index[d] for d in dates):
        return []
    ratios = [stock[d]/index[d] for d in dates]
    return [[d, round(100*r/ratios[0], 4)] for d, r in zip(dates, ratios)]
