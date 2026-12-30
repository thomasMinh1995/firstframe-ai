const assert = require("node:assert/strict");
const sample = require("../../tests/pdf-contract.json");
const {pdfFits} = require(process.argv[2]+"/screenplayImport/contract.js");
assert.equal(pdfFits(sample),true);
for (const change of [
  {raw_text:"a".repeat(600001)}, {raw_text:"a\n".repeat(40000)},
  {page_ends:Array(251).fill(1)}, {raw_text:"Câu\rkhác"}, {raw_text:"Câu\x00khác"},
  {reviewed:{...sample.reviewed,scenes:Array(301).fill(sample.reviewed.scenes[0])}}
]) assert.equal(pdfFits({...sample,...change}),false);

const scene=sample.reviewed.scenes[0];
const blocks=n=>({...scene,blocks:Array(n).fill(scene.blocks[0])});
const review=scenes=>({reviewed:{...sample.reviewed,scenes}});
for(const d of [-1,0,1]){
  for(const change of [
    {raw_text:"🎬".repeat(600000+d)}, {raw_text:"\n".repeat(39999+d)},
    {page_ends:Array(250+d).fill(1)}, {segments:Array(40000+d).fill(sample.segments[0])},
    {edits:Array(40000+d).fill({line:1,text:"Đèn"})},
    {decisions:Array(40300+d).fill({from:1,keep_source_only:true})},
    review(Array(300+d).fill(scene)), review([blocks(500+d)]),
    review([...Array(19).fill(blocks(500)),blocks(250),blocks(250+d)]),
  ]) assert.equal(pdfFits({...sample,...change}),d<=0);
  const data={...sample,raw_text:"Đèn",edits:Array.from({length:1000},(_,i)=>({line:i+1,text:"x".repeat(8300)}))};
  data.raw_text+="x".repeat(8*1024*1024-Buffer.byteLength(JSON.stringify(data))+d);
  assert.equal(pdfFits(data),d<=0);
}
