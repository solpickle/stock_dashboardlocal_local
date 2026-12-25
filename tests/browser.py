"""Offline Windows integration check. Run after generating dashboard/index.html."""
import os
from pathlib import Path
import subprocess
import tempfile
import shutil

dashboard = Path(__file__).resolve().parents[1]/'dashboard'
chrome = Path(os.environ['ProgramFiles'])/'Google/Chrome/Application/chrome.exe'
if not chrome.exists():
    chrome = Path(os.environ['ProgramFiles(x86)'])/'Microsoft/Edge/Application/msedge.exe'
script = """
<script>
function check(ok, name){ if(!ok) throw Error(name);document.title=name }
const selected=rows[0]
$('[data-group]').click()
check(rows.length===selected.covered && rows.every(s=>s.industry===selected.industry),'industry')
$('#reset').click()
check(rows.length && rows.every(s=>s.rs>=70&&s.cap>=1000),'defaults')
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
detail(stocks.find(s=>s.lines))
check($('#plot polyline'),'PASS')
</script>"""
with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
    base=Path(tmp)
    for asset in ['app.js','styles.css']:
        shutil.copy(dashboard/asset,base)
    html=(dashboard/'index.html').read_text('utf8')
    (base/'check.html').write_text(html.replace('</body>',script+'</body>'),'utf8')
    for page,marker in [(dashboard/'index.html','data-group="0"'),(base/'check.html','<title>PASS</title>')]:
        result=subprocess.run([str(chrome),'--headless','--disable-background-networking',
            '--host-resolver-rules=MAP * ~NOTFOUND','--proxy-server=127.0.0.1:1',
            '--user-data-dir='+str(base/'profile'),'--dump-dom',page.as_uri()],
            capture_output=True,timeout=35)
        dom=result.stdout.decode('utf8','replace')
        assert marker in dom,(dom[:350],result.stderr[-300:])
        print(page.name,'passed')
