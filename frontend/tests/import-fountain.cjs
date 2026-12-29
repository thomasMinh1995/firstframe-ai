const assert = require("node:assert/strict");
const {parseText} = require(process.argv[2] + "/screenplayImport/text.js");
const raw = ".BẾP\n!MẸ\n\n@Huy\nMình về nhé.\n\n...còn mưa.";
const f = text => parseText(text, "fountain");
const result = f(raw);
assert.deepEqual(result.segments.map(s=>[s.role,s.strip_marker]), [
  ["heading","."],["action","!"],["blank",undefined],["speaker","@"],
  ["dialogue",undefined],["blank",undefined],["action",undefined],
]);
assert.deepEqual(result.issues, []);
assert.equal(result.lines.map(l=>l.text+l.end).join(""), raw);
assert.equal(parseText(raw).segments.some(s=>s.strip_marker),false);
assert.deepEqual(f("EXT. SEA\n\n@Nam\nI'm here.\n!HEY!\n.Đường").segments.map(s=>s.role),
  ["heading","blank","speaker","dialogue","action","heading"]);
for (const text of ["[[ghi chú]]","@Huy","(nhỏ giọng)","CUT TO:",">FADE OUT",
    "### Bếp","===", "AN ^", "INT. ROOM #45#", "Title: Rain", "/* hidden */","**Lặng**",
    "A [[note]] here", "Rain *again*", "~Singing"]) {
  assert.ok(f("INT. ROOM\n\n"+text).issues.some(i=>i.line===3),text);
}
const notes=f("/*\nINT. NOT A SCENE\nNAME\nLine\n*/\nEXT. SEA\nRain.");
assert.equal(notes.segments.filter(s=>s.role==="heading").length,1);
assert.deepEqual(notes.issues.map(i=>i.line),[1,2,3,4,5]);
assert.ok(notes.segments.slice(0,5).every(s=>s.role==="source"));
assert.equal(f("INT. ROOM\n\n@An\n\nNext").segments.some(s=>s.role==="speaker"),false);
assert.equal(f("...Tối\n.123\n. Cảnh").segments.filter(s=>s.role==="heading").length,1);
console.log("PASS Fountain: forced elements, dialogue stops, notes, exceptions and intact source");
