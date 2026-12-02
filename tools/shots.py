#!/usr/bin/env python3
"""Screenshots of every tab and section (phone and desktop) for before/after comparison.
  python3 tools/shots.py save   tests/baseline     (take the reference pictures)
  python3 tools/shots.py check  tests/baseline     (take new ones and compare; exit 1 on any difference)"""
import sys, os, http.server, threading, socketserver, functools
from playwright.sync_api import sync_playwright
from PIL import Image, ImageChops
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
mode, base = sys.argv[1], os.path.abspath(sys.argv[2])
cur=os.path.join(os.path.dirname(base),'current') if mode=='check' else base
os.makedirs(cur,exist_ok=True)
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
H=functools.partial(H,directory=root)
srv=socketserver.TCPServer(('127.0.0.1',0),H); port=srv.server_address[1]
threading.Thread(target=srv.serve_forever,daemon=True).start()
FREEZE="*,*::before,*::after{animation:none !important;transition:none !important;caret-color:transparent !important}"
def tab(pg,t): pg.locator('text=%s >> visible=true'%t).first.click(); pg.wait_for_timeout(700)
DUMP=os.environ.get('DUMP')
PROPS=['display','position','top','left','right','bottom','width','height','margin-top','margin-right','margin-bottom','margin-left','padding-top','padding-right','padding-bottom','padding-left','color','background-color','background-image','border-top-width','border-top-color','border-right-width','border-bottom-width','border-bottom-color','border-left-width','border-radius','font-size','font-weight','font-family','line-height','letter-spacing','text-align','opacity','visibility','overflow-x','overflow-y','flex-direction','flex-wrap','justify-content','align-items','gap','z-index','transform','box-shadow','text-decoration-line','white-space','cursor','pointer-events','content']
DJS='''(P)=>{const o=[];let n=0;document.querySelectorAll('body *').forEach(e=>{if(n++>9000||/^(SCRIPT|STYLE|PATH|DEFS)$/i.test(e.tagName))return;const c=getComputedStyle(e),r=[];for(const p of P)r.push(c.getPropertyValue(p));const b=getComputedStyle(e,'::before').content,a=getComputedStyle(e,'::after').content;o.push((e.id||e.tagName+'.'+String(e.className&&e.className.baseVal!==undefined?e.className.baseVal:e.className).slice(0,40))+'|'+r.join('~')+'|'+b+'|'+a)});return o}'''
def snap(pg,name):
    # wait until two pictures in a row are identical (things still settling), at most 8 tries
    prev=None
    for _ in range(8):
        pg.wait_for_timeout(350); img=pg.screenshot(full_page=True)
        if img==prev: break
        prev=img
    open(os.path.join(cur,name+'.png'),'wb').write(img)
    if DUMP:
        os.makedirs(DUMP,exist_ok=True); import json; json.dump(pg.evaluate(DJS,PROPS),open(os.path.join(DUMP,name+'.json'),'w'))
def run(pg,tag):
    pg.goto('http://127.0.0.1:%d/index.html'%port); pg.wait_for_timeout(3500); pg.add_style_tag(content=FREEZE)
    for t in ('BODY','FOOD','MIND'): tab(pg,t); snap(pg,'%s-%s'%(tag,t.lower()))
    tab(pg,'VITALS')
    for i,n in enumerate(('bmi','lab','tracker','treatment')):
        pg.locator('.ayu-vit-tabs button').nth(i).click(); pg.wait_for_timeout(700); snap(pg,'%s-health-%s'%(tag,n))
    pg.locator('#custom-rem-info-btn').click(); pg.wait_for_timeout(300); snap(pg,'%s-health-treatment-info'%tag)
    tab(pg,'CARE'); tab(pg,'My Day Plan'); snap(pg,'%s-care-daypan'%tag)
    pg.locator('#chk-alarm .ayu-chev').first.click(); pg.locator('#ayu-checklist .ayu-cl-nc').first.click(); pg.wait_for_timeout(500); snap(pg,'%s-care-daypan-open'%tag)
    tab(pg,'Health Breaks'); snap(pg,'%s-care-breaks'%tag)
    pg.locator('#alert-card-walk .alert-card-chev').click(); pg.wait_for_timeout(500); snap(pg,'%s-care-breaks-open'%tag)
    tab(pg,'CLOCK'); snap(pg,'%s-clock'%tag)
def capture():
    with sync_playwright() as p:
        b=p.chromium.launch()
        for tag,vp in (('m',{'width':361,'height':780}),('d',{'width':1100,'height':800})):
            c=b.new_context(viewport=vp,device_scale_factor=1,timezone_id='Asia/Kolkata')
            c.add_init_script("localStorage.setItem('ayuBase6-web-chosen','1')")   # the website's launch screen is skipped (first visit only)
            pg=c.new_page(); errs=[]; pg.on('pageerror',lambda e: errs.append(str(e)))
            pg.clock.set_fixed_time('2026-11-29T10:00:00+05:30')
            run(pg,tag)
            if errs: print('PAGE ERRORS',tag,errs); 
        b.close()

def failed(names):
    out=[]
    for f in names:
        a=Image.open(os.path.join(base,f)).convert('RGB'); n=Image.open(os.path.join(cur,f)).convert('RGB')
        if a.size!=n.size: out.append((f,'size',a.size,n.size)); continue
        diff=ImageChops.difference(a,n); d=diff.getbbox()
        if d:
            px=sum(1 for v in diff.convert('L').getdata() if v>24)   # a few stray pixels (anti-aliasing) are not a change
            if px>40: out.append((f,d,px))
    return out
if mode=='check':
    names=sorted(f for f in os.listdir(base) if f.endswith('.png')); total=len(names); bad=[]
    for attempt in range(3):   # a page that is still settling can shift fixed bars in a full-page picture; a real change fails every time
        capture(); bad=failed(names); names=[b[0] for b in bad]
        if not bad: break
    for b in bad: print('DIFF',*b)
    print('screens compared: %d, different: %d'%(total,len(bad))); sys.exit(1 if bad else 0)
capture(); print('saved to',cur)
