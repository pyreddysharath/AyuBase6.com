// stdin: JSON [{k:'js'|'css', c:'...'}]  stdout: JSON [{c:'...', e:'error or empty'}]
// JS: comments and whitespace only (no renaming, no restructuring). CSS: whitespace, comments and value shortening; rules keep their order.
const terser=require('terser'), csso=require('csso');
let d=''; process.stdin.on('data',x=>d+=x).on('end',async()=>{
  const items=JSON.parse(d), out=[];
  for(const it of items){
    try{
      if(it.k==='js'){ const r=await terser.minify(it.c,{compress:false,mangle:false,format:{comments:false,semicolons:true}}); out.push({c:r.code!==undefined?r.code:it.c,e:''}); }
      else { const r=csso.minify(it.c,{restructure:false,comments:false}); out.push({c:r.css,e:''}); }
    }catch(e){ out.push({c:it.c,e:String(e.message||e).slice(0,120)}); }
  }
  process.stdout.write(JSON.stringify(out));
});
