"""Render one immutable research pair. MCP acquisition belongs to Codex."""
import argparse
import json
import re
from datetime import date, datetime, timedelta, timezone
from html import escape
from pathlib import Path

from build_dashboard import ROOT, read
from normalize_data import normalize, KEYS
from validate_data import validate

IST = timezone(timedelta(hours=5, minutes=30))


def save_pair(folder, name, html, data, *, data_suffix=False):
    if not re.fullmatch(r'[A-Za-z0-9_&.-]+' if data_suffix else '[a-z0-9_]+', name):
        raise ValueError('Use lowercase letters, digits and underscores')
    payload = json.dumps(data, ensure_ascii=False, allow_nan=False, indent=2)
    folder.mkdir(parents=True, exist_ok=True)
    version = 1
    while True:
        stem = name if version == 1 else f'{name}_v{version}'
        paths = [folder/(stem+ext) for ext in ('.html','_data.json' if data_suffix else '.json')]
        if not any(p.exists() for p in paths):
            break
        version += 1
    created = []
    try:
        for path, content in zip(paths, (html,payload)):
            with path.open('x',encoding='utf8') as f:
                created.append(path)
                f.write(content)
    except Exception:
        for path in created:
            path.unlink(missing_ok=True)
        raise
    return paths


def scan(args):
    industries = list(dict.fromkeys(args.industries))
    cfg = read(ROOT/'config/settings.json')
    cfg.update(validationSymbols=[], optionalBenchmark=True, broadMarket=False,
               minCap=args.cap, minRS=args.rs)
    d = normalize(args.prefix,cfg,{i:[i] for i in industries})
    validate(d)
    stocks = d['stocks']
    filters = dict(cap=args.cap,rs=args.rs)
    if args.change is not None:
        filters['delta'] = args.change
    def eligible(s):
        return all(v is None or (s[k] is not None and s[k]>=v) for k,v in
                   [('d1' if k=='delta' else k,v) for k,v in filters.items()])
    matches = sum(map(eligible,stocks))
    histories = sum(bool(s.get('lines')) for s in stocks)
    d['missing'] = {k:n for k in KEYS+['stage','rating','rel3'] if
                    (n:=sum(s.get(k) is None for s in stocks))}
    d.update(config=cfg,past=[],report=dict(filters=filters,sort=args.sort,
             direction=1 if args.asc else -1,matches=matches),title='Sector RS scan',
             coverage=f"{len(stocks)} companies · {matches} opening matches · "+' / '.join(industries),
             sources='StockScan screens, ratios and industry strength',
             parameters=f"Cap ≥ ₹{args.cap:g} crore · "+('No minimum RS' if args.rs is None else f'RS ≥ {args.rs:g}')+
             (f" · Δ RS 1M ≥ {args.change:g}" if args.change is not None else '')+
             f" · {args.sort} {'ascending' if args.asc else 'descending'}",
             methodology='StockScan RS changes are points. Relative 3M uses the ratio of stock and Nifty 500 gross returns. Stage estimates use 30-week slope and price structure. Industry screens can exceed strength membership. Latest ratio dates are inferred from the batch.')
    if histories or d['benchmarkDate']:
        d['sources'] += f' · Zerodha daily candles for {histories} stocks'
        if d['benchmarkDate']:
            d['sources'] += ' and Nifty 500'
    d['warnings'] = (f"{d['missing'].get('rs',0)} missing RS · {d['missing'].get('stage',0)} unclassified stages · "
                     "Market-wide rating unavailable · Adjustment status unverified")
    if args.note:
        d['warnings'] += ' · '+args.note
    return d


def narrative(d):
    sections = []
    if not d['sections']:
        raise ValueError('No research sections')
    for section in d['sections']:
        headers = section['columns']
        if not headers or any(len(row)!=len(headers) for row in section['rows']):
            raise ValueError('Check research table dimensions')
        head = ''.join('<th>'+escape(h)+'</th>' for h in headers)
        rows = ''.join('<tr>'+''.join('<td>'+escape(str(v) if v is not None else '—')+'</td>'
                       for v in row)+'</tr>' for row in section['rows'])
        sections.append(f"<h2>{escape(section['heading'])}</h2><p>{escape(section['analysis'])}</p>"
                        f'<div class="grid"><table><thead><tr>{head}</tr></thead><tbody>{rows}</tbody></table></div>')
    return ''.join(sections)


def render(d, now):
    d['execution'] = now.isoformat(timespec='seconds')
    if date.fromisoformat(d['day'])>now.date():
        raise ValueError('Future market date')
    required = ('title','sources','parameters','coverage','warnings','methodology')
    if any(not str(d.get(k) or '').strip() for k in required):
        raise ValueError('Incomplete research metadata')
    summary = (f"<section><h2>{escape(d['title'])}</h2><p>Research date {now.date()} IST · Market data {d['day']}<br>"+
               '<br>'.join(escape(d[k]) for k in required[1:4])+
               f"</p><details><summary style='color:#ebbc76'> {escape(d['warnings'])}</summary>"
               f"<p>{escape(d['methodology'])}</p></details></section>")
    layout = 'scan' if 'report' in d else 'research'
    template = (ROOT/'templates'/f'{layout}.html').read_text(encoding='utf8')
    css = (ROOT/'dashboard/styles.css').read_text(encoding='utf8')
    html = template.replace('<link rel="stylesheet" href="styles.css">','<style>'+css+'</style>')
    if layout=='scan':
        js = (ROOT/'dashboard/app.js').read_text(encoding='utf8')
        payload = json.dumps(d,allow_nan=False).replace('<',r'\u003c')
        html = html.replace('<script src="app.js"></script>','<script>'+js+'</script>')
        html = html.replace('@@DATA@@',payload)
    else:
        html = html.replace('@@SECTIONS@@',narrative(d))
    return html.replace('<main>','<main>'+summary,1)


def main():
    parser = argparse.ArgumentParser()
    modes = parser.add_subparsers(dest='mode',required=True)
    s = modes.add_parser('scan')
    s.add_argument('prefix',type=Path)
    s.add_argument('industries',nargs='+')
    s.add_argument('--cap',type=float,default=1000)
    s.add_argument('--rs',type=float,default=70)
    s.add_argument('--no-min-rs',dest='rs',action='store_const',const=None)
    s.add_argument('--data-suffix',action='store_true')
    s.add_argument('--change',type=float)
    s.add_argument('--sort',choices=['rs','cap','d1','d3','close','pe','gap','r3','r6','rel3','forensic'],default='rs')
    s.add_argument('--asc',action='store_true')
    s.add_argument('--note')
    s.add_argument('--name',default='sector_rs_scan')
    r = modes.add_parser('research')
    r.add_argument('input',type=Path)
    r.add_argument('--name',required=True)
    args = parser.parse_args()
    now = datetime.now(IST)
    d = scan(args) if args.mode=='scan' else read(args.input)
    html = render(d,now)
    print(d['day'],d['coverage'])
    for p in save_pair(ROOT/'reports'/now.date().isoformat(),args.name,html,d,data_suffix=getattr(args,'data_suffix',False)):
        print(p)


if __name__=='__main__':
    main()
