// Isolated QA API only. Compare all P01 documents after the author confirmation.
const {chromium}=require("playwright");
const fs=require("node:fs");
const path=require("node:path");
const assert=require("node:assert/strict");
const qa=process.env.FIRSTFRAME_QA_DIRECTORY;
assert.ok(qa && path.basename(qa).startsWith("firstframe-workspace-"));
const seed=require(qa+"/seed.json");
const root=process.env.PDF_CASES;
const files=fs.readdirSync(root).filter(f=>f.endsWith(".pdf")).sort();
assert.equal(files.length,24);
(async()=>{
 const browser=await chromium.launch({channel:"chrome"});
 try{
  for(const file of files){
   const expected=JSON.parse(fs.readFileSync(path.join(root,file.replace(/pdf$/,"json")),"utf8"));
   const page=await browser.newPage({viewport:{width:390,height:844}});
   page.setDefaultTimeout(6000);
   const button=name=>page.getByRole("button",{name,exact:true});
   const writes=[];
   page.on("request",r=>{if(r.method()==="POST") writes.push(r);});
   await page.goto("http://127.0.0.1:3034/workspace?project="+seed.id);
   await page.locator(".project-switcher > summary").click();
   await button("Nhập kịch bản").click();
   const dialog=page.locator(".ff-import");
   await dialog.locator('input[accept=".pdf"]').setInputFiles(path.join(root,file));
   await dialog.getByRole("checkbox").check();
   await button("Phân tích cấu trúc").click();
   await dialog.locator("[data-pdf-review]").waitFor();
   const preview=button("Xem bản sẽ nhập");
   for(let i=0;i<expected.lines.length && !await preview.isEnabled();i++){
     await dialog.getByRole("button",{name:/Cần kiểm tra/}).click();
     const line=Number(await dialog.locator("[aria-current=true]").getAttribute("data-pdf-line"));
     assert.equal(await dialog.getByLabel("Sửa dòng").inputValue(),expected.lines[line-1].text);
     await button("Duyệt dòng").click();
   }
   await preview.click();
   assert.equal(writes.length,0);
   const saved=page.waitForResponse(r=>r.url()==="http://127.0.0.1:8034/api/screenplay-imports" && r.request().method()==="POST");
   await button("Xác nhận & tạo dự án").click();
   const result=await saved;
   assert.equal(result.status(),201,file);
   assert.equal(writes.length,1);
   const data=writes[0].postDataJSON();
   assert.deepEqual(data.raw_text.split("\n"),expected.lines.map(l=>l.text));
   assert.equal(data.page_ends.length,expected.pages.length);
   const project=await result.json();
   const scenes=project.screenplay_versions[0].screenplay.scenes;
   assert.equal(scenes.length,1);
   const dialogue=scenes[0].blocks.filter(b=>b.kind==="dialogue");
   assert.deepEqual(dialogue.map(b=>b.speaker),expected.turns.map(t=>t.speaker));
   assert.deepEqual(dialogue.flatMap(b=>b.text.split("\n")),expected.lines.filter(l=>l.role==="dialogue").map(l=>l.text));
   await page.close();
  }
  console.log("PASS 24 PDF files from picker to SQLite v1");
 } finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1});
