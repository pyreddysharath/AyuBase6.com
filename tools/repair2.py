#!/usr/bin/env python3
"""Finds pieces that only break computed styles in combination: binary search over the changed pieces (reverting a prefix to the base), reverts the piece found, repeats until the whole set matches /tmp/sd/ref.
   python3 tools/repair2.py [base=main]"""
import sys, os, subprocess, shutil, json
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(root)
base=sys.argv[1] if len(sys.argv)>1 else 'main'; REF=os.environ.get('REF','/tmp/sd/ref')
names=subprocess.run(['git','diff','--name-only',base,'--','src'],capture_output=True,text=True).stdout.split()
names=[n for n in names if os.path.exists(n) and subprocess.run(['git','cat-file','-e',f'{base}:{n}'],capture_output=True).returncode==0]
SAVED='/tmp/sd/repair2_new.json'
NEW=json.load(open(SAVED)) if os.path.exists(SAVED) else {n:open(n,encoding='utf-8',newline='').read() for n in names}
json.dump(NEW,open(SAVED,'w'))
BASE={n:subprocess.run(['git','show',f'{base}:{n}'],capture_output=True).stdout.decode('utf-8') for n in names}
def setstate(applied):
    for n in names: open(n,'w',encoding='utf-8',newline='').write(NEW[n] if n in applied else BASE[n])
def test(applied):
    setstate(set(applied)); subprocess.run(['python3','tools/build.py'],check=True,capture_output=True)
    d='/tmp/sd/rtry'; shutil.rmtree(d,ignore_errors=True)
    subprocess.run(['python3','tools/shots.py','save','/tmp/sd/rtry_png'],env=dict(os.environ,DUMP=d),capture_output=True)
    return subprocess.run(['python3','tools/stylediff.py',REF,d],capture_output=True,text=True).returncode==0
order=[l.strip() for l in open('src/manifest.txt') if l.strip()]
names.sort(key=lambda n: order.index(n[4:]) if n[4:] in order else 0)
P=list(names); bad=[]
while not test(P):
    lo,hi=0,len(P)       # reverting P[:lo] still fails, reverting P[:hi] is clean
    while hi-lo>1:
        m=(lo+hi)//2
        if test(P[m:]): hi=m
        else: lo=m
    c=P[hi-1]; bad.append(c); P.remove(c); print('CULPRIT',c,flush=True)
setstate(set(P)); subprocess.run(['python3','tools/build.py'],check=True,capture_output=True)
print('reverted',len(bad),bad,flush=True); print('REPAIRDONE',flush=True)
