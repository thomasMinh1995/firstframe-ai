const buffer=require("./studio-browser-helpers.cjs");
const assert=require("node:assert/strict");
const {chromium}=require("playwright");
const qa=process.env.FIRSTFRAME_QA_DIRECTORY;
assert.ok(qa && require("node:path").basename(qa).startsWith("firstframe-workspace-"));
const seed=require(qa+"/seed.json");
const api="http://127.0.0.1:8034/api";
const app="http://127.0.0.1:3034";
async function test(browser,width) {
  const page=await browser.newPage({viewport:{width,height:820}});
  page.setDefaultTimeout(7500);
  const errors=[],writes=[];
  page.on("pageerror",e=>errors.push(e.message));
  page.on("request",r=>{if(r.method()==="POST") writes.push(r);});
  await page.goto(app+"/workspace?project="+seed.id);
  const button=name=>page.getByRole("button",{name,exact:true});
  const menu=page.locator(".project-switcher > summary");
  await menu.press("Enter");
  await button("Nhập kịch bản").press("Enter");
  const dialog=page.locator(".ff-import");
  const long=width!==320;
  await dialog.locator('input[accept=".pdf"]').setInputFiles(long?
    {name:"STUDIO.pdf",mimeType:"application/pdf",buffer}:process.env.PDF_CASES+"/vni-split0-aside0-gap0.pdf");
  await dialog.getByRole("checkbox").check();
  await button("Phân tích cấu trúc").press("Enter");
  await button("Xem bản sẽ nhập").press("Enter");
  const confirm=button("Xác nhận & tạo dự án");
  await confirm.waitFor();
  const title=dialog.getByLabel("Tên phim");
  assert.doesNotMatch(await title.inputValue(),/STUDIO|vni-split/);
  await title.fill("Phim "+width);
  assert.equal(await confirm.count(),0);
  await button("Xem bản sẽ nhập").press("Enter");
  assert.deepEqual(writes,[]);
  if(width===390) await page.route(api+"/screenplay-imports",async route=>{
    const response=await route.fetch();
    assert.equal(response.status(),201);
    await route.abort();
  });
  await confirm.press("Enter");
  if(width===390) await button("Kiểm tra kết quả nhập").click();
  await page.locator(".script-heading-input").first().waitFor({timeout:15000});
  assert.equal(writes.length,1);
  const request=writes[0].postDataJSON();
  assert.equal(request.format,"pdf");
  assert.equal(request.title,"Phim "+width);
  assert.equal(request.page_ends.length,long?115:1);
  const id=new URL(page.url()).searchParams.get("project");
  assert.ok(id && id!==seed.id);
  const saved=await (await page.request.get(api+"/projects/"+id)).json();
  assert.equal(saved.screenplay_versions[0].id,saved.import_version_id);
  assert.equal(saved.screenplay.scenes.length,long?115:1);
  if(long) assert.equal(saved.screenplay.scenes.at(-1).blocks.at(-1).text,"Take 12. Shall we try from the top?");
  else assert.equal(saved.screenplay.scenes[0].blocks[1].speaker,"MẸ");
  await menu.press("Enter");
  await button("Xem bản gốc").press("Enter");
  const source=dialog.getByLabel("Trang PDF",{exact:true});
  if(long) await source.selectOption("115");
  assert.match(await dialog.locator("pre").innerText(),long?/STUDIO 115/:/An xem ĐÈN/);
  await page.keyboard.press("Escape");
  assert.deepEqual(errors,[]);
  console.log("PASS",width,"scenes",saved.screenplay.scenes.length,"bytes",writes[0].postDataBuffer().length);
  await page.close();
}
(async()=>{
 const browser=await chromium.launch({channel:"chrome"});
 try{for(const w of [320,390,1440]) await test(browser,w);}
 finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
