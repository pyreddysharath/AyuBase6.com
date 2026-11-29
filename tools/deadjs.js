// Lists (or removes) functions that nothing calls: a named function whose name appears nowhere else in the page, scripts or content files.
// usage: node tools/deadjs.js [--apply]   (checks function declarations; keeps window.x= exports and names used in markup/strings)
const fs=require('fs'),path=require('path'),cp=require('child_process'),terser=require('terser');
const R=path.join(__dirname,'..'),S=R+'/src',apply=process.argv.includes('--apply');
const files=fs.readFileSync(S+'/manifest.txt','utf8').split('\n').filter(Boolean);
(async()=>{
let all=''; for(const f of files) all+=fs.readFileSync(S+'/'+f,'utf8')+'\n';
for(const f of cp.execSync('git ls-files',{cwd:R}).toString().split('\n')) if(/^(config|content)\/.*\.(json|js)$|^sw\.js$/.test(f)) all+=fs.readFileSync(R+'/'+f,'utf8')+'\n';
const cnt=n=>{ const m=all.match(new RegExp('(?<![\\w$.])'+n.replace(/\$/g,'\\$')+'(?![\\w$])','g')); return m?m.length:0; };
const found=[]; const re=/<script\b([^>]*)>([\s\S]*?)<\/script>/g;
for(const f of files){ const t=fs.readFileSync(S+'/'+f,'utf8'); let m;
  while((m=re.exec(t))){ if(/src=/.test(m[1])||!m[2].trim()) continue; const body=m[2], off=m.index+m[0].indexOf('>')+1;
    const dre=/(^|\n)([ \t]*)(async\s+)?function\s+([A-Za-z_$][\w$]*)\s*\(/g; let d;
    while((d=dre.exec(body))){ const name=d[4]; if(cnt(name)===1) found.push({f,name,start:off+d.index+d[1].length,body,bodyOff:off,at:d.index+d[1].length}); } } }
console.log('uncalled functions:',found.length);
const byf={}; found.forEach(x=>(byf[x.f]=byf[x.f]||[]).push(x.name)); for(const f in byf) console.log(' ',f,byf[f].join(', '));
if(apply){
  for(const f of Object.keys(byf)){ let t=fs.readFileSync(S+'/'+f,'utf8'); const items=found.filter(x=>x.f===f).sort((a,b)=>b.start-a.start);
    for(const x of items){ // find the matching closing brace of the function body
      let i=t.indexOf('{',x.start+x.name.length), depth=0, str=null, j=i;
      for(;j<t.length;j++){ const c=t[j]; if(str){ if(c==='\\') j++; else if(c===str) str=null; continue; }
        if(c==='"'||c==="'"||c==='`'){ str=c; continue; } if(c==='/'&&t[j+1]==='/'){ j=t.indexOf('\n',j); continue; } if(c==='/'&&t[j+1]==='*'){ j=t.indexOf('*/',j)+1; continue; }
        if(c==='{') depth++; else if(c==='}'){ depth--; if(!depth) break; } }
      t=t.slice(0,x.start)+t.slice(j+1); }
    fs.writeFileSync(S+'/'+f,t); }
}
})();
