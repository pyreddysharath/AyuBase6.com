#!/usr/bin/env python3
"""Builds index.html from src/ (pieces joined in src/manifest.txt order), with comments and whitespace removed from styles and scripts.
  python3 tools/build.py          write index.html (minified)
  python3 tools/build.py --dev    write index.html unminified (for reading)
  python3 tools/build.py --check  fail if index.html is not what src/ builds (minified)"""
import os, sys, re, json, subprocess
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src=os.path.join(root,'src')
if '--check' not in sys.argv:
    subprocess.run([sys.executable,os.path.join(root,'tools','privacy_date.py')],check=True)   # keeps the privacy policy date right (it follows the text)
else:
    if subprocess.run([sys.executable,os.path.join(root,'tools','privacy_date.py'),'--check']).returncode: sys.exit(1)
files=[l.strip() for l in open(os.path.join(src,'manifest.txt'),encoding='utf-8') if l.strip()]
raw=''.join(open(os.path.join(src,f),encoding='utf-8',newline='').read() for f in files)
BLK=re.compile(r'<(script|style)\b([^>]*)>([\s\S]*?)</\1>')
def minify(text):
    items=[]; spans=[]
    for m in BLK.finditer(text):
        tag,attrs,body=m.group(1),m.group(2),m.group(3)
        if not body.strip(): continue
        if tag=='script':
            t=re.search(r'type\s*=\s*["\']?([^"\'\s>]+)',attrs)
            if 'src=' in attrs or (t and 'javascript' not in t.group(1) and 'module' not in t.group(1)): continue
            items.append({'k':'js','c':body})
        else: items.append({'k':'css','c':body})
        spans.append(m)
    r=subprocess.run(['node',os.path.join(root,'tools','min.js')],input=json.dumps(items),capture_output=True,text=True,check=True)
    res=json.loads(r.stdout); out=[]; pos=0; errs=0
    for m,x in zip(spans,res):
        if x['e']: errs+=1; sys.stderr.write('kept unminified (%s): %s\n'%(x['e'],m.group(3)[:60].replace('\n',' ')))
        out.append(text[pos:m.start(3)]); out.append(x['c']); pos=m.end(3)
    out.append(text[pos:]); return ''.join(out)
out=raw if '--dev' in sys.argv else minify(raw)
p=os.path.join(root,'index.html')
if '--check' in sys.argv:
    cur=open(p,encoding='utf-8',newline='').read()
    if cur!=out: print('index.html is NOT the build of src/ (edit src/, then run tools/build.py)'); sys.exit(1)
    print('ok: index.html matches src/ (%d pieces)'%len(files)); sys.exit(0)
open(p,'w',encoding='utf-8',newline='').write(out)
print('built index.html from %d pieces, %d bytes%s'%(len(files),len(out.encode()),' (unminified)' if '--dev' in sys.argv else ''))
