const assert=require("node:assert/strict");
const {chromium}=require("playwright");
const app="http://127.0.0.1:3034";
const qa=process.env.FIRSTFRAME_QA_DIRECTORY;
assert.ok(qa && require("node:path").basename(qa).startsWith("firstframe-workspace-"));
const seed=require(qa+"/seed.json");

async function check(browser,width) {
  const page=await browser.newPage({viewport:{width,height:width===320?568:840}});
  page.setDefaultTimeout(6000);
  const errors=[],posts=[];
  page.on("pageerror",e=>errors.push(e.message));
  page.on("request",r=>{if(r.method()==="POST") posts.push(r.url());});
  await page.goto(app+"/workspace?project="+seed.id);
  await page.locator(".project-switcher > summary").click();
  const button=name=>page.getByRole("button",{name,exact:true});
  const trigger=button("Nhập kịch bản");
  await trigger.click();
  const dialog=page.getByRole("dialog",{name:"Nhập kịch bản"});
  await dialog.waitFor();
  const file=dialog.locator("input[type=file]");
  await file.setInputFiles({name:"invalid.txt",mimeType:"text/plain",buffer:Buffer.from([255])});
  await dialog.getByRole("alert").waitFor();
  await file.setInputFiles({name:"Mưa.fountain",mimeType:"text/plain",buffer:Buffer.from(".BẾP\r\n!Mưa rơi.")});
  await page.waitForFunction(()=>document.querySelector("#import-raw")?.value.includes("Mưa rơi"));
  assert.equal(await dialog.locator("#import-format").inputValue(),"fountain");
  await dialog.locator("#import-raw").fill("NỘI. BẾP\nMẹ ngồi.\n\nMẸ\nĂn cơm đi.");
  await button("Phân tích cấu trúc").click();
  await dialog.locator("[data-import-review]").waitFor();
  assert.ok(await dialog.evaluate(d=>d.scrollWidth<=d.clientWidth+1));
  assert.deepEqual(posts,[]);
  await page.keyboard.press("Escape");
  await dialog.waitFor({state:"hidden"});
  assert.equal(await page.locator("#project-picker").inputValue(),seed.id);
  assert.deepEqual(errors,[]);
  await page.close();
}

(async()=>{
  const browser=await chromium.launch({channel:"chrome",headless:true});
  try {for(const width of [1280,320,390]) await check(browser,width);}
  finally {await browser.close();}
  console.log("PASS local import at 1280, 320 and 390");
})().catch(error=>{console.error(error);process.exitCode=1;});
