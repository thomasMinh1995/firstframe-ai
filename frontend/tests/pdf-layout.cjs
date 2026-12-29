const assert=require("node:assert/strict");
const {layoutPdf}=require("../app/screenplayImport/pdfLayout.ts");
const {readRegions}=require("../app/screenplayImport/pdfVni.ts");

function run(text,x,y,w=text.length*6){
  return {text,font:"A",transform:[12,0,0,-12,x,y],width:w,height:12,endOfLine:true};
}
function page(number,...runs){
  return {number,width:600,height:800,runs,needsInspection:!runs.length};
}
const pages=[
  page(1,run("MÙA XA",230,300)),
  page(2,run("12A",550,92),run("NỘI. NHÀ - NGÀY",90,90),run("12A",36,91),
    run("MINH",240,130),run("Xin",150,148),run("chào.",175,148),
    run("1.",500,40),run("",90,180),run("Ghi chú",75,770)),
  page(3,run("Ghi chú",75,770),run("2.",500,40),run("23",150,80),
    run("TRÁI",120,120),run("PHẢI",360,120)),
  page(4),
];
const regions=readRegions(pages);
const source=JSON.stringify({pages,regions});
const result=layoutPdf(pages,regions);
const lines=result.flatMap(p=>p.lines);
assert.deepEqual(lines.flatMap(l=>l.ids).sort(),regions.map(r=>r.id).sort());
assert.equal(JSON.stringify({pages,regions}),source);
assert.equal(result[0].lines[0].hint,"cover");
assert.equal(result[3].needsInspection,true);
const second=result[1].lines;
assert.deepEqual(second.slice(0,4).map(l=>l.hint),["pageNumber","sceneCode","body","sceneCode"]);
assert.equal(second[2].text,"NỘI. NHÀ - NGÀY");
assert.equal(second[4].x,240);
assert.equal(second[5].text,"Xin chào.");
assert.equal(second[5].gap,18);
assert.equal(second[5].ids.length,2);
assert.equal(second[6].hint,"blank");
assert.equal(second[7].hint,"running");
assert.equal(result[2].lines.find(l=>l.text==="23").hint,"body");
assert.equal(result[2].lines.filter(l=>l.issues.includes("columns")).length,2);
assert.throws(()=>layoutPdf(pages,regions.slice(1)),/coverage/);
assert.throws(()=>layoutPdf(pages,[...regions,regions[0]]),/coverage/);
assert.throws(()=>layoutPdf(pages,[{...regions[0],page:9},...regions.slice(1)]),/coverage/);

function layout(...items){
  const input=[page(1,...items)];
  return layoutPdf(input,readRegions(input))[0].lines;
}
assert.equal(layout(run("EXT. HILL",72,90))[0].hint,"body");
assert.equal(layout(run("Cảnh",72,90),run("một",96,90))[0].text,"Cảnhmột");
assert.equal(layout(run("X",72,90),run("X",72,90))[0].issues.includes("overlap"),true);
assert.equal(layout(run("42",72,100))[0].hint,"body");
assert.equal(layout(run("A",72,90),run("B",72,120)).length,2);
assert.equal(layout(run("Ï",72,90))[0].issues.includes("encoding"),true);
const rotated=run("A",72,90);
rotated.transform=[0,12,12,0,72,90];
assert.ok(layout(rotated)[0].issues.includes("orientation"));
console.log("PASS PDF visual line order, margin IDs, columns, coverage and repeated furniture");
const rail=layout(...[1,2,3,4].flatMap(n=>[
  run(String(n),40,100*n),run(n===4?"CẮT":"INT. ROOM",100,100*n),
]),run("5",40,500));
assert.deepEqual(rail[6].issues,["margin"]);
assert.equal(rail[6].hint,"sceneCode");
assert.equal(rail[7].hint,"body");
assert.equal(rail[8].hint,"body");
