const assert=require("node:assert/strict");
const {layoutPdf,hasRotatedText,columnContext}=require("../app/screenplayImport/pdfLayout.ts");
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
// Source order stays interleaved. The context includes the whole exchange even from its last line.
const exchange=layout(run("INT. BUS",90,90),
  run("LAN",190,120),run("AN",390,120),
  run("Đi!",100,136),run("Wait.",330,136),
  run("(khẽ)",120,152),run("(beat)",350,152),
  run("Nhanh!",100,168),run("Stay",330,168),
  run("here.",330,184),run("Rain.",100,216));
const context=(lines,i)=>columnContext({...page(1),lines,needsInspection:false},i);
const unchanged=JSON.stringify(exchange);
for(let i=1;i<=9;i++)assert.deepEqual(context(exchange,i),[[1,3,5,7],[2,4,6,8,9]]);
assert.equal(JSON.stringify(exchange),unchanged);
for(const i of [0,10])assert.equal(context(exchange,i),undefined);
const pair=layout(run("Left",100,120),run("Right",330,120));
assert.deepEqual(context(pair,1),[[0],[1]]);
assert.equal(context(layout(run("A",90,120),run("B",250,120),run("C",410,120)),1),undefined);
assert.equal(context(layout(run("A",100,120),run("B",100,120)),0),undefined);
assert.equal(context([...pair,{...exchange[9],x:220,y:136}],2),undefined);
assert.equal(context([...pair,{...exchange[9],heading:true,y:136}],2),undefined);
assert.equal(context([...pair,{...pair[0],right:360,y:136},{...pair[1],x:410,right:455,y:136}],0),undefined);
const table=Array.from({length:21},(_,i)=>pair.map(l=>({...l,y:120+i*16}))).flat();
assert.equal(context(table,3),undefined,"Keep large tables in the bounded line navigator");
assert.equal(context([{...pair[0],issues:["encoding","columns"]},pair[1]],1),undefined);
assert.deepEqual(context([...pair,...exchange.slice(7,9)],0),[[0],[1]]);
assert.equal(columnContext({...page(1),lines:pair},0),undefined);
assert.equal(layout(run("EXT. HILL",72,90))[0].hint,"body");
assert.equal(layout(run("Cảnh",72,90),run("một",96,90))[0].text,"Cảnhmột");
assert.equal(layout(run("X",72,90),run("X",72,90))[0].issues.includes("overlap"),true);
assert.equal(layout(run("42",72,100))[0].hint,"body");
assert.equal(layout(run("A",72,90),run("B",72,120)).length,2);
assert.equal(layout(run("Ï",72,90))[0].issues.includes("encoding"),true);
const rotated=run("A",72,90);
rotated.transform=[0,12,12,0,72,90];
assert.ok(layout(rotated)[0].issues.includes("orientation"));
const oblique={...run("Nghiêng",72,90),transform:[12,0,3,-12,72,90]};
assert.ok(!layout(oblique)[0].issues.includes("orientation"),"Italic glyphs still read left to right");
function blocked(...runs){return hasRotatedText({lines:layout(...runs)});}
for(const matrix of [[0,12,12,0],[-12,0,0,12],[0,-12,-12,0]]){
  const turn=(text,x,y)=>({...run(text,x,y),transform:[...matrix,x,y]});
  assert.ok(blocked(oblique,turn("Wait!",150,120)));
  assert.ok(!blocked(oblique,turn(" ",150,120),turn("2.",545,25)));
  assert.ok(blocked(turn("2.",150,120)),"A number inside the script is content");
}
console.log("PASS PDF visual line order, margin IDs, columns, coverage and repeated furniture");
const rail=layout(...[1,2,3,4].flatMap(n=>[
  run(String(n),40,100*n),run(n===4?"CẮT":"INT. ROOM",100,100*n),
]),run("5",40,500));
assert.deepEqual(rail[6].issues,["margin"]);
assert.equal(rail[6].hint,"sceneCode");
assert.equal(rail[7].hint,"body");
assert.equal(rail[8].hint,"body");

for(const prefix of ["INT.","EXT.","INT/EXT.","INT. / EXT.","EXT./INT.","I/E.",
  "NỘI.","NGOẠI.","NỘI/NGOẠI.","NGOẠI. / NỘI."]){
  const text=prefix+"SÂN GA / PLATFORM 7";
  assert.equal(layout(run(text,100,120))[0].heading,true,text);
}
for(const code of ["12","12A","96B.","105","A12B"]){
  const title="INT./EXT.BUS - DAY";
  for(const side of ["left","right","both"]){
    const runs=[run(title,100,150)];
    if(side!=="right") runs.push(run(code,40,150));
    if(side!=="left") runs.push(run(code,540,150));
    const items=layout(...runs);
    assert.deepEqual(items.filter(l=>l.heading).map(l=>l.text),[title]);
    assert.deepEqual(items.filter(l=>l.hint==="sceneCode").map(l=>l.text),runs.slice(1).map(r=>r.text));
  }
  const [glued]=layout(run(code+title,95,150));
  assert.equal(glued.text,code+title);
  assert.equal(glued.headingText,title);
  assert.ok(glued.issues.includes("margin"));
}
const split=page(1,...[run("105",40,100),run(" ",58,100,42),run("NGO",100,100),
  {...run("ẠI.NHÀ",118,100),font:"B"},run(" ",154,100,366),run("105",520,100)]
  .map(r=>({...r,endOfLine:false})));
const decoded=readRegions([split]);
const cells=layoutPdf([split],decoded)[0].lines;
assert.deepEqual(cells.flatMap(l=>l.ids).sort(),decoded.map(r=>r.id).sort());
assert.deepEqual(cells.filter(l=>l.text).map(l=>[l.hint,l.text]),
  [["sceneCode","105"],["body","NGOẠI.NHÀ"],["sceneCode","105"]]);
assert.ok(cells.find(l=>l.heading));
for(const value of ["1999 INT. HOTEL","12 High Street","GUARD #1","Wait 12.","INT. ROOM 12","JOSÉ","Chờ 12 phút."]){
  const [line]=layout(run(value,100,150));
  assert.equal(line.headingText??line.text,value);
  assert.equal(line.hint,"body");
}
const room=layout(run("INT. ROOM",445,150),run("12",505,150));
assert.equal(room[0].text,"INT. ROOM 12");
assert.ok(room[0].issues.includes("margin"));
const mixedPage=layout(run("Revision 1",260,30),run("12INT. ROOM 12",100,100),run("12",540,100));
assert.equal(mixedPage[0].hint,"cover");
assert.equal(mixedPage[1].headingText,"INT. ROOM 12");
assert.equal(mixedPage[2].hint,"sceneCode");
const repeatedRight=layout(...[1,2,3].flatMap(n=>[
  run("NỘI. SẢNH",100,100*n),run(String(n),475,100*n),
]));
assert.equal(repeatedRight.filter(l=>l.hint==="sceneCode").length,3);
const single=layout(run("12A INT. ROOM 12    12A",40,200));
assert.equal(single[0].headingText,"INT. ROOM 12");
assert.deepEqual(single[0].ids,["1:0"]);
assert.equal(layout(run("INT. ROOM 12",40,200))[0].heading,true);
assert.equal(layout(run("Kịch bản",70,30))[0].hint,"body");
// The room number coincides with the left scene code, but is not in a gutter.
const same=layout(run("12",40,150),run("INT. ROOM",100,150),run("12",160,150));
assert.equal(same.find(l=>l.heading).text,"INT. ROOM 12");
assert.equal(same.filter(l=>l.hint==="sceneCode").length,1);
// A long heading can run up against a known right-hand column.
const long=layout(...[1,2,3].flatMap(n=>[
  run(String(n),40,n*100),run("INT. HALL",100,n*100,n===3?434:70),run(String(n),540,n*100),
]));
assert.equal(long.filter(l=>l.hint==="sceneCode").length,6);

const marked=layout(run("°EXT. STATION - NIGHT",58,140),run("72",562,140));
assert.ok(marked[0].heading);
assert.equal(marked[0].text,"°EXT. STATION - NIGHT");
assert.equal(marked[1].hint,"sceneCode");
assert.equal(layout(run("°EXT. STATION - NIGHT",58,140))[0].heading,undefined);
const skipped=layout(run("7",40,150),run("MONTAGE",100,150),run("7",532,150));
assert.deepEqual(skipped.map(l=>l.hint),["sceneCode","body","sceneCode"]);
assert.ok(skipped[1].numbered && !skipped[1].heading);
const revision=layout(...[1,2,3].flatMap(n=>[
  run("EXT. GATE",100,n*100),run(String(n),540,n*100),
]),run("Revision",260,24),run("4",540,24));
assert.equal(revision[1].hint,"pageNumber");
assert.ok(!revision[0].numbered);
const alone=layout(...[1,2,3].flatMap(n=>[
  run("PART "+n,100,n*100),run(String(n),540,n*100),
]));
assert.equal(alone.filter(l=>l.numbered).length,3);

// A counter is meaningful at the page edge. Keep the same string in the script.
const counters=layout(run("EXT. HILL",100,110),run("1 of 1",155,240),run("1 of 1",40,774));
assert.deepEqual(counters.map(l=>l.hint),["body","body","pageNumber"]);
const splitCounter=layout(run("1",30,754),run("of",42,754),run("12",60,754));
assert.deepEqual(splitCounter.map(l=>[l.hint,l.text]),[["pageNumber","1 of 12"]]);
assert.equal(splitCounter[0].ids.length,3);
assert.equal(layout(run("Wait for 1 of 2",155,758))[0].hint,"body");
for(const value of ["1","42","1/2","1999"]) assert.equal(layout(run(value,160,752))[0].hint,"body");
assert.equal(layout(run("42",294,768))[0].hint,"pageNumber");
assert.equal(layout(run("1",40,35),run("INT. BUS",100,35),run("1",538,35))[0].hint,"sceneCode");
assert.equal(layout(run("Trang 2 / 12",480,36))[0].hint,"pageNumber");
assert.equal(layout(run("Page 3 of 9",40,760))[0].hint,"pageNumber");

const versions=[1,2,3].map(n=>page(n,
  run(n===2?"The lights flicker.":"Revision Blue "+n,270,22),
  ...(n>1?[run("Wait here.",155,31)]:[]),
  run("INT. CABIN - DAY",95,90),run("Revision Blue "+n,270,260),
  run("GUARD "+n,245,738),run("Wait here.",155,754),run("JOSÉ",245,772)));
const originals=readRegions(versions);
const checked=layoutPdf(versions,originals);
assert.deepEqual(checked.map(p=>p.lines[0].hint),["running","body","running"]);
for(const pg of checked) assert.ok(pg.lines.slice(1).every(l=>l.hint==="body"));
assert.deepEqual(checked.flatMap(p=>p.lines.flatMap(l=>l.ids)).sort(),originals.map(r=>r.id).sort());
const firstPage=layout(run("MÙA XA",230,30),run("INT. HALL - DAY",100,90),run("Rain.",100,120));
assert.deepEqual(firstPage.map(l=>l.hint),["cover","body","body"]);
assert.ok(firstPage[1].heading);

const headers=[1,2,3].map(n=>page(n,run("SHOOTING SCRIPT",240,20),
  run(n===2?"Bản sửa đỏ 2":"Bản sửa xanh "+n,267,42),run("INT. BUS",100,100)));
const repeats=layoutPdf(headers,readRegions(headers));
assert.deepEqual(repeats.map(p=>p.lines[0].hint),["running","running","running"]);
assert.deepEqual(repeats.map(p=>p.lines[1].hint),["running","body","running"]);
