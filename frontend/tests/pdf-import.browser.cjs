const {chromium}=require("playwright");
const assert=require("node:assert/strict");
const {setup,project}=require("./onboarding.browser.cjs");
(async()=>{
 const browser=await chromium.launch({channel:"chrome"});
 try {
  for (const width of [320,390,1440]) {
   const t=await setup(browser,{projects:[project()],viewport:{width,height:width===320?568:844}});
   const page=t.page, errors=[], writes=[];
   page.setDefaultTimeout(6000);
   page.on("pageerror",e=>errors.push(e.message));
   page.on("request",r=>{if(r.method()==="POST") writes.push(r.url());});
   await page.goto(process.env.TOUR_TEST_URL+"/workspace?project=p1");
   await page.locator(".project-switcher > summary").press("Enter");
   const trigger=page.getByRole("button",{name:"Nhập kịch bản",exact:true});
   await trigger.press("Enter");
   const box=page.locator(".ff-import");
   const file=box.locator('input[accept=".pdf"]');
   await file.setInputFiles({name:"bad.pdf",mimeType:"application/pdf",buffer:Buffer.from("bad")});
   await box.getByRole("alert").waitFor();
   await file.setInputFiles(process.env.PDF_CASES+"/vni-split0-aside0-gap0.pdf");
   await box.locator("[data-pdf-preview]").waitFor();
   assert.match(await box.innerText(),/An xem ĐÈN/);
   await page.keyboard.press("Tab");
   assert.ok(await box.evaluate(d=>d.contains(document.activeElement)&&document.activeElement.matches(":focus-visible")));
   assert.ok(await box.evaluate(d=>d.scrollWidth<=d.clientWidth+1));
   const detail=box.locator("details").first();
   if(!await detail.evaluate(d=>d.open)) await detail.locator("summary").press("Enter");
   await detail.getByRole("button",{name:/Giữ Unicode/}).press("Enter");
   await box.getByRole("button",{name:"Hoàn tác"}).press("Enter");
   assert.match(await box.locator("pre").innerText(),/An xem ĐÈN/);
   await box.getByRole("checkbox").press("Space");
   await box.getByRole("button",{name:"Phân tích cấu trúc"}).press("Enter");
   await box.locator("[data-pdf-review]").waitFor();
   const edit=box.getByLabel("Sửa dòng");
   await edit.fill("NỘI. KHO");
   await box.getByRole("button",{name:"Hoàn tác"}).press("Enter");
   assert.equal(await edit.inputValue(),"INT. KHO - DAY");
   assert.ok(await box.evaluate(d=>d.scrollWidth<=d.clientWidth+1));
   assert.deepEqual(writes,[]);
   await page.keyboard.press("Escape");
   await box.waitFor({state:"hidden"});
   assert.ok(await trigger.evaluate(n=>document.activeElement===n));
   assert.deepEqual(errors,[]);
   console.log("PASS PDF",width);
   await t.close();
  }
 } finally {await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
