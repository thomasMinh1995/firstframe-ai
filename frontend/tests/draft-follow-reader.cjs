const assert=require('node:assert/strict');
const {draftRunSummary,workflowItemDisplay,parentWorkflowItems,nextDraftFollow,draftReaderHeading}=require(process.argv[2]+'/draftWorkflowState.js');
const make=(id,status='completed',kind=id)=>({id,kind,status,scene_id:null,children:[],result:{kind,id,candidate_revision:3},started_at:null,finished_at:null,error_code:null});
const review={...make('review','running'),children:[{...make('review:a','running','review_scene'),scene_id:'a'}]};
const run={id:'r',project_id:'p',status:'running',step:'review',candidate_revision:3,completed_scenes:3,total_scenes:3,adopted_revision:null,cancel_requested:false,workflow_items:[...['analysis','intent','plan','plan_review','outline'].map(id=>make(id)),{...make('write:a','completed','write'),scene_id:'a'},review,make('draft')]};
const snapshot=JSON.stringify(run);
assert.match(draftRunSummary(run),/Đã viết 3\/3 cảnh · Đang góp ý/);
assert.deepEqual(workflowItemDisplay(run.workflow_items.at(-1),run),{label:'Đã viết xong · Đang chờ góp ý',complete:false});
assert.equal(parentWorkflowItems(run.workflow_items).filter(i=>workflowItemDisplay(i,run).complete).length,6,'draft card cannot imply completion while review is running');
assert.match(draftRunSummary({...run,status:'ready'}),/^Toàn bộ nháp sẵn sàng/);
assert.equal(workflowItemDisplay(make('draft'),{...run,status:'ready'}).complete,true);
assert.match(draftRunSummary({...run,status:'partial',review_error:'missing'}),/Nháp đã lưu một phần.*Góp ý chưa hoàn tất/);
assert.equal(workflowItemDisplay(make('draft'),{...run,status:'partial'}).complete,false);
assert.match(draftRunSummary({...run,adopted_revision:4}),/^Đã nhận vào workspace/);
assert.match(draftRunSummary({...run,status:'cancelled',cancel_requested:true}),/^Lượt đã kết thúc/);
assert.equal(JSON.stringify(run),snapshot,'status projection preserves saved progress');
require.extensions['.css']=()=>{};
const React=require('react'),{renderToStaticMarkup}=require('react-dom/server');
const {DraftWorkflow}=require(process.argv[2]+'/DraftWorkflow.js');
const markup=renderToStaticMarkup(React.createElement(DraftWorkflow,{run,candidate:null,following:true,onFollowingChange(){},onRead(){}}));
assert.match(markup,/Theo dõi cảnh đang chạy/);
assert.match(markup,/Đã viết xong · Đang chờ góp ý/);
assert.match(markup,/6\/8 bước đã có kết quả/);

// A saved Story plan still needs an author decision before evaluation.
const pendingPlan={...run,status:'partial',step:'plan_review',continue_block_reason:'pending_turn',
  workflow_items:[make('analysis'),make('intent'),make('plan'),make('plan_review','skipped'),
    make('outline','pending'),make('write','pending'),make('review','pending'),{...make('draft','pending'),result:null}]};
const {UiLanguageProvider}=require(process.argv[2]+'/UiLanguage.js');
const renderRun=(value,initial='vi')=>renderToStaticMarkup(React.createElement(UiLanguageProvider,{enabled:true,initial},
  React.createElement(DraftWorkflow,{run:value,candidate:null,following:false,onFollowingChange(){},onRead(){}})));
const pendingBefore=JSON.stringify(pendingPlan);
const planMarkup=renderRun(pendingPlan);
assert.ok(planMarkup.includes('3/8 bước đã có kết quả · 1 bước cần xem'),'pending_turn must count the saved plan once');
assert.match(planMarkup,/Cần duyệt phần thân/);
assert.match(renderRun(pendingPlan,'en'),/3\/8 steps with results · 1 step needs attention/);
const planCard=planMarkup.split('data-workflow-id="plan"')[1].split('</li>')[0];
assert.doesNotMatch(planCard,/draft-workflow-check|aria-current="step"/);
assert.equal(workflowItemDisplay(make('plan'),pendingPlan,null,'en').label,'Review the middle of the Story plan');
assert.equal(JSON.stringify(pendingPlan),pendingBefore);
const attention=(change)=>renderRun({...pendingPlan,...change}).match(/· (\d+) bước cần xem/)[1];
assert.equal(attention({workflow_items:pendingPlan.workflow_items.map(i=>i.kind==='plan'?make('plan','warning'):i)}),'1');
assert.equal(attention({workflow_items:pendingPlan.workflow_items.map(i=>i.kind==='intent'?make('intent','warning'):i)}),'2');
assert.equal(attention({workflow_items:pendingPlan.workflow_items.filter(i=>i.kind!=='plan')}),'0');
for(const reason of ['pending_scene',null,'outline_rejected']){
  const clear={...pendingPlan,continue_block_reason:reason};
  assert.equal(attention(clear),'0');
  assert.doesNotMatch(renderRun(clear),/Cần duyệt phần thân/);
  assert.deepEqual(workflowItemDisplay(make('plan'),clear),{label:'Đã có kết quả',complete:true});
}

const {WorkspaceNavigation}=require(process.argv[2]+'/WorkspaceTools.js');
const nav=(project,draftRun,tourStep)=>renderToStaticMarkup(React.createElement(WorkspaceNavigation,{project,draftRun,tourStep}));
assert.match(nav({id:'p',screenplay:null},run),/Chưa nhận nháp vào workspace/);
assert.match(nav({id:'another',screenplay:null},run),/Chưa có kịch bản/);
assert.doesNotMatch(nav({id:'p',screenplay:{}},run),/Chưa nhận nháp/);
assert.match(nav({id:'p',screenplay:{}},run),/Bản đang lưu · Nháp mới chưa nhận/);
for(const step of ['new-project','save'])assert.match(nav({id:'p',screenplay:{}},null,step),/aria-controls="workspace-idea" aria-current="step"/,'non-writing tour steps preserve the current parent');
console.log('PASS status projection, honest draft completion, follow control and project-scoped navigation labels');
const enabled={enabled:true,manual:false};
const editing=nextDraftFollow(enabled,false,false);
assert.deepEqual(editing,{enabled:false,manual:false},'editing clarification alone is resumable');
const paused=nextDraftFollow(editing,false);
assert.deepEqual(paused,{enabled:false,manual:true},'manual scrolling while already editing must remain a manual pause');
assert.deepEqual(nextDraftFollow(paused,false,false),paused,'later field interactions cannot clear a manual pause');
assert.deepEqual(nextDraftFollow(paused,true),enabled,'explicitly enabling follow clears a manual pause');
const candidate={revision:3,project:{screenplay:{scenes:['a','b','c'].map(id=>({id,heading:`Tên cảnh ${id}`,blocks:[{text:'Saved'}]}))}}};
assert.equal(draftReaderHeading({...run,status:'ready'},candidate,'scene:b'),'Toàn bộ nháp sẵn sàng · Đang đọc cảnh 2/3 · Tên cảnh b');
assert.match(draftReaderHeading({...run,status:'ready'},candidate,'scene:b',true),/Đang sửa cảnh 2\/3/);
assert.match(draftReaderHeading({...run,status:'ready'},{...candidate,revision:2}),/^Đang tải nháp đã lưu/);
assert.match(draftReaderHeading({...run,status:'ready'},{...candidate,revision:4}),/^Toàn bộ nháp sẵn sàng/,'a newer confirmed autosave remains ready while the run snapshot catches up');
assert.match(draftReaderHeading({...run,status:'partial'},candidate),/^Nháp đã lưu một phần/);
assert.match(draftReaderHeading({...run,adopted_revision:4},candidate),/^Nháp đã nhận/);
const readyMarkup=renderToStaticMarkup(React.createElement(DraftWorkflow,{run:{...run,status:'ready',workflow_items:run.workflow_items.map(item=>({...item,status:'completed',children:item.children.map(child=>({...child,status:'completed'}))}))},candidate,following:true,onFollowingChange(){},onRead(){}}));
const readingMarkup=saved=>renderToStaticMarkup(React.createElement(DraftWorkflow,{
 run,candidate:saved,following:true,onFollowingChange(){},onRead(){},
}));
assert.match(readingMarkup(candidate),/data-read-opener="summary"/);
assert.doesNotMatch(readingMarkup({...candidate,revision:2}),/data-read-opener="summary"/);
assert.doesNotMatch(readingMarkup({revision:3,project:{screenplay:{scenes:[]}}}),/data-read-opener="summary"/);
assert.match(readyMarkup,/Nháp Firstframe chưa nhận/);
assert.match(readyMarkup,/draft-workflow-current is-active/,'ready status retains its sticky anchor');
assert.match(readyMarkup,/Đã hoàn tất 3 cảnh · Nháp đã lưu/);
assert.match(readyMarkup,/>Đọc nháp<\/button>/);
console.log('PASS follow intent, manual pause preservation, ready reader context and stable completion status');
