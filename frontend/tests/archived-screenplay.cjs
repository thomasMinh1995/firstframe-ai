const assert=require('node:assert/strict');
const {workspaceJourney}=require(process.argv[2]+'/workspaceToolState.js');
const {guideFacts,suggestNext,pdfHelp}=require(process.argv[2]+'/guideRules.js');
const base={idea:'Chiếc ô',draft:null,screenplay:null,screenplay_versions:[]};
const archived={...base,screenplay_versions:[{id:'private-id',screenplay:{scenes:[]}}]};
const canRead=p=>workspaceJourney(p,false).find(step=>step.id==='workspace-export').available;
assert.equal(canRead(base),false);
assert.equal(canRead(archived),true,'Read & export must remain accessible after replacing the outline');
const facts=guideFacts(archived,{hasScreenplay:false});
assert.equal(facts.script,false);
assert.ok(!JSON.stringify(facts).includes('private-id'));
assert.match(pdfHelp({...facts,pdf:'ready'}),/Đọc & xuất/);
assert.equal(suggestNext({...facts,stage:'workspace-export',pdf:'ready'}).target,'reader');

const {matchesRestore}=require(process.argv[2]+'/restoreScreenplay.js');
const source={id:'a',version:2,scenes:[{heading:'Bếp'}],source_outline:{id:'old'}};
const before={id:'p',revision:9,screenplay:null,scene_outline:{id:'new'},screenplay_versions:[
  {id:'last',screenplay:{id:'b',version:8}},{id:'read',screenplay:source}
]};
const after={...before,revision:10,screenplay:{...source,version:9}};
assert.ok(matchesRestore(before,'read',after));
assert.ok(!matchesRestore(before,'last',after));
for(const change of [{revision:11},{id:'other'},{screenplay_versions:[]},{scene_outline:{id:'old'}}])
  assert.ok(!matchesRestore(before,'read',{...after,...change}));
for(const change of [{version:3},{id:'b'},{scenes:[]},{source_outline:{id:'new'}}])
  assert.ok(!matchesRestore(before,'read',{...after,screenplay:{...after.screenplay,...change}}));
