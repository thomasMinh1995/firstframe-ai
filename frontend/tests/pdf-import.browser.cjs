const {chromium}=require("playwright");
const assert=require("node:assert/strict");
const {setup,project}=require("./onboarding.browser.cjs");
async function checkRotation(page,box){
 const file=box.locator('input[accept=".pdf"]');
 const draft=box.locator("#import-raw");
 await draft.fill("INT. HOME - DAY\nThe ferry docks.");
 for(const both of [false,true]){
  const buffer=require("node:child_process").execFileSync(process.env.PYTHON||"python3",["-c",`
import sys
from io import BytesIO
from pypdf import PdfReader, PdfWriter
first, second = PdfReader(sys.argv[1]).pages
writer = PdfWriter()
writer.add_page(first.rotate(int(sys.argv[2])))
writer.add_page(second.rotate(int(sys.argv[3])))
out = BytesIO()
writer.write(out)
sys.stdout.buffer.write(out.getvalue())
`,process.env.PDF_CASES+"/bilingual/EN-2.pdf",...(both?["180","270"]:["0","90"])]);
  await file.setInputFiles({name:"pages.pdf",mimeType:"application/pdf",buffer});
  const preview=box.locator("[data-pdf-preview]");
  await preview.waitFor();
  const select=preview.getByLabel("Compare page");
  assert.equal(await select.inputValue(),"1");
  assert.deepEqual(await select.locator("option").allTextContents(),
    [both?"1 · Rotated text":"1","2 · Rotated text"]);
  assert.match(await preview.getByRole("alert").innerText(),both?/page 1.*rotated.*2 marked pages/:/page 2.*rotated/);
  await select.selectOption("2");
  assert.equal(await select.inputValue(),"2");
  assert.ok(await preview.getByRole("checkbox").isDisabled());
  assert.ok(await preview.getByRole("button",{name:"Analyze structure"}).isDisabled());
  assert.equal(await box.locator("[data-pdf-review]").count(),0);
  assert.ok(await box.evaluate(d=>d.scrollWidth<=d.clientWidth+1));
  let warning;
  page.once("dialog",async d=>{warning=d.type();await d.dismiss();});
  await page.keyboard.press("Escape");
  assert.equal(warning,"confirm","Keep the existing text draft when declining to cancel");
  await select.press("Tab");
  assert.ok(await preview.getByRole("button",{name:"Back to files"}).evaluate(n=>document.activeElement===n));
  await page.keyboard.press("Enter");
  await file.waitFor();
  assert.ok(await file.evaluate(n=>document.activeElement===n));
  assert.equal(await draft.inputValue(),"INT. HOME - DAY\nThe ferry docks.");
 }
 await draft.fill("");
}
async function checkColumns(page,box){
 const button=name=>box.getByRole("button",{name,exact:true});
 await box.locator('input[accept=".pdf"]').setInputFiles(process.env.PDF_CASES+"/bilingual/MIX-2.pdf");
 await box.getByRole("checkbox").check();
 await button("Phân tích cấu trúc").press("Enter");
 const panel=box.locator("[data-pdf-review]");
 await panel.waitFor();
 const preview=button("Xem bản sẽ nhập");
 assert.ok(await preview.isDisabled());
 await button("Đọc bản tạm").press("Enter");
 assert.deepEqual(await panel.locator(".pdf-blocks strong").allTextContents(),["LAN"]);
 assert.match(await panel.locator('[data-pdf-block="1"]').innerText(),/\(khẽ\)/);
 assert.equal(await button("Đến lỗi chặn (2)").count(),1,"Both columns require a reading order check");
 await button("Cảnh sau").press("Enter");
 await button("Đến lỗi chặn (2)").press("Enter");
 const edit=panel.getByLabel("Sửa dòng");
 assert.equal(await edit.inputValue(),"TRÁI");
 const columns=panel.locator(".import-columns .pdf-context");
 assert.deepEqual(await columns.locator("strong").allTextContents(),["Cột trái","Cột phải"]);
 const roles=()=>columns.locator("button small").allTextContents();
 assert.deepEqual(await roles(),["1 · Hành động / chỉ dẫn","2 · Hành động / chỉ dẫn"]);
 const [left,right]=await columns.evaluateAll(groups=>groups.map(g=>g.getBoundingClientRect()));
 if(page.viewportSize().width<600) assert.ok(right.top>=left.bottom);
 else assert.ok(right.left>=left.right);
 assert.equal(await panel.getByRole("combobox",{name:"Vai trò",exact:true}).inputValue(),"action");
 assert.match(await panel.locator("h3:focus").innerText(),/Trang 1/);
 assert.match(await panel.getByRole("alert").innerText(),/Trang 1.*cột/);
 assert.match(await panel.getByRole("alert").innerText(),/vai trò/);
 assert.equal(await button("Duyệt dòng").count(),0);
 await button("Xác nhận thứ tự dòng này").press("Enter");
 assert.ok(await preview.isDisabled());
 assert.equal(await button("Cần kiểm tra (2)").count(),1,"Position must not approve the left line’s role");
 assert.equal(await panel.locator("h3:focus").count(),1);
 assert.equal(await panel.getByText(/Đã xác nhận thứ tự/).count(),1);
 assert.equal(await button("Duyệt dòng").count(),1);
 assert.equal(await button("Duyệt và đến dòng tiếp").count(),0);
 await button("Hoàn tác").press("Enter");
 assert.equal(await button("Đến lỗi chặn (2)").count(),1);
 assert.equal(await button("Duyệt dòng").count(),0);
 await button("Xác nhận thứ tự dòng này").press("Enter");
 await button("Đọc bản tạm").press("Enter");
 assert.equal(await panel.locator("[data-pdf-block]").innerText(),"Không một bóng người.","Resume the scene being read");
 await page.locator("#ui-language").selectOption("en",{force:true});
 await button("Go to blocking line (1)").press("Enter");
 assert.equal(await panel.getByLabel("Edit line").inputValue(),"RIGHT");
 assert.deepEqual(await columns.locator("strong").allTextContents(),["Left column","Right column"]);
 const actions=["1 · Action / direction","2 · Action / direction"];
 assert.deepEqual(await roles(),actions);
 assert.match(await columns.locator("[aria-current=true]").innerText(),/RIGHT/);
 await columns.first().getByRole("button").press("Space");
 assert.equal(await panel.getByLabel("Edit line").inputValue(),"TRÁI");
 await columns.first().getByRole("button").focus();
 await page.keyboard.press("Tab");
 assert.equal(await columns.last().locator("button:focus-visible").count(),1);
 await page.keyboard.press("Enter");
 assert.equal(await panel.getByLabel("Edit line").inputValue(),"RIGHT");
 assert.equal(await button("Go to blocking line (1)").count(),1);
 assert.ok(await box.evaluate(d=>d.scrollWidth<=d.clientWidth+1));
 assert.match(await panel.getByRole("alert").innerText(),/Page 1.*columns/);
 await button("Confirm this line’s position").press("Space");
 assert.equal(await button("Go to blocking line (1)").count(),0);
 assert.equal(await button("Check lines (2)").count(),1);
 assert.ok(await button("Preview import").isDisabled());
 assert.equal(await panel.getByText(/Position confirmed/).count(),1);
 const role=panel.getByRole("combobox",{name:"Role",exact:true});
 await role.selectOption("speaker");
 assert.deepEqual(await roles(),["Action / direction","Speaker cue"],"An unlinked cue makes the order uncertain");
 await button("Undo").press("Enter");
 assert.deepEqual(await roles(),actions);
 await role.selectOption("source");
 assert.deepEqual(await roles(),["1 · Action / direction","Source only"]);
 assert.equal(await button("Go to blocking line (1)").count(),1);
 await button("Confirm this line’s position").press("Enter");
 assert.equal(await button("Keep only in source").count(),1);
 assert.equal(await button("Check lines (2)").count(),1);
 await button("Undo").press("Enter");
 await button("Undo").press("Enter");
 assert.equal(await role.inputValue(),"action");
 assert.deepEqual(await roles(),actions);
 await button("Approve line").press("Enter");
 assert.ok(await button("Preview import").isDisabled());
 await button("Check lines (1)").press("Enter");
 assert.equal(await panel.getByLabel("Edit line").inputValue(),"TRÁI");
 await button("Approve line").press("Space");
 assert.ok(await button("Preview import").isEnabled());
 await button("Preview import").press("Enter");
 await button("Next scene").press("Enter");
 assert.equal(await panel.locator(".pdf-blocks strong").count(),0);
 assert.equal(await panel.locator("[data-pdf-block]").innerText(),"Không một bóng người.");
 await button("Previous scene").press("Enter");
 await panel.locator('[data-pdf-block="4"]').press("Enter");
 await panel.getByLabel("Edit line").fill("RIGHT!");
 assert.equal(await button("Confirm and create project").count(),0);
 assert.equal(await button("Go to blocking line (1)").count(),1);
 await button("Confirm this line’s position").press("Enter");
 assert.ok(await button("Preview import").isDisabled(),"Confirming order must not approve a text edit");
 assert.equal(await button("Approve line").count(),1);
 await button("Undo").press("Enter");
 await button("Undo").press("Enter");
 assert.ok(await button("Preview import").isEnabled());
 await button("Undo").press("Enter");
 assert.ok(await button("Preview import").isDisabled());
 await button("Undo").press("Enter");
 assert.equal(await button("Check lines (2)").count(),1);
 await button("Undo").press("Enter");
 await button("Undo").press("Enter");
 assert.equal(await button("Go to blocking line (2)").count(),1);
 await page.locator("#ui-language").selectOption("vi",{force:true});
 assert.ok(await box.evaluate(d=>d.scrollWidth<=d.clientWidth+1));
 await page.keyboard.press("Escape");
 await box.waitFor({state:"hidden"});
}
async function checkApproveNext(page,box){
 const buffer=require("node:child_process").execFileSync(process.env.PYTHON||"python3",["-c",`
import sys
from scripts.pdf_bilingual_cases import _case
from scripts.pdf_import_corpus import render
sys.stdout.buffer.write(render(_case("fruit", [[
    (100,740,"heading","EXT. FARM - DAY"), (100,700,"action","Rain."),
    (100,660,"action","The gate opens."), (100,620,"action","Mai arrives."),
],[
    (100,740,"heading","INT. SHED - DAY"), (100,700,"action","Two baskets."),
    (100,660,"action","She sits down."),
]])))
`],{cwd:"../backend"});
 const button=name=>box.getByRole("button",{name,exact:true});
 const line=i=>box.locator('[data-pdf-line="'+i+'"]').press("Enter");
 await box.locator('input[accept=".pdf"]').setInputFiles({name:"fruit.pdf",mimeType:"application/pdf",buffer});
 await box.getByRole("checkbox").check();
 await button("Phân tích cấu trúc").press("Enter");
 await box.locator("[data-pdf-review]").waitFor();
 const ids=[2,3,4,6,7];
 for(const en of [true,false]){
  await page.locator("#ui-language").selectOption(en?"en":"vi",{force:true});
  const texts=en?["Rain falls.","Mai stops.","A lychee drops.","Mai picks it up.","She smiles."]:
   ["Mưa rơi.","Mai dừng lại.","Một quả vải rụng.","Mai nhặt lên.","Cô mỉm cười."];
  const edit=box.getByLabel(en?"Edit line":"Sửa dòng");
  const next=button(en?"Approve and go to next line":"Duyệt và đến dòng tiếp");
  const single=button(en?"Approve line":"Duyệt dòng");
  const ready=button(en?"Preview import":"Xem bản sẽ nhập");
  const check=n=>button((en?"Check lines":"Cần kiểm tra")+" ("+n+")");
  const undo=()=>button(en?"Undo":"Hoàn tác").press("Enter");
  await line(2);
  for(const [i,id] of ids.entries()){
   await line(id);
   await edit.fill(texts[i]);
  }
  assert.equal(await check(5).count(),1);
  assert.equal(await next.count(),1,"Approve and advance on an ordinary line");
  assert.ok(await box.evaluate(d=>d.scrollWidth<=d.clientWidth+1));
  await next.dblclick();
  assert.equal(await edit.inputValue(),texts[0],"Wrap once even on double click");
  await undo();
  assert.equal(await edit.inputValue(),texts[4]);
  const draft=button(en?"Read draft":"Đọc bản tạm");
  await draft.press("Enter");
  await check(5).press("Enter");
  await next.press("Enter");
  await draft.press("Enter");
  assert.match(await box.locator(".pdf-blocks h3").innerText(),/INT. SHED/);
  await button(en?"Edit structure":"Sửa cấu trúc").press("Enter");
  await undo();
  assert.equal(await edit.inputValue(),texts[0]);
  await line(3);
  await edit.fill("");
  assert.equal(await next.count(),0);
  await line(2);
  await next.press("Enter");
  assert.equal(await edit.inputValue(),"");
  assert.equal(await next.count(),0);
  await undo();
  await undo();
  for(const quick of [en,!en]){
   await line(2);
   let actions=0;
   for(const [i,text] of texts.entries()){
    assert.equal(await edit.inputValue(),text);
    assert.equal(await check(5-i).count(),1);
    assert.equal(await next.count(),Number(i<4));
    assert.ok(await ready.isDisabled());
    if(quick && i<4){
     await single.press("Tab");
     assert.ok(await next.evaluate(b=>document.activeElement===b));
     await page.keyboard.press(en?"Enter":"Space");
     assert.equal(await box.locator("h3:focus").count(),1);
    }else{
     await single.press("Enter");
     assert.equal(await edit.inputValue(),text);
     if(i<4){await check(4-i).press("Enter");actions++;}
    }
    actions++;
   }
   assert.equal(actions,quick?5:9);
   assert.ok(await ready.isEnabled());
   for(const i of [4,3,2,1,0]){
    await undo();
    assert.equal(await check(5-i).count(),1);
    if(quick) assert.equal(await edit.inputValue(),texts[i]);
   }
  }
  for(let i=0;i<ids.length;i++) await undo();
  assert.ok(await ready.isEnabled());
 }
 await page.keyboard.press("Escape");
 await box.waitFor({state:"hidden"});
}
async function checkTurnPair(page,box){
 const buffer=require("node:child_process").execFileSync(process.env.PYTHON||"python3",["-c",`
import sys
from scripts.pdf_bilingual_cases import _case
from scripts.pdf_import_corpus import render
sys.stdout.buffer.write(render(_case("turn", [[
    (100,740,"heading","INT. BUS - DAY"), (100,710,"action","Rain."),
    (250,90,"speaker","MAI"), (160,70,"dialogue","Wait for me"),
],[
    (160,740,"dialogue","at the station."), (100,680,"action","The bus stops."),
]])))
`],{cwd:"../backend"});
 const button=name=>box.getByRole("button",{name,exact:true});
 await box.locator('input[accept=".pdf"]').setInputFiles({name:"turn.pdf",mimeType:"application/pdf",buffer});
 await box.getByRole("checkbox").check();
 await button("Phân tích cấu trúc").press("Enter");
 await box.locator("[data-pdf-review]").waitFor();
 for(const en of [true,false]){
  await page.locator("#ui-language").selectOption(en?"en":"vi",{force:true});
  await box.locator(en?'[data-pdf-line="3"]':'[data-pdf-line="5"]').press("Enter");
  const both=button(en?"Approve cue and dialogue":"Duyệt tên và lời");
  const single=button(en?"Approve line":"Duyệt dòng");
  const ready=button(en?"Preview import":"Xem bản sẽ nhập");
  const undo=button(en?"Undo":"Hoàn tác");
  assert.equal(await both.count(),1);
  assert.equal(await button(en?"Approve and go to next line":"Duyệt và đến dòng tiếp").count(),0);
  assert.ok((await box.innerText()).includes(en?"Page 1 · Line 3 / Page 2 · Line 5":"Trang 1 · Dòng 3 / Trang 2 · Dòng 5"));
  assert.ok((await box.locator("pre").allTextContents()).includes("MAI\nWait for me\nat the station."));
  assert.ok(await box.evaluate(d=>d.scrollWidth<=d.clientWidth+1));
  await both.press("Tab");
  assert.ok(await single.evaluate(n=>document.activeElement===n));
  await single.press("Shift+Tab");
  await page.keyboard.press(en?"Enter":"Space");
  assert.ok(await ready.isEnabled());
  assert.ok(await box.locator("h3[tabindex]").evaluate(n=>document.activeElement===n));
  await undo.press("Enter");
  assert.equal(await button(en?"Check lines (2)":"Cần kiểm tra (2)").count(),1);
  await single.press("Enter");
  assert.ok(await ready.isDisabled());
  assert.equal(await both.count(),0);
  await undo.press("Enter");
 }
 await page.keyboard.press("Escape");
 await box.waitFor({state:"hidden"});
}
async function checkOpening(page,box){
 const buffer=require("node:child_process").execFileSync(process.env.PYTHON||"python3",["-c",`
import sys
from scripts.pdf_bilingual_cases import _case
from scripts.pdf_import_corpus import render
sys.stdout.buffer.write(render(_case("opening", [[
    (100,740,"action","Draft 2"), (100,706,"action","Fade in."),
    (100,670,"heading","INT. BUS - DAY"), (100,640,"action","Rain."),
]])))
`],{cwd:"../backend"});
 const button=name=>box.getByRole("button",{name,exact:true});
 await box.locator('input[accept=".pdf"]').setInputFiles({name:"opening.pdf",mimeType:"application/pdf",buffer});
 await box.getByRole("checkbox").check();
 await button("Phân tích cấu trúc").press("Enter");
 await box.locator("[data-pdf-review]").waitFor();
 for(const en of [true,false]){
  await page.locator("#ui-language").selectOption(en?"en":"vi",{force:true});
  const attach=button(en?"Attach to start of scene 1":"Gắn vào đầu cảnh 1");
  const keep=button(en?"Keep only in source":"Chỉ giữ ở nguồn");
  const role=box.getByRole("combobox",{name:en?"Role":"Vai trò",exact:true});
  const count=n=>button((en?"Go to blocking line":"Đến lỗi chặn")+" ("+n+")").count();
  assert.equal(await count(2),1);
  assert.equal(await role.inputValue(),"action");
  assert.ok(await box.evaluate(d=>d.scrollWidth<=d.clientWidth+1));
  await attach.press("Tab");
  assert.ok(await keep.evaluate(n=>document.activeElement===n));
  await keep.press("Space");
  assert.equal(await count(1),1);
  assert.equal(await role.inputValue(),"source");
  assert.equal(await keep.count(),0);
  await button(en?"Undo":"Hoàn tác").press("Enter");
  assert.equal(await count(2),1);
  assert.equal(await role.inputValue(),"action");
  assert.equal(await keep.count(),1);
 }
 await box.getByLabel("Sửa dòng",{exact:true}).fill("Draft 3");
 assert.equal(await button("Chỉ giữ ở nguồn").count(),0);
 await button("Hoàn tác").press("Enter");
 await page.keyboard.press("Escape");
 await box.waitFor({state:"hidden"});
}
async function checkPrintedPairs(box){
 // Same extracted text and positions. Only the number of printed glyphs differs.
 for(const legacy of [true,false]){
  const buffer=require("node:child_process").execFileSync(process.env.PYTHON||"python3",["-c",`
import sys
from scripts.pdf_bilingual_cases import _case
from scripts.pdf_import_corpus import render
legacy = sys.argv[1] == "true"
lines = ["Hồ ra sân.", "An calls Hố.", "Hỗn on the sign."] if legacy else [
    "Hoà ra sân.", "An calls Hoá.", "Hoãn on the sign."]
lines += [f"Bus {i} leaves." for i in range(1, 13)]
cells = [(90, 740 - i * 20, "action", s) for i, s in enumerate(lines)]
sys.stdout.buffer.write(render(_case("pairs", [cells], encoding="vni" if legacy else "unicode")))
`,String(legacy)],{cwd:"../backend"});
  await box.locator('input[accept=".pdf"]').setInputFiles({name:"pairs.pdf",mimeType:"application/pdf",buffer});
  const prefix=legacy?"Cần kiểm tra":"So sánh";
  const summaries=box.locator("[data-pdf-preview] details summary");
  await summaries.first().waitFor();
  const raw=["Hoà ra sân.","An calls Hoá.","Hoãn on the sign."];
  assert.deepEqual(await summaries.allTextContents(),raw.map(s=>prefix+" · "+s));
  if(!legacy) await summaries.first().press("Enter");
  await box.getByRole("button",{name:"Đọc theo VNI · Hồ ra sân."}).click();
  assert.match(await box.locator("pre").innerText(),/^Hồ ra sân\./);
  await box.getByRole("button",{name:"Hoàn tác"}).click();
  assert.match(await box.locator("pre").innerText(),/^Hoà ra sân\./);
  assert.equal(await summaries.first().innerText(),prefix+" · "+raw[0]);
  await box.getByRole("button",{name:"Quay lại chọn tệp"}).click();
 }
}

async function checkPrintedRoles(page,box){
 const buffer=require("node:child_process").execFileSync(process.env.PYTHON||"python3",["-c",`
import sys
from scripts.pdf_bilingual_cases import _case
from scripts.pdf_import_corpus import render
top = (272, 824, "source", "LAST TRAIN")
pages = [
    [top, (32, 744, "source", "1"), (100, 744, "heading", "INT. TRAIN - DAY"),
     (250, 714, "speaker", "MAI (V.O.)"), (175, 698, "dialogue", "Đợi chút."),
     (205, 682, "aside", "(nhìn ra"), (212, 666, "aside", "cửa sổ)"),
     (175, 650, "dialogue", "Ready?"), (100, 620, "action", "A train passes."),
     (250, 150, "speaker", "AN & KIM"), (175, 134, "dialogue", "Chúng tôi"),
     (250, 118, "source", "(MORE)")],
    [top, (250, 775, "source", "AN & KIM (CONT'D)"), (175, 759, "dialogue", "are ready."),
     (32, 723, "source", "2"), (100, 723, "heading", "EXT. PLATFORM - DAY"),
     (100, 700, "action", "Cửa mở.")],
    [top, (32, 744, "source", "3"), (100, 744, "heading", "INT. TRAIN - NIGHT"),
     (32, 712, "source", "4"), (100, 712, "action", "OMITTED"),
     (250, 680, "speaker", "MIA (ON SCREEN)"), (175, 664, "dialogue", "Welcome back.")],
]
sys.stdout.buffer.write(render(_case("roles", pages)))
`],{cwd:"../backend"});
 await box.locator('input[accept=".pdf"]').setInputFiles({name:"roles.pdf",mimeType:"application/pdf",buffer});
 await box.getByRole("checkbox").check();
 await box.getByRole("button",{name:"Phân tích cấu trúc"}).click();
 const summary=box.locator(".pdf-source > summary");
 await summary.press("Enter");
 for(const en of [true,false]){
  await page.locator("#ui-language").selectOption(en?"en":"vi",{force:true});
  const button=name=>box.getByRole("button",{name,exact:true});
  const final=button(en?"Preview import":"Xem bản sẽ nhập");
  assert.match(await summary.innerText(),en?/Auto-detected 9/:/Tự nhận diện 9/);
  for(const [name,n] of [[en?"Review headers":"Duyệt lại đầu trang",3],[en?"Review continuation markers":"Duyệt lại dấu nối trang",2]]){
   await button(name).press("Enter");
   assert.equal(await button((en?"Check lines":"Cần kiểm tra")+" ("+n+")").count(),1);
   assert.ok(await final.isDisabled());
   await button(en?"Undo":"Hoàn tác").press("Enter");
   assert.ok(await final.isEnabled());
  }
  assert.ok(await box.evaluate(d=>d.scrollWidth<=d.clientWidth+1));
 }
 await page.keyboard.press("Escape");
 await box.waitFor({state:"hidden"});
}
async function checkLayout(page,box){
 const buffer=require("node:child_process").execFileSync(process.env.PYTHON||"python3",["-c",`
import sys
from scripts.pdf_bilingual_cases import _case
from scripts.pdf_import_corpus import render
sys.stdout.buffer.write(render(_case("layout", [[
    (32, 820, "source", str(n)),
    (32, 740, "source", str(n+10)), (100, 740, "heading", "INT. BUS - DAY"),
    (540, 740, "source", str(n+10)), (100, 710, "action", "Xe dừng."),
    (32, 24, "source", f"{n} of 3")
] for n in range(1,4)])))
`],{cwd:"../backend"});
 await box.locator('input[accept=".pdf"]').setInputFiles({name:"layout.pdf",mimeType:"application/pdf",buffer});
 await box.getByRole("checkbox").press("Space");
 await box.getByRole("button",{name:"Phân tích cấu trúc"}).press("Enter");
 const panel=box.locator("[data-pdf-review]"),source=panel.locator(".pdf-source");
 for(const en of [true,false]){
  await page.locator("#ui-language").selectOption(en?"en":"vi",{force:true});
  const button=(vi,english)=>box.getByRole("button",{name:en?english:vi,exact:true});
  const undo=button("Hoàn tác","Undo"),save=button("Xác nhận & tạo dự án","Confirm and create project");
  const final=button("Xem bản sẽ nhập","Preview import");
  const pending=n=>button("Cần kiểm tra ("+n+")","Check lines ("+n+")");
  await final.press("Enter");
  assert.equal(await save.count(),1);
  const summary=source.locator("summary");
  assert.match(await summary.innerText(),en?/Auto-detected 12/:/Tự nhận diện 12/);
  await summary.press("Enter");
  assert.equal(await source.getByRole("checkbox").count(),0);
  await button("Duyệt lại nhóm số trang","Review page numbers").press("Enter");
  assert.equal(await save.count(),0);
  assert.equal(await pending(6).count(),1);
  assert.ok(await final.isDisabled());
  assert.equal(await panel.locator("h3:focus").count(),1);
  assert.ok(!await source.getByRole("checkbox").isChecked());
  await undo.press("Enter");
  await button("Xem mã cảnh","Inspect scene codes").press("Enter");
  await button("Duyệt lại dòng này","Review this line").press("Enter");
  assert.equal(await pending(1).count(),1);
  await button("Chỉ giữ dòng này ở nguồn","Keep only in source").press("Enter");
  assert.ok(await final.isEnabled());
  await panel.getByLabel(en?"Edit line":"Sửa dòng").fill("99");
  assert.equal(await pending(3).count(),1);
  assert.ok(await final.isDisabled());
  for(let i=0;i<3;i++) await undo.press("Enter");
  assert.ok(await final.isEnabled());
  assert.ok(await box.evaluate(d=>d.scrollWidth<=d.clientWidth+1));
  await summary.press("Enter");
 }
 await page.keyboard.press("Escape");
 await box.waitFor({state:"hidden"});
}
async function languages(page,box,width){
 const buffer=require("node:child_process").execFileSync(process.env.PYTHON||"python3",["-c",`
import sys
from scripts.pdf_bilingual_cases import _case
from scripts.pdf_import_corpus import render
sys.stdout.buffer.write(render(_case("languages", [[
    (32,740,"source","12A"), (100,740,"heading","I/E.BUS - DAY"), (540,740,"source","12A"),
    (100,710,"action","MẸ chờ ở bến."), (250,670,"speaker","JOSÉ"),
    (160,650,"dialogue","Wait 12 phút nhé."),
], [
    (32,740,"source","13"), (100,740,"action","BẾN XE"), (540,740,"source","13"),
    (100,710,"action","Xe dừng."), (100,670,"heading","EXT. PIER - DAY"),
    (100,640,"action","The boat leaves."),
    (250,80,"speaker","HẠ (LỚN)"),
], [
    (275,820,"source","One-off header"), (160,740,"dialogue","Chờ nhé."),
    (250,710,"speaker","GUARD #1 (O.S.)"), (160,690,"dialogue","All clear."),
    (250,650,"inline_dialogue","TÚ (TEXT): Hẹn lúc 10:30."),
]], encoding="mixed")))
`],{cwd:"../backend"});
 await box.locator('input[accept=".pdf"]').setInputFiles({name:"mixed.pdf",mimeType:"application/pdf",buffer});
 await box.getByRole("checkbox").check();
 await box.getByRole("button",{name:"Phân tích cấu trúc"}).click();
 const panel=box.locator("[data-pdf-review]");
 const expected=[["12A","source"],["I/E.BUS - DAY","heading"],["12A","source"],
   ["MẸ chờ ở bến.","action"],["JOSÉ","speaker"],["Wait 12 phút nhé.","dialogue"]];
 for(const writing of width===1440?["en","vi"]:["vi"]){
  const select=panel.getByLabel(/Ngôn ngữ sáng tác|Writing language/);
  await select.selectOption(writing);
  for(const ui of ["en","vi"]){
   // The modal makes the workspace picker inert. Trigger the same provider change in place.
   await page.locator("#ui-language").selectOption(ui,{force:true});
   const en=ui==="en";
   assert.equal(await panel.getByLabel(en?"Writing language":"Ngôn ngữ sáng tác").inputValue(),writing);
   const draft=panel.getByRole("button",{name:en?"Read draft":"Đọc bản tạm",exact:true});
   const final=panel.getByRole("button",{name:en?"Preview import":"Xem bản sẽ nhập",exact:true});
   const save=box.getByRole("button",{name:/Confirm and create project|Xác nhận & tạo dự án/});
   assert.equal(await draft.count(),1,"Read scenes with unresolved warnings");
   await draft.press("Enter");
   assert.equal(await save.count(),0);
   assert.equal(await final.count(),0);
   assert.equal(await panel.locator(".pdf-blocks h3:focus").count(),1);
   await panel.locator('[data-pdf-block="1"]').press("Enter");
   assert.equal(await panel.getByLabel(en?"Edit line":"Sửa dòng").inputValue(),"Wait 12 phút nhé.");
   assert.equal(await panel.locator("h3:focus").count(),1);
   await draft.press("Enter");
   await panel.getByRole("button",{name:en?"Next scene":"Cảnh sau",exact:true}).press("Enter");
   assert.match(await panel.locator(".pdf-blocks h3").innerText(),/EXT. PIER/);
   const summary=panel.locator(".pdf-source > summary");
   await summary.press("Enter");
   await panel.locator(".pdf-source").getByRole("button").press("Enter");
   assert.equal(await panel.getByLabel(en?"Go to scene":"Đến cảnh",{exact:true}).inputValue(),"0");
   await summary.press("Enter");
   await draft.press("Enter");
   assert.match(await panel.locator(".pdf-blocks h3").innerText(),/EXT. PIER/);
   await panel.getByRole("button",{name:en?"Edit structure":"Sửa cấu trúc",exact:true}).press("Enter");
   await panel.getByLabel(en?"Go to page":"Đến trang",{exact:true}).selectOption("1");
   await summary.press("Enter");
   const codes=panel.getByRole("checkbox",{name:/Matched scene codes|Mã cảnh đã khớp/});
   assert.match(await summary.innerText(),/\b4\b/);
   await codes.press("Space");
   assert.ok(await codes.isChecked());
   assert.ok(await final.isDisabled());
   await panel.getByRole("button",{name:en?"Undo":"Hoàn tác"}).press("Enter");
   assert.ok(!await codes.isChecked());
   await summary.press("Enter");
   assert.equal(await panel.locator("[data-pdf-line]").count(),7);
   for(const [i,[text,role]] of expected.entries()){
    await panel.locator('[data-pdf-line="'+(i+1)+'"]').click();
    assert.equal(await panel.getByLabel(en?"Edit line":"Sửa dòng").inputValue(),text);
    assert.equal(await panel.getByLabel(en?"Role":"Vai trò").inputValue(),role);
   }
   assert.equal(await panel.getByLabel(en?"Speaker":"Người nói",{exact:true}).inputValue(),"JOSÉ");
   // Two headings and two numbered rows, but one pair is at the wrong position.
   const jump=panel.getByRole("button",{name:en?"Check unmatched scene code · Page 2":"Xem mã cảnh chưa khớp · Trang 2"});
   await jump.press("Enter");
   assert.equal(await panel.locator("h3:focus").count(),1);
   assert.equal(await panel.getByLabel(en?"Edit line":"Sửa dòng").inputValue(),"BẾN XE");
   assert.ok(await box.evaluate(d=>d.scrollWidth<=d.clientWidth+1));
   await panel.getByLabel(en?"Role":"Vai trò").selectOption("heading");
   assert.equal(await jump.count(),0);
   assert.ok(await panel.getByRole("button",{name:en?"Preview import":"Xem bản sẽ nhập"}).isDisabled());
   await panel.getByRole("button",{name:en?"Undo":"Hoàn tác"}).click();
   assert.equal(await jump.count(),1);
   const go=panel.getByLabel(en?"Go to page":"Đến trang",{exact:true});
   const role=panel.getByLabel(en?"Role":"Vai trò");
   const who=panel.getByLabel(en?"Speaker":"Người nói",{exact:true});
   const undo=()=>panel.getByRole("button",{name:en?"Undo":"Hoàn tác"}).press("Enter");
   const line=n=>panel.locator('[data-pdf-line="'+n+'"]').press("Enter");
   await go.selectOption("3");
   assert.equal(await role.inputValue(),"speaker");
   await role.selectOption("source");
   await line(15);
   assert.equal(await who.inputValue(),"HẠ (LỚN)");
   await undo();
   assert.equal(await who.inputValue(),"One-off header");
   await who.fill("HẠ");
   await line(14);
   await role.selectOption("source");
   await line(15);
   assert.equal(await who.inputValue(),"HẠ");
   await undo();
   await undo();
   await line(16);
   await role.selectOption("source");
   await line(17);
   assert.equal(await who.inputValue(),"");
   assert.match(await panel.getByRole("alert").innerText(),en?/Enter a speaker/:/Nhập tên người nói/);
   await undo();
   assert.equal(await who.inputValue(),"GUARD #1 (O.S.)");
   await line(18);
   assert.equal(await role.inputValue(),"inline_dialogue");
   assert.equal(await who.inputValue(),"TÚ (TEXT)");
   assert.ok(await box.evaluate(d=>d.scrollWidth<=d.clientWidth+1));
   await go.selectOption("1");
  }
 }
}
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
   const layers=process.env.PDF_CASES+"/layers/";
   await file.setInputFiles(layers+"image.pdf");
   await box.getByRole("alert").filter({hasText:/Trang 2.*ảnh/}).waitFor();
   assert.equal(await box.locator("[data-pdf-preview]").count(),0);
   await page.locator("#ui-language").selectOption("en",{force:true});
   await file.setInputFiles(layers+"hidden.pdf");
   await box.getByRole("alert").filter({hasText:/Page 2.*invisible/}).waitFor();
   await checkRotation(page,box);
   await file.setInputFiles(layers+"mixed.pdf");
   await box.getByRole("checkbox",{name:/images.*2/i}).waitFor();
   assert.equal(await box.getByRole("alert").count(),0);
   assert.ok(!await box.getByRole("checkbox").isChecked());
   assert.ok(await box.getByRole("button",{name:"Analyze structure"}).isDisabled());
   await box.getByLabel("Compare page").selectOption("2");
   assert.match(await box.locator("pre").innerText(),/The ferry docks/);
   await page.locator("#ui-language").selectOption("vi",{force:true});
   await box.getByRole("checkbox",{name:/ảnh.*2/}).check();
   await box.getByRole("button",{name:"Quay lại chọn tệp"}).click();
   await file.setInputFiles(process.env.PDF_CASES+"/mixed-split0-aside0-gap0.pdf");
   const comparison=box.locator("details").filter({hasText:"MEÏ"});
   assert.equal(await comparison.locator("summary").innerText(),"So sánh · MẸ");
   await comparison.locator("summary").press("Enter");
   await comparison.getByRole("button",{name:/Giữ Unicode/}).click();
   assert.match(await box.locator("pre").innerText(),/An xem ĐÈN\.\nMEÏ\nAn ơi,/);
   await comparison.getByRole("button",{name:/Đọc theo VNI/}).click();
   assert.match(await box.locator("pre").innerText(),/\nMẸ\n/);
   const undo=box.getByRole("button",{name:"Hoàn tác"});
   await undo.click();
   assert.match(await box.locator("pre").innerText(),/\nMEÏ\n/);
   await undo.click();
   assert.match(await box.locator("pre").innerText(),/\nMẸ\n/);
   await box.getByRole("button",{name:"Quay lại chọn tệp"}).click();
   await file.setInputFiles(process.env.PDF_CASES+"/vni-split0-aside0-gap0.pdf");
   await box.locator("[data-pdf-preview]").waitFor();
   assert.ok(!await box.getByRole("checkbox").isChecked());
   assert.match(await box.innerText(),/An xem ĐÈN/);
   await page.keyboard.press("Tab");
   assert.ok(await box.evaluate(d=>d.contains(document.activeElement)&&document.activeElement.matches(":focus-visible")));
   assert.ok(await box.evaluate(d=>d.scrollWidth<=d.clientWidth+1));
   const detail=box.locator("details").first();
   if(!await detail.evaluate(d=>d.open)) await detail.locator("summary").press("Enter");
   await detail.getByRole("button",{name:/Giữ Unicode/}).press("Enter");
   async function keepEdits(action){
    let warning;
    page.once("dialog",async d=>{warning=d.type();await d.dismiss();});
    await action();
    await box.waitFor({state:"visible",timeout:1500});
    assert.equal(warning,"confirm","PDF edits need confirmation before leaving");
   }
   const escape=()=>page.keyboard.press("Escape");
   const back=()=>box.getByRole("button",{name:"Quay lại PDF"}).click();
   await keepEdits(()=>box.getByRole("button",{name:"Quay lại chọn tệp"}).click());
   await keepEdits(escape);
   await box.getByRole("button",{name:"Hoàn tác"}).press("Enter");
   assert.match(await box.locator("pre").innerText(),/An xem ĐÈN/);
   await box.getByRole("checkbox").press("Space");
   await box.getByRole("button",{name:"Phân tích cấu trúc"}).press("Enter");
   await box.locator("[data-pdf-review]").waitFor();
   const edit=box.getByLabel("Sửa dòng");
   await edit.fill("NỘI. KHO");
   for(const ime of [{isComposing:true},{keyCode:229}]){
    await edit.dispatchEvent("keydown",{key:"Escape",...ime});
    assert.equal(await edit.inputValue(),"NỘI. KHO");
   }
   await keepEdits(escape);
   await keepEdits(()=>box.getByRole("button",{name:"Hủy",exact:true}).click());
   await keepEdits(back);
   assert.equal(await edit.inputValue(),"NỘI. KHO");
   await box.getByRole("button",{name:"Hoàn tác"}).press("Enter");
   assert.equal(await edit.inputValue(),"INT. KHO - DAY");
   assert.ok(await box.evaluate(d=>d.scrollWidth<=d.clientWidth+1));
   assert.deepEqual(writes,[]);
   const title=box.getByLabel("Tên phim");
   const original=await title.inputValue();
   await title.fill("Phim mới");
   await keepEdits(back);
   await title.fill(original);
   const language=box.getByLabel("Ngôn ngữ sáng tác");
   await language.selectOption("en");
   await title.click();
   await keepEdits(escape);
   await language.selectOption("vi");
   await box.getByLabel("Đến trang",{exact:true}).selectOption("1");
   await box.getByLabel("Đến cảnh",{exact:true}).selectOption("0");
   await box.locator("[data-pdf-line='4']").press("Enter");
   assert.equal(await edit.inputValue(),"An ơi,");
   assert.equal(await box.getByLabel("Người nói",{exact:true}).inputValue(),"MẸ");
   const cdp=await page.context().newCDPSession(page);
   await edit.focus();
   await cdp.send("Input.imeSetComposition",{text:"á",selectionStart:1,selectionEnd:1});
   await cdp.send("Input.insertText",{text:"á"});
   assert.ok((await edit.inputValue()).includes("á"));
   for(let n=0;n<5 && await box.getByRole("button",{name:"Hoàn tác"}).count();n++)
     await box.getByRole("button",{name:"Hoàn tác"}).press("Enter");
   assert.ok(await box.getByRole("button",{name:"Xem bản sẽ nhập"}).isEnabled());
   await box.getByRole("button",{name:"Đọc bản tạm"}).press("Enter");
   assert.equal(await box.getByRole("button",{name:"Xác nhận & tạo dự án"}).count(),0);
   await box.getByRole("button",{name:"Sửa cấu trúc"}).press("Enter");
   await box.getByRole("button",{name:"Xem bản sẽ nhập"}).press("Enter");
   assert.equal(await box.getByRole("button",{name:"Xác nhận & tạo dự án"}).count(),1);
   await box.locator("[data-pdf-block='1']").press("Enter");
   assert.equal(await box.getByRole("button",{name:"Xác nhận & tạo dự án"}).count(),0);
   assert.equal(await edit.inputValue(),"An ơi,");
   assert.ok(await box.evaluate(d=>d.scrollWidth<=d.clientWidth+1));
   assert.deepEqual(writes,[]);
   page.once("dialog",async d=>{errors.push(d.type());await d.dismiss();});
   await escape();
   await box.waitFor({state:"hidden"});
   assert.ok(await trigger.evaluate(n=>document.activeElement===n));
   await trigger.press("Enter");
   await checkApproveNext(page,box);
   await trigger.press("Enter");
   await checkColumns(page,box);
   await trigger.press("Enter");
   await checkOpening(page,box);
   await trigger.press("Enter");
   await checkTurnPair(page,box);
   await trigger.press("Enter");
   await checkPrintedPairs(box);
   await checkLayout(page,box);
   await trigger.press("Enter");
   await checkPrintedRoles(page,box);
   await trigger.press("Enter");
   await languages(page,box,width);
   assert.deepEqual(writes,[]);
   assert.deepEqual(errors,[]);
   console.log("PASS PDF",width);
   await t.close();
  }
 } finally {await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
