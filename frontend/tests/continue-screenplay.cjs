const assert = require("node:assert/strict");
const api = require(process.argv[2] + "/projectsApi.js");
const {appendRequest, continueScreenplay, verifyAppend} = require(process.argv[2] + "/continueScreenplay.js");

async function check() {
  const scene = {id:"a", title:"Bếp", action:"Cha đặt thư."};
  const frozen = {id:"plan", version:1, source:{id:"source"}, scenes:[scene]};
  const outline = {...frozen, version:2, scenes:[scene, {...scene,id:"b"}]};
  const old = {id:"old", version:4, source_outline:frozen, scenes:[
    {id:"first",source_scene_id:"a",heading:"Bếp sau mưa",blocks:[{speaker:"Lan",text:"Mẹ ơi."}]}]};
  const before = {id:"p",revision:6,screenplay:old,scene_outline:outline,
    scene_handoff:{outline_id:"plan",version:2,project_revision:6,scenes:outline.scenes}};
  for (const diff of [{id:"other"}, {source:{id:"other"}}, {scenes:[...outline.scenes].reverse()},
    {scenes:[{...scene,action:"Đổi"},outline.scenes[1]]}, {scenes:[scene]}, {provenance:{"m2:a:title":{}}}])
    assert.equal(appendRequest({...before,scene_outline:{...outline,...diff}}),null);
  for (const diff of [{revision:7}, {scene_target_changed:true}, {import_version_id:"pdf"}, {scene_handoff:null}])
    assert.equal(appendRequest({...before,...diff}),null);
  const request = appendRequest(before);
  assert.deepEqual(request,{mode:"append",request_id:request.request_id,revision:6,screenplay_id:"old",
    screenplay_version:4,outline_id:"plan",outline_version:2});
  const added = {id:"new",source_scene_id:"b",heading:"Bếp",blocks:[]};
  const next = {id:request.request_id,version:1,source_revision:6,source_outline:outline,scenes:[...old.scenes,added]};
  const after = {...before,revision:7,screenplay:next,screenplay_versions:[{screenplay:old}]};
  for (const diff of [{revision:8},{id:"q"},{screenplay_versions:[]},{screenplay_selections:[{}]},
    ...[{id:"foreign"},{source_outline:frozen},{scenes:[added]},{scenes:[...old.scenes,{...added,blocks:[{}]}]},
      {scenes:[{...old.scenes[0],blocks:[]},added]}].map(value=>({screenplay:{...next,...value}}))])
    assert.equal(verifyAppend(before,request,{...after,...diff}),"changed");
  const calls = [];
  let failure = new Error("lost"), saved = after;
  api.projectRequest = async (_,method,body) => {
    calls.push(method || "GET");
    if (method === "POST") { assert.deepEqual(body,request); throw failure; }
    return saved;
  };
  assert.equal(await continueScreenplay(before,request,false),after);
  failure = new api.ProjectRequestError("conflict",409);
  saved = {...after,screenplay:old,screenplay_versions:[...after.screenplay_versions,{screenplay:next}]};
  assert.equal(await continueScreenplay(before,request,false),"history");
  saved = before;
  assert.equal(await continueScreenplay(before,request,true),"retry");
  failure = new api.ProjectRequestError("unsupported",422,[]);
  assert.equal(await continueScreenplay(before,request,false),"rejected");
  assert.deepEqual(calls,["POST","GET","POST","GET","GET","POST"]);
}
check().catch(error=>{console.error(error);process.exitCode=1;});
