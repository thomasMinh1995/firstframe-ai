const assert=require("node:assert/strict");
const {decodeVni,readRegions}=require("../app/screenplayImport/pdfVni.ts");

for (const [raw,expected] of [
  ["aø aù aû aõ aï", "à á ả ã ạ"],
  ["aê aé aè aú aü aë", "ă ắ ằ ẳ ẵ ặ"],
  ["aâ aá aà aå aã aä", "â ấ ầ ẩ ẫ ậ"],
  ["eø eù eû eõ eï eâ eá eà eå eã eä", "è é ẻ ẽ ẹ ê ế ề ể ễ ệ"],
  ["ì í æ ó ò", "ì í ỉ ĩ ị"],
  ["oø où oû oõ oï oâ oá oà oå oã oä", "ò ó ỏ õ ọ ô ố ồ ổ ỗ ộ"],
  ["ô ôø ôù ôû ôõ ôï", "ơ ờ ớ ở ỡ ợ"],
  ["uø uù uû uõ uï ö öø öù öû öõ öï", "ù ú ủ ũ ụ ư ừ ứ ử ữ ự"],
  ["yø yù yû yõ î ñ", "ỳ ý ỷ ỹ ỵ đ"],
]) {
  assert.equal(decodeVni(raw),expected);
  assert.equal(decodeVni(raw.toUpperCase()),expected.toUpperCase());
}

function run(text,x=0,y=30,font="f1",endOfLine=false){
  return {text,font,transform:[12,0,0,-12,x,y],width:text.length*6,height:12,endOfLine};
}
const page=(...runs)=>({number:1,width:600,height:840,runs,needsInspection:false});
const read=(...runs)=>readRegions([page(...runs)]);
const one=(s,font)=>read(run(s,0,30,font))[0];

for(const text of ["MẸ", "Bố ơi, có đó không?", "EXT. SHOP - DAY", "Tôi có ô tô", "điện ảnh"]){
  assert.equal(one(text,"ABCDEF+VNI-Couri").text,text);
}
assert.equal(one("MEÏ").text,"MẸ");
assert.equal(one("ÑEØN").text,"ĐÈN");
assert.equal(one("NGÖÔØI BOÁ").text,"NGƯỜI BỐ");
assert.equal(one("MEÏ và ĐÈN").text,"MẸ và ĐÈN");
assert.equal(one("MEÏ và ĐÈN").review,true);
assert.equal(one("MẸ".normalize("NFD")).text,"MẸ");
assert.equal(one("A\uFFFD").review,true);
assert.equal(one("Muõ").review,true);
assert.equal(one("Muõ").text,"Muõ");
assert.equal(one("Muõ").candidate,"Mũ");
const split=read(run("ME"),run("Ï",12));
assert.equal(split.length,1);
assert.deepEqual([split[0].first,split[0].last,split[0].text],[0,1,"MẸ"]);
for(const pair of [
  [run("ME"),run("Ï",40)],
  [run("ME"),run("Ï",12,50)],
  [run("ME"),run("Ï",12,30,"f2")],
  [run("ME",0,30,"f1",true),run("Ï",12)],
])assert.equal(read(...pair).length,2);
const pages=[page(run("MEÏ"),run("ÑEØN",0,50),run("ñi",0,70)),{...page(run("MẸ")),number:2}];
const before=JSON.stringify(pages);
const regions=readRegions(pages);
assert.equal(regions[2].text,"đi");
assert.equal(regions[3].text,"MẸ");
assert.equal(readRegions(pages,{"1:0":"unicode"})[0].text,"MEÏ");
assert.equal(readRegions(pages,{"1:0":"vni"})[0].text,"MẸ");
assert.equal(readRegions([page(run("Muõ"))],{"1:0":"vni"})[0].text,"Mũ");
assert.equal(JSON.stringify(pages),before);
console.log("PASS VNI conversion, Unicode preservation, split runs and overrides");

assert.equal(decodeVni("Aï Aø Uû Aû Aå Oï Oø"),"Ạ À Ủ Ả Ẩ Ọ Ò");
assert.equal(one("München").text,"München");
assert.equal(one("Tôi").text,"Tôi");
assert.equal(one("Ï").review,true);
assert.equal(one("Tôi có một ý tưởng.").text,"Tôi có một ý tưởng.");

// A two-cell word can extract as three characters. Unicode in other rows shares the font.
const mixed=page(run("ĐÈN"),{...run("MEÏ",0,50),width:12},run("An ơi,",0,70));
const [lamp,mother,reply]=readRegions([mixed]);
assert.deepEqual([mother.text,mother.review],["MẸ",false]);
for (const [choice,text] of [["unicode","MEÏ"],["vni","MẸ"]]) {
  const chosen=readRegions([mixed],{[mother.id]:choice});
  assert.deepEqual(chosen,[lamp,{...mother,choice,text},reply]);
}
assert.deepEqual(readRegions([mixed])[1],mother);
const [prev,word,next]=mixed.runs;
assert.ok(read(prev,word)[1].review);
assert.ok(read(prev,word,{...next,font:"f2"})[1].review);
assert.ok(read(prev,word,{...next,width:next.width*2})[1].review);
for (const text of ["MEÏ","NAÏVE","MEÏ và ĐÈN","MEÏÏ","Muõ","München"]) {
  const middle=read(run("ĐÈN"),run(text,0,50),run("An ơi,",0,70))[1];
  assert.ok(middle.review,text);
  if (text==="München") assert.equal(middle.text,text);
}

// A painted Unicode pair spans two cells. A legacy glyph can extract as the same pair.
const samples=Array.from({length:12},(_,i)=>run("Bus "+(i+1)+" leaves.",0,80+i*18));
const check=(r,...rest)=>read(r,...rest,...samples)[0];
for(const text of ["Hoà","HOÁ","Hoãn","Hoà calls.","Hoà tắt the light.","Hoà, Hoá","Hoà yêu quá.","Xuân Hoà"]){
  const r=run(text), kept=check(r);
  assert.deepEqual([kept.text,kept.review],[text,false]);
  assert.notEqual(kept.candidate,text);
  const sheet=[page(r,...samples)];
  for(const choice of ["vni","unicode"]){
    assert.equal(readRegions(sheet,{[kept.id]:choice})[0].text,choice==="vni"?kept.candidate:text);
  }
  assert.deepEqual(readRegions(sheet)[0],kept);
  assert.ok(check({...r,width:r.width-6}).review);
}
const hoa=run("Hoà");
assert.ok(!check(hoa,{...run(" ",18),height:0}).review);
const shorter=read({...hoa,width:12},run("MEÏ"),run("ÑEØN"),...samples)[0];
assert.deepEqual([shorter.text,shorter.review],["Hồ",false]);
assert.ok(check(hoa,run("MEÏ")).review);
assert.ok(check(hoa,run("Đèn"),run("MEÏ")).review);
for(const r of [
  {...hoa,transform:[10,0,0,-12,0,30]},{...hoa,transform:[12,1,0,-12,0,30]},
  {...hoa,height:10},{...hoa,font:"f2"},{...hoa,width:17.4},{...hoa,width:0},
  run("Muõ"),run("Hoà Muõ"),run("Hoàuõ"),run("Hoà ñi"),run("Hoà \uFFFD"),run("Hoà \u0300")
]) assert.ok(check(r).review,r.text);
assert.ok(check(run("Ho"),run("à",12)).review);
const space={...run(" ",18),height:0};
assert.ok(!check(hoa,space,run("goes.",24)).review);
assert.ok(check(hoa,space,{...run("Hoá",24),width:12}).review);
assert.ok(read(hoa,...samples.slice(0,3))[0].review);
assert.ok(read(hoa,...samples.map(()=>run("SAME")))[0].review);
// Tabular numbers alone don't prove the surrounding words use fixed-width letters.
assert.ok(read(hoa,...samples.map((_,i)=>run(String(995+i))))[0].review);
const tiny=r=>({...r,width:r.text.length*0.4});
assert.ok(read(tiny(hoa),...samples.map(tiny))[0].review);
assert.ok(read(hoa,...samples.map((r,i)=>({...r,width:r.width+i})))[0].review);
