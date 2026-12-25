const $ = q => document.querySelector(q)
const data = JSON.parse($('#dataset').textContent)
const {stocks,groups,config:c,past} = data
const esc = x => String(x).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('"','&quot;')
const tabs = ['Sector Radar','Stock Scanner','Emerging RS Leaders','Watchlist']
const views = ['High RS leaders','Fastest RS improvers','Emerging leaders','Near-breakout candidates','Weakening former leaders']
const rules = [
 [s=>s.rs>=c.leader,'RS ≥ '+c.leader],
 [s=>s.d1>0,'Positive 1M change, largest first'],
 [s=>s.rs>=c.emerging && s.d1!=null && s.d1>=c.change,'RS ≥ '+c.emerging+' and 1M change ≥ '+c.change],
 [s=>s.rs>=c.near && s.gap!=null && s.gap<=c.gap,'RS ≥ '+c.near+' and within '+c.gap+'% of high'],
 [s=>s.rs!=null && s.d1!=null && s.rs-s.d1>=c.former && s.d1<=c.drop,'Previous RS ≥ '+c.former+' and change ≤ '+c.drop]]
const radar = {rank:'Rank',industry:'Industry',strength:'Strength',d1:'Δ 1M',count:'Members',out:'Outperforming',acc:'Accumulating',con:'Consolidating',under:'Underperforming',covered:'Scanned'}
if(past.length){
 const [date,,previous]=past.at(-1)
 radar.since='Δ since '+date
 for(const g of groups) g.since=previous[g.industry]==null?null:g.strength-previous[g.industry]
}
const cols = {symbol:'Symbol',name:'Company',rs:'StockScan RS',d1:'Δ RS 1M',d3:'Δ RS 3M',cap:'Cap ₹ cr',close:'Close ₹',pe:'P/E',gap:'Below 52W high',rel3:'vs Nifty 500 3M',r3:'Return 3M',r6:'Return 6M',r12:'Return 1Y',stage:'Stage est.',forensic:'Forensic',sector:'Sector',industry:'Industry',rating:'MarketRadar RS Rating',peer:'vs industry 3M',dw:'Δ RS 1W',d6:'Δ RS 6M',r1:'Return 1M',rel1:'vs Nifty 500 1M',rel6:'vs Nifty 500 6M',rel12:'vs Nifty 500 1Y',ma50:'SMA 50D',ma200:'SMA 200D',ma30:'SMA 30W',volumeRatio:'Volume / avg 20D',roce:'ROCE',opm:'OPM',debt:'Debt / equity',exchange:'Exchange'}
const defaults = {cap:c.minCap,rs:c.minRS,...(data.report?.filters||{})}
let prefs = {}, persistent = true
try { prefs = JSON.parse(localStorage.getItem('radar.v1')) || {} } catch {persistent=false}
let {filters:f={...defaults},watch=[],hidden=Object.keys(cols).slice(19)}=prefs
if(data.report) f={...defaults}
let tab=0, view=0, key='strength', dir=-1, rows=[], fields=[]
function save(){
 try {localStorage.setItem('radar.v1',JSON.stringify({filters:f,watch,hidden}))}
 catch {persistent=false; $('#storage').textContent='Session only · storage unavailable'}
}
const fmt = x => x==null?'—':typeof x==='number'?x.toLocaleString('en-IN',{maximumFractionDigits:2}):esc(x)
const pct = /^(r\d+|rel\d+|peer|gap|roce|opm)$/
function cell(k,v){
 if(v==null) return '<span class="muted">'+(data.report?.filters.rs===null?'N/A':'—')+'</span>'
 if(k==='strength') return '<b>'+fmt(v)+'</b><meter min="0" max="100" value="'+v+'"></meter>'
 if(k==='stage') return ['','1 · Basing','2 · Advancing','3 · Topping','4 · Declining'][v]
 const signed=/^(since|d[136w]|r\d+|rel\d+|peer)$/.test(k)
 return '<span class="'+(signed && v?(v>0?'up':'down'):k==='rs'?'score':'')+'">'+(signed&&v>0?'+':'')+fmt(v)+(pct.test(k)?'%':'')+'</span>'
}
function options(k,label,list){
 return '<label>'+label+'<select id="'+k+'"><option value="">All</option>'+[...new Set(list)].sort().map(x=>'<option '+(f[k]===x?'selected':'')+'>'+esc(x)+'</option>').join('')+'</select></label>'
}
const limits = {cap:['Min cap ₹ cr','cap',1],max:['Max cap ₹ cr','cap',-1],rs:['Min RS','rs',1],delta:['Min Δ RS 1M','d1',1],pe:['Max P/E','pe',-1],forensic:['Min forensic','forensic',1],gap:['Max gap %','gap',-1]}
function matches(s){
 return (!f.q || (s.symbol+' '+s.name).toLowerCase().includes(f.q.trim().toLowerCase())) &&
 ['sector','industry','stage'].every(k=>!f[k]||String(s[k]??'U')===f[k]) &&
 (!f.theme||s.themes.includes(f.theme)) && (!f.positive||s.d1>0) &&
 Object.entries(limits).every(([k,[,field,sign]])=>f[k]==null||f[k]===''||(s[field]!=null && sign*s[field]>=sign*Number(f[k])))
}
function filters(){
 return '<section id="filters"><label>Search<input type="search" placeholder="Company or ticker" id="q" value="'+esc(f.q||'')+'"></label>'+
 options('sector','Sector',stocks.map(s=>s.sector))+options('industry','Industry',groups.map(g=>g.industry))+options('theme','Theme',stocks.flatMap(s=>s.themes))+
 options('stage','Stage estimate',['1','2','3','4','U']).replace('>U</option>',' value="U">Unclassified</option>')+
 Object.entries(limits).map(([k,[label]])=>'<label>'+label+'<input type="number" step="any" id="'+k+'" value="'+esc(f[k]??'')+'"></label>').join('')+
 '<label><input type="checkbox" id="positive" '+(f.positive?'checked':'')+'> Positive Δ RS 1M</label><button id="clear">Clear</button><button id="reset">Defaults</button></section>'
}
function openTab(i){
 tab=i; key=i===0?'strength':i===2&&view!==0?'d1':'rs'; dir=i===2&&view===4?1:-1
 if(i===1 && data.report){key=data.report.sort;dir=data.report.direction}
 $('nav').innerHTML=tabs.map((t,j)=>'<button data-tab="'+j+'" class="'+(i===j?'active':'')+'">'+t+(j===3?' · '+watch.length:'')+'</button>').join('')
 $('#page').innerHTML=(i===1?filters():i===2?'<div class="views">'+views.map((v,j)=>'<button data-view="'+j+'" class="'+(j===view?'active':'')+'">'+v+'</button>').join('')+'</div>':'')+
 '<div class="bar"><h2>'+['Industry strength','Scanner results',views[view],'Research watchlist'][i]+'</h2><span id="count"></span>'+
 (i?'<details><summary>Columns</summary><aside>'+Object.keys(cols).slice(1).map(k=>'<label><input type="checkbox" data-col="'+k+'" '+(hidden.includes(k)?'':'checked')+'>'+cols[k]+'</label>').join('')+'</aside></details>':'')+
 '<button id="csv">Export CSV ↓</button></div><p>'+['Ranks and breadth cover the StockScan universe. Select an industry to scan its listed companies.','Select a ticker for history and benchmark comparisons.',rules[view][1]+' · All screened companies','Saved in this browser · Select a star to remove'][i]+'</p><div class="grid"></div>'
 draw()
}
function draw(){
 const labels=tab?cols:radar
 fields=Object.keys(labels).filter(k=>!tab||!hidden.includes(k))
 rows=tab===0?[...groups]:stocks.filter(tab===1?matches:tab===2?rules[view][0]:s=>watch.includes(s.id))
 rows.sort((a,b)=>a[key]==null?Number(b[key]!=null):b[key]==null?-1:dir*(typeof a[key]==='string'?a[key].localeCompare(b[key]):a[key]-b[key]))
 $('#count').textContent=rows.length+' '+(tab?'stocks':'industries')
 $('.grid').innerHTML='<table><thead><tr>'+(tab?'<th>Save</th>':'')+fields.map(k=>'<th><button data-sort="'+k+'">'+labels[k]+(key===k?(dir<0?' ↓':' ↑'):'')+'</button></th>').join('')+'</tr></thead><tbody>'+
 rows.map((s,i)=>'<tr '+(tab?'':'data-group="'+i+'"')+'>'+(tab?'<td><button aria-label="Watch '+esc(s.symbol)+'" data-star="'+s.id+'">'+(watch.includes(s.id)?'★':'☆')+'</button></td>':'')+
 fields.map(k=>'<td>'+((!tab&&k==='industry')||k==='symbol'?'<button class="link" data-detail="'+i+'">'+fmt(s[k])+'</button>':cell(k,s[k]))+'</td>').join('')+'</tr>').join('')+'</tbody></table>'+
 (rows.length?'':'<p class="empty">'+(tab===3?'Use ☆ in the scanner to save a company.':'No matches for these criteria.')+'</p>')
}

function detail(s){
 const history=past.filter(([,map])=>map[s.id]).map(([date,map])=>[date,...map[s.id]])
 history.push([data.day,s.rs,s.close,s.rel3,s.peer])
 $('article').innerHTML='<h2>'+esc(s.name)+'</h2><p>'+esc(s.exchange+':'+s.symbol+' · '+s.industry)+'</p>'+
 '<table><tr><th>Date</th><th>RS</th><th>Close</th><th>vs Nifty 500 3M %</th><th>vs peers 3M %</th></tr>'+
 history.reverse().map(r=>'<tr>'+r.map(x=>'<td>'+fmt(x)+'</td>').join('')+'</tr>').join('')+'</table>'+
 (s.lines?'<h3>Relative strength line · Nifty 500 = benchmark</h3><select id="period"><option value="21">1M</option><option selected value="63">3M</option><option value="126">6M</option><option value="252">12M</option></select><div id="plot"></div><p>Zerodha close ₹'+fmt(s.kiteClose)+' · SMA 200D ₹'+fmt(s.kite200)+' · Volume / 20D avg '+fmt(s.volumeRatio)+'</p>':'<p>No daily candles for this company.</p>')+
 '<p>Weinstein estimate · '+(s.stage?cell('stage',s.stage):'Unclassified')+'</p><a target="_blank" rel="noopener" href="https://www.stockscans.in/company/'+encodeURIComponent(s.exchange)+':'+encodeURIComponent(s.symbol)+'">StockScan company report ↗</a>'
 if(s.lines){
  const plot=()=>{
   const line=s.lines[$('#period').value]
   if(!line.length){$('#plot').textContent='Insufficient aligned sessions';return}
   const y=line.map(r=>r[1]),min=Math.min(...y),range=Math.max(...y)-min||1
   const points=y.map((v,i)=>[i*500/(y.length-1),115-110*(v-min)/range].join(',')).join(' ')
   $('#plot').innerHTML='<svg viewBox="0 0 500 120"><polyline points="'+points+'" stroke="currentColor" fill="none" stroke-width="2"/></svg>'+line[0][0]+' → '+data.day+' · 100 → '+fmt(y.at(-1))+' · '+(y.at(-1)>100?'Improving':y.at(-1)<100?'Weakening':'Flat')
  }
  $('#period').onchange=plot;plot()
 }
 $('dialog').showModal()
}
function csv(){
 const quote=v=>'"'+String(typeof v==='string'&&/^[=+@-]/.test(v)?"'"+v:v??'').replaceAll('"','""')+'"'
 const lines=[fields.map(k=>(tab?cols:radar)[k]),...rows.map(s=>fields.map(k=>s[k]))]
 const a=document.createElement('a')
 a.href=URL.createObjectURL(new Blob(['\uFEFF'+lines.map(r=>r.map(quote).join(',')).join('\r\n')],{type:'text/csv'}))
 a.download='MarketRadar-'+data.day+'.csv';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000)
}
document.oninput=({target:t})=>{
 if(t.closest('#filters')){f[t.id]=t.type==='checkbox'?t.checked:t.value;save();draw()}
 if(t.dataset.col){
  hidden=Object.keys(cols).filter(k=>k!=='symbol'&&!document.querySelector('[data-col="'+k+'"]').checked)
  save();draw()
 }
}
document.onclick=({target:t})=>{
 const a=t.dataset, group=t.closest('[data-group]')
 if(group){f={industry:rows[group.dataset.group].industry};save();openTab(1)}
 else if(a.tab!=null) openTab(+a.tab)
 else if(a.view!=null){view=+a.view;openTab(2)}
 else if(a.sort){dir=key===a.sort?-dir:-1;key=a.sort;draw()}
 else if(a.star){
  watch=watch.includes(a.star)?watch.filter(x=>x!==a.star):[...watch,a.star]
  save();$('[data-tab="3"]').textContent='Watchlist · '+watch.length;draw()
 }
 else if(a.detail!=null) detail(rows[a.detail])
 else if(t.id==='reset'||t.id==='clear'){f=t.id==='clear'?{}:{...defaults};save();openTab(1)}
 else if(t.id==='csv')csv()
 else if(t.id==='dismiss')$('dialog').close()
}
$('#asof').textContent=data.kind+'  ·  '+data.day
$('#meta').innerHTML='<b>'+stocks.length+'</b> companies <b>'+groups.length+'</b> industries <b>'+stocks.filter(s=>s.rs>=c.leader).length+'</b> RS ≥ '+c.leader+' <b>'+stocks.filter(s=>s.d1>0).length+'</b> improving 1M <span id="storage"></span>'
$('#info').innerHTML='<details open><summary>Coverage & missing values</summary><p>'+Object.entries(data.missing).map(([k,n])=>(cols[k]||k)+' '+n).join(' · ')+'</p></details>'+
 '<p>StockScan · All screen matches. Members shows the strength universe. Zerodha · '+stocks.filter(s=>s.lines).length+' stocks with daily candles. Nifty 500 through '+fmt(data.benchmarkDate)+'. Eligible histories '+data.universe+'. Adjustment status unverified. Stage — means insufficient or ambiguous evidence.</p>'+
 '<p>'+esc(data.issues.join(' '))+'</p><p>Refreshed '+esc(data.refresh)+' · Research screens only · <a href="../METHODOLOGY.md">Methodology</a></p>'
if(data.report){
 $('#asof').textContent='Market data · '+data.day
 $('#info').innerHTML='<details open><summary>Missing values</summary><p>'+Object.entries(data.missing).map(([k,n])=>(cols[k]||k)+' '+n).join(' · ')+'</p></details><p>'+esc(data.issues.join(' '))+'</p>'
}
save();openTab(data.report?1:0)
