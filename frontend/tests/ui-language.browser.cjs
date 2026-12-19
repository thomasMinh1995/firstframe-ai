// Isolated sessions, no project access. Run against a build with the selector enabled.
const {chromium} = require("playwright");
const assert = require("node:assert/strict");
const url = process.env.TOUR_TEST_URL || "http://127.0.0.1:3034";

async function check(browser, width) {
  const context = await browser.newContext({viewport:{width,height:900}, reducedMotion:"reduce"});
  const page = await context.newPage();
  const errors = [];
  page.on("pageerror", e=>errors.push(e.message));
  page.on("console", m=>{if (/hydration|did not match/i.test(m.text())) errors.push(m.text())});
  const first = await page.goto(url);
  assert.match(await first.text(), /<html[^>]*lang="vi"/);
  const select = page.locator("#ui-language");
  assert.equal(await select.count(), 1, "One interface language selector on the landing page");
  await page.getByRole("combobox",{name:"Ngôn ngữ giao diện"}).waitFor();
  await page.keyboard.press("Tab");
  for(let i=0; i<12 && !await select.evaluate(el=>el===document.activeElement); i++)
    await page.keyboard.press("Tab");
  assert.ok(await select.evaluate(el=>el.matches(":focus-visible") && getComputedStyle(el).outlineStyle!=="none"));
  await page.evaluate(()=>{window.samePage=true});
  await page.keyboard.press("e");
  await page.keyboard.press("Enter");
  await page.waitForFunction(()=>document.documentElement.lang==="en");
  assert.equal(await page.evaluate(()=>window.samePage),true);
  assert.equal(await select.inputValue(),"en");
  assert.equal(await page.getByRole("combobox",{name:"Interface language"}).count(),1);
  assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
  assert.equal((await context.cookies()).find(c=>c.name==="ff_ui_language")?.value,"en");
  const [en,vi] = await Promise.all([page.reload(),browser.newPage().then(async other=>{
    const html=await (await other.goto(url)).text();
    await other.close();
    return html;
  })]);
  assert.match(await en.text(), /<html[^>]*lang="en"/);
  assert.match(vi, /<html[^>]*lang="vi"/);
  assert.match(await page.locator("h1").innerText(),/short screenplay/);
  assert.match(await page.locator("#vai-dau-mua").innerText(),/Sit down and have some with me/);
  assert.ok(await page.getByText("Start writing",{exact:false}).count() >= 2);
  await page.goto(new URL("/sample",url).href);
  assert.match(await page.locator("main").innerText(),/MORNING/);
  assert.doesNotMatch(await page.locator("main").innerText(),/Sit down and have some with me/);
  await select.selectOption("vi");
  await page.waitForFunction(()=>document.documentElement.lang==="vi");
  await page.route("**/api/demo/scenarios**",route=>route.fulfill({json:[],headers:{"access-control-allow-origin":"*"}}));
  await page.goto(new URL("/demo",url).href);
  await page.locator(".empty-project").waitFor();
  await select.selectOption("en");
  assert.equal(await page.locator(".eyebrow").innerText().then(t=>t.toLowerCase()),"firstframe · local demo");
  await select.selectOption("vi");
  assert.deepEqual(errors,[]);
  await page.goto(new URL("/tools",url).href);
  await select.selectOption("en");
  assert.equal(await page.locator("h1").innerText(),"Tools");
  await page.goto(new URL("/prototype",url).href);
  await page.getByRole("textbox",{name:"Your idea"}).fill("Bến xe {0}");
  await select.selectOption("vi");
  assert.equal(await page.getByRole("textbox",{name:"Ý tưởng của bạn"}).inputValue(),"Bến xe {0}");
  let reads = 0;
  await page.route("**/api/datasets/**",route=>{
    reads++;
    return route.fulfill({json:[], headers:{"access-control-allow-origin":"*"}});
  });
  await page.goto(new URL("/datasets",url).href);
  await page.getByText(/Chưa có dataset\./).waitFor();
  const beforeSwitch = reads;
  assert.ok(beforeSwitch > 0);
  await page.locator("#review-filter").selectOption("approved");
  await select.selectOption("en");
  await page.getByText("No dataset yet.",{exact:false}).waitFor({timeout:3000});
  assert.equal(await page.locator("#review-filter").inputValue(),"approved");
  assert.equal(reads,beforeSwitch,"changing language must not refetch the dataset");
  await context.close();
}

const {setup,project,reveal,analysis,fullProject} = require("./onboarding.browser.cjs");
const {openWorkspaceNavigation} = require("./workspace-browser-helpers.cjs");

const { checkOpenRun, assertUncovered, fruit } = require('./guide-draft-run-browser-helpers.cjs');
const { checkSaveRotation, checkExplore, checkExploreAfterScroll } = require('./guide-save-browser-helpers.cjs');

async function checkFinishTour(browser, largeText = false) {
  const data = {...fullProject(fruit.id), title: fruit.title, idea: fruit.idea};
  const {page, mock, close} = await setup(browser, {projects: [data], viewport: {width: 320, height: 568}});
  try {
    if (largeText) await page.addStyleTag({content: 'html { font-size: 200%; }'});
    const button = name => page.getByRole('button', {name, exact: true});
    await page.locator('#ui-language').selectOption('en');
    await page.locator('#tour-help').press('Space');
    await button('Take the 7-step tour').press('Enter');
    for (let step = 1; step <= 7; step++) {
      await page.getByText(`Step ${step}/7`, {exact: true}).waitFor();
      await page.locator('#tour-title:focus').waitFor();
      if (step < 7) await button('Next').press('Enter');
    }
    // An action on a locator could scroll a clipped button into view.
    for (const name of ['Finish tour', 'Previous', 'Skip tour']) await assertUncovered(button(name), name);
    await page.keyboard.press('Shift+Tab');
    assert.ok(await button('Skip tour').evaluate(el => el.matches(':focus-visible')));
    await page.keyboard.press('Shift+Tab');
    assert.ok(await button('Finish tour').evaluate(el => el.matches(':focus-visible')));
    await page.keyboard.press('Enter');
    await page.locator('#save-status:focus').waitFor();
    assert.deepEqual(mock.projects, [data]);
    assert.ok(mock.calls.every(c => c.method === 'GET'));
  } finally { await close(); }
}

async function guideSuggestions(browser, width) {
  const data = {...project(), idea:"Huy học AI.", analysis:{...analysis(),missing_information:["Huy mua vải ở đâu?"]}};
  const {page,mock,close} = await setup(browser,{projects:[data],viewport:{width,height:844}});
  try {
    const nav = await openWorkspaceNavigation(page);
    await nav.locator('[aria-controls="workspace-choices"]').press("Enter");
    await page.locator("#workspace-choices").waitFor();
    await page.locator("#tour-help").press("Space");
    const guide = page.locator("#workspace-guide");
    assert.match(await guide.innerText(), /Bỏ trống để Firstframe đề xuất/);
    await page.locator("#ui-language").selectOption("en");
    assert.match(await guide.innerText(), /Let Firstframe suggest answers/);
    await guide.getByRole("button",{name:"Take the 7-step tour"}).press("Enter");
    const tour = page.getByRole("dialog");
    const next = tour.getByRole("button",{name:"Next",exact:true});
    await tour.locator("#tour-title:focus").waitFor();
    await next.press("Enter");
    await tour.getByRole("heading",{name:"Story idea",exact:true}).waitFor();
    await tour.locator("#tour-title:focus").waitFor();
    await next.press("Enter");
    await tour.getByText("Step 3/7",{exact:true}).waitFor();
    assert.match(await tour.innerText(), /Firstframe suggestions/);
    await page.keyboard.press("Escape");
    assert.equal(await page.locator("#idea").inputValue(), data.idea);
    assert.deepEqual(mock.projects,[data]);
    assert.ok(mock.calls.every(call => call.method === "GET"));
  } finally { await close(); }
}

async function workspace(browser, width) {
  const p = {...project(),title:"Lưu thay đổi",idea:"Mẹ muốn ăn vải đầu mùa. Huy đạp xe đi mua."};
  const {page,mock,close} = await setup(browser,{projects:[p],viewport:{width,height:900}});
  const ui = page.locator("#ui-language");
  const writes = () => mock.calls.filter(call=>call.method !== "GET");
  const duration = page.locator("#brief-duration");
  await reveal(page,duration);
  await duration.fill("421");
  await page.locator("#save-error").waitFor();
  await ui.selectOption("en");
  assert.match(await page.locator("#save-error").innerText(),/Duration.*120.*420/);
  assert.equal(await page.locator('[data-tour="new-project"]').textContent(),"New project");
  assert.equal(await page.locator("#workspace-idea").textContent(),"Story idea");
  assert.equal(await page.getByRole("combobox",{name:"Writing language"}).count(),1);
  const about = page.getByRole("button",{name:"About writing language"});
  await about.press("Space");
  assert.match(await page.locator("#writing-help").innerText(),/Existing outlines/);
  await about.press("Enter");
  assert.ok(await page.locator("#writing-help").isHidden());
  assert.equal(await page.locator("#response-language").inputValue(),"vi");
  assert.equal(await page.locator("#response-language option:checked").textContent(),"Vietnamese");
  assert.ok(await page.locator("#response-language").evaluate(el=>
    !!(el.compareDocumentPosition(document.querySelector('[data-tour-action="analyze"]')) & Node.DOCUMENT_POSITION_FOLLOWING)));
  assert.equal(await page.locator('#project-picker option:checked').textContent(),p.title);
  assert.equal(await page.locator('nav[aria-label="Story journey"]').count(),1);
  assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
  assert.equal(await duration.inputValue(),"421");
  assert.equal(writes().length,0);
  let release;
  mock.holdSave = new Promise(resolve=>{release=resolve});
  const saving = page.waitForRequest(req=>req.method()==="PUT");
  await duration.fill("240");
  await saving;
  assert.equal(await page.locator("#save-status").innerText(),"Saving…");
  await ui.selectOption("vi");
  release();
  await page.waitForFunction(()=>document.querySelector("#save-status").textContent==="Đã lưu");
  assert.equal(writes().length,1);
  assert.equal(writes()[0].body.response_language,"vi");
  assert.equal(writes()[0].body.title,p.title);
  assert.equal(writes()[0].body.idea,p.idea);
  assert.deepEqual(writes()[0].body.constraints,["Thời lượng mục tiêu: 240 giây."]);
  const trigger = page.locator('[data-tour-action="analyze"]');
  await reveal(page,trigger);
  let finish;
  mock.hold = new Promise(resolve=>{finish=resolve});
  await trigger.click();
  const operation = page.locator("#workspace-operation");
  await operation.waitFor({state:"attached"});
  await operation.evaluate(node=>{window.originalProgress=node});
  await ui.selectOption("en");
  const title = await operation.getAttribute("aria-label");
  finish();
  assert.equal(title,"Operation progress");
  await page.waitForFunction(()=>document.querySelector("#workspace-operation")?.querySelector("h2")?.textContent==="Completed and saved");
  assert.ok(await operation.evaluate(node=>node===window.originalProgress));
  assert.equal(writes().filter(call=>call.method==="POST").length,1);
  assert.equal(mock.projects[0].response_language,"vi");
  await ui.selectOption("vi");
  assert.equal(await operation.getAttribute("aria-label"),"Tiến trình xử lý");
  assert.equal(writes().length,2);
  await ui.selectOption("en");
  await page.locator("#tour-help").press("Enter");
  const guide = page.locator("#workspace-guide");
  assert.equal(await guide.getAttribute("aria-label"),"FirstFrame guide");
  await ui.selectOption("vi");
  assert.equal(await guide.getAttribute("aria-label"),"Trợ lý FirstFrame");
  await ui.selectOption("en");
  await guide.getByRole("button",{name:"Take the 7-step tour"}).click();
  const tour = page.getByRole("dialog");
  await tour.waitFor();
  assert.equal(await tour.locator("h2").innerText(),"New project");
  await tour.getByRole("button",{name:"Next",exact:true}).click();
  await tour.getByRole("heading",{name:"Story idea",exact:true}).waitFor();
  assert.match(await tour.innerText(), /Review choices in Clarify/);
  assert.doesNotMatch(await tour.innerText(), /Clarify my idea/);
  await page.keyboard.press("Escape");
  await tour.waitFor({state:"hidden"});
  assert.equal(writes().length,2);
  await close();
}

async function practice(browser, width) {
  const data = {...project(), idea: "Huy học AI và muốn viết về mẹ.", analysis: analysis(), response_language: "vi"};
  const {page,mock,close} = await setup(browser,{projects:[data],viewport:{width,height:844}});
  try {
    const language = page.locator("#ui-language");
    const tour = page.getByRole("dialog");
    const button = name => page.getByRole("button",{name,exact:true});
    assert.equal(await page.title(), "Firstframe");
    await language.selectOption("en");
    await button("Review your answers").waitFor();
    assert.equal(await page.title(), "Firstframe · Writing workspace");
    assert.equal(await page.locator("#idea").inputValue(), data.idea);
    await button("Help").click();
    await page.locator("#workspace-guide").getByRole("button",{name:/7/}).click();
    await button("Next").click();
    assert.match(await tour.innerText(), /Review your answers/);
    await button("Next").click();
    await button("Practice").click();
    const progress = page.locator("#tour-progress");
    assert.ok(await button("Resume tour").isDisabled());
    assert.match(await progress.innerText(), /Create story plan/);
    await language.selectOption("vi");
    assert.match(await progress.innerText(), /Tạo khung truyện/);
    assert.equal(await page.locator("#idea").inputValue(), data.idea);
    await language.selectOption("en");
    await page.reload();
    await progress.filter({hasText:/Clarify/}).waitFor();
    await button("Resume tour").click();
    await tour.getByText("Step 3/7",{exact:true}).waitFor();
    assert.equal(await button("Next").count(),0);
    assert.deepEqual(mock.projects,[data]);
    assert.ok(mock.calls.every(c => c.method === "GET"));
  } finally { await close(); }
}

async function journey(browser, width, response_language) {
  const data = require("../../docs/evaluations/m3-scene-review-qwen7b-2026-10-27/inputs.json")[0].project;
  const p = {...structuredClone(data), response_language, analysis:analysis(), title:"Chiều ở bến xe {0}"};
  const {page,mock,close} = await setup(browser,{projects:[p],viewport:{width,height:900}});
  const ui = page.locator("#ui-language");
  const status = page.locator('#response-language');
  const before = page.url();
  const switchTo = async language => {
    await ui.selectOption(language);
    await page.waitForFunction(l=>document.documentElement.lang===l,language);
    assert.equal(await status.inputValue(), response_language);
    assert.equal(page.url(),before);
    assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth <= innerWidth),page.url() + " overflow");
  };
  const stages = ["idea","choices","draft","outline","script","export"];
  const labels = ["Story idea","Clarify","Story plan","Scene outline","Write & revise","Read & export"];
  for (const [index,stage] of stages.entries()) {
    if (width<=760) await page.locator('.workspace-mobile-toggle').press("Enter");
    const target = "#workspace-" + stage;
    await page.locator('button[aria-controls="'+target.slice(1)+'"]').click();
    const heading = page.locator(target);
    await heading.waitFor();
    if (stage==="idea") await page.locator("#idea").evaluate(n=>n.setSelectionRange(1,5));
    await switchTo("en");
    assert.equal(await heading.textContent(), labels[index]);
    assert.equal(await page.locator("#workspace-history").textContent(),"Saved versions");
    if (stage==="idea") assert.deepEqual(await page.locator("#idea").evaluate(n=>[n.selectionStart,n.selectionEnd]),[1,5]);
    if (stage==="draft") {
      const field=page.locator('[data-revision-target="section-1"]');
      await field.locator(".story-edit-button").click();
      const content=field.locator("textarea");
      const savedText=await content.inputValue();
      // Native typing is capped. Exercise the second guard, also used by undo after a sibling grows.
      await content.evaluate(el=>{
        const set=Object.getOwnPropertyDescriptor(HTMLTextAreaElement.prototype,"value").set;
        set.call(el, "x".repeat(el.maxLength+1));
        el.dispatchEvent(new Event("input",{bubbles:true}));
      });
      assert.match(await field.getByRole("alert").innerText(), /10,000 characters/);
      await switchTo("vi");
      assert.match(await field.getByRole("alert").innerText(), /10.000 ký tự/);
      assert.equal(await content.inputValue(),savedText);
      await content.press("Escape");
      // Escape restores focus on the next frame, before Enter can open mobile navigation.
      await field.locator(".story-edit-button:focus").waitFor();
    } else await switchTo("vi");
  }
  assert.deepEqual(mock.projects,[p]);
  await ui.selectOption("en");
  await page.goto(new URL("/library?project="+p.id,url).href);
  await page.locator(".library-scene").first().waitFor();
  const script = page.locator(".library-script-text .script-copy").first();
  const original = await script.textContent();
  assert.ok(original.length);
  assert.equal(await script.getAttribute("lang"),"");
  assert.equal(await ui.inputValue(),"en");
  assert.equal(await page.title(),"Firstframe · Writing workspace");
  await ui.selectOption("vi");
  assert.equal(await script.textContent(),original);
  assert.equal(mock.calls.filter(call=>call.method!=="GET").length,0);
  await close();
}

async function disabled(browser) {
  const p = {...project(),response_language:"en"};
  const {page,context,mock,close} = await setup(browser,{projects:[p]});
  await context.addCookies([{name:"ff_ui_language",value:"en",url}]);
  const response = await page.reload();
  await page.locator("#response-language").waitFor({state:"attached"});
  assert.match(await response.text(), /<html[^>]*lang="vi"/);
  assert.equal(await page.locator("#ui-language").count(),0);
  assert.equal(await page.locator("#response-language").inputValue(),"en");
  assert.equal((await context.cookies()).find(c=>c.name==="ff_ui_language")?.value,"en");
  assert.equal(mock.calls.filter(call=>call.method!=="GET").length,0);
  await close();
  console.log("PASS disabled build keeps the UI cookie and the project's writing language");
}

async function recovery(browser) {
  const p = {...project(),response_language:"auto",idea:"Huy\nMẹ {0}"};
  const {page,mock,close} = await setup(browser,{projects:[p],viewport:{width:320,height:740}});
  let posts=0;
  await page.route("**/api/projects/*/clarify/stream**",route=>{
    if (route.request().method()!=="POST") return route.fallback();
    posts++;
    return route.fulfill({contentType:"application/x-ndjson",headers:{"access-control-allow-origin":"*"},
      body:JSON.stringify({type:"error",code:"response_language_required",detail:"Hãy chọn tiếng."})+"\n"});
  });
  const trigger=page.locator('[data-tour-action="analyze"]');
  await reveal(page,trigger);
  await trigger.press("Enter");
  const problem=page.locator("#workspace-error");
  await problem.waitFor();
  await page.locator("#ui-language").selectOption("en");
  assert.match(await problem.innerText(), /Choose a writing language/);
  await page.getByRole("button",{name:"Choose a writing language",exact:true}).press("Enter");
  const choice=page.locator("#response-language");
  await page.waitForFunction(()=>document.activeElement?.id==="response-language");
  assert.equal(await choice.inputValue(),"auto");
  assert.equal(mock.calls.filter(call=>call.method!=="GET").length,0);
  const saved=page.waitForResponse(res=>res.request().method()==="PUT");
  await choice.selectOption("vi");
  await saved;
  await page.locator("#ui-language").selectOption("vi");
  assert.equal(await page.locator("#idea").inputValue(),p.idea);
  assert.equal(await choice.inputValue(),"vi");
  assert.equal(mock.calls.filter(call=>call.method!=="GET").length,1);
  assert.equal(mock.projects[0].response_language,"vi");
  assert.equal(posts,1);
  await close();
}

async function preferences(browser) {
  const context = await browser.newContext();
  await context.addCookies([{name:"ff_ui_language",value:"fr",url}]);
  const page = await context.newPage();
  await page.addInitScript(()=>Object.defineProperty(document,"cookie",{
    get:()=>"",set:()=>{throw Error("denied")}
  }));
  const response = await page.goto(url);
  assert.match(await response.text(), /<html[^>]*lang="vi"/);
  await page.locator("#ui-language").selectOption("en");
  await page.locator(".language-warning").filter({hasText:/only/}).waitFor();
  await page.reload();
  assert.equal(await page.locator("#ui-language").inputValue(),"vi");
  await context.close();
}

(async()=>{
  const browser=await chromium.launch({channel:"chrome"});
  try {
    if (process.argv.includes("--disabled")) {await disabled(browser);return}
    await checkFinishTour(browser);
    await checkFinishTour(browser, true);
    await checkSaveRotation(browser, 320, 568, true);
    for (const [w,h] of [[1280,720], [320,568], [390,844]]) {
      await checkExplore(browser, w, h, 'history', true);
      await checkExplore(browser, w, h, 'outline', true);
    }
    await checkExplore(browser, 320, 568, 'history', true, {rotate: true});
    await checkExplore(browser, 390, 844, 'history', true, {rotate: true});
    await checkExplore(browser, 375, 667, 'outline', true, {rotate: true, mobile: false});
    await checkExplore(browser, 360, 640, 'outline', true, {rotate: true});
    await checkExploreAfterScroll(browser);
    await checkExplore(browser, 320, 260, 'history', true);
    await checkOpenRun(browser, 568, 320, {en: true, rotate: true});
    await checkOpenRun(browser, 568, 320, {en: true, rotate: true, mobile: true});
    for (const width of [320,390,1440]) {
      await check(browser,width); await workspace(browser,width); await practice(browser,width);
      await guideSuggestions(browser,width);
      await checkOpenRun(browser, width, width === 320 ? 568 : 844, {en: true});
      if (width === 320) await checkOpenRun(browser, width, 568, {en: true, direct: true});
    }
    await preferences(browser);
    await recovery(browser);
    for (const [width,language] of [[320,"auto"],[390,"en"],[1440,"vi"]]) await journey(browser,width,language);
    console.log("PASS independent SSR, keyboard, in-place switching, persistence at 320/390/1440");
  } finally {await browser.close()}
})().catch(error=>{console.error(error);process.exitCode=1});
