const assert = require('node:assert/strict');
const {sampleScreenplay,landingExample,sampleOutline,sampleSceneBlocks}=require('../app/sampleProject.ts');
assert.equal(typeof sampleScreenplay,'function','Need both full versions of Vải đầu mùa');
const first=sampleScreenplay('before'), revised=sampleScreenplay('after');
assert.deepEqual(first.slice(0,3),revised.slice(0,3));
assert.equal(first.length,4);
assert.deepEqual(first.map(s=>s.source_scene_id),sampleOutline.map(s=>s.id));
assert.deepEqual(first[0].blocks,sampleSceneBlocks);
for (const [scenes,line] of [[first,'before'],[revised,'after']]) {
  const ids=scenes.flatMap(s=>s.blocks.map(b=>b.id));
  assert.equal(ids.length,new Set(ids).size);
  assert.match(scenes[3].heading,/BẾP NHÀ HUY.*TRƯA/);
  assert.ok(scenes.every(s=>s.blocks.length && !/^\d/.test(s.heading)));
  assert.equal(scenes[3].blocks.at(-1).speaker,'MẸ');
  assert.equal(scenes[3].blocks.at(-1).text,landingExample[line]);
  assert.equal(scenes[3].blocks[0].text,landingExample.sceneBlocks[0].text);
}
const {initialSample,readSample}=require('../app/sample/tour/session.ts');
for(const raw of ['bad','{}','null',JSON.stringify({...initialSample,step:5}),JSON.stringify({...initialSample,saved:['evil']}),JSON.stringify({...initialSample,saved:['before']})])
  assert.deepEqual(readSample(raw),initialSample);
const valid={...initialSample,step:1,idea:true};
assert.deepEqual(readSample(JSON.stringify(valid)),valid);
console.log('PASS four-scene sample, both endings and guarded session restore');
