// Removes style rules whose every selector matches a regex (used to retire a retired look). usage: node tools/rmsel.js '<regex>' [--apply]
const csso=require('csso'),fs=require('fs'),path=require('path');
const S=path.join(__dirname,'..','src'), re=new RegExp(process.argv[2]), apply=process.argv.includes('--apply');
const files=fs.readFileSync(S+'/manifest.txt','utf8').split('\n').filter(Boolean); let n=0, sel0=0;
for(const f of files){ let t=fs.readFileSync(S+'/'+f,'utf8'), ops=[]; const sre=/<style\b[^>]*>([\s\S]*?)<\/style>/g; let m;
  while((m=sre.exec(t))){ const off=m.index+m[0].indexOf('>')+1; let ast; try{ast=csso.syntax.parse(m[1],{positions:true,parseValue:false,parseRulePrelude:true});}catch(e){continue;}
    (function walk(list){ list.forEach(x=>{ if(x.type==='Atrule'){ if(/keyframes|font-face|page|property/i.test(x.name)||!x.block) return; walk(x.block.children.toArray()); }
      else if(x.type==='Rule'&&x.prelude.type==='SelectorList'){ const ss=x.prelude.children.toArray().map(s=>csso.syntax.generate(s)); const hit=ss.map(s=>re.test(s));
        if(hit.every(Boolean)){ ops.push([off+x.loc.start.offset,off+x.loc.end.offset,'']); n++; }
        else if(hit.some(Boolean)){ ops.push([off+x.prelude.loc.start.offset,off+x.prelude.loc.end.offset,ss.filter((s,i)=>!hit[i]).join(',')]); sel0++; } } }); })(ast.children.toArray()); }
  if(apply&&ops.length){ ops.sort((a,b)=>b[0]-a[0]); for(const [s,e,r] of ops) t=t.slice(0,s)+r+t.slice(e); fs.writeFileSync(S+'/'+f,t); } }
console.log('rules',n,'selectors in live rules',sel0);
