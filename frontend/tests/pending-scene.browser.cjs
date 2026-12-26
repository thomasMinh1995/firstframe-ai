// Hai tấm vé, disposable SQLite and fake providers only.
const assert = require('node:assert/strict');
const { randomUUID } = require('node:crypto');
const outline = 'Linh vào trước, ngồi một mình. Ghế cạnh Linh vẫn gập. Ba bước vào. Ba bấm hai tấm vé rồi ngồi xuống bên con. Màn ảnh sáng lên.';
const ending = 'Ba ngồi cạnh con khi màn ảnh bừng sáng.';

module.exports = async function checkPending({page, project, api, host, width, step, english=false, discard=false}) {
 const t = (vi,en) => english ? en : vi;
 const client = page.context().request;
 async function send(path, method='GET', data) {
  const r = await client.fetch(api+path, {method,data});
  assert.ok(r.ok(), method+' '+path+' '+r.status());
  return r.json();
 }
 const control = values => send('/__test/control','POST',values);
 const counts = async () => {
  const s = await send('/__test/state');
  return [s.provider_stages, s.writing_requests, s.review_requests];
 };
 const panel = page.locator('#draft-run');
 const area = panel.locator('.pending-scene');
 const button = (vi,en) => panel.getByRole('button',{name:t(vi,en),exact:true});
 const press = (vi,en) => button(vi,en).press('Enter');
 const show = async () => {
  await page.locator('.project-fields:not([inert])').waitFor({state:'attached'});
  const nav = page.locator('.workspace-mobile-toggle[aria-expanded="false"]:visible');
  if(await nav.count()) await nav.click();
  await page.getByRole('button',{name:t('Tùy chọn: tạo nháp tự động','Optional · Create a draft automatically'),exact:true}).press('Enter');
  await press('Xem cảnh chờ','Review pending scene');
  await area.locator('.pending-verdict:focus').waitFor(); // Focus arrives after the content is mounted.
 };
 assert.equal((await send('/api/projects/'+project.id)).id,project.id,'Expected the mobile fixture project');
 const p = await send('/api/projects','POST');
 const url = '/api/projects/'+p.id, root = url+'/draft-runs', key = randomUUID(), path = root+'/'+key;
 const source = await send(url,'PUT',{revision:p.revision,title:'Hai tấm vé',answers:[],draft:null,
  idea:'Linh về dọn quầy vé. Linh đưa tiền xin hai vé. Trong khán phòng tối, ghế bên cạnh vẫn gập. Ba bước vào, bấm hai tấm vé rồi ngồi xuống bên con khi màn ảnh sáng lên.',
  constraints:['Đúng 2 cảnh. Cảnh đầu ở quầy vé, cảnh sau trong khán phòng.','Phim ngắn 90 giây.']});
 async function settled() {
  for(let n=0;n<100;n++){
   const run = await send(path);
   if(run.status!=='running')return run;
   await new Promise(resolve=>setTimeout(resolve,100));
  }
  assert.fail('Draft failed to settle');
 }
 try {
  await control({ticket_example:step});
  await send(root,'POST',{request_id:key,review_scenes:true,revision:source.revision});
  const current = await settled();
  if(current.status==='needs_input')await send(path+'/continue','POST',{candidate_revision:current.candidate_revision});
  assert.equal((await settled()).continue_block_reason,'pending_scene');
  const before = await counts();
  await page.goto(host+'/?project='+p.id);
  await show();
  assert.match(await area.locator('blockquote').innerText(),/bấm hai tấm vé/);
  assert.match(await area.locator('.pending-verdict').innerText(),step==='write'?/máy chiếu|Projector/:/ý định|intention/);
  assert.equal(await panel.locator('.draft-adoption').count(),0);
  assert.ok(await area.evaluate((el,w)=>el.getBoundingClientRect().right<=w+1&&el.scrollWidth<=el.clientWidth+1&&
    [...el.querySelectorAll('button')].every(b=>b.offsetHeight>=44),width));
  await page.keyboard.press('Escape');
  assert.equal(await page.locator('html').getAttribute('lang'),english?'en':'vi');
  await area.locator('button:focus').waitFor();
  await press('Xem cảnh chờ','Review pending scene');
  const fields = area.locator('textarea');
  await fields.last().waitFor();
  if(discard){
   const endpoint = path+'/pending-scene';
   const original = await send(endpoint);
   const mine = step==='write'?ending:outline;
   await fields.last().fill(mine);
   // A second tab saved a different revision. Preserve this tab's input, never replay it.
   await send(endpoint,'POST',{action:'check',candidate_revision:original.candidate_revision,actions:original.actions});
   await press('Kiểm tra và lưu','Check and save');
   await area.getByText(/Lượt này đã thay đổi|This run changed/).waitFor();
   assert.equal(await fields.last().inputValue(),mine);
   assert.equal(await fields.last().isEditable(),false);
   page.once('dialog',d=>d.accept());
   await press('Mở lại bản đã lưu','Reopen saved scene');
   await area.locator('.pending-verdict:focus').waitFor();
   assert.equal(await fields.last().inputValue(),original.actions.at(-1));
   await control({lose_response_suffix:endpoint});
   await press('Kiểm tra và lưu','Check and save');
   await area.getByText(/Chưa xác nhận được|Result unconfirmed/).waitFor();
   await press('Mở lại bản đã lưu','Reopen saved scene');
   await area.locator('.pending-verdict:focus').waitFor();
   assert.equal((await send('/__test/state')).calls.filter(c=>c.path===endpoint&&c.method==='POST').length,3);
   page.once('dialog',d=>d.accept());
   await press('Bỏ cảnh chờ','Discard pending scene');
   await area.waitFor({state:'detached'});
   assert.equal((await send(path)).continue_block_reason,'pending_discarded');
   assert.deepEqual(await counts(),before);
   assert.deepEqual(await send(url),source);
   return;
  }
  const check = () => press('Kiểm tra và lưu','Check and save');
  const editor = step==='write'?fields.nth(2):fields.first();
  const correct = step==='write'?'Ba bấm cả hai tấm vé.':outline;
  const wrong = correct.replace('Ba bấm','Linh bấm');
  // Try to leave in the first input event, before React can run a passive effect.
  await editor.evaluate(el=>window.addEventListener('input',()=>{
   el.dataset.unloadBlocked=String(!window.dispatchEvent(new Event('beforeunload',{cancelable:true})));
  },{once:true}));
  await editor.fill(wrong);
  assert.equal(await editor.getAttribute('data-unload-blocked'),'true');
  if(step==='write')await fields.last().fill(ending);
  assert.equal(await page.evaluate(()=>window.dispatchEvent(new Event('beforeunload',{cancelable:true}))),false);
  const picker = page.locator('#project-picker');
  await picker.selectOption(project.id,{force:true});
  await page.getByText(/kiểm tra và lưu phần sửa|Check and save your pending scene/i).first().waitFor({state:'attached'});
  assert.equal(await picker.inputValue(),p.id);
  assert.equal(await editor.inputValue(),wrong);
  await check();
  await area.getByText(/Người thực hiện|wrong person/).waitFor();
  assert.equal(await button('Dùng trong bản nháp','Use in draft').count(),0);
  assert.equal(await page.evaluate(()=>window.dispatchEvent(new Event('beforeunload',{cancelable:true}))),true);
  const cards = panel.locator('.draft-workflow-toggle input');
  await cards.check();
  if(step==='write')assert.equal(await panel.locator('[data-read-opener="summary"]').count(),1);
  await press('Đến cảnh chờ','Go to pending scene');
  await area.locator('.pending-verdict:focus').waitFor();
  await cards.uncheck();
  await press('Giữ để sau','Keep for later');
  await area.locator('button:focus').waitFor();
  await picker.selectOption(project.id,{force:true});
  await page.waitForFunction(id=>document.querySelector('#project-picker')?.value===id,project.id);
  assert.equal(await area.count(),0);
  await page.goto(host+'/?project='+p.id);
  await show();
  assert.equal(await editor.inputValue(),wrong);
  await editor.fill(correct);
  await check();
  await area.getByText(/Đã khớp yêu cầu|Matches the requirement/).waitFor();
  await page.reload();
  await show();
  assert.equal(await editor.inputValue(),correct);
  await editor.fill(wrong);
  assert.equal(await button('Dùng trong bản nháp','Use in draft').count(),0);
  assert.match(await area.locator('.pending-verdict').innerText(),/Bản đã lưu|Saved version/);
  await editor.fill(correct);
  await press('Dùng trong bản nháp','Use in draft');
  await area.waitFor({state:'detached'});
  assert.deepEqual(await counts(),before);
  assert.deepEqual(await send(url),source);
  await panel.locator('.draft-run-status button:enabled').waitFor();
  await press('Tiếp tục bước chưa gửi','Continue unsent step');
  await panel.getByText(/Toàn bộ nháp sẵn sàng|Full draft ready/i).first().waitFor();
  assert.equal((await send(path)).completed_scenes,2);
  assert.deepEqual(await send(url),source);
  await Promise.all([page.waitForResponse(r=>r.url()===api+path+'/adopt'),press('Nhận toàn bộ nháp (2 cảnh)','Accept full draft (2 scenes)')]);
  const adopted = await send(url);
  const actions = adopted.screenplay.scenes[1].blocks.map(b=>b.text);
  if(step==='write') assert.equal(actions.at(-1),ending);
  else assert.equal(adopted.scene_outline.scenes[1].action,outline);
  assert.match(actions.join(' '),/Ba bấm .*hai tấm vé.*màn ảnh .*sáng/i);
  const selected = await send(url+'/screenplay-selections','POST',{request_id:randomUUID(),revision:adopted.revision,source_version_id:'current'});
  assert.deepEqual(selected.screenplay_handoff.screenplay,adopted.screenplay);
  const pdf = await client.get(api+url+'/screenplay-selections/'+selected.screenplay_handoff.id+'/pdf');
  assert.equal((await pdf.body()).subarray(0,5).toString(),'%PDF-');
 } finally {
  await control({ticket_example:null,lose_response_suffix:null});
 }
};

// Run this file directly against the language-enabled QA build to exercise both locales.
async function bilingual(){
 const api='http://127.0.0.1:8034',host='http://127.0.0.1:3034';
 const {chromium} = require('playwright');
 const dir = process.env.FIRSTFRAME_QA_DIRECTORY;
 assert.ok(dir&&require('node:path').basename(dir).startsWith('firstframe-workspace-'));
 const project = JSON.parse(require('node:fs').readFileSync(dir+'/seed.json','utf8'));
 const browser = await chromium.launch({channel:'chrome',headless:true});
 try {
  for(const english of [false,true])for(const width of [320,390,1280]){
   for(const step of ['outline','write']){
    const context = await browser.newContext({viewport:{width,height:900},isMobile:width<760,hasTouch:width<760,reducedMotion:'reduce'});
    try {
     await context.route('**/api/**',r=>new URL(r.request().url()).origin===api?r.continue():r.abort());
     assert.ok((await context.request.get(api+'/__test/state')).ok());
     assert.ok((await context.request.get(api+'/api/projects/'+project.id)).ok());
     await context.addCookies([{url:host,name:'ff_ui_language',value:english?'en':'vi'}]);
     await context.addInitScript(()=>localStorage.setItem('firstframe:onboarding',JSON.stringify({
      version:1,status:'dismissed',stepId:'save',projectId:null,
     })));
     const page = await context.newPage(), errors=[];
     page.setDefaultTimeout(12000);
     page.on('pageerror',e=>errors.push(e.message));
     const options = {page,width,project,api,host,step,english};
     await module.exports(options);
     if(width===1280)await module.exports({...options,discard:true});
     assert.deepEqual(errors,[]);
     console.log('PASS',english?'en':'vi',width,step);
    } finally { await context.close(); }
   }
  }
 } finally { await browser.close(); }
}
if(require.main===module)bilingual().catch(e=>{console.error(e);process.exitCode=1});
