const {chromium}=require('playwright');
const assert=require('node:assert/strict');
const seed=require(process.env.FIRSTFRAME_QA_DIRECTORY+'/seed.json');
// Only the draft endpoints are simulated. Keep project reads on the disposable fixture.
const ui=process.env.DRAFT_TEST_UI || 'http://127.0.0.1:3034', api=process.env.DRAFT_TEST_API || 'http://127.0.0.1:8034';
async function test(browser,mode){
 const p=await browser.newPage({viewport:{width:mode==="auto"?320:390,height:850},reducedMotion:'reduce'});
 p.setDefaultTimeout(25000);
 const errors=[];
 p.on('pageerror',e=>errors.push(e.message));
 await p.addInitScript(()=>localStorage.setItem('firstframe:onboarding:v2',JSON.stringify({version:3,status:'dismissed',stepId:'new-project',projectId:null})));
 let run,posts=0,cancels=0;
 await p.route('**/*',async r=>{
  const q=r.request(),url=new URL(q.url());
  if(![ui,api].includes(url.origin))return r.abort();
  const path=url.pathname;
  if(!path.includes('/draft-runs'))return r.continue();
  const reply=json=>r.fulfill({json,headers:{'Access-Control-Allow-Origin':ui,'Access-Control-Allow-Credentials':'true'}});
  if(path.endsWith('/draft-runs')){
   if(q.method()==='GET')return reply(run?[run]:[]);
   run={id:q.postDataJSON().request_id,project_id:seed.id,source_revision:seed.revision,candidate_revision:1,completed_scenes:0,total_scenes:2,step:'plan',status:'running',error:null,review_error:null,sending:false,cancel_requested:false,adopted_revision:null};
   return reply(run);
  }
  if(path.endsWith('/candidate'))return reply({project:seed,revision:run.candidate_revision});
  if(path.endsWith('/cancel')){
   cancels++;
   run={...run,status:'cancelled',cancel_requested:true,can_continue:false};
   return reply(run);
  }
  if(path.endsWith('/continue')){
   posts++;
   assert.deepEqual(q.postDataJSON(),{candidate_revision:2,auto_503:true});
   run={...run,status:'ready',step:'done',candidate_revision:3,can_continue:false,provider_rejection:null,error:null};
   return mode==='lost'?r.abort():reply(run);
  }
  if(mode==='disabled' && run.status==='partial')delete run.auto_continue_at;
  if(run.status==='running')run={...run,status:'partial',candidate_revision:2,can_continue:true,provider_rejection:'unavailable',error:'503',auto_continue_at:new Date(Date.now()+4000).toISOString()};
  return reply(run);
 });
 try{
  await p.goto(ui+'/?project='+seed.id);
  await p.locator('.workspace-tools-at-hand select').waitFor();
  const menu=p.locator('.workspace-mobile-toggle:visible');
  if(await menu.count())await menu.press('Enter');
  await p.locator('.workspace-rail .workspace-run-link').first().press('Enter');
  const panel=p.locator('#draft-run');
  await panel.getByRole('button',{name:'Tạo bản nháp mới',exact:true}).click();
  const skip=panel.getByRole('button',{name:'Bỏ qua lần thử lại'});
  await skip.waitFor();
  if(mode==='cancel')await panel.getByRole('button',{name:'Dừng tạo kịch bản'}).click();
  if(mode==='skip')await skip.click();
  if(mode==='reload')await p.reload();
  if(mode==='offline')await p.evaluate(()=>window.dispatchEvent(new Event('offline')));
  await p.waitForTimeout(10500);
  assert.deepEqual(errors,[]);
  assert.equal(cancels,mode==='cancel'?1:0);
  assert.equal(posts,['auto','lost'].includes(mode)?1:0);
  console.log('PASS',mode,posts);
 }catch(e){throw new Error('Draft recovery failed: '+mode,{cause:e})}
 finally{await p.close()}
}
(async()=>{const b=await chromium.launch({channel:'chrome',headless:true});try{for(const m of ['auto','skip','reload','offline','lost','cancel','disabled'])await test(b,m)}finally{await b.close()}})();
