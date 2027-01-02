const assert = require('node:assert/strict');
const api = require(process.argv[2] + '/projectsApi.js');
const {matchesOpening, startFirstScene} = require(process.argv[2] + '/openingRequest.js');

async function check() {
  const source = {id:'s', title:'Bếp', action:'  Lan mở ô.\n'};
  const outline = {id:'o', version:4, scenes:[source], source:{id:'plan'}};
  const before = {id:'p', revision:6, scene_outline:outline, screenplay_versions:[{id:'past'}]};
  const request = {request_id:'script', revision:6, first_scene:{scene_id:'s', copy_action:true}};
  const block = {id:'b', kind:'action', speaker:'', text:source.action};
  const scene = {id:'new', source_scene_id:'s', heading:'Bếp', blocks:[block]};
  const script = {id:'script', version:1, source_revision:6, source_outline:outline, scenes:[scene]};
  const after = {...before, revision:7, screenplay:script};
  assert.equal(matchesOpening(before, request, after),true);
  for (const change of [{id:'other'}, {revision:8}, {scene_outline:null}, {screenplay_versions:[]},
    {screenplay_selections:[{}]}]) assert.ok(!matchesOpening(before, request, {...after,...change}));
  for (const diff of [{id:'foreign'}, {version:2}, {source_revision:5}, {scenes:[scene,scene]},
    {source_outline:{...outline,version:5}}, ...[{source_scene_id:'other'}, {heading:'Kho'},
      {blocks:[]}, {blocks:[block,block]}, {blocks:[{...block,text:source.action.trim()}]},
      {blocks:[{...block,kind:'dialogue'}]}].map(s=>({scenes:[{...scene,...s}]}))])
    assert.ok(!matchesOpening(before, request, {...after,screenplay:{...script,...diff}}));

  const calls = [];
  api.projectRequest = async (_,method) => {
    calls.push(method ?? 'GET');
    if (method) throw new Error('lost');
    return before;
  };
  assert.equal(await startFirstScene(before,request,false),null);
  assert.deepEqual(calls.splice(0),['POST','GET']);
  api.projectRequest = async (_,method) => { calls.push(method ?? 'GET'); return after; };
  assert.equal(await startFirstScene(before,request,true),after);
  assert.deepEqual(calls.splice(0),['GET']);
  api.projectRequest = async (_,method) => {
    calls.push(method);
    throw new api.ProjectRequestError('conflict',409);
  };
  await assert.rejects(startFirstScene(before,request,false),{status:409});
  assert.deepEqual(calls,['POST']);
}
check().catch(error=>{console.error(error);process.exitCode=1;});
