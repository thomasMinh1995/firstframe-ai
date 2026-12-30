// Run with ui_workspace_fixture.py and the local P01 corpus. No real accounts or scripts.
const assert=require("node:assert/strict");
const {chromium}=require("playwright");
const path=require("node:path");
const qa=process.env.FIRSTFRAME_QA_DIRECTORY;
assert.ok(qa && path.basename(qa).startsWith("firstframe-workspace-"));
const seed=require(path.join(qa,"seed.json"));
const app="http://127.0.0.1:3034";
const api="http://127.0.0.1:8034/api";
const imports=api+"/screenplay-imports";

async function recover(browser,mode){
  const committed=mode==="reload";
  const page=await browser.newPage({viewport:{width:390,height:844}});
  page.setDefaultTimeout(7500);
  const posts=[],errors=[],checks=[];
  page.on("pageerror",e=>errors.push(e.message));
  page.on("request",r=>{
    if(r.method()==="POST") posts.push(r);
    if(r.method()==="GET" && r.url().startsWith(imports+"/")) checks.push(r.url());
  });
  const get=async suffix=>{
    const result=await page.request.get(api+"/projects"+suffix);
    assert.equal(result.status(),200);
    return result.json();
  };
  const before=await get("/"+seed.id);
  const count=(await get("")).length;
  await page.goto(app+"/workspace?project="+seed.id);
  const button=name=>page.getByRole("button",{name,exact:true});
  async function open(){
    await page.locator(".project-switcher > summary").press("Enter");
    await button("Nhập kịch bản").press("Enter");
  }
  await open();
  const dialog=page.locator(".ff-import");
  await dialog.locator('input[accept=".pdf"]').setInputFiles(process.env.PDF_CASES+"/vni-split0-aside0-gap0.pdf");
  await dialog.getByRole("checkbox").check();
  await button("Phân tích cấu trúc").click();
  const title=dialog.getByLabel("Tên phim");
  if(!committed || !await title.inputValue()) await title.fill("Hồi âm");
  await dialog.getByLabel("Sửa dòng").fill("NỘI. SÂN KHẤU - NGÀY");
  await button("Duyệt dòng").click();
  await button("Xem bản sẽ nhập").click();
  const confirm=button("Xác nhận & tạo dự án");
  assert.equal(await confirm.count(),1,"Missing PDF confirmation");
  assert.equal(posts.length,0);
  if(mode==="mismatch"){
    await page.route(imports,route=>{
      const copy=route.request().postDataJSON();
      copy.reviewed.scenes[0].heading="INT. WRONG - DAY";
      return route.continue({postData:JSON.stringify(copy)});
    },{times:1});
    const response=page.waitForResponse(r=>r.url()===imports && r.request().method()==="POST");
    await confirm.click();
    assert.equal((await response).status(),409);
    await dialog.getByRole("alert").waitFor();
    assert.equal((await get("")).length,count);
    await button("Sửa cấu trúc").click();
    assert.equal(await confirm.count(),0);
    assert.equal(await dialog.getByLabel("Sửa dòng").inputValue(),"NỘI. SÂN KHẤU - NGÀY");
    assert.deepEqual(errors,[]);
    await page.close();
    console.log("PASS PDF mismatch rejected without creating a project");
    return;
  }
  await page.route(imports,async route=>{
    if(committed) await route.fetch();
    await route.abort();
  },{times:1});
  await confirm.evaluate(b=>{b.click();b.click();});
  const check=button("Kiểm tra kết quả nhập");
  await check.waitFor();
  assert.equal(posts.length,1);
  const body=posts[0].postDataJSON();
  assert.equal(body.format,"pdf");
  assert.equal(body.schema_version,2);
  assert.equal(body.confirmed,true);
  assert.equal(body.raw_text.split("\n")[0],"INT. KHO - DAY");
  assert.deepEqual(body.edits,[{line:1,text:"NỘI. SÂN KHẤU - NGÀY"}]);
  assert.ok(!/vni-split0|%PDF/.test(posts[0].postData()),"Do not send a filename or the PDF");
  const storage=await page.evaluate(()=>JSON.stringify(sessionStorage));
  assert.ok(storage.includes(body.request_id));
  assert.doesNotMatch(storage,/Hồi âm|SÂN KHẤU|INT\. KHO/);
  const retry=button("Gửi lại cùng mã");
  assert.equal(await retry.count(),0);
  if(committed){
    page.once("dialog",d=>d.accept());
    await page.reload();
    await open();
  }
  await check.click();
  if(!committed) await retry.click();
  await page.locator(".script-heading-input").first().waitFor();
  assert.deepEqual(checks,[imports+"/"+body.request_id]);
  assert.equal(posts.length,committed?1:2);
  if(!committed) assert.deepEqual(posts[1].postDataJSON(),body);
  const id=await page.locator("#project-picker").inputValue();
  assert.notEqual(id,seed.id);
  assert.equal((await get("")).length,count+1);
  assert.deepEqual(await get("/"+seed.id),before);
  const project=await get("/"+id);
  assert.equal(project.screenplay.version,1);
  assert.equal(project.screenplay.scenes[0].heading,body.edits[0].text);
  const source=await get("/"+id+"/import-source");
  assert.equal(source.raw_text,body.raw_text);
  assert.deepEqual(source.edits,body.edits);
  assert.ok(!await page.evaluate(id=>JSON.stringify(sessionStorage).includes(id),body.request_id));
  assert.deepEqual(errors,[]);
  await page.close();
  console.log("PASS PDF recovery",committed?"reload after commit":"retry after 404");
}
(async()=>{
  const browser=await chromium.launch({channel:"chrome"});
  try{for(const mode of ["retry","reload","mismatch"]) await recover(browser,mode);}
  finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
