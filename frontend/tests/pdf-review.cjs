const assert=require("node:assert/strict");
const {previewPdf}=require(process.argv[2]+"/screenplayImport/pdfReview.js");
const data=require("../../tests/pdf-contract.json");
const rows=data.raw_text.split("\n").map((text,i)=>({
  raw:text,text:i===2?"Lên rồi!":text,page:i===2?2:1,role:data.segments[i].role,review:false
}));
const preview=list=>previewPdf(list,data.title,data.language,data.request_id);
assert.deepEqual(preview(rows).request,data);
assert.ok(!preview(rows.slice(0,2)).request);
assert.ok(!preview(rows.map(r=>({...r,review:true}))).request);
const extra={page:2,role:"dialogue",raw:"Mau!",text:"Mau!",join:true};
const joined=preview([...rows,extra]).request;
assert.equal(joined.reviewed.scenes[0].blocks[0].text,"Lên rồi!\nMau!");
assert.deepEqual(joined.page_ends,[2,4]);
const aside={...extra,role:"action",text:"(cười)",join:false};
const result=preview([...rows.slice(0,2),aside,rows[2]]).request;
assert.deepEqual(result.reviewed.scenes[0].blocks.map(b=>b.kind),["action","dialogue"]);
assert.equal(result.reviewed.scenes[0].blocks[1].speaker,"MẸ");
assert.equal(result.decisions[0].keep_source_only,true);
assert.ok(!preview([...rows,rows[0],extra]).request);

// The parser keeps a single turn across parentheticals. The preview must not
// forget the cue on the second piece of dialogue or cross a newly added scene.
const continuation=[...rows.map(r=>({...r,turn:1})),
  {...aside,turn:1,aside:true},{...extra,turn:1,join:false}];
const second=preview(continuation);
assert.deepEqual(second.issues,[]);
assert.equal(second.request.reviewed.scenes[0].blocks[2].speaker,"MẸ");
assert.ok(!preview([...continuation.slice(0,-1),rows[0],continuation.at(-1)]).request);
assert.ok(!preview(continuation.map((r,i)=>i===3?{...r,aside:false}:r)).request);
const {pdfRows}=require(process.argv[2]+"/screenplayImport/pdfReview.js");
function blank(needsInspection) {
  return pdfRows([{number:1,width:600,needsInspection,lines:[
    {hint:"blank",page:1,text:"",issues:[]}
  ]}])[0];
}
assert.equal(blank(false).review,false);
assert.equal(blank(true).review,true);
assert.equal(preview([...rows, {...blank(false),page:2}]).request.segments.at(-1).role,"blank");

const {layoutPdf}=require(process.argv[2]+"/screenplayImport/pdfLayout.js");
const {readRegions}=require(process.argv[2]+"/screenplayImport/pdfVni.js");
const input=[{number:1,width:600,height:800,runs:["96B. NỘI.NHÀ","Mưa rơi."].map((text,i)=>({
  text,transform:[12,0,0,-12,100,120+i*24],font:"A",width:80,height:12,endOfLine:true,
}))}];
const numbered=pdfRows(layoutPdf(input,readRegions(input)));
assert.ok(numbered[0].review);
assert.equal(preview(numbered).request,null);
const approved=preview(numbered.map(r=>({...r,review:false}))).request;
assert.equal(approved.raw_text,"96B. NỘI.NHÀ\nMưa rơi.");
assert.deepEqual(approved.edits,[{line:1,text:"NỘI.NHÀ"}]);
assert.equal(approved.reviewed.scenes[0].heading,"NỘI.NHÀ");

// One coded row has no heading and another heading has no code. The totals still match.
const points=[
  ["INT. GATE",100,120],["Cửa mở.",100,140],
  ["12A",32,180],["SÂN GA",100,180],["12A",540,180],["Xe đi.",100,200],
  ["13",32,240],["INT. GATE",100,240],["13",540,240],["Đèn tắt.",100,260],
];
const pages=[{number:1,width:600,height:800,runs:points.map(([text,x,y])=>({
  text,transform:[12,0,0,-12,x,y],font:"A",width:text.length*6,height:12,endOfLine:true,
}))}];
const flagged=pdfRows(layoutPdf(pages,readRegions(pages)));
assert.deepEqual(flagged.flatMap((r,i)=>r.numbered?[i]:[]),[3,7]);
assert.deepEqual(preview(flagged).starts,[0,7]);
assert.equal(flagged[3].role,"action");
assert.equal(flagged[3].review,true);
assert.equal(flagged[9].review,false);
assert.equal(preview(flagged).request,null);
const fixed=flagged.map((r,i)=>({...r,role:i===3?"heading":r.role,review:false}));
const repaired=preview(fixed).request;
assert.deepEqual(repaired.reviewed.scenes.map(s=>s.heading),["INT. GATE","SÂN GA","INT. GATE"]);
assert.deepEqual(repaired.raw_text.split("\n"),points.map(([text])=>text));

// A revision must never become the speaker of a reply carried over to the next page.
const spreads=[
  [["Revision Blue 1",270,24],["INT. BUS - DAY",100,110],["The bus stops.",100,138],
    ["DRIVER",250,746],["1 of 2",34,780]],
  [["Revision Blue 2",270,24],["Last stop.",155,100],["DRIVER",250,746],["Last stop.",155,762],["2 of 2",34,780]],
].map((items,i)=>({number:i+1,width:600,height:800,runs:items.map(([text,x,y])=>({
  text,font:"A",transform:[12,0,0,-12,x,y],width:text.length*6,height:12,endOfLine:true,
}))}));
const across=pdfRows(layoutPdf(spreads,readRegions(spreads)));
assert.deepEqual(across.map(r=>r.role),["source","heading","action","speaker","source",
  "source","dialogue","speaker","dialogue","source"]);
assert.ok(across.filter(r=>r.role==="source").every(r=>r.review));
assert.equal(preview(across).request,null);
const confirmed=preview(across.map(r=>({...r,review:false}))).request;
assert.deepEqual(confirmed.page_ends,[5,10]);
assert.deepEqual(confirmed.raw_text.split("\n"),spreads.flatMap(p=>p.runs.map(r=>r.text)));
const reply={kind:"dialogue",speaker:"DRIVER",text:"Last stop."};
assert.deepEqual(confirmed.reviewed.scenes[0].blocks.slice(1),[reply,reply]);

// An action between the name and the first line is not a parenthetical.
const cut=preview([...rows.slice(0,2),{...aside,raw:"Rain.",text:"Rain."},rows[2]]);
assert.deepEqual(cut.issues,[1,3]);
assert.equal(cut.scenes[0].blocks[1].speaker,"");

const {changePdfRole,selectSourceGroup}=require(process.argv[2]+"/screenplayImport/pdfReview.js");
const run=(text,x,y)=>({text,font:"A",transform:[12,0,0,-12,x,y],width:text.length*6,height:12,endOfLine:true});
const pair=(first,second)=>[first,second].map((runs,i)=>({number:i+1,width:600,height:800,runs}));
// A continuation is a single turn even when source-only markers split its blocks.
for(const [name,more,suffix,first,last] of [
  ["AN","(TIẾP)","(TIẾP)","Chờ đến khi","nước rút nhé."],
  ["O'NEIL (V.O.)","(MORE)","(CONT'D)","By the time","the tide turned."],
]){
  const sheets=pair([run("INT. HOME",100,80),run(name,250,680),run(first,160,700),run(more,250,720)],
    [run(name+" "+suffix,250,80),run(last,160,100),run("EXT. PARK",100,180),
     run("GUARD #1 (O.S.)",250,200),run("OK.",160,220)]);
  for(const width of [600,840]){
    sheets[1].width=width;
    const review=pdfRows(layoutPdf(sheets,readRegions(sheets)));
    review[3].review=false;
    assert.equal(preview(review).request,null,"the repeated cue still needs review");
    assert.deepEqual(preview(review).issues,[4]);
    assert.equal(review[4].role,"source");
    review[4].review=false;
    const saved=preview(review).request;
    assert.deepEqual(saved.page_ends,[4,9]);
    assert.deepEqual(saved.raw_text.split("\n"),sheets.flatMap(p=>p.runs.map(r=>r.text)));
    assert.deepEqual(saved.reviewed.scenes.map(s=>s.blocks.map(b=>[b.speaker,b.text])),
      [[[name,first],[name,last]],[["GUARD #1 (O.S.)","OK."]]]);
  }
  // Without either marker the same printed column can look like action.
  // Approving the page counter must not silently accept that interpretation.
  const bare=pair(sheets[0].runs.slice(0,3),[run("2.",804,24),...sheets[1].runs.slice(1)]);
  bare[1].width=840;
  const unmarked=pdfRows(layoutPdf(bare,readRegions(bare)));
  const counters=preview(unmarked).groups.pageNumber;
  assert.deepEqual(counters,[3]);
  const grouped=preview(selectSourceGroup(unmarked,counters,true));
  assert.ok(grouped.issues.includes(4));
  assert.equal(grouped.request,null);
  // A parenthetical between a repeated cue and its reply leaves both uncertain.
  sheets[1].runs.splice(1,0,run("(softly)",180,90));
  const interrupted=pdfRows(layoutPdf(sheets,readRegions(sheets)));
  assert.ok(interrupted.slice(4,7).every(row=>row.review));
  assert.equal(interrupted[6].raw,last);
}
const before=pair([run("INT. HOME",90,100),run("AN (LỚN)",245,744)],
  [run("One-off header",270,25),run("Đợi nhé.",155,80),run("BÌNH",245,110),run("Ừ.",155,134)]);
const sheet=layoutPdf(before,readRegions(before)),bad=pdfRows(sheet);
const good=changePdfRole(sheet,bad,2,"source");
assert.equal(bad[2].role,"speaker");
assert.deepEqual(good.map(r=>r.role),["heading","speaker","source","dialogue","speaker","dialogue"]);
const accept=list=>preview(list.map(r=>({...r,review:false})));
assert.deepEqual(accept(good).scenes[0].blocks.map(b=>b.speaker),["AN (LỚN)","BÌNH"]);
assert.ok(accept(good).request);
const manual=bad.map((r,i)=>i===3?{...r,speaker:"Tên đã sửa"}:r);
assert.equal(accept(changePdfRole(sheet,manual,2,"source")).scenes[0].blocks[0].speaker,"Tên đã sửa");
assert.equal(preview(bad).scenes[0].blocks[1].speaker,"One-off header");
const missing=changePdfRole(sheet,good,4,"source");
assert.ok(accept(missing).issues.includes(5));
assert.equal(accept(missing).scenes[0].blocks.at(-1).speaker,"");
assert.equal(accept(missing).request,null);

const compact={page:1,role:"inline_dialogue",raw:"TÚ (TEXT): Hẹn lúc 10:30.",text:"TÚ (TEXT): Hẹn lúc 10:30."};
const single=accept([rows[0],compact]);
assert.equal(single.request.segments[1].role,"inline_dialogue");
assert.deepEqual(single.scenes[0].blocks,[{kind:"dialogue",speaker:"TÚ (TEXT)",text:"Hẹn lúc 10:30."}]);
assert.equal(single.request.raw_text.split("\n")[1],compact.raw);
const renamed=accept([rows[0],{...compact,speaker:"AN"}]).request;
assert.ok(renamed.decisions.some(d=>d.from===2 && d.speaker==="AN"));
for (const text of ["AN",": Lên!","AN:   "]) assert.deepEqual(accept([rows[0],{...compact,text}]).issues,[1]);
const noLeak=accept([rows[0],compact,{...rows[2],review:false}]);
assert.deepEqual(noLeak.issues,[2]);
const described=accept([...continuation.slice(0,-2),{...continuation.at(-2),text:"An đứng lên."},continuation.at(-1)]);
assert.deepEqual(described.issues,[4]);
const multiple=accept([...rows.slice(0,2),{...rows[2],speaker:"THU"},extra]);
assert.equal(multiple.scenes[0].blocks[0].speaker,"THU");
assert.equal(multiple.scenes[0].blocks.length,1);
const locked=bad.map((r,i)=>i===1?{...r,manualRole:true}:r);
assert.equal(changePdfRole(sheet,locked,2,"source")[1].role,"action");

// A direction can stay below a stranded cue. An intervening action breaks the link.
for(const [middle,expectedName] of [["(ngập ngừng)","AN (LỚN)"],["Rain.",""]]){
  const test=pair([...before[0].runs,run(middle,middle==="Rain."?90:190,762)],before[1].runs);
  const pages=layoutPdf(test,readRegions(test)),rows=pdfRows(pages);
  const fixed=accept(changePdfRole(pages,rows,3,"source"));
  assert.equal(fixed.scenes[0].blocks.find(b=>b.text==="Đợi nhé.").speaker,expectedName);
  assert.equal(fixed.issues.includes(4),!expectedName);
}

// A readable draft is independent from permission to submit it.
const orphan={...rows[0],role:"action",text:"Intro",raw:"Intro",review:true};
const draft=preview([orphan,...rows,{...extra,speaker:"",review:true}]);
assert.deepEqual(draft.blockers,[0,4]);
assert.deepEqual(draft.unassigned,[0]);
assert.equal(draft.scenes[0].blocks[0].speaker,"MẸ");
assert.equal(draft.request,null);
assert.deepEqual(preview([rows[0]]).blockers,[0]);
assert.equal(accept([...rows,{...blank(true),page:3}]).request,null);
assert.equal(accept([...rows,{...blank(false),page:2}]).request.page_ends[1],4);
assert.equal(accept([...rows,{...extra,raw:"Hi",text:"A\x01B"}]).request,null);
assert.equal(accept([rows[0],{...rows[1],text:"X".repeat(199)+" (TIẾP)"},rows[2]]).request,null);

const numberedRows=preview(flagged);
assert.deepEqual(numberedRows.groups.sceneCode,[6,8]);
assert.deepEqual(numberedRows.exceptions,[2,4]);
assert.deepEqual(numberedRows.blockers,[]);
const selected=selectSourceGroup(flagged,numberedRows.groups.sceneCode,true);
assert.deepEqual(preview(selected).issues,[2,3,4]);
assert.equal(preview(selected).request,null);
assert.deepEqual(preview(selectSourceGroup(selected,[6,8],false)).issues,numberedRows.issues);
const changedTitle=selected.map((r,i)=>i===7?{...r,role:"action",manualRole:true}:r);
assert.deepEqual(preview(changedTitle).groups.sceneCode,[]);
assert.deepEqual(preview(changedTitle).issues,[2,3,4,6,8]);

const sample=pair([run("12A",32,100),run("INT. SET",100,100),run("12A",540,100),
  run("Lights.",100,122),run("1 of 2",40,770)],[run("Rain.",100,150),run("2 of 2",40,770)]);
const groupLayout=layoutPdf(sample,readRegions(sample));
const margins=pdfRows(groupLayout),groups=preview(margins).groups;
assert.deepEqual(groups,{pageNumber:[4,6],sceneCode:[0,2]});
const both=selectSourceGroup(margins,[...groups.pageNumber,...groups.sceneCode],true);
const grouped=preview(both).request;
assert.deepEqual(grouped.decisions,[1,3,5,7].map(from=>({from,keep_source_only:true})));
assert.deepEqual(grouped.page_ends,[5,7]);
assert.equal(grouped.raw_text,margins.map(r=>r.raw).join("\n"));
assert.deepEqual(grouped.reviewed,accept(margins).request.reviewed);
assert.equal(preview(margins).request,null);
for(const issue of ["encoding","columns","overlap","orientation"]){
  const unsafe=structuredClone(groupLayout);
  unsafe[1].lines.at(-1).issues.push(issue);
  assert.deepEqual(preview(pdfRows(unsafe)).groups.pageNumber,[4]);
}
const mismatch=structuredClone(sample);
mismatch[0].runs[2].text="12B";
mismatch[1].runs.at(-1).text="2 of 9";
const manualCheck=preview(pdfRows(layoutPdf(mismatch,readRegions(mismatch))));
assert.deepEqual(manualCheck.groups,{pageNumber:[4],sceneCode:[]});
assert.deepEqual(manualCheck.exceptions,[0,2,6]);
assert.equal(preview(both.map((r,i)=>i===0?{...r,text:"42"}:r)).request,null);
assert.equal(preview(both.map((r,i)=>i===4?{...r,role:"dialogue"}:r)).request,null);

// A matching number inside the heading column may be a room number.
const interior=structuredClone(sample);
interior[0].runs[2].transform[4]=182;
const ambiguous=pdfRows(layoutPdf(interior,readRegions(interior)));
assert.deepEqual(preview(ambiguous).groups.sceneCode,[]);
const missingPage={...blank(true),page:3};
assert.ok(accept([...rows,{...missingPage,blankPage:true}]).request);
const accidental=selectSourceGroup([...rows,missingPage],[1,2,3],true);
assert.equal(preview(accidental).request,null);
const lengthy=Array.from({length:60},()=>({...extra,raw:"n",role:"source",text:"A".repeat(10000)}));
assert.equal(accept([...rows,...lengthy]).request,null);

// Two columns on page two need the reader's explicit decision, even after generic approval.
const sides=pair([run("INT. HALL",100,90),run("FLASHBACK",250,112),run("Rain.",155,130)],
  [run("TRÁI",100,100),run("RIGHT",370,100),run("CẮT SANG:",400,132),
   run("EXT. PARK",100,168),run("No one.",100,190)]);
const splitLayout=layoutPdf(sides,readRegions(sides)),splitRows=pdfRows(splitLayout);
const unchecked=accept(splitRows);
assert.deepEqual(unchecked.blockers,[3,4]);
assert.equal(unchecked.request,null);
assert.deepEqual(unchecked.blockers.map(i=>splitRows[i].page),[2,2]);
assert.equal(accept(selectSourceGroup(splitRows,[3,4],true)).request,null);
const ordered=splitRows.map((r,i)=>i===3 || i===4?{...r,orderChecked:true}:r);
const pendingRoles=preview(ordered);
assert.deepEqual(pendingRoles.blockers,[]);
assert.ok([3,4].every(i=>pendingRoles.issues.includes(i)));
assert.equal(pendingRoles.request,null);
assert.deepEqual(accept(ordered.map((r,i)=>i===4?splitRows[i]:r)).blockers,[4]);
const savedOrder=accept(ordered).request;
assert.deepEqual(savedOrder.page_ends,[3,8]);
assert.deepEqual(savedOrder.raw_text.split("\n"),sides.flatMap(p=>p.runs.map(r=>r.text)));
assert.deepEqual(savedOrder.reviewed.scenes.map(s=>s.blocks.map(b=>[b.kind,b.text])),[
  ["FLASHBACK","Rain.","TRÁI","RIGHT","CẮT SANG:"].map(t=>["action",t]),[["action","No one."]]]);
assert.equal(accept(changePdfRole(splitLayout,ordered,3,"source")).request,null);
const twoWarnings=structuredClone(splitLayout);
twoWarnings[1].lines[0].issues.push("encoding");
const bothChecks=pdfRows(twoWarnings);
assert.equal(bothChecks[3].warning,"encoding");
assert.deepEqual(accept(bothChecks).blockers,[3,4]);

// Each margin has its own evidence. Reviewing one line is independent of reviewing the whole group.
const numberedPages=[1,2,3].map(n=>({number:n,width:600,height:800,runs:[
  run(String(n),32,22),run(String(n),32,120),run("INT. ROOM 12",100,120),run(String(n),540,120),
  run("Room 12.",100,144),run(n+" of 3",32,762),
]}));
const asLayout=pages=>layoutPdf(pages,readRegions(pages));
const repeatedLayout=asLayout(numberedPages),autoRows=pdfRows(repeatedLayout);
const ready=preview(autoRows),pageNumbers=[0,5,6,11,12,17],codes=[1,3,7,9,13,15];
assert.deepEqual(ready.issues,[]);
assert.deepEqual(ready.automatic,{pageNumber:pageNumbers,sceneCode:codes});
assert.deepEqual(ready.groups,{pageNumber:[],sceneCode:[]});
assert.ok(autoRows.every(r=>r.grouped===undefined));
assert.deepEqual(ready.request,accept(autoRows).request);
assert.deepEqual(ready.request.page_ends,[6,12,18]);
assert.deepEqual(ready.request.decisions.filter(d=>d.keep_source_only).map(d=>d.from),
  [...pageNumbers,...codes].sort((a,b)=>a-b).map(i=>i+1));
assert.equal(ready.scenes[0].action,"Room 12.");
const returned=selectSourceGroup(autoRows,[1],false);
assert.deepEqual(preview(returned).issues,[1]);
assert.deepEqual(preview(returned).groups.sceneCode,[1]);
assert.deepEqual(preview(selectSourceGroup(autoRows,pageNumbers,false)).issues,pageNumbers);
assert.deepEqual(preview(autoRows),ready);

const {editPdfRow}=require(process.argv[2]+"/screenplayImport/pdfReview.js");
for(const prior of [autoRows,selectSourceGroup(autoRows,codes,true),autoRows.map(r=>({...r,review:false}))]){
  for(const i of [1,2,3]){
    const edited=editPdfRow(prior,i,{text:i===2?"INT. GATE":"4",review:true});
    const v=preview(edited);
    assert.deepEqual(v.issues,[1,2,3]);
    assert.deepEqual(v.exceptions,[1,3]);
    assert.equal(v.request,null);
    assert.ok(accept(edited).request);
    const switched=changePdfRole(repeatedLayout,prior,i,"action");
    assert.ok([1,2,3].every(j=>preview(switched).issues.includes(j)));
    assert.ok(preview(prior).request);
  }
}

for(const skip of [1,3]){
  const single=structuredClone(numberedPages);
  for(const p of single) p.runs.splice(skip,1);
  const result=preview(pdfRows(asLayout(single)));
  assert.equal(result.automatic.sceneCode.length,3);
  single[2].runs[skip===1?2:1].transform[4]+=skip===1?24:18;
  assert.equal(preview(pdfRows(asLayout(single))).automatic.sceneCode.length,0);
}
const wrong=structuredClone(numberedPages);
wrong[0].runs[3].text="7";
wrong[1].runs.at(-1).text="2 of 4";
const badNumbers=preview(pdfRows(asLayout(wrong)));
assert.deepEqual(badNumbers.exceptions,[1,3,11]);
assert.deepEqual(badNumbers.automatic.pageNumber,[0,6,12]);
assert.equal(badNumbers.request,null);
const inspect=structuredClone(repeatedLayout);
inspect[0].needsInspection=true;
assert.deepEqual(preview(pdfRows(inspect)).automatic,{pageNumber:[],sceneCode:[]});
const crowded=structuredClone(numberedPages);
for(const p of crowded) p.runs.splice(1,0,run("Seat",100,22));
assert.deepEqual(preview(pdfRows(asLayout(crowded))).automatic.pageNumber,[6,13,20]);
for(const issue of ["encoding","columns","orientation","overlap"]){
  const copy=structuredClone(repeatedLayout);
  copy[0].lines[0].issues.push(issue);
  assert.ok(preview(pdfRows(copy)).issues.includes(0));
}
const covered=[{number:1,width:600,height:800,runs:[run("The ferry",250,340)]},
  ...numberedPages.map(p=>({...p,number:p.number+1}))];
assert.equal(preview(pdfRows(asLayout(covered))).automatic.pageNumber.length,6);
const inconsistent=structuredClone(covered);
inconsistent[3].runs[0].text="4";
assert.deepEqual(preview(pdfRows(asLayout(inconsistent))).automatic.pageNumber,[]);

// Three isolated matches do not form a sequence. Mid-page numerals stay in the dialogue.
const scattered=[1,2,3,4,5].map(n=>({number:n,width:600,height:800,runs:[
  ...(n%2?[run(String(n),32,22)]:[]),run("INT. BUS - DAY",100,120),
  run("DRIVER",250,148),run(String(n),160,170),
]}));
const isolated=preview(pdfRows(asLayout(scattered)));
assert.deepEqual(isolated.automatic.pageNumber,[]);
assert.equal(isolated.groups.pageNumber.length,3);
assert.deepEqual(isolated.scenes.map(s=>s.blocks[0].text),["1","2","3","4","5"]);
assert.ok(isolated.scenes.every(s=>s.blocks[0].speaker==="DRIVER"));

// Encoding is only one of several reasons to check a line or its speaker.
function printedReply(extra,gap=18){
  const cells=[
    ["INT. BUS - DAY",100,100],["LAN",250,120],["Hoà",160,120+gap],
    [extra,184,120+gap],...Array.from({length:12},(_,i)=>["A bus leaves gate "+i+".",100,220+i*18])
  ];
  const sheets=[{number:1,width:600,height:800,runs:cells.map(args=>run(...args))}];
  const parsed=readRegions(sheets);
  assert.ok(!parsed[2].review);
  const result=pdfRows(layoutPdf(sheets,parsed));
  assert.equal(result[2].raw,"Hoà "+extra);
  assert.deepEqual(result.slice(1,3).map(r=>r.role),["speaker","dialogue"]);
  return result.slice(1,3);
}
assert.ok(printedReply("ơi!").every(r=>!r.review));
const unresolved=printedReply("Muõ");
assert.equal(unresolved[1].warning,"encoding");
assert.ok(unresolved.every(r=>r.review));
const distant=printedReply("ơi!",48);
assert.equal(distant[1].warning,undefined);
assert.ok(distant.every(r=>r.review));

// An unresolved heading also keeps its two margin codes out of the automatic set.
const namedScene=structuredClone(numberedPages);
namedScene[2].runs.splice(-1,0,run("Lights out.",100,180),run("She waits.",100,200));
namedScene[0].runs[2]=run("INT. NHÀ HOÀ",100,120);
const withCodes=()=>preview(pdfRows(asLayout(namedScene)));
assert.deepEqual(withCodes().automatic.sceneCode,codes);
assert.deepEqual(withCodes().issues,[]);
namedScene[0].runs[2].width-=6;
const uncertainScene=withCodes();
assert.ok([1,2,3].every(i=>uncertainScene.issues.includes(i)));
assert.equal(uncertainScene.request,null);

// A wrapped direction is narrower than speech and returns to the same speaker.
const sheetsOf=(...pages)=>pages.map((runs,i)=>({number:i+1,width:600,height:800,runs}));
const parse=(...pages)=>pdfRows(asLayout(sheetsOf(...pages)));
const talk=[run("INT. TRAIN",100,80),run("MAI (V.O.)",250,100),run("Đi thôi.",175,120)];
for(const words of [["(nhìn ra","cửa sổ)"],["(turns","to the","window)"]]){
  const parts=words.map((s,i)=>run(s,i?212:205,136+16*i));
  const script=parse([...talk,...parts,run("Ready?",175,136+16*words.length)]);
  const result=preview(script);
  assert.deepEqual(result.issues,[]);
  assert.deepEqual(result.request.reviewed.scenes[0].blocks.map(b=>[b.speaker,b.text]),
    [["MAI (V.O.)","Đi thôi."],["",words.join("\n")],["MAI (V.O.)","Ready?"]]);
  assert.equal(preview(editPdfRow(script,3,{text:"She leaves.",review:true})).request,null);
}
// PDF.js can emit an empty run on the same baseline as a font change.
const spacer=preview(parse([...talk,run("(nhìn ra",205,136),run("",212,152),
  run("cửa sổ)",212,152),run("Ready?",175,168)]));
assert.equal(spacer.request.segments[4].role,"blank");
assert.deepEqual(spacer.scenes[0].blocks.map(b=>b.speaker),["MAI (V.O.)","","","MAI (V.O.)"]);
const interrupted=(end,x=212,y=152)=>parse([...talk,run("(nhìn ra",205,136),run(end,x,y),run("Ready?",175,y+16)]);
for(const bad of [interrupted("cửa sổ"),interrupted("BÌNH",250),interrupted("EXT. SÂN",100),
  interrupted("cửa sổ)",212,172),interrupted("cửa sổ)",175)])assert.ok(preview(bad).issues.includes(3));
const literal=parse([...talk,run("(say",175,136),run("what?)",175,152),run("Ready?",175,168)]);
assert.equal(preview(literal).scenes[0].blocks[0].text,"Đi thôi.\n(say\nwhat?)\nReady?");

// Keep composite cues verbatim and only propose them in a clear cue/reply layout.
for(const name of ["KIM (ON SCREEN)","AN/MAI","VÂN & AN","TEACHER 1/2"]){
  const script=parse([talk[0],run(name,250,100),run("Hello.",175,116)]);
  assert.equal(preview(script).scenes[0].blocks[0].speaker,name);
  assert.deepEqual(preview(script).issues,[]);
  for(const [x,reply] of [[100,175],[250,100],[250,230]]){
    const prose=parse([talk[0],run(name,x,100),run("The doors close.",reply,116)]);
    assert.equal(prose[1].role,"action");
  }
}
assert.equal(parse([talk[0],run("Black & White",250,100),talk[2]])[1].role,"action");

// A numbered OMITTED stays in the scene, with just the code in the source.
function omission(label,x=100,count=3){
  const list=numberedPages.slice(0,count).map(p=>({...p,runs:p.runs.slice(1,5)}));
  list.at(-1).runs.push(run("15",32,168),run(label,x,168));
  return pdfRows(asLayout(list));
}
const skipped=omission("OMITTED"),kept=preview(skipped);
assert.deepEqual(kept.issues,[]);
assert.equal(kept.scenes.length,3);
assert.deepEqual(kept.scenes[2].blocks.at(-1),{kind:"action",text:"OMITTED",speaker:""});
assert.ok(kept.automatic.sceneCode.includes(12));
assert.ok(kept.request.decisions.some(d=>d.from===13 && d.keep_source_only));
for(const i of [12,13])assert.deepEqual(preview(editPdfRow(skipped,i,{text:"Changed"})).issues,[12,13]);
for(const other of [omission("MONTAGE"),omission("OMITTED?"),omission("OMITTED",175),omission("OMITTED",100,2)])
  assert.ok(preview(other).issues.includes(other.length-1));

// Both ends of a page break share one verification, including after edits.
for(const [mark,suffix] of [["(MORE)","(CONT’D)"],["(TIẾP)","(TIẾP)"]]){
  const first=[talk[0],run("AN (O.S.)",250,660),run("Stay",175,676),run(mark,250,692)];
  const next=[run("AN (O.S.) "+suffix,250,65),run("here.",175,81)];
  assert.ok(preview(parse(first)).issues.includes(3),"an unmatched marker at EOF requires review");
  const script=parse(first,next),v=preview(script);
  assert.deepEqual(v.issues,[]);
  assert.deepEqual(v.automatic.continuation,[3,4]);
  assert.deepEqual(preview(selectSourceGroup(script,[3],false)).issues,[3,4]);
  assert.deepEqual(v.request.decisions.filter(d=>d.keep_source_only).map(d=>d.from),[4,5]);
  assert.deepEqual(v.scenes[0].blocks.map(b=>b.speaker),["AN (O.S.)","AN (O.S.)"]);
  for(const i of [1,3,4,5]){
    const changed=preview(editPdfRow(script,i,{text:"Changed",review:true}));
    assert.ok(changed.issues.includes(3) && changed.issues.includes(4));
  }
  const bigger=sheetsOf(first,next);
  bigger[1].width=760;
  const other=mark==="(MORE)"?"(TIẾP)":"(CONT'D)";
  for(const bad of [pdfRows(asLayout(bigger)),parse(first,[run("BO "+suffix,250,65),next[1]]),
    parse(first,[run("AN (O.S.) "+other,250,65),next[1]]),
    parse(first,[next[0],run("here.",196,81)]),parse(first,[next[0]]),parse(first.slice(0,3),next)])
    assert.ok(preview(bad).issues.length && !preview(bad).automatic.continuation);
}

// Only matching printed headers, never the identical words in the body.
const masthead=(n,label="SUMMER",x=282)=>[run(label,x,15),run("EXT. ROAD",100,85),run("SUMMER",100,105),
  ...(n===3?[run("MINH",250,746)]:[])];
const tops=parse(masthead(1),masthead(2),masthead(3),[run("SUMMER",282,15),run("Đợi đã.",175,80)]);
const headers=preview(tops);
assert.deepEqual(headers.automatic.running,[0,3,6,10]);
assert.deepEqual(headers.issues,[]);
assert.deepEqual(headers.scenes.map(s=>s.action),["SUMMER","SUMMER","SUMMER"]);
assert.equal(headers.scenes.at(-1).blocks.at(-1).speaker,"MINH");
assert.deepEqual(preview(selectSourceGroup(tops,[3],false)).issues,[3]);
assert.deepEqual(preview(editPdfRow(tops,3,{text:"Other",review:true})).issues,[3]);
const variant=preview(parse(masthead(1),masthead(1),masthead(1),masthead(1,"SUMMER",286),masthead(1,"WINTER")));
assert.deepEqual(variant.automatic.running,[0,3,6]);
assert.ok(variant.issues.includes(9));
assert.ok(variant.issues.includes(12));
assert.equal(variant.scenes[3].blocks.at(-1).text,"WINTER");

// Independent printed openings on two earlier pages support a resumption after action.
const priorTalk=[...talk,run("Mai walks.",100,144)];
const resume=(name="MAI (V.O.)",x=175)=>[run(name+" (CONT'D)",250,70),run("Wait.",x,86)];
for(const suffix of [resume(),[run("MAI (V.O.) (TIẾP)",250,70),run("Khoan.",175,86)]]){
  const script=parse(priorTalk,priorTalk,suffix);
  assert.deepEqual(preview(script).issues,[]);
  assert.equal(script.at(-1).turn,8);
  assert.equal(preview(script).scenes[1].blocks.at(-1).speaker,"MAI (V.O.)");
}
for(const bad of [parse(priorTalk,resume()),parse([...priorTalk,...priorTalk],resume()),
  parse(priorTalk,priorTalk,resume("AN")),parse(priorTalk,priorTalk,resume("MAI (V.O.)",198)),
  parse(priorTalk,priorTalk,[run("EXT. PARK",100,45),...resume()]),
  parse(priorTalk,[...priorTalk.slice(0,2),run("Chờ.",198,120),priorTalk[3]],resume())])
  assert.ok(preview(bad).issues.includes(bad.length-2));

// A resumption inferred from other pages cannot justify a later off-column reply.
const chain=parse(priorTalk,priorTalk,[...resume(),run("Door closes.",100,120),
  run("MAI (V.O.) (CONT'D)",250,146),run("Stop.",198,162)]);
assert.deepEqual(preview(chain).issues,[11]);
const originalChain=parse([...priorTalk,run("MAI (V.O.) (CONT'D)",250,172),run("Wait.",175,188),
  run("Door closes.",100,212),run("MAI (V.O.) (CONT'D)",250,240),run("Stop.",175,256)]);
assert.deepEqual(preview(originalChain).issues,[]);

// Parenthesized labels on a cue are suggestions until the writer confirms them.
for(const label of ["AN (TRẺ)","ALEX (YOUNG)","BÀ (NGƯỜI LÁI XE)","JUNE (BUS DRIVER)"]){
  const rows=parse([run("INT. TRAIN",100,80),run(label,250,100),
    run("Đợi một chút.",175,116),run("Just a second.",175,132),
    run("MAI (O.S.)",250,160),run("(khẽ)",205,176),run("Ready?",175,192)]);
  const draft=preview(rows);
  assert.deepEqual(rows.map(r=>r.role),["heading","speaker","dialogue","dialogue","speaker","action","dialogue"],label);
  assert.deepEqual(draft.issues,[1]);
  assert.equal(draft.request,null);
  const saved=preview(editPdfRow(rows,1,{review:false})).request;
  assert.equal(saved.raw_text,rows.map(r=>r.raw).join("\n"));
  assert.deepEqual(saved.edits,[]);
  assert.deepEqual(saved.reviewed.scenes[0].blocks.map(b=>[b.speaker,b.text]),
    [[label,"Đợi một chút.\nJust a second."],["","(khẽ)"],["MAI (O.S.)","Ready?"]]);
}

// Explicit opening choices preserve source order, even when chosen out of order.
const {openingTarget,canKeepOpeningSource,omittedGroup,keepOmitted}=require(process.argv[2]+"/screenplayImport/pdfReview.js");
const lead=["FADE IN","Draft 2","INTERCUT"].map(text=>({text,raw:text,page:1,role:"action",hint:"body",review:true}));
const intro=[...lead,...autoRows.map(r=>({...r,anchor:r.anchor===undefined?undefined:r.anchor+3}))];
const attach=(list,i)=>editPdfRow(list,i,{opening:openingTarget(list,i),review:false});
assert.deepEqual(preview(intro).unassigned,[0,1,2]);
assert.deepEqual(preview(editPdfRow(intro,2,{opening:5,review:false})).unassigned,[0,1]);
const partial=attach(attach(intro,2),0);
assert.deepEqual(preview(partial).unassigned,[1]);
assert.equal(preview(partial).request,null);
const linked=editPdfRow(changePdfRole([],partial,1,"source"),1,{review:false});
assert.ok(canKeepOpeningSource(partial,1,intro));
assert.ok(!canKeepOpeningSource(editPdfRow(partial,1,{text:"Draft 2"}),1,intro));
assert.ok(!canKeepOpeningSource(linked,1,intro));
for(const fields of [{numbered:true},{turn:0},{orderChecked:false},{warning:"missing"},{review:false}]){
 const unsafe=[lead[0],{...lead[1],...fields},...intro.slice(2)];
 assert.ok(!canKeepOpeningSource(unsafe,1,unsafe));
}
// A source-only line between the cue and the page break must not mask a reparse.
const acrossOpening=[lead[0],linked[1],{...lead[2],page:2},...intro.slice(3)];
assert.ok(!canKeepOpeningSource(acrossOpening,2,acrossOpening));
assert.ok(linked.every((r,i)=>i===1 || r===partial[i]));
const firstDraft=preview(linked);
assert.deepEqual(firstDraft.request.page_ends,[9,15,21]);
assert.equal(firstDraft.request.segments[1].role,"source");
assert.deepEqual(firstDraft.request,preview(editPdfRow(partial,1,{role:"source",review:false})).request);
assert.deepEqual(firstDraft.starts,[0,11,17]);
assert.deepEqual(firstDraft.automatic.sceneCode,codes.map(i=>i+3));
assert.deepEqual(firstDraft.links.get(2),{scene:0,block:1});
assert.deepEqual(firstDraft.scenes[0].blocks.map(b=>b.text),["FADE IN","INTERCUT","Room 12."]);
assert.deepEqual(firstDraft.request.decisions.filter(d=>d.heading),[{scene:0,heading:"INT. ROOM 12"}]);
assert.equal(firstDraft.request.segments[5].role,"source");
assert.equal(firstDraft.request.raw_text,intro.map(r=>r.raw).join("\n"));
assert.deepEqual(firstDraft.scenes.slice(1),ready.scenes.slice(1));
assert.deepEqual(preview(editPdfRow(linked,5,{text:"INT. OTHER",review:true})).unassigned,[0,2]);
assert.deepEqual(preview(changePdfRole([],linked,1,"heading")).unassigned,[0]);
assert.deepEqual(preview(editPdfRow(linked,0,{text:"Start",review:true})).unassigned,[0]);
assert.equal(openingTarget(lead,0),undefined);
assert.equal(openingTarget([{...lead[0],role:"dialogue"},...rows],0),undefined);
assert.equal(openingTarget([lead[0],{...rows[0],text:""}],0),undefined);

// Only an untouched, empty OMITTED heading with a matching pair can be kept together.
const emptySheets=structuredClone(numberedPages);
emptySheets[1].runs[2]=run("INT. ROOM (OMITTED)",100,120);
emptySheets[1].runs.splice(4,1);
const omittedRows=pdfRows(asLayout(emptySheets));
const cluster=list=>omittedGroup(list,8,preview(list));
assert.deepEqual(preview(omittedRows).blockers,[8]);
assert.deepEqual(cluster(omittedRows),[7,8,9]);
const keptGroup=keepOmitted(omittedRows,cluster(omittedRows));
const removed=preview(keptGroup);
assert.deepEqual(removed.scenes,[ready.scenes[0],ready.scenes[2]]);
assert.deepEqual(removed.issues,[]);
assert.deepEqual(removed.request.segments.slice(7,10).map(s=>s.role),["source","source","source"]);
assert.equal(removed.request.raw_text,omittedRows.map(r=>r.raw).join("\n"));
assert.equal(preview(omittedRows).scenes.length,3);
for(const i of [7,8,9]){
  assert.deepEqual(cluster(editPdfRow(omittedRows,i,{text:"changed",review:true})),[]);
  assert.equal(preview(editPdfRow(keptGroup,i,{text:"changed",review:true})).request,null);
}
assert.deepEqual(cluster(selectSourceGroup(omittedRows,[9],false)),[]);
assert.deepEqual(cluster(omittedRows.map((r,i)=>i===9?{...r,raw:"8",text:"8"}:r)),[]);
for(const role of ["action","source","speaker"]){
  const content=omittedRows.slice();
  content.splice(10,0,{...lead[0],page:2,role,hint:"body"});
  assert.deepEqual(cluster(content),[]);
}

// Cross-page review only covers the two flagged ends of an untouched turn.
{
  const {reviewablePair,approvePair}=require(process.argv[2]+"/screenplayImport/pdfReview.js");
  const line=(text,role,page,review=false)=>({text,raw:text,role,page,review,turn:1});
  for(const [cue,first,last] of [["MAI","Chờ tôi","ở nhà ga."],["JANE","Wait for me","at the station."]]){
    const script=[rows[0],line(cue,"speaker",1,true),line(first,"dialogue",1),
      {...line(last,"dialogue",2,true),join:true}];
    const eligible=(list,original=script,i=1)=>reviewablePair(list,original,i,preview(list));
    assert.deepEqual(eligible(script),[1,3]);
    assert.deepEqual(eligible(script,script,3),[1,3]);
    assert.equal(eligible(script,script,2),undefined);
    const accepted=approvePair(script,script,3,preview(script));
    const manual=editPdfRow(editPdfRow(script,1,{review:false}),3,{review:false});
    assert.ok(preview(accepted).request);
    assert.deepEqual(preview(accepted).request,preview(manual).request);
    assert.equal(accepted[0],script[0]);
    assert.equal(accepted[2],script[2]);
    assert.deepEqual(preview(script).issues,[1,3]);
    assert.equal(eligible(accepted),undefined);
    for(const [i,fields] of [[1,{text:"ANN"}],[2,{text:"Stop"}],[3,{speaker:"ANN"}],[3,{join:false}]]){
      const edited=editPdfRow(accepted,i,{...fields,review:true});
      assert.deepEqual(preview(edited).issues,i===2?[1,2,3]:[1,3]);
      assert.equal(preview(edited).request,null);
      assert.equal(eligible(edited),undefined);
    }
    for(const changed of [editPdfRow(script,1,{review:false}),editPdfRow(script,3,{review:false}),
      editPdfRow(script,2,{text:first}),editPdfRow(script,2,{role:"action",turn:undefined})]){
      assert.equal(approvePair(changed,script,1,preview(changed)),undefined);
    }
    for(const [i,fields] of [[3,{join:false}],[3,{turn:2}],[3,{speaker:"ANN"}],[3,{page:1}],
      [3,{page:3}],[2,{review:true}],[2,{aside:true}],[2,{warning:"encoding"}],[1,{orderChecked:true}],
      [2,{role:"source",hint:"running"}],[1,{manualRole:true}],[0,{text:"\ufffd"}]]){
      const bad=script.map((r,j)=>i===j?{...r,...fields}:r);
      assert.equal(eligible(bad,bad),undefined,JSON.stringify(fields));
    }
    const longer=[...script,{...script[3],review:false}];
    assert.equal(eligible(longer,longer),undefined);
    // A verified counter between the cue and its first reply can stay in source.
    const counter={raw:"2",text:"2",page:2,role:"source",hint:"pageNumber",review:true,anchor:2};
    const numbered=[rows[0],script[1],{...counter,match:"verified"},{...script[3],join:false}];
    assert.deepEqual(eligible(numbered,numbered),[1,3]);
    const uncertain=[rows[0],script[1],counter,numbered[3]];
    assert.equal(eligible(uncertain,uncertain),undefined);
  }
}
