"""Isolated offline browser test for the LAURUSLABS acceptance report."""
from pathlib import Path
import tempfile
import subprocess
import os
import sys

chrome = Path(os.environ['ProgramFiles'])/'Google/Chrome/Application/chrome.exe'
if not chrome.exists():
    chrome = Path(os.environ['ProgramFiles(x86)'])/'Microsoft/Edge/Application/msedge.exe'
script = """
<script>
function assertChart(value,name){
 if(!value){document.title='FAIL '+name;throw Error(name)}
}
function clickButton(group,name){
 Array.from($(group).children).find(b=>b.textContent===name).click()
}
window.addEventListener('error',e=>document.title='ERROR '+e.message)
setTimeout(()=>{
 assertChart(frame==='weekly' && $('chart').querySelector('canvas') && $('relative').querySelector('polyline'),'initial '+$('window').textContent)
 assertChart($('quarters').querySelectorAll('th').length===9 && $('annual').textContent.includes('FY26'),'periods')
 const old=$('quarters').textContent
 clickButton('growth','QoQ')
 assertChart(old!==$('quarters').textContent && $('quarters').textContent.includes('QoQ'),'QoQ')
 clickButton('frame','Daily')
 clickButton('range','3M')
 clickButton('scale','Log')
 setTimeout(()=>{
  const r=axis.getVisibleLogicalRange()
  assertChart(bars.length===d.daily.length && price.data().length===d.daily.length && r.to-r.from<70 && r.to-r.from>50,'daily range '+JSON.stringify(r))
  assertChart(chart.priceScale('right').options().mode===1,'log')
  const box=$('chart').getBoundingClientRect()
  const el=document.elementFromPoint(box.x+100,box.y+75)
  for(const event of ['mouseenter','mouseover','mousemove']) el.dispatchEvent(new MouseEvent(event,{bubbles:true,clientX:box.x+100,clientY:box.y+75,view:window}))
  setTimeout(()=>{
   assertChart(!$('quote').textContent.includes(d.day),'hover '+$('quote').textContent)
   axis.setVisibleLogicalRange({from:r.from-40,to:r.to-40})
   setTimeout(()=>{
    assertChart(axis.getVisibleLogicalRange().to<r.to-30,'pan')
    clickButton('range','Max')
    clickButton('scale','Linear')
    setTimeout(()=>{
     assertChart(axis.getVisibleLogicalRange().from<1 && $('endpoint').textContent.startsWith('100'),'max')
     document.title='SNAPSHOT PASS'
    },300)
   },300)
  },250)
 },350)
},500)
</script>"""
with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
    base=Path(tmp)
    file=base/'snapshot.html'
    html=Path(sys.argv[1]).read_text('utf8')
    # Advance animation frames on the headless virtual clock during interactions.
    html=html.replace('<head>','<head><script>window.requestAnimationFrame=f=>setTimeout(()=>f(performance.now()),16);window.cancelAnimationFrame=clearTimeout</script>',1)
    file.write_text(html.replace('</body>',script+'</body>'),'utf8')
    r=subprocess.run([str(chrome),'--headless','--disable-background-networking',
        '--host-resolver-rules=MAP * ~NOTFOUND','--proxy-server=127.0.0.1:1',
        '--window-size=1560,1050','--user-data-dir='+str(base/'profile'),
        '--virtual-time-budget=5000','--dump-dom',file.as_uri()],capture_output=True,timeout=35)
    dom=r.stdout.decode('utf8','replace')
    assert '<title>SNAPSHOT PASS</title>' in dom,dom[:500]
    print('Offline snapshot passed')
