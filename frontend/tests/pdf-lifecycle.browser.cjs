// Local SQLite fixture only. Keep the reference transcript outside Chrome.
const {chromium}=require("playwright");
const assert=require("node:assert/strict"),path=require("node:path");
const {execFileSync}=require("node:child_process");
const qa=process.env.FIRSTFRAME_QA_DIRECTORY;
assert.ok(qa && path.basename(qa).startsWith("firstframe-workspace-"));
const seed=require(qa+"/seed.json");
const api="http://127.0.0.1:8034/api", app="http://127.0.0.1:3034";

function checkPdf(file,lines){
  const text=execFileSync(process.env.PYTHON||"python",["-c",`
import sys
from pypdf import PdfReader
for n, page in enumerate(PdfReader(sys.argv[1]).pages, 1):
    lines = page.extract_text().splitlines()
    assert lines.pop(0).strip() == str(n)
    for line in lines:
        print(line)
`,file],{encoding:"utf8"});
  assert.deepEqual(text.trimEnd().split(/\r?\n/u),lines);
}

async function run(browser,key,who,ending){
  const file=path.resolve(process.env.PDF_CASES,"long",key);
  const gold=require(file+".json"),title="QA P27 "+key;
  const original=gold.lines.map(l=>l.text),v1=original.slice();
  const ends=gold.pages.map(n=>gold.lines.findLastIndex(l=>l.at[0]===n)+1);
  v1[2]=who;
  const page=await browser.newPage();
  page.setDefaultTimeout(15000);
  const button=name=>page.getByRole("button",{name,exact:true});
  const writes=[],errors=[];
  page.on("pageerror",e=>errors.push(e.message));
  await page.goto(app+"/workspace?project="+seed.id);
  await page.locator(".project-switcher > summary").click();
  await button("Nhập kịch bản").click();
  const dialog=page.locator(".ff-import");
  page.on("request",r=>{if(!["GET","HEAD","OPTIONS"].includes(r.method())) writes.push(r);});
  await dialog.locator('input[accept=".pdf"]').setInputFiles(file+".pdf");
  await dialog.getByRole("checkbox").check();
  await button("Phân tích cấu trúc").click();
  await dialog.getByLabel("Tên phim").fill(title);
  await dialog.getByLabel("Ngôn ngữ sáng tác").selectOption(key==="EN"?"en":"vi");
  await dialog.locator('[data-pdf-line="4"]').click();
  const speaker=dialog.getByLabel("Người nói",{exact:true});
  assert.equal(await speaker.inputValue(),original[2]);
  await speaker.fill(who);
  await button("Duyệt dòng").click();
  await button("Xem bản sẽ nhập").click();
  assert.equal(await dialog.locator(".pdf-blocks strong").first().innerText(),who);
  assert.equal(writes.length,0);
  const saved=page.waitForResponse(r=>r.url()===api+"/screenplay-imports" && r.request().method()==="POST");
  await button("Xác nhận & tạo dự án").click();
  const response=await saved;
  assert.equal(response.status(),201);
  const project=await response.json(),url=api+"/projects/"+project.id;
  assert.equal(writes.length,1);
  const body=writes[0].postDataJSON();
  assert.equal(body.language,key==="EN"?"en":"vi");
  assert.equal(body.schema_version,2);
  assert.equal(body.confirmed,true);
  assert.equal(project.screenplay.scenes.length,gold.headings.length);
  assert.equal(project.screenplay_versions[0].id,project.import_version_id);
  const lines=script=>script.scenes.flatMap(s=>[s.heading,...s.blocks.flatMap(b=>b.speaker?[b.speaker,b.text]:[b.text])]);
  assert.deepEqual(lines(project.screenplay),v1);
  const nav=page.locator(".screenplay-scene-list button");
  for(const i of [0,Math.floor(gold.pages.length/2),60,gold.pages.length-1]){
    await nav.nth(i).click();
    const scene=page.locator('[data-scene="'+project.screenplay.scenes[i].id+'"]');
    assert.equal(await scene.locator(".script-heading-input").inputValue(),original[ends[i-1]??0]);
  }
  const last=page.locator(".script-dialogue .script-copy-input").last();
  assert.equal(await last.inputValue(),original.at(-1));
  const savedEdit=page.waitForResponse(r=>r.url()===url && r.request().method()==="PUT");
  await last.fill(ending);
  assert.equal((await savedEdit).status(),200);
  await page.locator("#save-status").filter({hasText:/^Đã lưu$/}).waitFor();
  await page.reload();
  const current=await (await page.request.get(url)).json();
  const edited=[...v1.slice(0,-1),ending];
  assert.deepEqual(lines(current.screenplay),edited);
  assert.deepEqual(lines(current.screenplay_versions.find(v=>v.id===project.import_version_id).screenplay),v1);
  const source=await (await page.request.get(url+"/import-source")).json();
  assert.equal(source.raw_text,original.join("\n"));
  assert.deepEqual(source.page_ends,ends);
  await page.locator('.workspace-stage-nav button[aria-controls="workspace-script"]').click();
  await nav.last().click();
  assert.equal(await last.inputValue(),ending);
  await button("Đọc & xuất PDF").click();
  for(const [id,expected] of [["current",edited],[project.import_version_id,v1]]){
    await page.locator(".screenplay-version-picker select").selectOption(id);
    const download=page.waitForEvent("download");
    await page.locator("#workspace-export-choice").click();
    const dest=path.join(qa,key+(id==="current"?"-edit":"-v1")+".pdf");
    await (await download).saveAs(dest);
    checkPdf(dest,[title,...expected]);
  }
  assert.deepEqual(errors,[]);
  console.log("PASS",key,"pages",gold.pages.length,"POST bytes",writes[0].postDataBuffer().length,"v1 + current");
  await page.close();
}

(async()=>{
  const browser=await chromium.launch({channel:"chrome"});
  try{
    await run(browser,"VI","HẠ","Đèn cuối đã tắt.");
    await run(browser,"EN","RAY","The last light is off.");
    await run(browser,"MIX","TÚ","Đèn cuối đã tắt. All clear.");
  }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
