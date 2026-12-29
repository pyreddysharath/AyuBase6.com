/* Idle-work guard: opens the app as the Android app does, lets it settle for 20 s, then measures 15 s of doing nothing at 4x slower CPU.
   Fails (exit 1) if the page keeps re-measuring itself in the background: more than 25 style recalculations or more than 3 s of main-thread time.
   Run:  NODE_PATH=$(npm root -g) node tools/idle-check.js   (needs Playwright; serves ./index.html locally) */
const {chromium}=require('playwright'), fs=require('fs'), path=require('path');
const root=path.resolve(__dirname,'..');
(async()=>{
  const b=await chromium.launch(), ctx=await b.newContext({viewport:{width:360,height:803},isMobile:true,hasTouch:true,deviceScaleFactor:2}), p=await ctx.newPage();
  await p.route('**/*',r=>{const u=new URL(r.request().url()); if(u.host!=='ayubase6.com') return r.abort();
    const f=path.join(root,u.pathname==='/'?'index.html':u.pathname); if(fs.existsSync(f)&&fs.statSync(f).isFile()) return r.fulfill({path:f}); r.abort();});
  await p.addInitScript(()=>{window.AYU_ANDROID=true;window.Capacitor={isNativePlatform:()=>true,getPlatform:()=>'android'};
    ['ayuBase6-web-chosen','ayuBase6-tour-seen','ayuBase6-bill','ayuBase6-plan-chosen','ayuSetupDone','ayuBase6-welcome-card'].forEach(k=>localStorage.setItem(k,'1'));});
  const cd=await ctx.newCDPSession(p); await cd.send('Emulation.setCPUThrottlingRate',{rate:4}); await cd.send('Performance.enable');
  await p.goto('https://ayubase6.com/'); await p.waitForTimeout(20000);
  const get=async()=>Object.fromEntries((await cd.send('Performance.getMetrics')).metrics.map(x=>[x.name,x.value]));
  const a=await get(); await p.waitForTimeout(15000); const z=await get(); await b.close();
  const task=Math.round((z.TaskDuration-a.TaskDuration)*1000), rec=z.RecalcStyleCount-a.RecalcStyleCount;
  console.log('idle 15 s @4x: main-thread '+task+' ms, style recalcs '+rec+' (limits 3000 ms / 25)');
  if(task>3000||rec>25){ console.log('FAIL: background work while idle is too high'); process.exit(1); }
  console.log('ok');
})();
