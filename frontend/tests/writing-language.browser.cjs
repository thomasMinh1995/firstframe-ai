// Only the server projects a writing target. UI language stays local to the reader.
const {chromium} = require("playwright");
const assert = require("node:assert/strict");
const {setup,project,reveal} = require("./onboarding.browser.cjs");

async function saving(browser,width) {
  const targets = {project:"vi",outline:null,screenplay:null};
  const p = {...project(),idea:"Mẹ muốn ăn vải đầu mùa. Huy đạp xe đi mua.",response_language:"auto",writing_targets:targets};
  const {page, mock, close} = await setup(browser,{projects:[p],viewport:{width,height:880}});
  try {
    const ui = page.locator("#ui-language");
    const choice = page.locator("#response-language");
    const preview = page.locator('.writing-language [data-writing-target="project"]');
    const writes = () => mock.calls.filter(c=>c.method!=="GET");
    await reveal(page, choice);
    await preview.waitFor();
    assert.match(await preview.innerText(), /tiếng Việt/i);
    const description=await preview.getAttribute("id");
    assert.ok(description && (await choice.getAttribute("aria-describedby")).split(" ").includes(description));
    await ui.selectOption("en");
    await preview.filter({hasText:"Vietnamese"}).waitFor();
    assert.equal(writes().length,0);
    assert.ok(await choice.evaluate(el=>{
      const ctx=document.createElement("canvas").getContext("2d");
      ctx.font=getComputedStyle(el).font;
      return ctx.measureText(el.selectedOptions[0].text).width < el.clientWidth-30;
    }));
    let release;
    mock.holdSave = new Promise(resolve=>{release=resolve});
    mock.savePatch = {writing_targets:{...targets,project:"en"}};
    const pending = page.waitForRequest(r=>r.method()==="PUT");
    await page.locator("#idea").focus();
    await page.keyboard.press("Shift+Tab");
    await page.keyboard.press("Shift+Tab");
    assert.ok(await choice.evaluate(n=>n.matches(":focus-visible") && getComputedStyle(n).outlineStyle!=="none"));
    await page.keyboard.press("e");
    await page.keyboard.press("Enter");
    await pending;
    assert.match(await preview.innerText(), /Saving/);
    assert.doesNotMatch(await preview.innerText(), /Vietnamese|English/);
    await ui.selectOption("vi");
    await preview.filter({hasText:"Đang lưu"}).waitFor();
    release();
    await preview.filter({hasText:/tiếng Anh/i}).waitFor();
    assert.equal(writes().length,1);
    assert.equal(writes()[0].body.response_language,"en");
    assert.equal(writes()[0].body.idea,p.idea);
    assert.equal("writing_targets" in writes()[0].body,false);
    assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
    mock.failSave = true;
    await choice.selectOption("vi");
    await page.locator("#save-error").waitFor();
    assert.match(await preview.innerText(), /chưa lưu|không lưu/i);
    assert.equal(await choice.inputValue(),"vi");
    await ui.selectOption("en");
    assert.equal(mock.projects[0].response_language,"en");
    await page.locator('[data-tour-action="analyze"]').press("Enter");
    await page.locator(".project-fields:not([inert])").waitFor({state:"attached"});
    assert.equal(await choice.inputValue(),"vi");
    assert.equal(writes().filter(c=>c.method==="POST").length,0);
  } finally { await close(); }
}

async function previous(browser, legacy) {
  const p = {...project(),idea:"AI",response_language:"auto"};
  if(!legacy) p.writing_targets = {project:null,outline:null,screenplay:null};
  const {page, mock, close} = await setup(browser,{projects:[p]});
  try {
    const hint = page.locator('.writing-language [data-writing-target="project"]');
    await hint.waitFor();
    assert.match(await hint.innerText(), legacy ? /chưa xác định/i : /chọn/i);
    assert.ok(mock.calls.every(c=>c.method==="GET"));
  } finally { await close(); }
}

async function frozen(browser) {
  const p=structuredClone(require("../../docs/evaluations/m3-scene-review-qwen7b-2026-10-27/inputs.json")[0].project);
  p.response_language="auto";
  p.writing_targets={project:"vi",outline:"en",screenplay:"en"};
  for(const o of [p.scene_outline,p.screenplay.source_outline])
    o.source.context.idea="A father wants to meet his daughter before she leaves.";
  p.screenplay.writing_language="vi";
  const draftRun={id:"r",project_id:p.id,status:"ready",step:"done",source_revision:3,
    completed_scenes:2,total_scenes:2,candidate_revision:2,sending:false,cancel_requested:false,
    adopted_revision:null,error:null,review_error:null,target_language:"en"};
  const {page,mock,close}=await setup(browser,{projects:[p],mock:{draftRun},viewport:{width:1440,height:900}});
  try {
    const outline=page.locator('[data-writing-target="outline"]').first();
    await reveal(page,outline);
    assert.match(await outline.innerText(), /tiếng Anh/i);
    const pinned=page.locator('[data-writing-target="run"]');
    await reveal(page,pinned);
    assert.match(await pinned.innerText(), /tiếng Anh/i);
    const scene=page.locator(".screenplay-scene-list button").first();
    await reveal(page,scene);
    await scene.click();
    const opener=page.getByRole("button",{name:"Dàn cảnh & góp ý",exact:true});
    if(await opener.getAttribute("aria-expanded")==="false") await opener.click();
    const status=page.locator('.screenplay-assistance-context [data-writing-target="screenplay"]');
    await status.waitFor();
    assert.match(await status.innerText(), /tiếng Anh/i);
    assert.match(await status.innerText(), /tiếng Việt/i);
    assert.ok(mock.calls.every(c=>c.method==="GET"));
  } finally {await close();}
}

async function recover(browser,width,review) {
  const p=structuredClone(require("../../docs/evaluations/m3-scene-review-qwen7b-2026-10-27/inputs.json")[0].project);
  const code="generated_language_mismatch";
  const detail="Private provider details";
  const draftRun={id:"r",project_id:p.id,status:review?"ready":"partial",step:review?"done":"write",source_revision:p.revision,
    completed_scenes:review?2:1,total_scenes:2,candidate_revision:2,sending:false,cancel_requested:false,
    adopted_revision:null,target_language:"en",can_continue:false,
    error:review?null:detail,error_code:review?null:code,
    review_error:review?detail:null,review_error_code:review?code:null,
    continue_block_message:review?null:detail,continue_block_reason:review?"not_resumable":code};
  const {page,mock,close}=await setup(browser,{projects:[p],mock:{draftRun},mobile:width<600,viewport:{width,height:900}});
  try {
    const status=page.locator(".draft-run-status");
    const {openWorkspaceNavigation}=require("./workspace-browser-helpers.cjs");
    await openWorkspaceNavigation(page);
    const open=page.getByRole("button",{name:"Tùy chọn: tạo nháp tự động",exact:true});
    if(width<600) await open.tap();
    else await open.press("Enter");
    await status.waitFor();
    const error=review?page.locator(".form-message").filter({hasText:/ngôn ngữ|language/i}):status.getByRole("alert");
    await error.first().waitFor();
    assert.match(await error.first().innerText(),/ngôn ngữ/i);
    await page.locator("#ui-language").selectOption("en");
    await error.filter({hasText:/language/i}).first().waitFor();
    assert.match(await error.first().innerText(),review?/review|feedback/i:/saved|kept|unchanged/i);
    await page.locator("#ui-language").selectOption("vi");
    await error.filter({hasText:/ngôn ngữ/i}).first().waitFor();
    assert.equal(await status.getByRole("button",{name:/Tiếp tục|Thử lại/}).count(),0);
    assert.ok(!(await page.locator("body").innerText()).includes(detail));
    assert.ok(await status.evaluate(n=>n.scrollWidth<=n.clientWidth+1));
    assert.ok(mock.calls.every(c=>c.method==="GET"));
  } finally {await close();}
}

(async()=>{
  const browser=await chromium.launch({channel:"chrome",headless:true});
  try {
    for(const width of [320,390,1440]) await saving(browser,width);
    for(const legacy of [false,true]) await previous(browser,legacy);
    await frozen(browser);
    for(const width of [320,390,1440]) for(const review of [false,true]) await recover(browser,width,review);
    console.log("PASS server writing targets, keyboard, slow save, conflict, legacy API and recovery without resend");
  } finally { await browser.close(); }
})().catch(error=>{console.error(error);process.exitCode=1});
