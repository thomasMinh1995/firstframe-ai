// pnpm test discovers this suite. Parse source to catch duplicated keys before JS can overwrite them.
const ts = require("typescript");
const fs = require("node:fs");
const path = require("node:path");
const assert = require("node:assert/strict");
const root = path.resolve(__dirname,"../app");
const {labelsFor} = require(path.join(process.argv[2],"labels.js"));
function parse(name) {
  return ts.createSourceFile(name,fs.readFileSync(path.join(root,name),"utf8"),ts.ScriptTarget.Latest,true);
}
function visit(node, inspect) {
  inspect(node);
  ts.forEachChild(node, child => visit(child, inspect));
}

const catalogs = new Map();
function slots(text) {
  assert.ok(typeof text === "string" && text.trim(), "Empty label");
  assert.doesNotMatch(text, /<\/?[a-z][^>]*>|&(?:amp|lt|gt|quot|#\d+);/i);
  assert.doesNotMatch(text.replace(/\{\d+\}/g,""), /[{}]/);
  return [...text.matchAll(/\{(\d+)\}/g)].map(m=>Number(m[1])).sort((a,b)=>a-b);
}
function verify(key,value) {
  const args = slots(key);
  assert.deepEqual(args,args.map((_,i)=>i),key);
  assert.deepEqual(slots(value),args,key);
}
function checkCall(table,key,args) {
  assert.ok(table.has(key),"Missing label " + key);
  // TypeScript checks tuple spreads and expressions at the call site.
  if (args !== null) assert.equal(slots(key).length,args,key);
}
for (const name of fs.readdirSync(root).filter(f=>f.endsWith("Copy.ts"))) {
  const id = path.basename(name,".ts");
  const table = new Map();
  visit(parse(name), n => {
    if (!ts.isVariableDeclaration(n) || n.name.text !== id) return;
    const object = ts.isAsExpression(n.initializer) ? n.initializer.expression : n.initializer;
    for (const pair of object.properties) {
      const key = pair.name.text;
      assert.ok(!table.has(key), "Repeated key in " + id + ": " + key);
      verify(key,pair.initializer.text);
      table.set(key,pair.initializer.text);
    }
  });
  assert.ok(table.size, "Missing catalog " + id);
  catalogs.set(id,table);
}

// Brand names, retained product/technical terms and the original Vietnamese script in the editor.
const retained = new Map([
  ["DraftRunPanel.tsx",["Story plan ·"]],
  ["Workspace.tsx",["FirstFrame","Story plan"]],
  ["LandingPage.tsx",["FirstFrame"]],
  ["ScreenplayProposals.tsx",["Model:","· prompt"]],
  ["UiLanguage.tsx",["Tiếng Việt","English"]],
  ["datasets/page.tsx",["ID:"]],
  ["prototype/page.tsx",["f","firstframe","PROTOTYPE","VẢI ĐẦU MÙA"]],
]);
function checkFile(file) {
  const translators = new Map();
  visit(file, n => {
    if (ts.isVariableDeclaration(n) && n.initializer && ts.isCallExpression(n.initializer)
      && ["labelsFor","useLabels"].includes(n.initializer.expression.text)) {
      const key = n.initializer.arguments[0].text;
      if (catalogs.has(key)) translators.set(n.name.text,catalogs.get(key));
    }
    if (ts.isCallExpression(n) && translators.has(n.expression.text) && n.arguments.length
      && ts.isStringLiteralLike(n.arguments[0])) {
      checkCall(translators.get(n.expression.text),n.arguments[0].text,n.arguments.some(ts.isSpreadElement) ? null : n.arguments.length-1);
    }
    let value;
    if (ts.isJsxText(n)) value=n.text.trim();
    if (ts.isJsxAttribute(n) && /^(aria-label|title|alt|placeholder|aria-description|aria-valuetext|label)$/.test(n.name.text)
      && n.initializer && ts.isStringLiteralLike(n.initializer)) value=n.initializer.text;
    if (ts.isJsxExpression(n) && n.expression && ts.isStringLiteralLike(n.expression)) value = n.expression.text;
    if (!value || !/\p{L}/u.test(value) || retained.get(file.fileName)?.includes(value)) return;
    // The two versions of the headline use separate emphasis and line breaks.
    if (file.fileName === "LandingPage.tsx" && ts.findAncestor(n, node => ts.isConditionalExpression(node)
      && /\ben\b/.test(node.condition.getText(file)))) return;
    assert.fail(file.fileName + " untranslated JSX label " + value);
  });
}
for (const name of fs.readdirSync(root,{recursive:true}).filter(name=>/\.tsx?$/.test(name))) checkFile(parse(name));
assert.throws(()=>verify("Cảnh {0}", "Scene {1}"));
assert.throws(()=>verify("Cảnh {0}", "Scene"));
assert.throws(()=>verify("Mở", "<b>Open</b>"));
assert.throws(()=>checkCall(new Map(),"Mở",0));
const vi = "Ý tưởng {0}";
const example = { [vi]: "Idea {0}" };
assert.equal(labelsFor(example,"en")(vi,"$& {0}"),"Idea $& {0}");
assert.equal(labelsFor({},"en")(vi,"Huy"),"Ý tưởng Huy");
console.log("PASS",catalogs.size,"catalogs,",Array.from(catalogs.values(),x=>x.size).reduce((a,b)=>a+b),"labels");
