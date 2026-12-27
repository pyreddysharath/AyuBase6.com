#!/usr/bin/env python3
"""Keeps the privacy policy's "Last updated" date right by itself.
It hashes the policy text (privacy.html and the Privacy Policy tab, without their date lines). When the text has changed since
config/privacy-date.json was written, the date becomes today (India time) and is written into both places.
  python3 tools/privacy_date.py          update the date if the text changed
  python3 tools/privacy_date.py --check  fail if the date is out of step with the text (changes nothing)
tools/build.py runs it first, so a normal build keeps the date current."""
import os, re, sys, json, hashlib, datetime
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HTML=os.path.join(root,'privacy.html')
TAB=os.path.join(root,'src','shared','0074b-logo-early-rest.html')
STATE=os.path.join(root,'config','privacy-date.json')
R_HTML=re.compile(r'(Last updated )(\d\d-[A-Za-z]{3}-\d{4})')
R_TAB=re.compile(r'(<div class="pp-upd">Last updated: )(\d\d [A-Za-z]{3} \d{4})(</div>)')
def tab_block(t):
    i=t.index('id="sec-privacy"'); j=t.index('id="sec-',i+20) if 'id="sec-' in t[i+20:] else len(t); return i,j
def digest(h,t):
    i,j=tab_block(t); a=R_HTML.sub(r'\1',h); b=R_TAB.sub(r'\1\3',t[i:j])
    return hashlib.sha256((a+'\n--\n'+b).encode()).hexdigest()
def today(): return datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=5,minutes=30))).date()
def main(check):
    h=open(HTML,encoding='utf-8').read(); t=open(TAB,encoding='utf-8',newline='').read()
    st=json.load(open(STATE)); d=digest(h,t)
    if d==st['hash']: print('privacy date: ok (%s)'%st['date']); return 0
    if check: print('privacy date: policy text changed but the date was not updated; run python3 tools/privacy_date.py'); return 1
    n=today(); h2=R_HTML.sub(lambda m:m.group(1)+n.strftime('%d-%b-%Y'),h,1); i,j=tab_block(t)
    t2=t[:i]+R_TAB.sub(lambda m:m.group(1)+n.strftime('%d %b %Y')+m.group(3),t[i:j],1)+t[j:]
    open(HTML,'w',encoding='utf-8').write(h2); open(TAB,'w',encoding='utf-8',newline='').write(t2)
    json.dump({'hash':digest(h2,t2),'date':n.isoformat()},open(STATE,'w'),indent=1); open(STATE,'a').write('\n')
    print('privacy date: text changed, date set to',n.isoformat()); return 0
if __name__=='__main__': sys.exit(main('--check' in sys.argv))
