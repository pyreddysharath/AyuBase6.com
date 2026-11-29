#!/usr/bin/env python3
"""Where does start-up time go? Loads the page (CPU x4 slower), samples the JavaScript, and names the src/ piece that used the time.
   python3 tools/profile.py [label]    prints the top pieces and saves tests/perf/profile-<label>.json"""
import sys, os, json, subprocess, threading, http.server, socketserver, functools, shutil, tempfile
from playwright.sync_api import sync_playwright
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); label=sys.argv[1] if len(sys.argv)>1 else 'now'
files=[l.strip() for l in open(root+'/src/manifest.txt') if l.strip()]
lines=[]; n=0
for f in files:
    t=open(root+'/src/'+f,encoding='utf-8',newline='').read(); lines.append((n,f)); n+=t.count('\n')
subprocess.run(['python3',root+'/tools/build.py','--dev'],check=True,capture_output=True)
tmp=tempfile.mkdtemp(); shutil.copy(root+'/index.html',tmp+'/index.html'); subprocess.run(['python3',root+'/tools/build.py'],check=True,capture_output=True)
for d in ('config','content','lib','icons','favicons'):
    if os.path.isdir(root+'/'+d): os.symlink(root+'/'+d,tmp+'/'+d)
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
srv=socketserver.TCPServer(('127.0.0.1',0),functools.partial(Q,directory=tmp)); port=srv.server_address[1]
threading.Thread(target=srv.serve_forever,daemon=True).start()
def piece(line):
    p=lines[0][1]
    for s,f in lines:
        if s<=line: p=f
        else: break
    return p
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':361,'height':780}); c=pg.context.new_cdp_session(pg)
    c.send('Emulation.setCPUThrottlingRate',{'rate':4}); c.send('Profiler.enable'); c.send('Profiler.setSamplingInterval',{'interval':200})
    c.send('Profiler.start'); pg.goto('http://127.0.0.1:%d/index.html'%port); pg.wait_for_timeout(6000); prof=c.send('Profiler.stop')['profile']; b.close()
nodes={x['id']:x for x in prof['nodes']}; par={}
for x in prof['nodes']:
    for ch in x.get('children',[]): par[ch]=x['id']
self_us={}
for i,dt in zip(prof['samples'],prof['timeDeltas']): self_us[i]=self_us.get(i,0)+dt
agg={}
for i,us in self_us.items():
    cf=nodes[i]['callFrame']; fn=cf['functionName'] or '(anonymous)'
    if cf['url'].endswith('index.html'): k=piece(cf['lineNumber'])
    else:
        a=par.get(i); 
        while a and not nodes[a]['callFrame']['url'].endswith('index.html'): a=par.get(a)
        k='('+(cf['functionName'] or cf['url'] or 'native')+') called from '+(piece(nodes[a]['callFrame']['lineNumber']) if a else 'browser')
    agg[k]=agg.get(k,0)+us/1000
top=sorted(agg.items(),key=lambda x:-x[1])[:25]
for k,v in top: print('%7.0f ms  %s'%(v,k))
json.dump({'total_ms':sum(agg.values()),'top':[{'piece':k,'ms':round(v)} for k,v in top]},open(root+'/tests/perf/profile-%s.json'%label,'w'),indent=1)
