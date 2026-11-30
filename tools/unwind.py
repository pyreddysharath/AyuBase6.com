#!/usr/bin/env python3
"""Removes forced-specificity from styles where it provably changes nothing (computed style of every element identical in all 26 states).
   python3 tools/unwind.py important|stack <folder> [--keep-going]
   Pieces are tried as a group; a group that changes anything is split in halves until the pieces that need it are found (those stay as they are).
   Needs a reference:  DUMP=/tmp/sd/ref python3 tools/shots.py save /tmp/sd/ref_png"""
import sys, os, re, subprocess, shutil, glob
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(root)
mode, folder = sys.argv[1], sys.argv[2]; REF=os.environ.get('REF','/tmp/sd/ref')
files=[l.strip() for l in open('src/manifest.txt') if l.strip() and l.startswith(folder+'/')]
STYLE=re.compile(r'(<style\b[^>]*>)([\s\S]*?)(</style>)')
def xf(css):
    if mode=='important': return re.sub(r'\s*!important','',css)
    return re.sub(r':not\(#ayu-x\d+\)','',css)
def apply(fs):
    saved={}
    for f in fs:
        t=open('src/'+f,encoding='utf-8',newline='').read(); n=STYLE.sub(lambda m:m.group(1)+xf(m.group(2))+m.group(3),t)
        if n!=t: saved[f]=t; open('src/'+f,'w',encoding='utf-8',newline='').write(n)
    return saved
def revert(saved):
    for f,t in saved.items(): open('src/'+f,'w',encoding='utf-8',newline='').write(t)
def test():
    subprocess.run(['python3','tools/build.py'],check=True,capture_output=True)
    d='/tmp/sd/try'; shutil.rmtree(d,ignore_errors=True)
    subprocess.run(['python3','tools/shots.py','save','/tmp/sd/try_png'],env=dict(os.environ,DUMP=d),capture_output=True)
    r=subprocess.run(['python3','tools/stylediff.py',REF,d],capture_output=True,text=True); return r.returncode==0
kept=[]; skipped=[]
def go(fs):
    if not fs: return
    saved=apply(fs)
    if not saved: return
    if test(): kept.extend(saved); print('ok  ',len(saved),'pieces',flush=True); return
    revert(saved)
    if len(saved)==1: skipped.extend(saved); print('needs it:',list(saved)[0],flush=True); return
    ks=list(saved); h=len(ks)//2; go(ks[:h]); go(ks[h:])
SK=os.environ.get('SKIPLOG')
if SK: files=[f for f in files if f not in {l.split('needs it: ')[1].strip() for l in open(SK) if 'needs it: ' in l}]
go(files)
subprocess.run(['python3','tools/build.py'],check=True,capture_output=True)
print('changed',len(kept),'pieces; kept as they were',len(skipped))
