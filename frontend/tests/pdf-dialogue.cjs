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

// Keep the same dialogue when the second sheet is wider, centred or scaled.
function resizeTurn(cue,reply,{shift=0,scale=1,who="AN",mark="(TIẾP)",cut="EXT. PARK",gap=false}={}) {
  const page=(number,width,items)=>({number,width,lines:items.map(l=>({...l,page:number}))});
  const at=(x,s)=>line(x*scale+shift,s);
  return analyzePdf([
    page(1,595,[line(100,"INT. HOME"),line(250,who),line(160,"Wait"),line(250,mark)]),
    ...(gap?[page(2,595,[])]:[]),
    page(gap?3:2,842,[at(250,cue),{...reply,x:reply.x*scale+shift},at(100,cut),
      at(250,"BÌNH"),at(160,"OK."),at(100,"A bell rings.")]),
  ]);
}
for(const [name,more,suffix] of [["AN","(TIẾP)","(TIẾP)"],["O'NEIL (V.O.)","(MORE)","(CONT’D)"]]){
  for(const [shift,scale] of [[0,1],[123,1],[0,842/595]]){
    const parsed=resizeTurn(name+" "+suffix,line(160,"here."),{shift,scale,who:name,mark:more});
    assert.deepEqual(parsed.turns.map(t=>[t.speaker,t.lines]),[[name,[2,5]],["BÌNH",[8]]]);
    assert.deepEqual(parsed.scenes.map(s=>s.heading),[0,6]);
    assert.equal(parsed.lines[4].role,"continuation");
    assert.equal(parsed.lines[9].role,"action");
    assert.equal(parsed.turns[0].review,false);
  }
}
const uncut=resizeTurn("AN (TIẾP)",line(160,"here."),{cut:"Rain falls."});
assert.deepEqual(uncut.turns.map(t=>[t.speaker,t.lines]),[["AN",[2,5]],["BÌNH",[8]]]);
assert.equal(uncut.lines[6].role,"action");
// A gutter exactly at 14.5% still rounds to column 15 on an unchanged sheet.
const gutter=analyze([line(87,"INT. HOME"),line(183,"A NOTE"),line(150,"Rain falls.")]);
assert.deepEqual(gutter.lines.map(l=>l.role),["heading","action","action"]);
for(const [cue,reply,options] of [
  ["BÌNH (TIẾP)",line(160,"No.")],["AN (O.S.) (TIẾP)",line(160,"No.")],
  ["AN (LỚN) (TIẾP)",line(160,"No.")],["AN (TIẾP)",line(100,"A door opens.")],
  ["AN (TIẾP)",line(100,"EXT. STREET")],["AN (TIẾP)",line(160,"No.",["columns"])],
  ["AN (TIẾP)",line(160,"CUT TO:")],
  ["AN (TIẾP)",line(160,"No."),{gap:true}],
  ["AN (TIẾP)",{...line(160,"No."),numbered:true}],
]){
  const parsed=resizeTurn(cue,reply,options);
  assert.deepEqual(parsed.turns[0].lines,[2]);
  assert.ok(parsed.lines[4].review && parsed.lines[5].review);
}
const uncertain=analyze([start,speaker("AN"),say("Con về")],[say("rồi.")]);
assert.equal(uncertain.turns[0].review,true);
assert.deepEqual(uncertain.turns[0].lines,[2,3]);

// The cue is the final body line. No words have been spoken before the break.
function opening(cue,reply,{bottom=720,top=90,width=600,height=800,between=[],rest=[],missing=false}={}) {
  const sheet=(number,items)=>({number,width:number===1?600:width,height:number===1?800:height,
    needsInspection:number===2 && missing,lines:items.map(l=>({...l,page:number}))});
  return analyzePdf([sheet(1,[{...start,y:90},{...cue,y:bottom}]),
    sheet(2,[...between,{...reply,y:top},...rest])]);
}
const header=line(260,"Revision 2",[],"running");
for (const [name,text] of [["HẠ (LỚN)","Mình đi đâu?"],["DRIVER","Last stop."]]) {
  const parsed=opening(speaker(name),say(text),{between:[header]});
  assert.deepEqual(parsed.turns,[{speaker:name,cue:1,lines:[3],review:false}]);
  assert.deepEqual(parsed.lines.slice(1).map(l=>[l.role,l.review]),
    [["speaker",false],["source",false],["dialogue",false]]);
}
for (const [cue,reply,options] of [
  [speaker("AN"),say("Ngoại. Đợi con với!")],[speaker("AN"),say("MAI: Hello.")],
  [speaker("AN"),say("OTHER")],[speaker("An"),say("Hello.")],
  [speaker("AN (TIẾP)"),say("Hello.")],[line(235,"AN",["encoding"]),say("Hello.")],
  [speaker("AN"),line(154,"Hello.",["encoding"])],[speaker("AN"),line(212,"Hello.")],
  [line(512,"FINAL"),say("Smoke rises.")],
  ...[{bottom:410},{top:300},{width:660},{height:820},{missing:true},
     {between:[line(210,"(khẽ)")]},{between:[line(42,"11",[],"sceneCode")]},
     {rest:[line(154,"Goodbye.",["encoding"])]}].map(o=>[speaker("AN"),say("Hello."),o]),
]) {
  const parsed=opening(cue,reply,options);
  assert.equal(parsed.turns[0].review,true);
  assert.ok(parsed.lines[1].review && parsed.lines.find(l=>l.source.page===2 && l.source.hint==="body").review);
}
const splitName=opening(speaker("AN"),say("Hello."),{rest:[action("Rain."),action("AN: Wait.")]});
assert.equal(splitName.lines.at(-1).role,"action","A split cue is not new evidence for an inline speaker");
const later=opening(speaker("AN"),say("Hello."),{rest:[action("Rain."),speaker("AN (CONT'D)"),say("Wait.")]});
assert.deepEqual(later.turns.map(t=>t.review),[false,true]);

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

// Equal counts can hide both a false cut and a missed one. Check the exact positions.
const address=analyze([action("FADE IN:"),start,action("ĐÈN BẬT"),speaker("MẸ"),
  say("Ngoại. Đợi con với!"),say("Con về rồi."),start,action("Mưa rơi.")]);
assert.deepEqual(address.scenes.map(s=>s.heading),[1,6]);
assert.deepEqual(address.turns.map(t=>[t.speaker,t.lines]),[["MẸ",[4,5]]]);
assert.equal(address.lines[2].role,"action");
assert.equal(address.lines[0].role,"transition");
const quoted=analyze([start,speaker("MIA"),line(190,"(reading)"),say("INT. A room."),
  say("Go on."),say("EXT. The park."),start]);
assert.deepEqual(quoted.scenes.map(s=>s.heading),[0,6]);
assert.deepEqual(quoted.turns[0].lines,[3,4,5]);
const coded=analyze([start,speaker("MIA"),say("Wait."),
  {...say("INT. HALL"),numbered:true},action("Doors open.")]);
assert.deepEqual(coded.scenes.map(s=>s.heading),[0,3]);
assert.deepEqual(coded.turns[0].lines,[2]);
const repeat=analyze([start,speaker("MẸ"),say("Ngoại. Con đây."),say("Ngoại. Mở cửa đi.")]);
assert.equal(repeat.scenes.length,1);
assert.deepEqual(repeat.turns[0].lines,[2,3]);
// A single outlying opening heading must not shift the body of later scenes.
const margins=analyze([line(36,"EXT. PARK"),action("Rain."),start,action("Smoke."),start,
  speaker("MIA"),say("Hi."),action("A door opens.")]);
assert.deepEqual(margins.lines.slice(-3).map(l=>l.role),["speaker","dialogue","action"]);
// Small differences within the same rounded column must not turn an action into a reply.
const aligned=analyze([line(76.5,"INT. HOUSE"),speaker("MIA"),say("Hi."),line(98,"A door opens.")]);
assert.equal(aligned.lines.at(-1).role,"action");
const indented=analyze([start,speaker("LAN"),line(196,"Ngoại. Chờ con."),say("Con về rồi.")]);
assert.deepEqual(indented.turns.map(t=>[t.speaker,t.lines]),[["LAN",[2,3]]]);

const older=analyze([start,speaker("HẠ (LỚN)")],
  [line(280,"Revision 2",[],"running"),line(190,"(khẽ)"),say("Đến giờ rồi."),
    speaker("GUARD #1 (O.S.)"),say("Ready."),speaker("HẠ"),say("Đi.")]);
assert.deepEqual(older.turns.map(t=>[t.speaker,t.lines]),[
  ["HẠ (LỚN)",[4]],["GUARD #1 (O.S.)",[6]],["HẠ",[8]]]);
assert.equal(older.lines[3].role,"aside");
assert.ok(older.turns[0].review);
for(const cue of ["AN (TEXT)","AN (TEXT/ VO)","AN (TEXT CHO BÌNH)","AN (LỚN) (V.O)","BẢO #2"]){
  assert.equal(analyze([start,speaker(cue),say("A: B.")]).turns[0].speaker,cue);
  assert.equal(analyze([start,action(cue),action("Mưa.")]).turns.length,0);
}
const silent=analyze([start,action("MONTAGE: Đường vắng."),speaker("LAN (LỚN)"),action("Mưa.")]);
assert.equal(silent.turns.length,0);
assert.equal(silent.lines[2].review,true);
const tiep=analyze([start,speaker("LAN (LỚN)"),say("Một"),speaker("(MORE)")],
  [speaker("LAN (LỚN) (TIẾP)"),say("hai."),action("Đèn tắt."),speaker("LAN (TIẾP)"),say("Ba.")]);
assert.deepEqual(tiep.turns.map(t=>[t.speaker,t.lines]),[["LAN (LỚN)",[2,5]],["LAN",[8]]]);
assert.equal(tiep.lines[4].role,"continuation");
assert.ok(tiep.turns[1].review);
const inline=analyze([start,speaker("AN"),say("Wait."),action("An sits."),
  action("AN: Time: 10."),speaker("TÚ (TEXT): Đi thôi."),action("GHI CHÚ: Tối.")]);
assert.deepEqual(inline.turns.map(t=>[t.speaker,t.lines]),[["AN",[2]],["AN",[4]],["TÚ (TEXT)",[5]]]);
assert.equal(inline.lines[4].role,"inline_dialogue");
assert.equal(inline.lines[6].role,"action");
assert.ok(inline.lines[6].review);
const plain=analyze([start,speaker("MAI"),say("Wait."),action("Đèn sáng."),action("Mai: 10:30.")]);
assert.equal(plain.turns.at(-1).speaker,"Mai");
assert.ok(plain.lines.at(-1).review);
const moreVi=analyze([start,speaker("AN"),line(190,"(tiếp)"),say("Một"),speaker("(TIẾP)")],
  [speaker("AN (TIẾP)"),say("hai.")]);
assert.equal(moreVi.lines[2].role,"aside");
assert.equal(moreVi.lines[4].role,"continuation");
assert.deepEqual(moreVi.turns.map(t=>t.lines),[[3,6]]);
const unknown=analyze([start,action("Lan: Chờ đã.")]);
assert.equal(unknown.lines[1].review,true);
assert.equal(unknown.turns.length,0);

// A direction can be centered like a cue, or followed by an indented action.
for(const [role,labels] of [
  ["action",["MONTAGE","MONTAGE: The docks.","MONTAGE SEQUENCE","FLASHBACK","END FLASHBACK","OMITTED","HỒI TƯỞNG"]],
  ["transition",["CUT TO:","CUT TO BLACK","FADE IN ON A ROAD","CẮT SANG","CẮT SANG: SẢNH","CẮT SANG NHÀ","CẮT  SANG:"]],
]){
  for(const label of labels){
    const marked=analyze([start,speaker(label),say("Lights dim."),start,action("Mưa.")]);
    assert.deepEqual(marked.lines.map(l=>l.role),["heading",role,"action","heading","action"],label);
    assert.equal(marked.turns.length,0);
    assert.equal(analyze([start,speaker("LINH"),say(label),action("Rain.")]).turns.length,0,label);
  }
}
// Check standalone transitions at the right edge and similar speech or captions.
for(const [heading,reply] of [[start,"Đợi đã."],[action("INT. ROOM - NIGHT"),"Wait."]]){
  for(const text of ["FADE INTO:","SMASHCUT TO:"]){
    const right=line(456,text);
    const cut=analyze([start,action(reply),right,heading,action(reply)]);
    assert.deepEqual([cut.lines[2].role,cut.lines[2].review],["transition",false],text);
    assert.equal(cut.scenes.length,2);
    assert.equal(cut.turns.length,0);
    const spoken=analyze([heading,speaker("MAI"),say(reply),say(text),heading]);
    assert.equal(spoken.lines[3].role,"dialogue");
    assert.deepEqual(spoken.turns[0].lines,[2,3]);
    for(const other of [speaker(text),line(456,text+" "+reply),line(456,text.slice(0,-1)),
      line(456,text,["encoding"])]){
      assert.ok(analyze([start,other,heading]).lines[1].review,text);
    }
    assert.ok(analyze([start,right,action(reply)]).lines[1].review);
    assert.ok(analyze([start,right],[heading]).lines[1].review);
    assert.ok(analyze([start,right,line(90,heading.text,["overlap"])]).lines[1].review);
  }
}
const literal=analyze([start,speaker("MAI"),say("Cut to the chase."),say("Cắt sang bên trái đi."),
  line(190,"(khẽ hơn)"),say("Please."),speaker("FLASHBACK: HOME"),say("Rain.")]);
assert.deepEqual(literal.turns.map(t=>[t.speaker,t.lines]),[["MAI",[2,3,5]]]);
assert.equal(literal.lines[4].role,"aside");
assert.equal(literal.lines[6].role,"action");
assert.equal(analyze([start,speaker("CUT TONY"),say("Hi.")]).turns[0].speaker,"CUT TONY");
for(const cue of ["CUT TO the street","Cắt sang căn bếp","FADE IN on a studio","MONTAGE OF the city"]){
  assert.equal(analyze([start,speaker(cue),say("A door opens.")]).turns.length,0,cue);
}
// Shouting in the dialogue column must not silently end the turn.
for(const text of ["CẮT SANG BÊN TRÁI ĐI!","CUT TO THE CHASE!","CUT TO WHAT?"]){
  const shout=analyze([start,speaker("MAI"),say(text),say("Này."),say(text),say("CUT TO: RAIN!")]);
  assert.deepEqual(shout.turns.map(t=>[t.speaker,t.lines]),[["MAI",[2,3,4]]],text);
  assert.equal(shout.lines[5].role,"transition");
  assert.equal(analyze([start,speaker(text),say("Rain.")]).turns.length,0);
}

// Only a standalone uppercase label immediately followed by a clear reply.
for(const text of ["AN (cười)","ALEX (laughs)","AN (TRẺ","ALEX ()","AN (TRẺ) extra",
  "1 (YOUNG)","(laughs)","AN (TRẺ): Đi nhé.","ALEX (YOUNG): Wait.","MONTAGE (NIGHT)"]){
  const result=analyze([start,speaker(text),say("Wait.")]);
  assert.equal(result.turns.length,0,text);
}
const young=speaker("AN (TRẺ)");
for(const group of [
  [start,action("AN (TRẺ)"),say("Đi thôi.")],
  [start,young,start,say("Đi thôi.")],
  [start,young,action("An mở cửa.")],
  [start,young,line(205,"Đi thôi.")],
  [start,young,{...say("Wait."),gap:40}],
  [start,young,say("(cười)"),say("Đi thôi.")],
  [start,young,line(154,"Wait.",["columns"])],
  [start,{...young,issues:["encoding"]},say("Wait.")],
  [start,young,say("CẮT SANG: SÂN")],
  [start,young,say("MAI: Chờ nhé.")],
  [start,young,say("DOOR OPENS")],
  [young,say("Wait.")],
]){
  assert.equal(analyze(group).turns.length,0);
}
assert.equal(analyze([start,young],[say("Wait.")]).turns.length,0);
for(const text of ["(cười)","(laughs)"]){
  const separate=analyze([start,speaker("AN"),line(190,text),say("Right.")]);
  assert.equal(separate.lines[2].role,"aside");
  assert.equal(separate.turns[0].speaker,"AN");
}
