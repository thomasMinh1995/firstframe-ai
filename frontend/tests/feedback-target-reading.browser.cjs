// All project requests are intercepted. No model, real data or write request.
const { openWorkspaceNavigation } = require('./workspace-browser-helpers.cjs');
const {chromium}=require('playwright'),assert=require('node:assert/strict'),fs=require('node:fs/promises');
const {setup,fullProject,edit}=require('./onboarding.browser.cjs');
function fixture(){
 const p=fullProject('p1');
 p.idea='Một bữa cơm';p.constraints=[];p.answers=['Giữ kết mở.'];
 p.analysis={artifact_id:'a',summary:'Một khoảng dừng.',notes:[],missing_information:['Kết?']};
 p.author_context={idea:p.idea,constraints:[],clarifications:[{question:'Kết?',answer:p.answers[0],input_index:0}],pending_questions:[]};
 p.draft={title:'Bữa cơm',logline:'Một khoảng dừng',sections:[{title:'Beginning',purpose:'Mở',content:'Mẹ đặt bát cơm. Con kéo ghế.'},{title:'Ending',purpose:'Dừng',content:'Mẹ vẫn chờ.'}]};
 p.feedback={artifact_id:'f',passed:false,rubric_scores:{},findings:[],revision_notes:[{note_id:'n',artifact_id:'f',comparison:'mismatch',observation:'Một nhận xét cục bộ.',suggestion:'Cân nhắc giữ khoảng dừng.',decision_id:'answer-0',decision_quote:p.answers[0],decision_question:'Kết?',targets:[{target_id:'section-1',quote:'Mẹ vẫn chờ.'},{target_id:'section-0-part-1',quote:'Con kéo ghế.'}]}]};
 p.feedback_is_current=true;p.feedback_source={project_id:p.id,artifact_id:'f',revision:p.revision,content_key:'qa',draft:structuredClone(p.draft),context:structuredClone(p.author_context)};
 return p;
}
(async()=>{
 const browser=await chromium.launch({channel:'chrome',headless:true});
 const output=process.env.TOUR_SCREENSHOTS||'/tmp/firstframe-bk07-reading';await fs.mkdir(output,{recursive:true});
 try{
  for(const width of [1440,390,320]){
   await checkThreeSources(browser, width);
   const t=await setup(browser,{projects:[fixture()],viewport:{width,height:900},storage:JSON.stringify({version:2,status:'dismissed',stepId:'save',projectId:'p1'})});
   try{
    const {page,mock}=t,original=structuredClone(mock.projects);
    await (await openWorkspaceNavigation(page)).getByRole('button',{name:/Story plan/}).click();
    const preview=page.locator('[data-card-id="section-1"] .story-card-feedback-summary');
    assert.equal(await preview.count(),1,'Feedback preview belongs to its primary card');
    assert.match(await preview.innerText(),/Một nhận xét cục bộ\./);
    assert.equal(await page.locator('[data-card-id="section-0-part-1"] .story-card-feedback-summary').count(),0);
    const open=()=>page.getByRole('button',{name:'Xem góp ý cho card 2',exact:true}).click();
    await open();const panel=page.locator('.card-feedback');await panel.waitFor();
    await panel.getByText(/Card đang mở là ngữ cảnh đối chiếu/).waitFor();
    const target=panel.locator('[data-review-target="section-1"]');
    assert.match(await target.innerText(),/Đoạn được nhận xét:[\s\S]*Kết thúc[\s\S]*Mẹ vẫn chờ\./);
    assert.equal(await panel.locator('details').getAttribute('open'),null,'sources are visible with the AI note closed');
    await panel.getByText('FirstFrame góp ý · tham khảo',{exact:true}).waitFor();
    await panel.getByRole('heading',{name:'Đối chiếu với quyết định của bạn'}).waitFor();
    await panel.getByText('Giữ kết mở.',{exact:true}).waitFor();
    await panel.getByText('Con kéo ghế.',{exact:true}).waitFor();
    await panel.getByText('Đoạn này cho thấy điều gì về quyết định đã lưu?',{exact:false}).waitFor();
    assert.equal(await panel.getByText('Một nhận xét cục bộ.',{exact:true}).isVisible(),false);
    assert.equal(await panel.getByText('Cân nhắc giữ khoảng dừng.',{exact:false}).isVisible(),false);
    await page.screenshot({path:`${output}/neighbor-${width}.png`});
    await panel.getByText('Xem nhận xét của Firstframe',{exact:true}).click();
    await panel.getByText('Một nhận xét cục bộ.',{exact:true}).waitFor();
    await panel.getByText('Cân nhắc giữ khoảng dừng.',{exact:false}).waitFor();
    await panel.getByRole('button',{name:'Đóng góp ý cạnh card',exact:true}).click();
    await page.waitForFunction(()=>document.activeElement?.getAttribute('aria-label')==='Xem góp ý cho card 2');
    assert.equal(mock.calls.filter(c=>c.method!=='GET').length,0);
    // Opening/closing while another field is dirty preserves the exact unsaved buffer.
    const input=page.locator('#section-0-part-1');
    await edit(page,'section-0-part-1');
    await input.fill('Con kéo ghế chậm, chưa nói.');
    assert.equal(await preview.count(),0,'Stale feedback stays out of the active card');
    await open();await panel.getByText(/Góp ý cũ thuộc bản trước/).waitFor();
    assert.equal(await panel.locator('[data-review-target]').count(),0,'old note is not rebound to the new buffer');
    assert.equal(await panel.getByRole('heading',{name:'Đối chiếu với quyết định của bạn'}).count(),0);
    await panel.getByRole('button',{name:'Đóng góp ý cạnh card',exact:true}).click();
    assert.equal(await input.inputValue(),'Con kéo ghế chậm, chưa nói.');
    assert.equal(mock.calls.filter(c=>c.method!=='GET').length,0);assert.deepEqual(mock.projects,original);
    assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth+1),false);
    console.log(`PASS BK-07 reading ${width}: visible primary quote, neighbor role, saved source, close focus, stale/dirty buffer, no writes/AI`);
   }finally{await t.close()}
  }
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});

async function checkThreeSources(browser, width) {
 const p = fixture();
 const lines = ['Mẹ đặt bát cơm.', 'Con kéo ghế.', 'Mẹ lại đặt bát cơm.'];
 p.draft.sections[0].content = lines.join(' ');
 p.feedback_source.draft = structuredClone(p.draft);
 const targets = [2, 0, 1].map(i => ({ target_id: i ? 'section-0-part-' + i : 'section-0', quote: lines[i] }));
 p.feedback.revision_notes[0].targets = targets;
 const t = await setup(browser, { projects: [p], viewport: { width, height: 900 },
   storage: JSON.stringify({version:2,status:'dismissed',stepId:'save',projectId:'p1'}) });
 try {
  const {page, mock} = t, original = structuredClone(mock.projects);
  await (await openWorkspaceNavigation(page)).getByRole('button', {name:/Story plan/}).click();
  assert.equal(await page.locator('.story-card-feedback-summary').count(), 1);
  const panel = page.locator('.card-feedback');
  for (const index of [3, 1, 2]) {
   await page.getByRole('button', {name:'Xem góp ý cho card ' + index, exact:true}).click();
   await panel.locator('[data-review-target="section-0-part-2"]').waitFor();
   for (const target of targets) await panel.getByText(target.quote, {exact:true}).waitFor();
   await panel.getByRole('button', {name:'Đóng góp ý cạnh card', exact:true}).click();
  }
  assert.deepEqual(mock.projects, original);
  assert.equal(mock.calls.filter(c => c.method !== 'GET').length, 0);
  assert.equal(await page.evaluate(() => document.documentElement.scrollWidth > innerWidth + 1), false);
  console.log('PASS three sources', width);
 } finally { await t.close(); }
}
