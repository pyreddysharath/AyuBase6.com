#!/usr/bin/env python3
"""Start-up performance of index.html on a slowed-down phone (CPU x4, 361px wide), median of 5 runs.
  python3 tools/perf.py <label>   saves tests/perf/<label>.json     python3 tools/perf.py compare <a> <b>"""
import sys, os, json, gzip, statistics, http.server, threading, socketserver, functools
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
out=os.path.join(root,'tests','perf')
if sys.argv[1]=='compare':
    a=json.load(open(os.path.join(out,sys.argv[2]+'.json'))); b=json.load(open(os.path.join(out,sys.argv[3]+'.json')))
    for k in a:
        if isinstance(a[k],(int,float)) and k in b:
            d=b[k]-a[k]; pct=(d/a[k]*100) if a[k] else 0
            print('%-28s %12s -> %12s   %+.1f%%'%(k,a[k],b[k],pct))
    sys.exit(0)
from playwright.sync_api import sync_playwright
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
srv=socketserver.TCPServer(('127.0.0.1',0),functools.partial(H,directory=root)); port=srv.server_address[1]
threading.Thread(target=srv.serve_forever,daemon=True).start()
raw=open(os.path.join(root,'index.html'),'rb').read()
res={'label':sys.argv[1],'bytes_raw':len(raw),'bytes_gzip':len(gzip.compress(raw,6))}
INIT="""window.__m={boot:null,lt:0,ltn:0};new PerformanceObserver(function(l){l.getEntries().forEach(function(e){window.__m.lt+=e.duration;window.__m.ltn++})}).observe({entryTypes:['longtask']});
(function w(){var d=document.documentElement;if(d&&!d.classList.contains('ayu-boot')&&window.__m.seen){window.__m.boot=Math.round(performance.now());return}if(d&&d.classList.contains('ayu-boot'))window.__m.seen=1;setTimeout(w,20)})()"""
runs=[]
with sync_playwright() as p:
    b=p.chromium.launch()
    for i in range(5):
        c=b.new_context(viewport={'width':361,'height':780},user_agent='Mozilla/5.0 (Linux; Android 14) Chrome/120 Mobile Safari/537.36')
        pg=c.new_page(); cdp=c.new_cdp_session(pg); cdp.send('Emulation.setCPUThrottlingRate',{'rate':4}); cdp.send('Performance.enable')
        pg.add_init_script(INIT); pg.goto('http://127.0.0.1:%d/index.html'%port); pg.wait_for_timeout(7000)
        m={x['name']:x['value'] for x in cdp.send('Performance.getMetrics')['metrics']}
        t=pg.evaluate("""()=>{var n=performance.getEntriesByType('navigation')[0],f=performance.getEntriesByName('first-contentful-paint')[0];var r=0;for(var s of document.styleSheets){try{r+=s.cssRules.length}catch(e){}}return {dcl:Math.round(n.domContentLoadedEventEnd),load:Math.round(n.loadEventEnd),fcp:f?Math.round(f.startTime):null,boot:window.__m.boot,lt:Math.round(window.__m.lt),ltn:window.__m.ltn,nodes:document.getElementsByTagName('*').length,css_rules:r,style_blocks:document.querySelectorAll('style').length,script_blocks:document.querySelectorAll('script').length,heap_mb:performance.memory?Math.round(performance.memory.usedJSHeapSize/1048576*10)/10:null}}""")
        t.update({'script_ms':round(m['ScriptDuration']*1000),'style_recalc_ms':round(m['RecalcStyleDuration']*1000),'layout_ms':round(m['LayoutDuration']*1000),'task_ms':round(m['TaskDuration']*1000)})
        runs.append(t); c.close()
    b.close()
for k in runs[0]:
    v=[r[k] for r in runs if r[k] is not None]
    if v: res[k]=statistics.median(v)
os.makedirs(out,exist_ok=True); json.dump(res,open(os.path.join(out,sys.argv[1]+'.json'),'w'),indent=1)
print(json.dumps(res,indent=1))
