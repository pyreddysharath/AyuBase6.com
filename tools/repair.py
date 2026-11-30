#!/usr/bin/env python3
"""Finds which changed pieces (src vs a base git ref) make computed styles differ from the reference, by bisecting; reverts those to the base.
   python3 tools/repair.py [base=main]   (needs /tmp/sd/ref; ends with the culprits reverted)"""
import sys, os, subprocess, shutil, json
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(root)
base=sys.argv[1] if len(sys.argv)>1 else 'main'; REF=os.environ.get('REF','/tmp/sd/ref')
names=subprocess.run(['git','diff','--name-only',base,'--','src'],capture_output=True,text=True).stdout.split()
names=[n for n in names if os.path.exists(n) and subprocess.run(['git','cat-file','-e',f'{base}:{n}'],capture_output=True).returncode==0]
SAVED='/tmp/sd/repair_new.json'
NEW=json.load(open(SAVED)) if os.path.exists(SAVED) else {n:open(n,encoding='utf-8',newline='').read() for n in names}
BASE={n:subprocess.run(['git','show',f'{base}:{n}'],capture_output=True).stdout.decode('utf-8') for n in names}
os.makedirs('/tmp/sd',exist_ok=True); json.dump(NEW,open(SAVED,'w'))
def setstate(applied):
    for n in names: open(n,'w',encoding='utf-8',newline='').write(NEW[n] if n in applied else BASE[n])
def test(applied):
    setstate(set(applied)); subprocess.run(['python3','tools/build.py'],check=True,capture_output=True)
    d='/tmp/sd/rtry'; shutil.rmtree(d,ignore_errors=True)
    subprocess.run(['python3','tools/shots.py','save','/tmp/sd/rtry_png'],env=dict(os.environ,DUMP=d),capture_output=True)
    return subprocess.run(['python3','tools/stylediff.py',REF,d],capture_output=True,text=True).returncode==0
bad=[]
def find(c):
    if not c: return
    if test(c): print('clean',len(c),flush=True); return
    if len(c)==1: bad.append(c[0]); print('CULPRIT',c[0],flush=True); return
    h=len(c)//2; find(c[:h]); find(c[h:])
print('changed pieces',len(names),flush=True)
find(names)
setstate(set(names)-set(bad)); subprocess.run(['python3','tools/build.py'],check=True,capture_output=True)
print('reverted',len(bad),bad,flush=True); print('REPAIRDONE',flush=True)
