const assert = require("node:assert/strict");
const sample = require("../../tests/pdf-contract.json");
const {pdfFits} = require(process.argv[2]+"/screenplayImport/contract.js");
assert.equal(pdfFits(sample),true);
for (const change of [
  {raw_text:"a".repeat(600001)}, {raw_text:"a\n".repeat(40000)},
  {page_ends:Array(251).fill(1)}, {raw_text:"Câu\rkhác"}, {raw_text:"Câu\x00khác"},
  {reviewed:{...sample.reviewed,scenes:Array(301).fill(sample.reviewed.scenes[0])}}
]) assert.equal(pdfFits({...sample,...change}),false);
