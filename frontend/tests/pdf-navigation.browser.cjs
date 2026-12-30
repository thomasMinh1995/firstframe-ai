// Local benchmark. Use the PDF import QA build and Python with backend test dependencies.
const buffer=require('./studio-browser-helpers.cjs');
const assert=require("node:assert/strict");
const {chromium}=require("playwright");
const {setup,project}=require("./onboarding.browser.cjs");
const url=process.env.TOUR_TEST_URL;
const runs=Number(process.env.PDF_NAV_RUNS??1);
assert.ok(Number.isInteger(runs) && runs>0);
async function sample(browser,width,en){
  const test=await setup(browser,{projects:[project()],mobile:width<600,viewport:{width,height:width===320?568:844}});
  const {page}=test;
  const writes=[];
  page.on("request",r=>{if(r.method()==="POST") writes.push(r.url());});
  if(en) await page.context().addCookies([{url,name:"ff_ui_language",value:"en"}]);
  await page.goto(url+"/workspace?project=p1");
  await page.locator(".project-switcher > summary").press("Enter");
  const trigger=page.getByRole("button",{name:en?"Import screenplay":"Nhập kịch bản",exact:true});
  await trigger.press("Enter");
  const dialog=page.locator(".ff-import");
  const start=performance.now();
  await dialog.locator('input[accept=".pdf"]').setInputFiles({name:"studio.pdf",mimeType:"application/pdf",buffer});
  await dialog.locator("[data-pdf-preview]").waitFor({timeout:20000});
  await dialog.getByRole("checkbox").check();
  await dialog.getByRole("button",{name:en?"Analyze structure":"Phân tích cấu trúc"}).click();
  const panel=dialog.locator("[data-pdf-review]");
  const edit=panel.getByLabel(en?"Edit line":"Sửa dòng");
  assert.equal(await edit.inputValue(),"INT. STUDIO 1 - DAY");
  const load=performance.now()-start;
  const scene=panel.getByLabel(en?"Go to scene":"Đến cảnh",{exact:true});
  assert.equal(await scene.count(),1,"Missing scene navigation");
  const jumpStart=performance.now();
  await scene.selectOption("114");
  assert.equal(await edit.inputValue(),"INT. STUDIO 115 - DAY");
  await page.evaluate(()=>new Promise(done=>requestAnimationFrame(()=>requestAnimationFrame(()=>done()))));
  const jump=performance.now()-jumpStart;
  const count=await panel.locator("[data-pdf-line]").count();
  assert.ok(count>0 && count<=40,"Only a window of 4255 lines should be mounted");
  assert.ok(await dialog.evaluate(d=>d.scrollWidth<=d.clientWidth+1 && d.contains(document.activeElement)));
  assert.ok(await panel.locator("h3:focus").count(),"Scene jump should focus the source position");
  await panel.getByRole("button",{name:en?"Preview import":"Xem bản sẽ nhập"}).press("Enter");
  const blocks=panel.locator("[data-pdf-block]");
  assert.equal(await blocks.count(),12);
  await panel.getByRole("button",{name:en?"More blocks":"Khối tiếp"}).press("Enter");
  await panel.locator("[data-pdf-block='12']").waitFor();
  await page.evaluate(()=>new Promise(done=>requestAnimationFrame(()=>requestAnimationFrame(()=>done()))));
  assert.ok(await panel.locator(".pdf-blocks").evaluate(el=>el.contains(document.activeElement)),
    "Paging through preview should keep focus in the preview");
  await panel.locator("[data-pdf-block='23']").press("Enter");
  assert.equal(await edit.inputValue(),"Take 12. Shall we try from the top?");
  assert.equal(await panel.locator("[aria-current=true]").getAttribute("data-pdf-line"),"4255");
  await panel.getByLabel(en?"Go to page":"Đến trang",{exact:true}).selectOption("61");
  assert.equal(await edit.inputValue(),"INT. STUDIO 61 - DAY");
  const stop=performance.now();
  await page.keyboard.press("Escape");
  await dialog.waitFor({state:"hidden"});
  const cancel=performance.now()-stop;
  assert.ok(await trigger.evaluate(n=>document.activeElement===n));
  assert.deepEqual(writes,[]);
  // Closing a finished preview and interrupting a live worker exercise different paths.
  await trigger.press("Enter");
  await dialog.locator('input[accept=".pdf"]').setInputFiles({name:"again.pdf",mimeType:"application/pdf",buffer});
  const status=dialog.getByRole("status");
  await status.filter({hasText:/Đang đọc trang|Reading page/}).waitFor();
  const cancelRead=performance.now();
  await dialog.getByRole("button",{name:en?"Stop reading":"Dừng đọc",exact:true}).press("Enter");
  await status.waitFor({state:"hidden"});
  await page.evaluate(()=>new Promise(done=>requestAnimationFrame(()=>requestAnimationFrame(()=>done()))));
  const inFlight=performance.now()-cancelRead;
  assert.equal(await dialog.locator("[data-pdf-preview]").count(),0);
  assert.deepEqual(writes,[]);
  await test.close();
  return {load,jump,cancel,inFlight};
}

(async()=>{
  const browser=await chromium.launch({channel:"chrome"});
  try {
    console.log("Chrome",browser.version(),"runs per width",runs);
    for(const width of [320,390,1440]){
      const results=[];
      for(let i=0;i<runs;i++) results.push(await sample(browser,width,(width===390)!==(i%2===1)));
      const p95=key=>Math.ceil(results.map(r=>r[key]).sort((a,b)=>a-b)[Math.ceil(runs*.95)-1]);
      console.log(width,"p95 ms",{load:p95("load"),jump:p95("jump"),cancel:p95("cancel"),inFlight:p95("inFlight")});
    }
  } finally {await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
