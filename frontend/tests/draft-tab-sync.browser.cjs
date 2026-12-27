// Run with streaming_acceptance_fixture.py and draft events enabled on both sides.
const {chromium}=require('playwright');
const assert=require('node:assert/strict');
const ui='http://127.0.0.1:3055',api='http://127.0.0.1:8055';
const fresh=page=>page.locator('#draft-run').getByRole('button',{name:'Tạo bản nháp mới',exact:true});
const picker=page=>page.locator('#draft-run .draft-run-picker select');

async function fixture(path,body){
 const response=await fetch(api+'/_fixture/'+path,body?{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify(body)}:{});
 const data=await response.json();assert.ok(data.fixture);return data;
}
async function open(context,project,width,channel=true,history=false){
 const page=await context.newPage();
 await page.setViewportSize({width,height:width===320?720:900});
 page.setDefaultTimeout(10000);
 if(!channel)await page.addInitScript(()=>{window.BroadcastChannel=undefined});
 if(history){
  const path='**/api/projects/'+project.id+'/draft-runs';
  const old={id:'older',project_id:project.id,status:'cancelled',step:'plan',source_revision:project.revision,
   candidate_revision:0,completed_scenes:0,total_scenes:0,sending:false,cancel_requested:false,
   error:null,review_error:null,adopted_revision:null};
  await page.route(path,async route=>{
   assert.equal(route.request().method(),'GET');
   const response=await route.fetch();
   await route.fulfill({json:[...await response.json(),old]});
  });
  await page.route(path+'/older',route=>route.fulfill({json:old}));
  await page.route(path+'/older/candidate',route=>route.fulfill({json:{revision:0,project}}));
 }
 await page.goto(ui+'/?project='+project.id);
 await page.locator('.workspace-tools-at-hand select').waitFor();
 const menu=page.locator('.workspace-mobile-toggle:visible');
 if(await menu.count())await menu.press('Enter');
 await page.locator('.workspace-rail .workspace-run-link').first().press('Enter');
 await fresh(page).waitFor();
 return page;
}
async function check(browser){
 const context=await browser.newContext({reducedMotion:'reduce'});
 const writes=[],errors=[];
 await context.addInitScript(origin=>{
  if(location.origin!==origin)return;
  localStorage.setItem('firstframe:onboarding:v2',JSON.stringify({version:3,status:'dismissed',stepId:'new-project',projectId:null}));
 },ui);
 context.on('page',page=>page.on('pageerror',e=>errors.push(e.message)));
 await context.route('**/*',route=>{
  const request=route.request(),url=new URL(request.url());
  if(![ui,api].includes(url.origin))return route.abort();
  if(url.pathname.includes('/draft-runs')&&request.method()==='POST')writes.push(url.pathname);
  return route.continue();
 });
 const sample={mode:'draft',sample:'lychees',scenes:2,existing:false};
 const other=await fixture('new',sample);
 const {project}=await fixture('new',sample);
 try{
  const source=await open(context,project,320);
  const observer=await open(context,project,390);
  const wide=await open(context,project,1280);
  const independent=await open(context,other.project,1280);
  const fallback=await open(context,project,390,false);
  const history=await open(context,project,1280,true,true);
  assert.equal(await picker(history).inputValue(),'older');
  // A delayed lookup failure must not overwrite the update triggered by the other tab.
  const path='**/api/projects/'+project.id+'/draft-runs';
  let unblock;
  const delayed=new Promise(resolve=>{unblock=resolve});
  const started=wide.waitForRequest(path);
  await wide.route(path,async route=>{
   await delayed;
   await route.fulfill({status:503,json:{detail:'Stale lookup'}});
  },{times:1});
  await wide.evaluate(()=>window.dispatchEvent(new Event('focus')));
  await started;
  await observer.locator('#draft-run').press('Tab');
  assert.ok(await fresh(observer).evaluate(el=>el===document.activeElement&&el.matches(':focus-visible')));
  await fresh(source).press('Enter');
  await picker(source).waitFor();
  const id=await picker(source).inputValue();
  assert.ok(id);
  for(const page of [observer,wide]){
   await picker(page).waitFor({timeout:5000});
   assert.equal(await picker(page).inputValue(),id);
   assert.equal(await fresh(page).count(),0);
   assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
  }
  const stale=wide.waitForResponse(r=>r.url().endsWith('/draft-runs')&&r.status()===503);
  unblock();
  await stale;
  assert.ok(await picker(observer).evaluate(el=>el===document.activeElement&&el.matches(':focus-visible')));
  await picker(history).locator('option[value="'+id+'"]').waitFor({state:'attached'});
  assert.equal(await picker(history).inputValue(),'older');
  assert.equal(await fresh(history).count(),0);
  const existing=history.locator('#draft-run').getByRole('button',{name:'Xem tiến độ',exact:true});
  await existing.press('Enter');
  await history.waitForFunction(id=>document.querySelector('.draft-run-picker select')?.value===id,id);
  console.log('PASS keep the selected older draft until explicitly opening the new run');
  assert.ok(await fresh(independent).isVisible());
  assert.equal(await picker(independent).count(),0);
  console.log('PASS one shared run in two pre-opened tabs, separate project unaffected');

  await fallback.route(path,route=>route.fulfill({status:503,json:{detail:'Fixture unavailable'}}),{times:1});
  await fallback.evaluate(()=>window.dispatchEvent(new Event('focus')));
  const retry=fallback.locator('#draft-run').getByRole('button',{name:'Thử tải lại lượt nháp'});
  await retry.waitFor();
  assert.equal(await fresh(fallback).count(),0);
  await retry.press('Enter');
  await picker(fallback).waitFor();
  assert.equal(await picker(fallback).inputValue(),id);
  assert.equal(await fresh(fallback).count(),0);
  console.log('PASS fallback on return without BroadcastChannel');

  const cards=observer.locator('.draft-workflow-toggle input');
  await cards.press('Space');
  await observer.locator('[data-workflow-id=plan][aria-current=step]').waitFor();
  await fixture(project.id+'/release',{gate:'planning'});
  await observer.locator('[data-workflow-id=plan_review][aria-current=step]').waitFor();
  assert.equal(await picker(wide).inputValue(),id);
  assert.equal(await fresh(wide).count(),0);
  assert.equal(await wide.getByRole('button',{name:'Thử tải lại lượt nháp'}).count(),0);
  assert.equal(await picker(observer).locator('option').count(),1);
  const state=await fixture(project.id);
  assert.equal(state.run.id,id);
  assert.equal(state.project.idea,project.idea);
  assert.deepEqual(state.project.screenplay,project.screenplay);
  assert.deepEqual(writes,['/api/projects/'+project.id+'/draft-runs']);
  assert.deepEqual(errors,[]);
  console.log('PASS observer receives progress, one POST and source preserved');
 }finally{
  await context.close();
  await fixture(project.id+'/release',{all:true});
 }
}
(async()=>{
 const browser=await chromium.launch({channel:'chrome',headless:true,args:['--disable-background-networking']});
 try{await check(browser)}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
