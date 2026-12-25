"""Offline Windows integration check. Run after generating dashboard/index.html."""
import os
from pathlib import Path
import subprocess
import tempfile
import shutil
import sys

dashboard = Path(__file__).resolve().parents[1]/'dashboard'
chrome = Path(os.environ['ProgramFiles'])/'Google/Chrome/Application/chrome.exe'
if not chrome.exists():
    chrome = Path(os.environ['ProgramFiles(x86)'])/'Microsoft/Edge/Application/msedge.exe'
script = """
<script>
function check(ok, name){ if(!ok) {document.title='FAIL '+name;throw Error(name)};document.title=name }
if(localStorage.getItem('expected')){
 check(watch.includes(localStorage.getItem('expected')),'watch reload')
 openTab(1)
 check(data.report ? rows.length===data.report.matches : f.q==='AKUMS' && rows.length===1,'filter reload')
 document.title='RESTORED'
}else{
check($('#asof').textContent.includes(data.day)&&$('#meta').textContent.includes(stocks.length+' companies'),'coverage')
if(data.report){
 check(tab===1&&rows.length===data.report.matches&&rows.every(s=>(defaults.rs==null||s.rs>=defaults.rs)&&s.cap>=defaults.cap),'report opening')
 check(rows.every((s,i)=>!i||s.rs<=rows[i-1].rs),'opening order')
 openTab(0)
}
const selected=rows[0]
$('[data-group]').click()
check(rows.length===selected.covered && rows.every(s=>s.industry===selected.industry),'industry')
$('#reset').click()
check(rows.length && rows.every(s=>(defaults.rs==null||s.rs>=defaults.rs)&&s.cap>=defaults.cap),'defaults')
$('#clear').click()
$('#sector').value=selected.sector
$('#sector').dispatchEvent(new Event('input',{bubbles:true}))
check(rows.length && rows.every(s=>s.sector===selected.sector),'sector')
$('[data-star]').click()
$('[data-tab="3"]').click()
check(rows.length===1,'watch')
$('[data-star]').click()
check(!rows.length,'remove')
$('[data-tab="2"]').click()
for(let i=0;i<5;i++){$('[data-view="'+i+'"]').click();check(rows.every(rules[i][0]),'leaders'+i)}
openTab(1)
function filter(id,value,expected){
 $('#clear').click()
 const el=$('#'+id)
 if(el.type==='checkbox') el.checked=value
 else el.value=value
 el.dispatchEvent(new Event('input',{bubbles:true}))
 const target=stocks.filter(expected)
 check(target.length===rows.length&&rows.every(expected),'filter '+id)
}
filter('q','akuMs',s=>s.symbol==='AKUMS')
filter('industry',selected.industry,s=>s.industry===selected.industry)
filter('theme',stocks.find(s=>s.industry==='Pharma CRAMS').themes[0],s=>s.industry==='Pharma CRAMS')
filter('stage','U',s=>s.stage==null)
for(const n of [1,2,3,4]) filter('stage',String(n),s=>s.stage===n)
filter('positive',true,s=>s.d1>0)
filter('cap',2000,s=>s.cap>=2000)
filter('max',2000,s=>s.cap!=null&&s.cap<=2000)
filter('delta',10,s=>s.d1>=10)
filter('rs',80,s=>s.rs>=80)
filter('pe',50,s=>s.pe!=null&&s.pe<=50)
filter('forensic',5,s=>s.forensic>=5)
filter('gap',10,s=>s.gap!=null&&s.gap<=10)
$('#clear').click()
check([...document.querySelectorAll('tbody tr')].some((tr,i)=>rows[i].pe==null&&tr.cells[fields.indexOf('pe')+1].textContent===(data.report?.filters.rs===null?'N/A':'—')),'missing')
for(const k of fields.filter(k=>stocks.some(s=>typeof s[k]==='number'))){
 const first=key===k?-dir:-1
 for(const direction of [first,-first]){
  $('[data-sort="'+k+'"]').click()
  check(rows.every((r,i)=>!i||r[k]==null||(rows[i-1][k]!=null&&direction*(r[k]-rows[i-1][k])>=0)),'sort '+k)
 }
}
const toggle=$('[data-col="pe"]')
toggle.click();check(!fields.includes('pe'),'hide');toggle.click()
filter('q','AKUMS',s=>s.symbol==='AKUMS')
let blob
URL.createObjectURL=b=>{blob=b;return 'blob:test'}
HTMLAnchorElement.prototype.click=function(){check(this.download.endsWith('.csv'),'filename')}
$('#csv').click()
check(blob.size>50,'csv')
$('[data-star]').click()
localStorage.setItem('expected',rows[0].id)
detail(stocks.find(s=>s.lines))
check($('#plot polyline'),'chart')
blob.text().then(t=>check(t.trim().split('\\r\\n').length===2&&t.includes('"AKUMS"')&&t.includes('"StockScan RS"'),'PASS'))
}
</script>"""
with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
    base=Path(tmp)
    pagepath=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else dashboard/'index.html'
    if len(sys.argv)==1:
        for asset in ['app.js','styles.css']:
            shutil.copy(dashboard/asset,base)
    html=pagepath.read_text('utf8')
    (base/'check.html').write_text(html.replace('</body>',script+'</body>'),'utf8')
    for page,marker in [(pagepath,'data-detail="0"' if len(sys.argv)>1 else 'data-group="0"'),(base/'check.html','<title>PASS</title>'),(base/'check.html','<title>RESTORED</title>')]:
        result=subprocess.run([str(chrome),'--headless','--disable-background-networking',
            '--host-resolver-rules=MAP * ~NOTFOUND','--proxy-server=127.0.0.1:1',
            '--user-data-dir='+str(base/'profile'),'--virtual-time-budget=3000','--dump-dom',page.as_uri()],
            capture_output=True,timeout=35)
        dom=result.stdout.decode('utf8','replace')
        assert marker in dom,(dom[:350],result.stderr[-300:])
        print(page.name,'passed')
