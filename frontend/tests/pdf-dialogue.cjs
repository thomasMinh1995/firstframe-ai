const assert=require("node:assert/strict");
const {scenePrefix}=require("../app/screenplayImport/pdfLayout.ts");
const {analyzePdf}=require("../app/screenplayImport/pdfDialogue.ts");
function line(x,text,issues=[],hint="body"){
  return {x,text,heading:scenePrefix.test(text),issues,hint,height:12,right:x+text.length*6,gap:15};
}
const action=s=>line(90,s), speaker=s=>line(235,s), say=s=>line(154,s);
const start=action("NỘI. NHÀ - TỐI");
function analyze(...groups){
  return analyzePdf(groups.map((rows,i)=>({number:i+1,width:600,height:800,needsInspection:!rows.length,
    lines:rows.map((row,j)=>({...row,page:i+1,y:90+j*15,ids:[(i+1)+":"+j]}))})));
}
const script=analyze([start,action("MỘT CÁNH CỬA"),action("Minh bước vào."),
  speaker("MẸ (V.O.)"),line(200,"(khẽ)"),say("Con về"),say("rồi à?"),
  speaker("MINH"),say("Vâng."),action("Minh đóng cửa."),action("EXT. YARD - NIGHT")]);
assert.equal(script.scenes.length,2);
assert.equal(script.turns.length,2);
assert.deepEqual(script.turns.map(t=>t.speaker),["MẸ (V.O.)","MINH"]);
assert.deepEqual(script.turns[0].lines,[5,6]);
assert.deepEqual(script.lines.map(l=>l.role),[
  "heading","action","action","speaker","aside","dialogue","dialogue","speaker","dialogue","action","heading"]);
assert.equal(script.turns[0].review,false);
const cross=analyze([start,speaker("AN"),say("Con về"),speaker("(MORE)")],
  [line(500,"2.",[],"pageNumber"),speaker("AN (CONT'D)"),say("rồi.")]);
assert.equal(cross.turns.length,1);
assert.equal(cross.turns[0].speaker,"AN");
assert.deepEqual(cross.turns[0].lines,[2,6]);
assert.equal(cross.lines[5].role,"continuation");
const uncertain=analyze([start,speaker("AN"),say("Con về")],[say("rồi.")]);
assert.equal(uncertain.turns[0].review,true);
assert.deepEqual(uncertain.turns[0].lines,[2,3]);
const change=analyze([start,speaker("AN"),say("Này."),speaker("(MORE)")],
  [speaker("BÌNH (CONT'D)"),say("Gì?")]);
assert.equal(change.turns.length,2);
assert.equal(change.turns[1].review,true);
const boundary=analyze([start,speaker("AN"),say("Này.")],[start,say("Đợi đã.")]);
assert.equal(boundary.turns.length,1);
assert.equal(boundary.lines.at(-1).review,true);
assert.equal(analyze([start,speaker("AN")]).lines.at(-1).review,true);
assert.equal(analyze([start,speaker("An"),say("Xin chào.")]).turns[0].review,true);
assert.equal(analyze([start,speaker("CUT TO:"),action("Đường phố.")]).turns.length,0);
assert.equal(analyze([start,line(230,"HAI",["columns"]),say("Hi")]).turns.length,0);
assert.equal(analyze([start,speaker("AN"),say("Hi")],[],[say("Hi")]).turns[0].lines.length,1);
assert.equal(analyze([start,action("Không có thoại.")]).turns.length,0);
assert.equal(analyze([action("Mưa rơi.")]).lines[0].review,true);
assert.equal(analyze([line(75,"1",["margin"],"sceneCode"),action("PHỐ")]).lines[1].review,true);
console.log("PASS PDF dialogue attribution, asides, transitions, ambiguous speakers and page breaks");

const resume=analyze([start,speaker("AN"),say("Một."),action("An dừng lại."),
  speaker("AN (CONT'D)"),say("Hai.")]);
assert.equal(resume.turns.length,2);
assert.equal(resume.turns[1].review,false);
assert.equal(analyze([start,speaker("AN"),say("Một."),start,
  speaker("AN (CONT'D)"),say("Hai.")]).turns[1].review,true);
assert.equal(analyze([start,speaker("AN"),say("Một."),speaker("AN (CONT'D)"),
  say("Hai.")]).turns[1].review,true);
assert.equal(analyze([start,speaker("AN"),line(150,"(khẽ)"),action("Dừng.")]).turns.length,0);

const known=[start,speaker("AN"),say("Này."),speaker("MAI"),say("Ơi."),
  speaker("AN"),say("Đi thôi."),speaker("An"),say("Đi nhé.")];
const match=analyze(known);
assert.equal(match.turns.at(-1).speaker,"An");
assert.equal(match.turns.at(-1).review,false);
assert.equal(analyze([...known.slice(0,-2),line(275,"An"),say("Ừ.")]).turns.at(-1).review,true);
assert.equal(analyze([start,speaker("AN"),say("Hi"),speaker("An"),say("Hi")]).turns.at(-1).review,true);
