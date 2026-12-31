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
