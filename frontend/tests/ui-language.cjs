const assert = require("node:assert/strict");
const path = require("node:path");
const {readUiLanguage,interfaceCopy} = require(path.join(process.argv[2],"language.js"));
assert.equal(typeof readUiLanguage,"function","UI preferences must have a separate parser");
for (const value of [undefined,"auto","EN","de","","vi","en;"]) assert.equal(readUiLanguage(value),"vi");
assert.equal(readUiLanguage("en"),"en");
assert.deepEqual(Object.keys(interfaceCopy.vi).sort(),Object.keys(interfaceCopy.en).sort());
assert.equal(interfaceCopy.en.label,"Interface language");
console.log("PASS interface language preference and copy");
