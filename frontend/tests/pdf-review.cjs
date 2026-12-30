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
