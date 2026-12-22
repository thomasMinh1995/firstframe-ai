const assert = require('node:assert/strict');
const React = require('react');
const {renderToStaticMarkup} = require('react-dom/server');
const {SceneProgress, resolveSceneTask} = require(process.argv[2]+'/SceneProgress.js');
const {measurement} = require(process.argv[2]+'/streamMetrics.js');
const task = {tool:'feedback',input:{request_id:'r',target_scene_id:'kitchen'},sourceRevision:3,
  projectId:'p',scriptId:'s',stage:'submitted',status:'running'};
const render = changes => renderToStaticMarkup(React.createElement(SceneProgress,
  {task:{...task,...changes}, number:1, folded:false, onStop:()=>{}}));
assert.match(render({}),/Dừng góp ý/);
assert.match(render({tool:'writing'}),/Dừng tạo/);
assert.doesNotMatch(render({sourceRevision:undefined}),/Dừng góp ý/);
assert.match(render({status:'stopping'}),/Đang dừng/);
assert.doesNotMatch(render({status:'stopping'}),/Đã dừng/);
assert.match(render({status:'lost'}),/Kiểm tra kết quả/);
const item={id:'r',target_scene_id:'kitchen',source_screenplay:{id:'s'},source_revision:3,status:'discarded'};
const project={id:'p',screenplay_reviews:[item]};
assert.equal(resolveSceneTask(task,project),null);
assert.equal(resolveSceneTask(task,project,'cancelled').status,'cancelled');
assert.equal(resolveSceneTask(task,{...project,screenplay_reviews:[{...item,source_revision:1}]},'cancelled').status,'lost');
assert.equal(resolveSceneTask(task,{...project,screenplay_reviews:[{...item,status:'ready'}]},'cancelled').status,'lost');
let now=0;
const m=measurement('feedback',()=>now);
now=100;m.stop();now=115;m.stop();now=142;m.end('cancelled');now=170;m.end('error');
assert.equal(m.row.stopMs,42);
assert.equal(m.row.outcome,'cancelled');
const {operationStatus}=require(process.argv[2]+'/streamControl.js');
(async()=>{
  const saved=global.fetch;
  const reply={project_id:'p',operation:'screenplay-reviews',request_id:'r',source_revision:3,status:'cancelled',result_id:null};
  try {
    for (const bad of [{project_id:'q'},{request_id:'late'},{operation:'screenplay-proposals'},
      {source_revision:0},{status:'completed'},{status:'unknown'},{result_id:'other'}]) {
      global.fetch=async()=>Response.json({...reply,...bad});
      await assert.rejects(operationStatus(task));
    }
    global.fetch=async(url,init)=>{
      assert.ok(url.endsWith('/api/projects/p/operations/r/cancel'));
      assert.equal(init.method,'POST');return Response.json({...reply,status:'cancel_requested'});
    };
    assert.equal(await operationStatus(task,true),'cancel_requested');
  } finally {global.fetch=saved}
  console.log('PASS stop controls, scoped response, single timing and durable cancellation');
})().catch(error=>{console.error(error);process.exitCode=1});
