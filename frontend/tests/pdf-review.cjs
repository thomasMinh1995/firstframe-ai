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
