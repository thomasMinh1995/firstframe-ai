// streaming_acceptance_fixture.py, both event flags on. Also run with NEXT_PUBLIC_WORKSPACE_STREAM_V2=draft.
const {chromium}=require('playwright');
const assert=require('node:assert/strict');
const ui='http://127.0.0.1:3055',api='http://127.0.0.1:8055';
async function fixture(path,body){
 const res=await fetch(api+'/_fixture/'+path,body?{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify(body)}:{});
 const result=await res.json();assert.ok(result.fixture);return result;
}
async function check(browser,width,old=false,leave=false,follow=false,pauseCase=null,rejected=null){
 const early=pauseCase==='early'||pauseCase==='past-cards';
 const {project}=await fixture('new',{mode:'draft',holdAnalysis:early,fault:rejected?'outline_rejected':pauseCase?'pending_turn':'',sample:follow?'lychees':undefined,scenes:2,existing:false});
 const release=gate=>fixture(project.id+'/release',gate?{gate}:{all:true});
 const page=await browser.newPage({viewport:{width,height:width===320?720:900},reducedMotion:'reduce'});
 const errors=[];
 page.setDefaultTimeout(14000);
 page.on('pageerror',e=>errors.push(e.message));
 await page.route('**/*',r=>[ui,api].includes(new URL(r.request().url()).origin)?r.continue():r.abort());
 await page.addInitScript(old=>{
  localStorage.setItem('firstframe:onboarding:v2',JSON.stringify({version:3,status:'dismissed',stepId:'new-project',projectId:null}));
  window.__ffStreamMetrics=[];
  const native=window.fetch,audit=window.audit={opened:0,active:0,peak:0,posts:0,pending:0,parallel:0};
  window.fetch=async(url,init={})=>{
   if(String(url).endsWith('/events')){
    audit.opened++;
    if(old)return new Response('{}',{status:404});
    audit.peak=Math.max(audit.peak,++audit.active);
    init.signal.addEventListener('abort',()=>audit.active--,{once:true});
   }
   if(String(url).includes('/draft-runs')&&init.method==='POST')audit.posts++;
   if(String(url).endsWith('/candidate')&&init.method==='GET'){
    audit.parallel=Math.max(audit.parallel,++audit.pending);
    try{
     const res=await native(url,init);
     if(!window.releaseFinal&&(await res.clone().json()).project.screenplay_reviews.length===2)
      await new Promise(resolve=>{window.releaseFinal=resolve});
     return res;
    }finally{audit.pending--}
   }
   return native(url,init);
  };
 },old);
 const key=k=>page.keyboard.press(k);
 async function tab(locator){
  await locator.waitFor();
  for(let i=0;i<90;i++){
   if(await locator.evaluate(el=>el===document.activeElement&&el.matches(':focus-visible')&&getComputedStyle(el).outlineStyle!=='none'))return;
   await key('Tab');
  }
  assert.fail('Keyboard cannot reach '+locator);
 }
 const frames=()=>page.evaluate(()=>new Promise(done=>requestAnimationFrame(()=>requestAnimationFrame(()=>done()))));
 try{
  await page.goto(ui+'/?project='+project.id);
  await page.locator('.workspace-tools-at-hand select').waitFor();
  const menu=page.locator('.workspace-mobile-toggle:visible');
  if(await menu.count()){
   await tab(menu);await key('Enter');await key('Escape');await frames();
   assert.ok(await menu.evaluate(el=>el===document.activeElement));await key('Enter');
  }
  await tab(page.locator('.workspace-rail .workspace-run-link').first());await key('Enter');
  const panel=page.locator('#draft-run');
  await tab(panel.getByRole('button',{name:/^(Tạo bản nháp mới|Create a new draft)$/}));await key('Enter');
  await tab(panel.locator('.draft-workflow-toggle input'));await key('Space');
  await page.waitForFunction(()=>window.audit.opened===1);
  if(follow){
   assert.equal(project.title,'Vải đầu mùa');
   const control=panel.locator('.draft-workflow-follow input');
   const focused=async()=>assert.ok(await control.evaluate(el=>el===document.activeElement&&el.matches(':focus-visible')),
    'follow checkbox should keep keyboard focus across draft steps');
   const current=panel.locator('.draft-workflow-children [aria-current="step"]');
   const visible=async()=>page.waitForFunction(()=>{
    const row=document.querySelector('.draft-workflow-children [aria-current="step"]');
    if(!row)return false;
    const box=row.getBoundingClientRect();
    return box.height>0&&box.bottom<=innerHeight&&box.top>=document.querySelector('.draft-workflow-current').getBoundingClientRect().bottom;
   });
   const fits=async()=>assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
   const settle=()=>page.evaluate(()=>new Promise(resolve=>{
    let last=scrollY,stable=0;
    function measure(){stable=last===scrollY?stable+1:0;last=scrollY;if(stable>=5)resolve();else requestAnimationFrame(measure)}
    measure();
   }));
   const firstVisible=()=> panel.locator('.draft-workflow-card').evaluateAll(cards=>{
    const top=document.querySelector('.draft-workflow-current').getBoundingClientRect().bottom;
    const card=cards.find(el=>el.getBoundingClientRect().top>=top&&el.getBoundingClientRect().top<innerHeight);
    return card&&{id:card.dataset.workflowId,y:card.getBoundingClientRect().top};
   });
   const inView=async()=>assert.ok(await control.evaluate(el=>{
    const box=el.getBoundingClientRect();return box.top>=0&&box.bottom<=innerHeight;
   }),'focused follow checkbox must stay on screen');
   await tab(control);await focused();
   if(early){
    await panel.locator('[data-workflow-id=analysis][aria-current=step]').waitFor();
    await settle();await key('PageUp');await settle();
    assert.equal(await control.isChecked(),false);
    const first=await firstVisible();
    if(pauseCase==='early'){
     await focused();await inView();
     assert.equal(first?.id,'analysis','first Page Up should keep the analysis card visible');
    }else{
     // A second Page Up must scroll freely, even past all the cards.
     await key('PageUp');await settle();
     assert.equal(await firstVisible(),undefined);
    }
    await release('analysis');
    await panel.locator('[data-workflow-id=plan][aria-current=step]').waitFor();
    await settle();
    if(pauseCase==='early'){
     assert.ok(Math.abs((await panel.locator('[data-workflow-id=analysis]').boundingBox()).y-first.y)<=3,
      'keep analysis in place as the plan arrives');
    }
   }
   else{
    await panel.locator('[data-workflow-id=plan][aria-current=step]').waitFor();
    await settle();
   }
   if(!early&&pauseCase!=='following'){
    await key('PageUp');
    await page.waitForFunction(()=>!document.querySelector('.draft-workflow-follow input')?.checked);
    await settle();
   }
   await focused();
   if(pauseCase!=='past-cards')await inView();
   const planAnchor=await firstVisible();
   if(pauseCase!=='past-cards')assert.ok(planAnchor,'a visible card during planning');
   const toggle=panel.locator('.draft-workflow-toggle input');
   const reading=panel.locator('[data-read-target=understanding]').first();
   if(pauseCase==='moved')await tab(reading);
   await release('planning');
   if(pauseCase){
    await panel.getByText(/Cần tác giả duyệt trước khi lập dàn cảnh/).first().waitFor();
    await panel.locator('[data-read-target=plan]').waitFor();
    await settle();await fits();
    const card=planAnchor&&panel.locator('[data-workflow-id="'+planAnchor.id+'"]');
    const drift=card?(await card.boundingBox()).y-planAnchor.y:null;
    if(pauseCase==='past-cards'){
     const visibleToggle=()=>toggle.evaluate(el=>el===document.activeElement&&el.matches(':focus-visible')
      &&el.getBoundingClientRect().top>=0&&el.getBoundingClientRect().bottom<=innerHeight);
     assert.ok(await visibleToggle(),'show the focused toggle without a visible card');
     const status=panel.locator('.draft-run-status');
     await status.evaluate(el=>el.style.paddingBottom='180px');
     await settle();
     assert.ok(await visibleToggle(),'keep focus in view after a late warning');
     await key('PageUp');await settle();
     const y=await page.evaluate(()=>scrollY);
     await status.evaluate(el=>el.style.paddingBottom='260px');
     await settle();
     assert.equal(await page.evaluate(()=>scrollY),y,'do not pull the reader back');
     await status.evaluate(el=>el.style.removeProperty('padding-bottom'));
     await settle();await key('Tab');await key('Shift+Tab');await settle();
    }else if(pauseCase!=='following'){
     assert.ok(Math.abs(drift)<=3,'pending turn drift '+drift);
     // A warning can wrap after the candidate has rendered, independently of React.
     const status=panel.locator('.draft-run-status');
     await status.evaluate(el=>el.style.paddingBottom='64px');
     await settle();
     assert.ok(Math.abs((await card.boundingBox()).y-planAnchor.y)<=3,'late status resize');
     await status.evaluate(el=>el.style.removeProperty('padding-bottom'));
     await settle();
    }
    assert.equal(await control.count(),0);
    const checkPlan=async()=>{
     const plan=panel.locator('[data-workflow-id=plan]');
     assert.equal(await panel.getByText(/Phần thân chưa có chuyển biến/).count(),1);
     assert.match(await panel.locator('.draft-workflow .storage-note').innerText(),/3\/8 bước đã có kết quả · 1 bước cần xem/);
     assert.equal(await plan.locator('.draft-workflow-status').innerText(),'Cần duyệt phần thân');
     assert.equal(await plan.locator('.draft-workflow-check').count(),0);
    };
    await checkPlan();
    const expected=pauseCase==='moved'?reading:toggle;
    assert.ok(await expected.evaluate(el=>{
     const box=el.getBoundingClientRect();
     return el===document.activeElement&&el.matches(':focus-visible')&&box.top>=0&&box.bottom<=innerHeight;
    }),'keep the reading focus or return to the card toggle');
    await tab(panel.locator('[data-read-target=plan]'));await key('Enter');
    await panel.getByRole('button',{name:'Quay lại card'}).press('Enter');
    await page.waitForFunction(()=>document.activeElement.dataset.readTarget==='plan');
    const saved=await fixture(project.id);
    assert.ok(!saved.calls.some(c=>['outline','writer'].includes(c.kind)));
    assert.equal(await page.evaluate(()=>window.audit.posts),1);
    assert.equal(saved.project.idea,project.idea);assert.deepEqual(saved.project.screenplay,project.screenplay);
    assert.deepEqual(errors,[]);
    if(pauseCase==='early'){
     await page.reload();
     await panel.locator('[data-read-target=plan]').waitFor();
     await checkPlan();await fits();
     assert.equal(await page.evaluate(()=>window.audit.posts),0);
    }
    console.log('PASS pending turn',width,pauseCase,{drift,focus:true});return;
   }
   const review=panel.locator('[data-workflow-id=plan_review][aria-current=step]');
   await review.waitFor();await settle();await focused();await inView();await fits();
   const planDrift=(await panel.locator('[data-workflow-id="'+planAnchor.id+'"]').boundingBox()).y-planAnchor.y;
   assert.ok(Math.abs(planDrift)<=3,'paused plan card drift '+planDrift);
   assert.equal(await control.isChecked(),false);
   await key('Space');await settle();await focused();await inView();
   assert.equal(await control.isChecked(),true);
   assert.ok(await review.evaluate(el=>{
    const box=el.getBoundingClientRect();
    return box.top<innerHeight&&box.bottom>document.querySelector('.draft-workflow-current').getBoundingClientRect().bottom;
   }),'Space resumes at plan review');
   await release('critic');
   if(rejected){
    await panel.locator('[data-workflow-id=outline][aria-current=step]').waitFor();
    await settle();await focused();await inView();
    if(rejected==='paused'){
     await key('PageUp');await settle();
     assert.equal(await control.isChecked(),false);
    }
    const plan=panel.locator('[data-read-target=plan]');
    if(rejected==='reading')await tab(plan);
    const paused=rejected==='paused'?await firstVisible():null;
    if(rejected==='paused')assert.ok(paused,'a visible card before outline rejection');
    await release('outline');
    await panel.getByText(/Cảnh 2 cần kiểm lại.*danh sách nhân vật/).first().waitFor();
    await control.waitFor({state:'detached'});await settle();await fits();
    const expected=rejected==='reading'?plan:toggle;
    const checkFocus=async()=>assert.ok(await expected.evaluate(el=>{
     const rect=el.getBoundingClientRect();
     return el===document.activeElement&&el.matches(':focus-visible')&&getComputedStyle(el).outlineStyle!=='none'
      &&rect.top>=0&&rect.bottom<=innerHeight;
    }),'outline rejection must retain focus on the reader or return it to the visible card toggle');
    await checkFocus();
    if(paused){
     const anchor=panel.locator('[data-workflow-id="'+paused.id+'"]');
     const drift=(await anchor.boundingBox()).y-paused.y;
     assert.ok(Math.abs(drift)<=3,'outline rejection drift '+width+' '+paused.id+' '+drift);
     const status=panel.locator('.draft-run-status');
     await status.evaluate(el=>el.style.paddingBottom='150px');
     await settle();
     assert.ok(Math.abs((await anchor.boundingBox()).y-paused.y)<=3,'late outline warning');
     await checkFocus();
     await key('PageUp');await settle();
     const y=await page.evaluate(()=>scrollY);
     await status.evaluate(el=>el.style.removeProperty('padding-bottom'));
     await settle();
     assert.equal(await page.evaluate(()=>scrollY),y,'respect manual scroll after rejection');
    }
    await tab(plan);await key('Enter');
    await tab(panel.getByRole('button',{name:'Quay lại card'}));await key('Enter');
    await page.waitForFunction(()=>document.activeElement.dataset.readTarget==='plan');
    const saved=await fixture(project.id);
    assert.equal(await page.evaluate(()=>window.audit.posts),1);
    assert.equal(saved.calls.filter(c=>c.kind==='outline').length,2);
    assert.ok(!saved.calls.some(c=>c.kind==='writer'));
    assert.equal(saved.project.idea,project.idea);assert.deepEqual(saved.project.screenplay,project.screenplay);
    assert.deepEqual(errors,[]);
    console.log('PASS outline rejection',width,rejected);return;
   }
   await release('outline');
   await visible();await frames();await fits();await focused();
   const first=await current.getAttribute('data-workflow-id');
   const scrollBefore=await page.evaluate(()=>window.scrollY);
   if(width===390)await page.mouse.wheel(0,-320);
   else await key('PageUp');
   await page.waitForFunction(y=>scrollY<y&&!document.querySelector('.draft-workflow-follow input')?.checked,scrollBefore);
   await settle();
   const anchor=await firstVisible();
   assert.ok(anchor,'a visible card after scrolling up');
   await release('scene:0');
   await panel.locator('progress[value="1"][max="2"]').waitFor();
   await panel.locator('[data-read-opener="'+first+'"]').waitFor({state:'attached'});
   await frames();await fits();
   const y=(await panel.locator('[data-workflow-id="'+anchor.id+'"]').boundingBox()).y;
   assert.ok(Math.abs(y-anchor.y)<=3,'paused card drift '+(y-anchor.y));
   assert.equal(await control.isChecked(),false);
   await key('Space');await visible();await focused();await fits();
   assert.equal(await control.isChecked(),true);
   const second=await current.getAttribute('data-workflow-id');
   assert.notEqual(second,first);
   const row=panel.locator('[data-workflow-id="'+second+'"]');
   await key('Space');await page.waitForFunction(()=>window.audit.active===0);
   await frames();
   const pausedY=(await row.boundingBox()).y;
   await release('scene:1');
   await panel.locator('progress[value="2"][max="2"]').waitFor();
   await panel.locator('[data-read-opener="'+second+'"]').waitFor({state:'attached'});
   await frames();await focused();await fits();
   const manualDrift=(await row.boundingBox()).y-pausedY;
   assert.ok(Math.abs(manualDrift)<=3,'manual pause drift '+manualDrift);
   assert.equal(await control.isChecked(),false);
   const saved=await fixture(project.id);
   assert.equal(saved.calls.filter(c=>c.kind==='writer').length,2);
   assert.deepEqual(saved.project.screenplay,project.screenplay);
   assert.equal(saved.project.idea,project.idea);
   assert.deepEqual(await page.evaluate(()=>[window.audit.posts,window.audit.opened,window.audit.peak]),[1,1,1]);
   assert.deepEqual(errors,[]);console.log('PASS follow',width,anchor.id,'drift',planDrift,y-anchor.y,manualDrift);return;
  }
  if(leave){
   const stop=page.getByRole('button',{name:/^(Dừng · Bản nháp|Hủy các bước tiếp theo)$/});
   await stop.waitFor();
   await page.locator('.workspace-stage-nav [aria-controls="workspace-idea"]:visible').press('Enter');
   await panel.waitFor({state:'hidden'});await frames();
   assert.equal(await page.evaluate(()=>window.audit.active),0,'hidden reader must release its stream');
   assert.equal(await stop.count(),0,'do not offer Stop for a hidden reader');
   await page.locator('.workspace-rail .workspace-run-link').first().press('Enter');
   await page.waitForFunction(()=>window.audit.opened===2);await stop.waitFor();await frames();
   assert.deepEqual(await page.evaluate(()=>[window.audit.peak,window.audit.posts]),[1,1]);
   console.log('PASS leave and reopen the draft stage');return;
  }
  if(!old&&width===1280){
   const control=panel.locator('.draft-workflow-follow input');
   await tab(control);await key('Space');await page.waitForFunction(()=>window.audit.active===0);
   await key('Space');await page.waitForFunction(()=>window.audit.opened===2);
  }
  await tab(panel.locator('[data-read-target="plan"]').first());await key('Enter');
  const picker=panel.locator('.draft-reader-picker select');
  await picker.waitFor();assert.equal(await picker.inputValue(),'plan');
  for(const stage of ['critic','outline','scene:0'])await release(stage);
  await panel.locator('progress[value="1"][max="2"]').waitFor();
  const first=panel.locator('[data-candidate-scene]').first();
  const firstId=await first.getAttribute('data-candidate-scene');
  await picker.locator('option[value="scene:'+firstId+'"]').waitFor({state:'attached'});
  await tab(picker);await key('Shift+Tab');await key('Tab');
  assert.ok(await picker.evaluate(el=>el===document.activeElement));
  await key('c');await frames();
  assert.equal(await picker.inputValue(),'scene:'+firstId);
  const line=first.getByText('Cha đặt phong thư kín lên bàn rồi lùi lại.',{exact:true});
  await line.waitFor();await line.evaluate(el=>el.scrollIntoView({block:'center'}));await frames();
  const y=(await line.boundingBox()).y;
  assert.ok(y>=0&&y<page.viewportSize().height);
  assert.equal(await panel.locator('.draft-workflow-follow input').isChecked(),false);
  await release('scene:1');
  await panel.locator('progress[value="2"][max="2"]').first().waitFor({state:'attached'});await frames();
  const drift=Math.abs((await line.boundingBox()).y-y);
  assert.ok(drift<=3,'reader moved '+drift+' px');
  assert.equal(await picker.inputValue(),'scene:'+firstId);
  const ready=panel.locator('.draft-run-status').getByText(/Toàn bộ nháp sẵn sàng|Full draft ready/);
  assert.equal(await ready.count(),0);await release('review');
  await page.waitForFunction(()=>!!window.releaseFinal);await frames();
  assert.equal(await ready.count(),0);
  const inspect=panel.getByRole('button',{name:/^(Kiểm tra tiến độ|Check progress)$/});
  const checked=page.waitForResponse(r=>/\/draft-runs\/[^/]+$/.test(r.url())&&r.request().method()==='GET');
  await inspect.press('Enter');await checked;await frames();
  assert.equal(await page.evaluate(()=>window.__ffStreamMetrics[0].total),null);
  await page.evaluate(()=>window.releaseFinal());await ready.first().waitFor();
  await page.waitForFunction(()=>window.__ffStreamMetrics[0].outcome==='success');
  assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth),false);
  await page.waitForFunction(el=>!el.disabled,await inspect.elementHandle());
  const audit=await page.evaluate(()=>window.audit);
  assert.deepEqual(audit,{opened:!old&&width===1280?2:1,active:0,peak:old?0:1,posts:1,pending:0,parallel:1});
  const saved=await fixture(project.id);
  assert.equal(saved.calls.length,10);assert.equal(saved.project.screenplay,null);
  assert.deepEqual(errors,[]);console.log('PASS',width,old?'fallback':'events',{drift,...audit});
 }finally{await release();await page.close()}
}
(async()=>{
 const browser=await chromium.launch({channel:'chrome',headless:true,args:['--disable-background-networking']});
 try{
  for(const w of [320,390,1280])await check(browser,w,false,false,true,'early');
  await check(browser,320,false,false,true,'past-cards');
  for(const w of [320,390,1280])await check(browser,w,false,false,true,null,'following');
  for(const w of [320,390,1280])await check(browser,w,false,false,true,null,'paused');
  await check(browser,390,false,false,true,null,'reading');
  for(const w of [320,390,1280])await check(browser,w,false,false,true,'paused');
  await check(browser,1280,false,false,true,'moved');
  await check(browser,320,false,false,true,'following');
  for(const w of [320,390,1280])await check(browser,w,false,false,true);
  await check(browser,1280,false,true);for(const w of [1280,320,390])await check(browser,w);await check(browser,390,true)}
 finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
