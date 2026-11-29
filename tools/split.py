#!/usr/bin/env python3
"""One-off: cut index.html into src/<area>/<NNNN>-<id>.html pieces (in order) plus src/manifest.txt.
The pieces joined in manifest order are byte-identical to index.html."""
import re, os, sys, shutil, collections
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
s=open(os.path.join(root,'index.html'),encoding='utf-8',newline='').read()
pat=re.compile(r'^<(style|script)\b[^>]*\bid="([^"]+)"[^>]*>',re.M)
ms=list(pat.finditer(s))
cuts=[0]+[m.start() for m in ms]+[len(s)]
if cuts[1]==0: cuts=cuts[1:]
AREAS=collections.OrderedDict([
 ('body',['#activity-panel','activity-panel']),
 ('food',['#nutrition-panel','nutrition-panel']),
 ('mind',['#mind-panel','mind-panel']),
 ('health',['#calculator-panel','calculator-panel','#lab-insights','#tracker-card','#custom-reminders-card','custom-rem','#lab-','ayu-vit-tabs']),
 ('care',['#routines-panel','routines-panel','#ayu-checklist','#chk-alarm','#alerts-panel','alerts-panel','alert-card','#start-my-day','rout-info','rout-cb']),
 ('clock',['#rem-al','rem-alarm','#clock-panel','clock-panel','#tab-clock']),
 ('footer',['#sec-backup','#tab-backup','#app-nav','footer-tabs','#sec-app','subtab-','#footer','footer-sub','ayuAppBanner','ayu-appb']),
])
def area(txt):
    hit=[a for a,keys in AREAS.items() if any(k in txt for k in keys)]
    return hit[0] if len(hit)==1 else ('shared' if hit else 'shared')
out=os.path.join(root,'src')
if os.path.isdir(out): shutil.rmtree(out)
os.makedirs(out)
man=[]
for i in range(len(cuts)-1):
    seg=s[cuts[i]:cuts[i+1]]
    m=pat.match(seg)
    name=(m.group(2) if m else 'page-start' if i==0 else 'part-%d'%i)
    name=re.sub(r'[^A-Za-z0-9_.-]','-',name)
    a=area(seg) if m else 'shared'
    rel='%s/%04d-%s.html'%(a,i,name)
    os.makedirs(os.path.join(out,a),exist_ok=True)
    open(os.path.join(out,rel),'w',encoding='utf-8',newline='').write(seg)
    man.append(rel)
open(os.path.join(out,'manifest.txt'),'w').write('\n'.join(man)+'\n')
cnt=collections.Counter(r.split('/')[0] for r in man)
print(len(man),'pieces',dict(cnt))
