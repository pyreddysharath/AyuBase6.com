#!/usr/bin/env python3
"""Moves each src/ piece into the folder of the tab it styles or scripts (by the ids and classes only that tab uses).
Order in src/manifest.txt does not change, so the build stays byte-identical.  python3 tools/classify.py"""
import json, os, re, collections, shutil
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src=os.path.join(root,'src')
tok=json.load(open(os.path.join(root,'tools','area-tokens.json')))
owner=collections.defaultdict(set)
for a,ts in tok.items():
    for t in ts: owner[t].add(a)
uniq={a:[t for t in ts if owner[t]=={a} and len(t)>3] for a,ts in tok.items()}
pats={a:[(re.compile(r'(?<![\w-])'+re.escape(t)+r'(?![\w-])') if t[0] in '#.' else None) for t in ts] for a,ts in uniq.items()}
def bare(t): return t[1:]
files=[l.strip() for l in open(os.path.join(src,'manifest.txt')) if l.strip()]
new=[]; moved=collections.Counter(); final=collections.Counter()
for f in files:
    txt=open(os.path.join(src,f),encoding='utf-8',newline='').read()
    sc={}
    for a,ts in uniq.items():
        n=0
        for t in ts:
            if re.search(r'(?<![\w-])'+re.escape(t)+r'(?![\w-])',txt) or (t[0]=='#' and re.search(r'[\'"]'+re.escape(bare(t))+r'[\'"]',txt)): n+=1
        sc[a]=n
    top=sorted(sc.items(),key=lambda x:-x[1])
    cur=f.split('/')[0]
    if top[0][1]>=1 and top[0][1]>=2*top[1][1]: a=top[0][0]
    else: a='shared' if cur=='shared' else cur
    if f.startswith('shared/') and a!='shared': pass
    name=os.path.basename(f)
    nf='%s/%s'%(a,name)
    if nf!=f:
        os.makedirs(os.path.join(src,a),exist_ok=True); shutil.move(os.path.join(src,f),os.path.join(src,nf)); moved[(cur,a)]+=1
    new.append(nf); final[a]+=1
open(os.path.join(src,'manifest.txt'),'w').write('\n'.join(new)+'\n')
print(dict(final)); print('moved',sum(moved.values()))
