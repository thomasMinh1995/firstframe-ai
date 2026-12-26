// Run only with tests/streaming_acceptance_fixture.py and a QA build pointed at port 8055.
const assert=require('node:assert/strict');
const {chromium}=require('playwright');
const {openWorkspaceNavigation}=require('./workspace-browser-helpers.cjs');
const {openScriptScene}=require('./screenplay-browser-helpers.cjs');
const api='http://127.0.0.1:8055/_fixture/',ui='http://127.0.0.1:3055';
const button=(root,name)=>root.getByRole('button',{name,exact:true});
async function post(path,body){
 const r=await fetch(api+path,{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify(body)});
 assert.equal(r.status,200);const data=await r.json();assert.equal(data.fixture,true);return data;
}
async function measure(page,name){
 const draft=name.startsWith('draft'), plan=name==='plan';
 const {project}=await post('new',{mode:draft?'draft':name,scenes:Number(name.at(-1))||2,existing:false});
 const release=()=>post(project.id+'/release',{all:true});
 try{
  await page.goto(ui+'/?project='+project.id);
  await page.locator('.workspace-tools-at-hand select').waitFor();
  if(draft){
   await button(page,'Tiến độ bản nháp').click();
   await button(page.locator('#draft-run'),'Tạo bản nháp mới').click();
   await page.locator('.draft-workflow-toggle input').check();
   await page.locator('[data-read-target="plan"]').click();
  }else{
   const nav=await openWorkspaceNavigation(page);
   if(plan){
    await nav.locator('button[aria-controls="workspace-choices"]').click();
    await page.locator('[data-tour-action="plan"]').click();
   }else{
    await nav.locator('button[aria-controls="workspace-script"]').click();
    const area=page.getByRole('region',{name:'Kịch bản',exact:true});
    await openScriptScene(area);
    if (!await page.locator('.review-side-panel[open]').count()) await button(area,'Dàn cảnh & góp ý').click();
    const details=page.locator('.screenplay-'+name+'-tools');
    if(!await details.evaluate(el=>el.open))await details.locator('summary').first().click();
    if(name==='writing')await button(details,'Xem phạm vi sửa').click();
    await button(details,name==='writing'?'Tạo phương án sửa trong phạm vi này':'Nhận góp ý cảnh này').click();
    await button(page,name==='writing'?'Xem phương án':'Xem góp ý').click();
   }
  }
  const content=page.locator(plan?'#plan-checkpoint-logline':draft?'#draft-run details[id$="-plan"] > p:first-of-type':
   name==='feedback'?'.script-review-note':'.screenplay-proposal-text').first();
  await content.waitFor(); await content.scrollIntoViewIfNeeded();
  await page.waitForFunction(()=>window.__ffStreamMetrics.some(m=>m.readable!=null),null,{timeout:3000})
    .catch(()=>assert.fail('Visible '+name+' content has no first-readable measurement'));
  const [early]=await page.evaluate(()=>window.__ffStreamMetrics);
  if(plan||draft){
   assert.equal(early.total,null);
   await release();
  }
  await page.waitForFunction(()=>window.__ffStreamMetrics[0]?.total!=null);
  const [row]=await page.evaluate(()=>window.__ffStreamMetrics);
  assert.equal(row.outcome,'success');assert.ok(row.first<=row.readable && !row.hidden);
  // Bound the clock offset by the local request, without mixing server and browser epochs.
  const clock=await page.evaluate(async url=>{
   const before=performance.now();
   const data=await (await fetch(url)).json();
   return {...data,before,after:performance.now()};
  },api+project.id+'/clock');
  assert.equal(clock.calls,draft?8+Number(name.at(-1)):plan?2:1,
    "Unexpected fixture call count for "+name);
  assert.ok(Number.isFinite(clock.commit_ms));
  const commit=(clock.before+clock.after)/2-(clock.now_ms-clock.commit_ms);
  const lag=row.start+row.readable-commit;
  const uncertainty=(clock.after-clock.before)/2;
  assert.ok(lag>=-uncertainty);
  const timing={};
  if(name==='writing'){
   assert.equal(clock.writer_posts,1,'Expected one Writer POST at the server');
   assert.ok(Number.isFinite(clock.serverFirst));
   timing.serverFirst=clock.serverFirst;
   if(clock.serverMeta!=null){
    assert.ok(clock.serverMeta>=0 && clock.serverMeta<=clock.serverFirst);
    timing.serverMeta=clock.serverMeta;
   }
  }
  return {...row,lag,uncertainty,calls:clock.calls,...timing};
 }finally{await release()}
}
(async()=>{
 const browser=await chromium.launch({channel:'chrome',headless:true,args:['--disable-background-networking']});
 try{
  const page=await browser.newPage({viewport:{width:1280,height:900},reducedMotion:'reduce'});
  page.setDefaultTimeout(12000);
  await page.route('**/*',r=>[ui,new URL(api).origin].includes(new URL(r.request().url()).origin)?r.continue():r.abort());
  await page.addInitScript(()=>{
   window.__ffStreamMetrics=[];
   localStorage.setItem('firstframe:onboarding:v2',JSON.stringify({version:3,status:'dismissed',stepId:'new-project',projectId:null}));
  });
  // Separate v2 diagnostic run. Keep the parser probe out of comparative timing samples.
  const recordMeta = process.env.SI_MEASURE_META === "1";
  if(recordMeta) await page.addInitScript(()=>{
   const parse = JSON.parse;
   JSON.parse = (...args)=>{
    const value = parse(...args);
    if(value?.type==="meta" && value.version===2 && value.sequence===0){
     const row = window.__ffStreamMetrics?.[0];
     if(row) row.meta ??= performance.now()-row.start;
    }
    return value;
   };
  });
  for(const name of (process.argv[3]||'plan,feedback,writing,draft2,draft6').split(',')){
   const rows=[];
   for(let i=0;i<=Number(process.argv[2]||1);i++){
    const row=await measure(page,name);
    if(i)rows.push(row);
    if(i && i%10===0)console.error(name,i);
   }
   const summary={};
   const server=name==='writing'?['serverFirst',...(rows.some(r=>r.serverMeta!=null)?['serverMeta']:[])]:[];
   for(const field of recordMeta?['meta','calls']:['first','available','readable','total','lag','uncertainty','calls',...server]){
    const samples=rows.map(row=>row[field]).sort((a,b)=>a-b);
    assert.ok(samples.every(Number.isFinite));
    summary[field]=[.5,.95].map(q=>Number(samples[Math.ceil(q*samples.length)-1].toFixed(1)));
   }
   console.log(name,JSON.stringify(summary));
  }
 }finally{await browser.close()}
})().catch(error=>{console.error(error);process.exitCode=1});
