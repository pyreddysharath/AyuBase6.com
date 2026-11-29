// Removes style rules that can never match: a selector needs a class or id that appears nowhere in the page markup, scripts or content files.
// Keeps anything whose name could be built in code ("ayu-tb-" + tab). usage: node tools/deadsel.js [--apply]
const csso=require('csso'),fs=require('fs'),path=require('path'),cp=require('child_process');
const R=path.join(__dirname,'..'), S=R+'/src', apply=process.argv.includes('--apply');
const files=fs.readFileSync(S+'/manifest.txt','utf8').split('\n').filter(Boolean);
let corpus='';
for(const f of files){ corpus+=fs.readFileSync(S+'/'+f,'utf8').replace(/<style\b[\s\S]*?<\/style>/g,' ')+'\n'; }
for(const f of cp.execSync('git ls-files',{cwd:R}).toString().split('\n')){ if(/^(config|content)\/.*\.(json|js|gs|svg)$/.test(f)||/^(sw\.js|manifest\.json)$/.test(f)) corpus+=fs.readFileSync(R+'/'+f,'utf8')+'\n'; }
// also class names written inside CSS content: [class*=...] etc. are ignored; JS may use only the words, so index every word
const words=new Set(corpus.match(/[A-Za-z0-9_-]+/g)||[]);
function alive(tok){
  if(words.has(tok)) return true;
  for(let i=tok.indexOf('-');i>=0;i=tok.indexOf('-',i+1)){ const p=tok.slice(0,i+1); if(new RegExp('[\'"`]'+p.replace(/[-]/g,'\\-')+'[\'"`+]').test(corpus)) return true; }
  for(let i=tok.indexOf('_');i>=0;i=tok.indexOf('_',i+1)){ const p=tok.slice(0,i+1); if(corpus.includes("'"+p+"'")||corpus.includes('"'+p+'"')) return true; }
  if(/\d/.test(tok)&&/[A-Za-z]/.test(tok)) { const base=tok.replace(/\d+/g,''); if(base&&words.has(base)) return true; }
  return false;
}
function selDead(sel){ // sel: Selector node; look only at top-level (not inside :not/:is/:where/:has) class and id names
  let dead=null;
  (function walk(n,inFn){
    if(dead) return;
    if(n.type==='PseudoClassSelector'&&n.children){ return; }   // :not() :is() :where() :has() :nth-child() ... skipped
    if((n.type==='ClassSelector'||n.type==='IdSelector')&&!inFn){ if(!alive(n.name)) dead=n.name; }
    if(n.children) n.children.forEach(c=>walk(c,inFn));
  })(sel,false);
  return dead;
}
let rulesDead=0,selsDead=0,removed=[];
for(const f of files){
  let t=fs.readFileSync(S+'/'+f,'utf8'), ops=[];
  const sre=/<style\b[^>]*>([\s\S]*?)<\/style>/g; let m;
  while((m=sre.exec(t))){
    const off=m.index+m[0].indexOf('>')+1; let ast; try{ast=csso.syntax.parse(m[1],{positions:true,parseValue:false,parseRulePrelude:true});}catch(e){continue;}
    (function walk(list){ list.forEach(n=>{
      if(n.type==='Atrule'){ if(/^(keyframes|-webkit-keyframes|font-face|page|property)$/i.test(n.name)||!n.block) return; walk(n.block.children.toArray()); }
      else if(n.type==='Rule'&&n.prelude.type==='SelectorList'){
        const sels=n.prelude.children.toArray(); const dd=sels.map(selDead);
        if(dd.every(Boolean)){ ops.push([off+n.loc.start.offset,off+n.loc.end.offset,'']); rulesDead++; removed.push(dd[0]); }
        else if(dd.some(Boolean)){ const keep=sels.filter((s,i)=>!dd[i]).map(s=>csso.syntax.generate(s)).join(','); ops.push([off+n.prelude.loc.start.offset,off+n.prelude.loc.end.offset,keep]); selsDead+=dd.filter(Boolean).length; }
      }}); })(ast.children.toArray());
  }
  if(apply&&ops.length){ ops.sort((a,b)=>b[0]-a[0]); for(const [s,e,r] of ops) t=t.slice(0,s)+r+t.slice(e); fs.writeFileSync(S+'/'+f,t); }
}
const top={}; removed.forEach(x=>top[x]=(top[x]||0)+1);
console.log('dead rules',rulesDead,'dead selectors inside live rules',selsDead);
console.log(Object.entries(top).sort((a,b)=>b[1]-a[1]).slice(0,40).map(e=>e.join(':')).join('  '));
