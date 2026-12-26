// Production build on 3055, SI fixture on 8055, v2 plan and both recovery flags.
const assert=require('node:assert/strict');
const {chromium}=require('playwright');
const {openWorkspaceNavigation}=require('./workspace-browser-helpers.cjs');
const api='http://127.0.0.1:8055',ui='http://127.0.0.1:3055';
async function fixture(path,body){
 const r=await fetch(api+'/_fixture/'+path,body?{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify(body)}:{});
 const data=await r.json();assert.equal(data.fixture,true);return data;
}
async function exercise(browser,width,live=false){
 const {project:p}=await fixture('new',{existing:true});
 const context=await browser.newContext({viewport:{width,height:900},reducedMotion:'reduce'});
 const page=await context.newPage(),errors=[];let writes=0;
 page.setDefaultTimeout(10000);
 page.on('pageerror',e=>errors.push(e.message));
 page.on('request',r=>{if(r.method()==='POST'&&r.url().includes('/plan/stream'))writes++});
 await context.route('**/*',r=>[api,ui].includes(new URL(r.request().url()).origin)?r.continue():r.abort());
 await page.addInitScript(live=>{
  localStorage.setItem('firstframe:onboarding:v2',JSON.stringify({version:3,status:'dismissed',stepId:'new-project',projectId:null}));
  const native=window.fetch;
  window.fetch=async(url,init)=>{
   const r=await native(url,init);
   if(!String(url).includes('/plan/stream'))return r;
   if(live)await r.body.cancel();else await r.text();
   window.lost=true;throw Error('connection lost');
  };
 },live);
 const release=()=>fixture(p.id+'/release',{all:true});
 try{
  await page.goto(ui+'/?project='+p.id);
  await page.locator('.workspace-tools-at-hand select').waitFor();
  await (await openWorkspaceNavigation(page)).locator('button[aria-controls="workspace-choices"]').click();
  const sent=page.waitForRequest(r=>r.url().includes('/plan/stream')&&r.method()==='POST');
  await page.locator('[data-tour-action="plan"]').click();
  assert.equal(new URL((await sent).url()).searchParams.get('stream_version'),'2');
  if(!live)await release();
  const events=live?page.waitForRequest(r=>r.method()==='GET'&&r.url().endsWith('/events')):null;
  await page.waitForFunction(()=>window.lost);
  if(width!==390)await page.reload();
  const status=page.locator('[data-recovery]');
  await status.waitFor();
  if(width===320){
   await context.setOffline(true);await page.waitForFunction(()=>!navigator.onLine);
   await context.setOffline(false);
  }
  if(live){
   await status.locator('[data-following]').waitFor();await events;
   await release();
  }
  await status.getByText(/Story plan · Đã hoàn tất/).waitFor();
  const other=await context.newPage();
  await other.goto(ui+'/?project='+p.id);
  await other.locator('.workspace-tools-at-hand select').waitFor();
  assert.equal(await other.locator('[data-recovery]').count(),0);
  await other.close();
  if(width===1280){
   await (await openWorkspaceNavigation(page)).locator('button[aria-controls="workspace-idea"]').click();
   await page.route('**/api/projects/'+p.id,r=>r.request().method()==='PUT'?r.abort():r.continue());
   await page.locator('#idea').fill('Cha đặt phong thư kín lên bàn rồi lùi lại.');
  }
  const show=status.getByRole('button',{name:'Xem phần đã lưu'});
  await show.waitFor();
  await show.focus();await page.keyboard.press('Tab');await page.keyboard.press('Shift+Tab');
  assert.ok(await show.evaluate(el=>document.activeElement===el&&el.matches(':focus-visible')&&getComputedStyle(el).outlineStyle!=='none'));
  await page.keyboard.press('Enter');
  await status.getByText('Story plan SI-03',{exact:true}).waitFor();
  assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth),false);
  if(width===1280)assert.equal(await page.locator('#idea').inputValue(),'Cha đặt phong thư kín lên bàn rồi lùi lại.');
  await page.keyboard.press('Escape');
  assert.ok(await show.evaluate(el=>document.activeElement===el));
  await page.locator('#ui-language').selectOption('en');
  await status.getByRole('button',{name:'View saved work'}).waitFor();
  assert.deepEqual(errors,[]);assert.equal(writes,1);
  const state=await fixture(p.id);
  assert.equal(state.calls.length,2);assert.deepEqual(state.project.draft,p.draft);
  console.log('PASS recovery',width,live);
 }finally{await release();await context.close()}
}
(async()=>{
 const browser=await chromium.launch({channel:'chrome',headless:true,args:['--disable-background-networking']});
 try{for(const w of [320,390,1280])await exercise(browser,w);await exercise(browser,1280,true)}
 finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
