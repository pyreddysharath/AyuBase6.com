#!/usr/bin/env python3
"""Builds index.html from src/ (pieces joined in src/manifest.txt order).
  python3 tools/build.py          write index.html
  python3 tools/build.py --check  fail if index.html is not what the pieces build"""
import os, sys
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src=os.path.join(root,'src')
files=[l.strip() for l in open(os.path.join(src,'manifest.txt'),encoding='utf-8') if l.strip()]
out=''.join(open(os.path.join(src,f),encoding='utf-8',newline='').read() for f in files)
p=os.path.join(root,'index.html')
if '--check' in sys.argv:
    cur=open(p,encoding='utf-8',newline='').read()
    if cur!=out: print('index.html is NOT the build of src/ (edit src/, then run tools/build.py)'); sys.exit(1)
    print('ok: index.html matches src/ (%d pieces)'%len(files)); sys.exit(0)
open(p,'w',encoding='utf-8',newline='').write(out)
print('built index.html from %d pieces, %d bytes'%(len(files),len(out.encode())))
