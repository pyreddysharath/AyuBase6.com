#!/usr/bin/env python3
"""Compares two folders written by:  DUMP=<folder> python3 tools/shots.py save <folder>
   (the computed style of every element in all 26 states).  python3 tools/stylediff.py A B   prints how many elements differ per state."""
import sys, os, json
a,b=sys.argv[1],sys.argv[2]; tot=0; TOL=int(os.environ.get('TOL','4'))
for f in sorted(os.listdir(a)):
    if not f.endswith('.json') or not os.path.exists(os.path.join(b,f)): continue
    x=json.load(open(os.path.join(a,f))); y=json.load(open(os.path.join(b,f)))
    from collections import Counter
    d=sum(((Counter(x)-Counter(y))+(Counter(y)-Counter(x))).values())   # order-free, so a banner that appears at a different moment is only a few entries
    if d>TOL: print(f,d,'entries differ'); tot+=d
print('total differing:',tot); sys.exit(1 if tot else 0)
