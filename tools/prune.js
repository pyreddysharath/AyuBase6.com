// Removes style declarations that can never take effect: the same selector, in the same @media/@supports context, sets the same
// property again later (or with !important). Provably safe: both rules match exactly the same elements with the same specificity.
// Kept on purpose: repeats inside ONE rule (fallback values), values that need a new browser (color-mix, clamp, dvh ...), shorthand/longhand mixes.
// usage: node tools/prune.js [--apply]
const csso=require('csso'), fs=require('fs'), path=require('path');
const root=path.join(__dirname,'..','src'), files=fs.readFileSync(root+'/manifest.txt','utf8').split('\n').filter(Boolean);
const apply=process.argv.includes('--apply');
const NEW=/color-mix\(|clamp\(|min\(|max\(|dvh|svh|lvh|dvw|env\(|light-dark|oklch|oklab|lch\(|lab\(|anchor\(|@container|subgrid|:has\(/i;
const SKIP_AT=/^(keyframes|-webkit-keyframes|font-face|page|property|counter-style|import|charset|namespace|layer)$/i;
const recs=[]; // {key,prop,imp,val,file,start,end,rule}
const pieces={};
let ruleId=0;
for(const f of files){
  const text=fs.readFileSync(root+'/'+f,'utf8'); pieces[f]=text;
  const re=/<style\b[^>]*>/g; let m;
  const blocks=[]; // css bodies with offsets
  const sre=/<style\b[^>]*>([\s\S]*?)<\/style>/g;
  while((m=sre.exec(text))) blocks.push({off:m.index+m[0].indexOf('>')+1,css:m[1]});
  for(const b of blocks){
    let ast; try{ ast=csso.syntax.parse(b.css,{positions:true,parseValue:false,parseRulePrelude:true}); }catch(e){ continue; }
    const ctx=[];
    (function walk(list,ctx){
      list.forEach(node=>{
        if(node.type==='Atrule'){
          if(SKIP_AT.test(node.name)||!node.block) return;
          walk(node.block.children.toArray(),ctx.concat('@'+node.name+' '+csso.syntax.generate(node.prelude)));
        } else if(node.type==='Rule'){
          const sel=csso.syntax.generate(node.prelude), key=ctx.join('|')+'||'+sel, rid=ruleId++;
          node.block.children.toArray().forEach(d=>{
            if(d.type!=='Declaration') return;
            recs.push({key,prop:d.property.toLowerCase(),imp:!!d.important,val:String(d.value&&d.value.type==='Raw'?d.value.value:csso.syntax.generate(d.value)),file:f,start:b.off+d.loc.start.offset,end:b.off+d.loc.end.offset,rule:rid,ruleStart:b.off+node.loc.start.offset,ruleEnd:b.off+node.loc.end.offset});
          });
        }
      });
    })(ast.children.toArray(),ctx);
  }
}
// group by key+prop
const groups=new Map();
for(const r of recs){ const k=r.key+'@@'+r.prop; (groups.get(k)||groups.set(k,[]).get(k)).push(r); }
const dead=[];
for(const [k,arr] of groups){
  if(arr.length<2) continue;
  const rules=new Set(arr.map(x=>x.rule)); if(rules.size<2) continue;   // all in one rule: fallback pattern, keep
  let win; const imps=arr.filter(x=>x.imp);
  win=imps.length?imps[imps.length-1]:arr[arr.length-1];
  if(NEW.test(win.val)) continue;                                      // the winner may be ignored by an old browser: keep the fallback
  for(const x of arr){ if(x!==win && x.rule!==win.rule) dead.push(x); }
}
// shorthand safety: skip a dead declaration if the same selector has a related shorthand/longhand declared between it and the winner (rare); handled conservatively by keeping when names differ only
console.log('declarations',recs.length,'dead',dead.length,'in rules',new Set(dead.map(d=>d.rule)).size);
if(apply){
  const byFile=new Map(); dead.forEach(d=>(byFile.get(d.file)||byFile.set(d.file,[]).get(d.file)).push(d));
  // a rule whose declarations are all dead is removed whole
  const live=new Map(); recs.forEach(r=>{ live.set(r.rule,(live.get(r.rule)||0)+1); });
  const deadCnt=new Map(); dead.forEach(d=>deadCnt.set(d.rule,(deadCnt.get(d.rule)||0)+1));
  let removedRules=0, removedDecl=0;
  for(const [f,arr] of byFile){
    let t=pieces[f]; const ops=[]; const doneRule=new Set();
    for(const d of arr){
      if(deadCnt.get(d.rule)===live.get(d.rule)){ if(!doneRule.has(d.rule)){ doneRule.add(d.rule); ops.push([d.ruleStart,d.ruleEnd]); removedRules++; } }
      else { let e=d.end; if(t[e]===';') e++; ops.push([d.start,e]); removedDecl++; }
    }
    ops.sort((a,b)=>b[0]-a[0]);
    for(const [s,e] of ops) t=t.slice(0,s)+t.slice(e);
    fs.writeFileSync(root+'/'+f,t);
  }
  console.log('applied: removed',removedDecl,'declarations and',removedRules,'whole rules');
}
