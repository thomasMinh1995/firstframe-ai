// Real Workspace in Chrome. Intercept only the QA API, including an intentionally late response.
const {chromium} = require("playwright");
const assert = require("node:assert/strict");
const {mkdir,writeFile} = require("node:fs/promises");
const path = require("node:path");
const {setup,project,reveal} = require("./onboarding.browser.cjs");
const {openWorkspaceNavigation} = require("./workspace-browser-helpers.cjs");
const out = process.env.TOUR_SCREENSHOTS;
const report = [];
const detail = "PRIVATE_REJECTED_TEXT";
const idea = "Mẹ nhắc muốn ăn vải đầu mùa. Huy đạp xe đi mua. Mẹ kéo ghế bên cạnh mình.";
const conflict = "author_intent_conflict", warning = "writing_evidence_uncertain";
const options = (p,width,mock) => ({projects:[p],mock,mobile:width<600,viewport:{width,height:900}});
const writes = m => m.calls.filter(r=>r.method!=="GET").length;

async function record(page,node,state,width,requests) {
  await node.scrollIntoViewIfNeeded();
  const {contrast,focus} = await node.evaluate(n=>{
    const rgb = value => (value.match(/[\d.]+/g)||[]).map(Number);
    const light = ([r,g,b])=>[r,g,b].map(x=>x/255).map(v=>v<=.04045?v/12.92:((v+.055)/1.055)**2.4)
      .reduce((s,v,i)=>s+v*[.2126,.7152,.0722][i],0)+.05;
    const surface=p=>{
      if(!p) return [255,255,255];
      const [r,g,b,a=1]=rgb(getComputedStyle(p).backgroundColor);
      if(a===1) return [r,g,b];
      const under=surface(p.parentElement);
      return [r,g,b].map((v,i)=>v*a+under[i]*(1-a));
    };
    const css=getComputedStyle(n);
    const ratio=(a,b)=>Math.max(light(a)/light(b),light(b)/light(a));
    const focus=n.matches(":focus-visible")&&parseFloat(css.outlineWidth)>0
      ? ratio(rgb(css.outlineColor),surface(n.parentElement)) : null;
    return {contrast:ratio(rgb(css.color),surface(n)),focus};
  });
  assert.ok(contrast>=4.5, state+" contrast "+contrast);
  assert.ok(!(await page.locator("body").innerText()).includes(detail));
  assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
  if(state.startsWith("focus")) assert.ok(focus>=3,state+" focus "+focus);
  report.push({state,width,requests,contrast,focus});
  if(out) await page.screenshot({path:path.join(out,state+"-"+width+".png")});
}

async function delayed(browser,width,rejected=true) {
  const p={...project(),title:"Vải đầu mùa",idea};
  const {page,mock,close}=await setup(browser,options(p,width));
  let release, sent=0;
  const gate = new Promise(resolve=>{release=resolve;});
  try {
    const action=page.locator('[data-tour-action="analyze"]');
    await reveal(page,action);
    await page.route("**/clarify/stream",async route=>{
      if(route.request().method()!=="POST") return route.fallback();
      sent++;
      await gate;
      if(!rejected) return route.abort("failed");
      const events=[{type:"error",code:conflict,detail,params:{stage:"reasoning",field:"summary",scene:999,raw:detail}},
        {type:"result",project:{...p,revision:1,idea:detail}}];
      await route.fulfill({status:200,headers:{"access-control-allow-origin":"*"},
        contentType:"application/x-ndjson",body:events.map(e=>JSON.stringify(e)).join("\n")+"\n"});
    });
    const triggered=page.waitForRequest(r=>r.url().endsWith("/clarify/stream")&&r.method()==="POST");
    await action.press("Enter");
    await triggered;
    const lang=page.locator("#ui-language");
    await lang.selectOption("en");
    release();
    const error=page.locator("#workspace-error");
    await error.waitFor();
    if(!rejected) {
      await page.locator("#workspace-operation .process-notice").filter({hasText:/after a disconnection/i}).waitFor();
      assert.doesNotMatch(await error.innerText(),/conflict/i);
      assert.equal(await page.locator("#idea").inputValue(),idea);
      assert.equal(sent,1);
      assert.equal(writes(mock),0);
      return;
    }
    assert.match(await error.innerText(),/summary.*conflict/i);
    assert.doesNotMatch(await error.innerText(),/999/);
    const progress=page.locator("#workspace-operation");
    await progress.waitFor();
    assert.doesNotMatch(await progress.innerText(),/after a disconnection/i);
    await record(page,error,"blocked-en",width,sent);
    await lang.selectOption("vi");
    await error.filter({hasText:/tóm tắt.*trái/i}).waitFor();
    await record(page,error,"blocked-vi",width,sent);
    const field=page.locator("#idea");
    assert.equal(await field.inputValue(),idea);
    await error.focus();
    await page.keyboard.press("Tab");
    const check=page.getByRole("button",{name:"Đối chiếu chất liệu"});
    assert.ok(await check.evaluate(n=>n===document.activeElement));
    await record(page,check,"focus-source",width,sent);
    await check.press("Enter");
    await page.waitForFunction(()=>document.activeElement?.id==="idea");
    await field.fill(idea+" Huy ngồi xuống.");
    assert.equal(await field.inputValue(),idea+" Huy ngồi xuống.");
    assert.match(await progress.innerText(),/thay đổi chưa lưu/i);
    assert.equal(sent,1);
    assert.equal(writes(mock),0);
  } finally {release();await close();}
}

function fixture() {
  const p=structuredClone(require(path.resolve("../docs/evaluations/m3-scene-review-qwen7b-2026-10-27/inputs.json"))[0].project);
  p.title="Vải đầu mùa"; p.idea=idea;
  p.screenplay.source_outline.source.context.idea=idea;
  const scene=p.screenplay.scenes[0];
  scene.heading="NỘI. BẾP NHÀ HUY – TRƯA";
  scene.blocks=[{...scene.blocks[0],kind:"dialogue",speaker:"MẸ",text:"Mẹ cảm ơn con đã đi mua vải."}];
  const yard=p.screenplay.scenes[1];
  yard.heading="NGOẠI. SÂN NHÀ HUY – TRƯA";
  yard.blocks=[{...yard.blocks[0],kind:"action",speaker:"",text:"Huy dựng xe cạnh cửa, đặt túi vải xuống."}];
  return p;
}

async function interrupted(browser,width) {
  const p=fixture();
  const item=(kind,id,status="completed",extra={})=>({kind,id,status,started_at:null,finished_at:null,scene_id:null,
    children:[],error_code:null,result:status==="completed"?{kind,id:extra.scene_id??null,candidate_revision:2}:null,...extra});
  const draftRun={id:"r",project_id:p.id,status:"partial",step:"write",source_revision:p.revision,
    completed_scenes:1,total_scenes:2,candidate_revision:2,sending:false,cancel_requested:false,
    adopted_revision:null,can_continue:false,continue_block_message:detail,continue_block_reason:conflict,
    error:detail,error_code:conflict,error_params:{stage:"screenplay_generation",field:"dialogue",scene:2},
    review_error:detail,review_error_code:"generated_language_mismatch",progress_version:1,progress_revision:2,
    workflow_items:[item("plan","plan","completed",{evidence_warning:warning}),
      item("plan_review","critic","warning",{error_code:"unsafe_suggestion"}),
      item("write","one","completed",{scene_id:p.screenplay.scenes[0].id,evidence_warning:warning}),
      item("write","two","failed",{error_code:conflict,evidence_warning:warning}),
      item("write","stale","completed",{scene_id:"absent",evidence_warning:warning}),
      item("write","future","completed",{scene_id:p.screenplay.scenes[1].id,evidence_warning:warning,
        result:{kind:"write",id:p.screenplay.scenes[1].id,candidate_revision:3}}),
      item("write","other","completed",{scene_id:p.screenplay.scenes[1].id,evidence_warning:warning,
        result:{kind:"write",id:p.screenplay.scenes[0].id,candidate_revision:2}}),
      item("write","unknown","completed",{scene_id:p.screenplay.scenes[1].id,evidence_warning:detail}),
      item("review","review","warning",{children:[item("review_scene","r1","warning")]})]};
  const {page,mock,close}=await setup(browser,options(p,width,{draftRun}));
  try {
    await openWorkspaceNavigation(page);
    const open=page.getByRole("button",{name:"Tùy chọn: tạo nháp tự động",exact:true});
    await open.press("Enter");
    const status=page.locator(".draft-run-status");
    const blocked=status.getByRole("alert");
    await blocked.waitFor();
    assert.match(await blocked.innerText(),/Cảnh 2.*thoại.*trái/i);
    assert.equal(await status.getByRole("button",{name:/Tiếp tục|Thử lại/}).count(),0);
    const caution=status.locator("[data-writing-warning]");
    await caution.waitFor();
    assert.match(await caution.innerText(),/Story plan.*Cảnh 1/is);
    await record(page,caution,"draft-vi",width,writes(mock));
    await page.locator("#ui-language").selectOption("en");
    await blocked.filter({hasText:/Scene 2.*dialogue.*conflict/i}).waitFor();
    assert.match(await caution.innerText(),/story plan.*scene 1/is);
    assert.doesNotMatch(await caution.innerText(),/scene 2/i);
    const reasons=page.locator(".form-message").filter({hasText:/suggested edit/i});
    assert.equal(await reasons.count(),1);
    assert.match(await reasons.innerText(),/Scene feedback 1.*language/is);
    await record(page,blocked,"draft-en",width,writes(mock));
    assert.equal(writes(mock),0);
  } finally {await close();}
}

async function proposal(browser,width) {
  const p=fixture(), scene=p.screenplay.scenes[0], id=require("node:crypto").randomUUID();
  const updated={...scene,blocks:[{...scene.blocks[0],kind:"dialogue",speaker:"MẸ",text:"Ngồi xuống ăn với mẹ đi."}]};
  p.screenplay_proposals=[{id,status:"ready",source_screenplay:structuredClone(p.screenplay),source_outline:p.scene_outline,
    source_revision:p.revision,source_content:"",created_at:p.updated_at,target_scene_id:scene.id,scene:updated,
    preview_scene:null,applied_revision:null,error:null,parameters:{},model:null,provider:null,prompt_version:"test",
    instructions:"Mẹ kéo ghế.",evidence_warning:warning}];
  const second=require("node:crypto").randomUUID();
  p.screenplay_proposals.push({...p.screenplay_proposals[0],id:second,status:"failed",error:conflict,
    target_scene_id:p.screenplay.scenes[1].id,scene:null,evidence_warning:undefined,
    error_params:{stage:"screenplay_generation",scene:2,field:"dialogue",raw:detail}});
  p.applicable_screenplay_proposal_ids=[id];
  const {page,mock,close}=await setup(browser,options(p,width));
  try {
    const scenes=page.locator(".screenplay-scene-list button");
    await reveal(page,scenes.first());
    await scenes.first().click();
    const tools=page.getByRole("button",{name:"Dàn cảnh & góp ý",exact:true});
    if(await tools.getAttribute("aria-expanded")==="false") await tools.click();
    const card=page.locator('[data-proposal-id="'+id+'"]');
    const writing=page.locator(".screenplay-writing-tools");
    const show=async()=>{if(!await writing.evaluate(n=>n.open)) await writing.locator(":scope > summary").press("Enter");};
    await show();
    const caution=card.locator("[data-writing-warning]");
    await caution.waitFor();
    assert.match(await caution.innerText(),/Cảnh 1.*đối chiếu/i);
    await record(page,caution,"preview-vi",width,writes(mock));
    const source=card.locator("summary").filter({hasText:"Nguồn và yêu cầu"});
    await source.press("Space");
    await card.getByText(idea,{exact:true}).waitFor();
    await source.press("Enter");
    const preview=card.getByRole("button",{name:"Xem trước khi áp dụng"});
    await preview.press("Enter");
    const heading=card.locator(".revision-confirmation > h4").first();
    const focused=n=>n.evaluate(node=>node===document.activeElement);
    await heading.waitFor();
    assert.ok(await focused(heading));
    await page.keyboard.press("Tab");
    assert.ok(await card.evaluate(n=>n.contains(document.activeElement)));
    await page.keyboard.press("Shift+Tab");
    assert.ok(await focused(source));
    await heading.press("Escape");
    await page.waitForFunction(()=>document.activeElement?.textContent==="Xem trước khi áp dụng");
    assert.ok(await focused(preview));
    await record(page,preview,"focus-preview",width,writes(mock));
    if(await page.locator(".review-sheet:visible").count()) await page.keyboard.press("Escape");
    await page.locator("#ui-language").selectOption("en");
    if(await tools.count()===0 && !await caution.isVisible()) {
      await page.locator('button[aria-controls$="-support"]').first().click();
      await show();
    }
    await caution.filter({hasText:/Scene 1.*compare/i}).waitFor();
    await record(page,caution,"preview-en",width,writes(mock));
    const failed=page.locator('[data-proposal-id="'+second+'"]');
    assert.equal(await failed.count(),0);
    async function checkSecond() {
      if(await page.locator(".review-sheet:visible").count()) await page.keyboard.press("Escape");
      await scenes.nth(1).press("Enter");
      const open=page.locator('button[aria-controls$="-support"]').first();
      if(await open.getAttribute("aria-expanded")==="false") await open.click();
      await show();
      await failed.locator(":scope > summary").press("Enter");
      const reason=failed.locator(".form-message").filter({hasText:/Scene 2.*dialogue.*conflict/i});
      await reason.waitFor();
      assert.equal(await reason.count(),1);
      assert.equal(await card.count(),0);
      assert.equal(await failed.locator("[data-writing-warning]").count(),0);
      return reason;
    }
    await record(page,await checkSecond(),"second-en",width,writes(mock));
    await page.reload();
    await scenes.nth(1).waitFor({state:"attached"});
    assert.equal(await page.locator("#ui-language").inputValue(),"en");
    const menu=page.locator('.workspace-mobile-toggle[aria-expanded="false"]:visible');
    if(await menu.count()) await menu.click();
    await page.locator('.workspace-stage-nav button[aria-controls="workspace-script"]').click();
    await scenes.nth(1).waitFor();
    await checkSecond();
    assert.equal(writes(mock),0);
    assert.deepEqual(mock.projects[0].screenplay,p.screenplay);
  } finally {await close();}
}

(async()=>{
  if(out) await mkdir(out,{recursive:true});
  const browser=await chromium.launch({headless:true,channel:"chrome"});
  try {
    for(const width of [320,390,1440]) {
      await delayed(browser,width,false);
      for(const check of [delayed,interrupted,proposal]) await check(browser,width);
      console.log("PASS "+width+"px writing-recovery");
    }
  } finally {
    await browser.close();
    if(out) await writeFile(path.join(out,"recovery.json"),JSON.stringify(report,null,2));
  }
})().catch(error=>{console.error(error);process.exitCode=1;});
