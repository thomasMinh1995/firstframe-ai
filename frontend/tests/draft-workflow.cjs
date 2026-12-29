const assert=require('node:assert/strict');
const {validProgress,newerRun,cardResult}=require(process.argv[2]+'/draftWorkflowState.js');
const {CandidateAutosave}=require(process.argv[2]+'/candidateAutosave.js');
const item={id:'analysis',kind:'analysis',scene_id:null,status:'completed',started_at:null,finished_at:null,error_code:null,children:[],result:{kind:'analysis',id:'a',candidate_revision:3}};
const run={id:'r',candidate_revision:3,progress_version:1,progress_revision:4,workflow_items:[item],can_continue:false,continue_block_reason:null,continue_block_message:null};
assert.equal(validProgress(run),true);assert.equal(validProgress({}),true);
for(const provider_rejection of ['rate_limited','unavailable',null])assert.equal(validProgress({...run,provider_rejection}),true);
for(const provider_rejection of ['429','503',['unavailable'],true])assert.equal(validProgress({...run,provider_rejection}),false);
for(const bad of [{...run,workflow_items:[{...item,kind:['analysis']}]},{...run,workflow_items:[{...item,status:['completed']}]},{...run,workflow_items:[{...item,result:{...item.result,kind:['analysis']}}]},{...run,progress_version:2},{...run,progress_revision:-1},{...run,workflow_items:[item,item]},{...run,workflow_items:[{...item,status:'fake'}]},{...run,workflow_items:[{...item,result:null}]},{...run,workflow_items:[{...item,result:{...item.result,candidate_revision:'3'}}]},{...run,workflow_items:[{...item,children:[item]}]}])assert.equal(validProgress(bad),false);
assert.equal(newerRun(run,{...run,progress_revision:3}),run);assert.equal(newerRun(run,{...run,candidate_revision:2}),run);assert.equal(newerRun(run,{...run,progress_revision:5}).progress_revision,5);
assert.equal(cardResult(item,{revision:2,project:{}}).target,'');assert.equal(cardResult(item,{revision:3,project:{analysis:{summary:'Ý đồ đã lưu'}}}).text,'Ý đồ đã lưu');assert.equal(cardResult({...item,kind:'write',scene_id:'missing'},{revision:3,project:{screenplay:{scenes:[]}}}),null);assert.equal(cardResult({...item,kind:'review',result:null},{revision:3,project:{screenplay_reviews:[{}]}}).target,'reviews');
const project={draft:null,answers:[],screenplay:null};const q=new CandidateAutosave(async()=>{},async()=>{});q.accept({revision:4,project});q.accept({revision:3,project:{...project,answers:['stale']}});assert.equal(q.getSnapshot().saved.revision,4);q.stop();
console.log('PASS workflow contract and ordering');

const {draftRunSummary,workflowItemDisplay}=require(process.argv[2]+'/draftWorkflowState.js');
const rejected={...run,status:'partial',step:'outline',total_scenes:0,completed_scenes:0,adopted_revision:null,continue_block_reason:'outline_rejected'};
const saved={revision:3,project:{draft:{title:'Bếp'},scene_outline:{scenes:[]}}};
const outline={...item,id:'outline',kind:'outline',result:{...item.result,kind:'outline'}};
assert.equal(cardResult(outline,saved),null);
assert.equal(cardResult(outline,{...saved,project:{scene_outline:{scenes:[{}]}}}).target,'outline');
assert.equal(workflowItemDisplay(outline,rejected,saved).complete,false);
assert.match(draftRunSummary(rejected,saved),/Chưa chuyển sang viết cảnh/);
for(const status of ['partial','interrupted','failed','cancelled','needs_input','running']){
  assert.doesNotMatch(draftRunSummary({...rejected,status,continue_block_reason:null},saved),/Đã viết 0\/|0 cảnh đã lưu/);
}
assert.doesNotMatch(draftRunSummary({...rejected,status:'running',cancel_requested:true}),/Đã viết 0\//);
assert.match(draftRunSummary({...rejected,step:'write',total_scenes:2,completed_scenes:1,continue_block_reason:null}),/Đã viết 1\/2/);
assert.doesNotMatch(draftRunSummary({...rejected,step:'plan',continue_block_reason:null}),/dàn cảnh/i);

const {draftRunSummary:summaryForUi}=require(process.argv[2]+'/draftWorkflowState.js');
assert.equal(summaryForUi({...run,status:'running',step:'write',total_scenes:4,completed_scenes:2},undefined,'en'),
 '2 scenes saved · Writing scene 3');

const {runFailure,continueMessage,repairStopped}=require(process.argv[2]+'/runMessages.js');
const pendingTurn={...run,continue_block_reason:'pending_turn'};
for(const [code,vi,en] of [
 ['missing',/chưa có chuyển biến/i,/missing/i],['repeated',/lặp lại/i,/repeats/i],
 ['closing_quote',/lời thoại cuối/i,/closing line/i],['reserved_cut',/điểm cắt/i,/cut/i],
 ['outside_source',/nguồn/i,/source/i],['unverified',/xác minh/i,/verify/i],
 ['too_long',/quá dài/i,/too long/i],
]){
 const value={...pendingTurn,pending_turn_reason:code};
 assert.match(continueMessage(value,'vi','PRIVATE'),vi);
 assert.match(continueMessage(value,'en','PRIVATE'),en);
}
for(const bad of ['PRIVATE','__proto__','constructor',['missing'],null,{}]){
 for(const language of ['vi','en']){
  const value={...pendingTurn,pending_turn_reason:bad};
  assert.equal(continueMessage(value,language,'legacy'),continueMessage(pendingTurn,language,'legacy'));
  const other={...run,continue_block_reason:'outline_rejected'};
  assert.equal(continueMessage({...other,pending_turn_reason:'missing'},language,'legacy'),
   continueMessage(other,language,'legacy'));
 }
}
const rejectedSpeaker=issue=>runFailure({...rejected,error:'PRIVATE',error_code:'outline_rejected',outline_speaker_issue:issue},'en');
for(const [code,expected] of [['speaker_cast',/cast/],['speaker_cue',/cue/],['speaker_length',/10,000/]]){
 const message=rejectedSpeaker({scene:2,code});
 assert.match(message,/Scene 2/);assert.match(message,expected);assert.doesNotMatch(message,/PRIVATE/);
}
for(const issue of [{code:'PRIVATE',scene:2},{code:'speaker_cast',scene:7},{code:'speaker_cue',scene:'1'},null]){
 assert.equal(rejectedSpeaker(issue),rejectedSpeaker(undefined));
}
assert.match(rejectedSpeaker(undefined),/Outline check failed/);
for(const [reason,expected] of [['empty_cast',/no cast/],['empty_speaker',/missing/],['cast_format',/format/],['not_listed',/not listed/]]){
 const message=rejectedSpeaker({scene:2,code:'speaker_cast',reason});
 assert.match(message,expected);assert.doesNotMatch(message,/PRIVATE/);
}
assert.equal(rejectedSpeaker({scene:2,code:'speaker_cast',reason:'PRIVATE'}),rejectedSpeaker({scene:2,code:'speaker_cast'}));
assert.match(runFailure({error:'internal', provider_rejection:'rate_limited'},'en'), /429/);
assert.match(runFailure({error:'internal', provider_rejection:'unavailable'},'en'), /503/);
assert.ok(!runFailure({error:'Internal error or private prompt'},'en').includes('private'));
assert.match(continueMessage({continue_block_reason:'configuration_changed'},'en',''),/configuration/);
assert.match(runFailure({review_error_code:'invalid_anchor'},'en',true),/link/);

const stopped = {continue_block_reason:'repair_rejected',completed_scenes:0,total_scenes:2};
assert.match(continueMessage(stopped,'en',''),/Check the outline/);
assert.match(continueMessage(stopped,'vi',''),/kiểm tra dàn cảnh/);
assert.match(continueMessage({...stopped,completed_scenes:1},'en',''),/accept the draft/);
const refused = {...stopped,continue_block_reason:'repair_refused',completed_scenes:1};
assert.ok(repairStopped(refused));
assert.match(continueMessage(refused,'vi',''),/1\/2 cảnh.*từ chối.*tự viết tiếp/);
assert.match(continueMessage(refused,'en',''),/1\/2 scenes.*declined.*accept the draft/);
