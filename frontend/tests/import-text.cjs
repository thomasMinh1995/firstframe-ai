const assert = require("node:assert/strict");
const { readText, decodeFile, parseText } = require(process.argv[2] + "/screenplayImport/text.js");
const samples = require("../../tests/import-samples.json");

for (const {raw_text, segments} of samples) {
  const parsed = parseText(raw_text);
  assert.deepEqual(parsed.segments, segments);
  assert.deepEqual(parsed.issues, []);
}
const raw = "\ufeffNỘI. BẾP – CHIỀU\r\nHuy dừng lại.\r\n\rMẸ (O.S.)\nCon ơi.\nVào đây.\r\n\r\nEXT. ROAD - NIGHT\nA car passes. 🎥\n";
const lines = readText(raw);
assert.equal(lines.map(l => l.text + l.end).join(""), raw);
assert.equal(decodeFile(new TextEncoder().encode(raw)), raw);
assert.deepEqual(parseText(raw).segments, [
  {from:1,to:1,role:"heading",scene:0},
  {from:2,to:2,role:"action",scene:0,block:0},
  {from:3,to:3,role:"blank"},
  {from:4,to:4,role:"speaker",scene:0,block:1},
  {from:5,to:6,role:"dialogue",scene:0,block:1},
  {from:7,to:7,role:"blank"},
  {from:8,to:8,role:"heading",scene:1},
  {from:9,to:9,role:"action",scene:1,block:0},
  {from:10,to:10,role:"blank"},
]);
const roles = raw => parseText(raw).segments.map(s => s.role);
for (const heading of ["int. KITCHEN", "EXT. HOUSE", "I/E. CAR", "INT./EXT. CAR",
    "NGOẠI. NGÕ", "NỘI/NGOẠI. NHÀ", "NỘI. HÈ".normalize("NFD")]) {
  assert.deepEqual(roles(heading + "\nTime passes."), ["heading","action"]);
}
assert.deepEqual(roles("INT. ROOM\n\nMẸ\nXin chào.\n\nHUY\nVâng."),
  ["heading","blank","speaker","dialogue","blank","speaker","dialogue"]);
assert.deepEqual(roles("EXT. SEA\nMột ngọn sóng.\nRồi một ngọn nữa."), ["heading","action"]);
assert.deepEqual(roles("EXT. SEA\n10:30 The boat arrives."), ["heading","action"]);
assert.deepEqual(roles("INT. ROOM\nMẸ: Con về rồi."), ["heading","inline_dialogue"]);
for (const snippet of ["RẦM!", "CẮT ĐẾN:", "MẸ", "MẸ: Chào", "CẢNH 2",
    "## Cảnh bếp", "NGƯỜI ĐI ĐƯỜNG\nNhìn sang.", "(thì thầm)", "12 GIỜ"]) {
  const p = parseText("EXT. SEA\n\n" + snippet);
  assert.ok(p.issues.some(i => i.line === 3), snippet);
}
assert.ok(parseText("A small boat.\nEXT. SEA\nRain.").issues.some(i => i.code === "missing_heading"));
assert.ok(parseText("EXT. SEA\nINT. ROOM\nRain.").issues.some(i => i.code === "empty_scene"));
assert.ok(parseText("INT. ROOM\n\nMẸ\n(thì thầm)\nChào.").issues.some(i => i.line === 4));
assert.throws(() => decodeFile(new Uint8Array([0xff,0xfe])));
assert.throws(() => decodeFile(new Uint8Array(1024 * 1024 + 1)), /file_limit/);
for (const bad of ["", "\ufeff  \n", "a\0b", "\ud800", "\udc00", "a\n".repeat(20000), "🎬".repeat(200001)]) {
  assert.throws(() => readText(bad));
}
assert.equal(readText("🎬".repeat(200000)).length, 1);
assert.equal(readText("a\r\n".repeat(19999)).length, 20000);
const longTalk = parseText("INT. ROOM\n\nMẸ\n(thì thầm)\nCon ngủ đi.\nĐƯỢC RỒI!\nNgủ nhé.");
assert.deepEqual(longTalk.segments.filter(s => s.role === "dialogue"), [
  {from:4, to:7, role:"dialogue", scene:0, block:0},
]);
assert.ok(parseText("EXT. SEA\n\nCỬA MỞ\nHuy bước ra.").issues.some(i=>i.line===3));
assert.ok(parseText("EXT. SEA\n\nMẸ\nHUY: Dạ!").issues.some(i=>i.line===3));
console.log("PASS imported text: offsets, bilingual scenes, dialogue, ambiguous lines and limits");
