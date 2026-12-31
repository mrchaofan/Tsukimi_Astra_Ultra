const {chromium}=require('playwright-core');
const path=require('node:path'),fs=require('node:fs');
(async()=>{
const b=await chromium.launch({executablePath:process.env.HOME+'/Library/Caches/ms-playwright/chromium_headless_shell-1259/chrome-headless-shell-mac-arm64/chrome-headless-shell',args:['--enable-unsafe-swiftshader','--use-angle=swiftshader','--ignore-gpu-blocklist'],headless:true});
try{
const p=await b.newPage({viewport:{width:1280,height:900},deviceScaleFactor:1});const warnings=[],net=[],issues=[];
p.on('console',m=>{if(['error','warning'].includes(m.type()))warnings.push(m.text().slice(0,275))});p.on('pageerror',e=>issues.push(e.toString()));p.on('request',r=>{if(/^https?:/.test(r.url()))net.push(r.url())});
await p.context().setOffline(true);await p.goto('file://'+path.resolve('月影/index.html'));await p.waitForFunction(()=>document.body.dataset.ready||document.querySelector('.fallback'),undefined,{timeout:40000});
console.log('ready',await p.locator('body').getAttribute('data-ready'),warnings,issues);
await p.screenshot({path:'work/web0.png'});
const click=async (id)=>{await p.locator(id).click({timeout:6500});await p.evaluate(()=>new Promise(ok=>requestAnimationFrame(()=>requestAnimationFrame(ok))))};
await click('#head');await p.screenshot({path:'work/web1.png'});
await click('[data-a="90"]');const side=await p.locator('#angles').textContent();await click('#hair');await click('#material');await click('#reset');
await p.mouse.move(606,395);await p.mouse.down();await p.mouse.move(700,390);await p.mouse.up();await p.mouse.wheel(0,-120);await p.waitForTimeout(250);
const drag=await p.locator('#angles').textContent();
await click('#compare');await click('[data-v="3"]');await click('[data-m="gray"]');await p.screenshot({path:'work/web2.png'});await click('[data-m="slice"]');await p.selectOption("#zcut","158");await click('#aligned');
const align=await p.locator('#angles').textContent();
const dec=await p.evaluate(async()=>{const r=JSON.parse(document.querySelector('#records').textContent);let a=[];for(let e of r){for(let item of ['ref','final','v0','gray','diff','marks']){let m=new Image;m.src=e[item];await m.decode();a.push(m.width+'x'+m.height)}}return a});
await p.setViewportSize({width:390,height:796});await click('#reset');await p.screenshot({path:'work/web3.png'});
const within=await p.evaluate(()=>[...document.querySelectorAll('main button,nav a,nav button')].every(e=>e.getBoundingClientRect().left>=0&&e.getBoundingClientRect().right<=innerWidth));
console.log({side,drag,align,within,issues,net,warnings: warnings.slice(0,3),decoded:dec.length});fs.writeFileSync('月影/核对/离线预览.json',JSON.stringify({side,drag,align,within,issues,net,warnings,decoded:dec},null,2));
} finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
