const assert = require('node:assert/strict');
const {projectRequest, ProjectRequestError,matchesOutline} = require(process.argv[2]+'/projectsApi.js');
const confirmation = {revision:5, outline_id:require('node:crypto').randomUUID(), outline_version:2,
  codes:['scene_count_below_minimum','cut_point']};
const params = {confirmation,scene_count:1,minimum_scenes:2};
const warning = {code:'manual_writing_warning', detail:'Do not parse this message', params};
async function check(status, data, expected) {
  global.fetch = async () => Response.json(data,{status});
  await assert.rejects(projectRequest('/fixture/screenplay','POST',{}), error => {
    assert.ok(error instanceof ProjectRequestError);
    assert.deepEqual(error.warning,expected);
    return true;
  });
}
(async()=>{
  await check(422,warning,params);
  const project={revision:5,scene_outline:{id:confirmation.outline_id,version:2,scenes:[{}],source:{}}};
  assert.ok(matchesOutline(project,params));
  for (const change of [{revision:6},{outline_id:'different'},{outline_version:3}])
    assert.ok(!matchesOutline(project,{...params,confirmation:{...confirmation,...change}}));
  assert.ok(!matchesOutline({...project,import_version_id:'imported'},params));
  assert.ok(!matchesOutline({...project,scene_target_changed:true},params));
  await check(409,warning);
  await check(422,{...warning,code:'invalid_request'});
  for(const codes of [[],['unknown'],['cut_point','cut_point'],['cut_point','unexpected']])
    await check(422,{...warning,params:{...params,confirmation:{...confirmation,codes}}});
  for(const invalid of [{minimum_scenes:1},{scene_count:0},{scene_count:'1'},{confirmation:null}])
    await check(422,{...warning,params:{...params,...invalid}});
})().catch(error=>{console.error(error);process.exitCode=1});
