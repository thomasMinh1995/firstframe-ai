// Run against TypeScript compiled to a temporary CommonJS directory.
const assert = require('node:assert/strict');
const { applyProgress, progressLanguage, progressCopy } = require(process.argv[2] + '/progressState.js');
const { streamProjectOperation, projectRequest, editableProject } = require(process.argv[2] + '/projectsApi.js');
const project = { id:'p1', title:'lab coach', updated_at:'now', revision:1, response_language:'en', idea:'untouched', constraints:[], answers:[], analysis:null, draft:null, feedback:null, feedback_is_current:false, versions:[], clarification_history:[] };
let steps = [];
for (const stage of ['prepare','fidelity','fidelity_audit','fidelity_audit','saving']) {
  steps = applyProgress(steps, {stage,status:'active'});
  steps = applyProgress(steps, {stage,status:'completed'});
}
assert.deepEqual(steps.map(s=>[s.stage,s.occurrence]), [['prepare',1],['fidelity',1],['fidelity_audit',1],['fidelity_audit',2],['saving',1]]);
assert.equal(steps.some(s=>s.stage==='evaluation'),false); // Skipped critic never shown as waiting/completed.
assert.equal(steps.every(s=>s.status==='completed'),true);
assert.equal(progressLanguage('en'),'en');
assert.equal(progressLanguage('auto'),'vi');
assert.notEqual(progressCopy.vi.stages.fidelity, progressCopy.en.stages.fidelity);
const snapshot = JSON.stringify(project);
function stream(text, chunkSize=7) {
 const bytes = new TextEncoder().encode(text);
 return new Response(new ReadableStream({start(controller) {
   for(let i=0;i<bytes.length;i+=chunkSize) controller.enqueue(bytes.slice(i,i+chunkSize));
   controller.close();
 }}));
}
(async()=>{
 let received=[];
 global.fetch=async()=>stream('\n'+JSON.stringify({type:'progress',stage:'fidelity',status:'active'})+'\n'+JSON.stringify({type:'result',project:{...project,title:'Tiếng Việt – lab coach'}}));
 const result=await streamProjectOperation(project,'review',e=>received.push(e),'en');
 assert.equal(result.title,'Tiếng Việt – lab coach');
 assert.equal(received[0].stage,'fidelity');
 assert.equal(JSON.stringify(project),snapshot);
 global.fetch=async()=>stream(JSON.stringify({type:'progress',stage:'fidelity',status:'completed'})+'\n');
 await assert.rejects(()=>streamProjectOperation(project,'review',()=>{},'en'),/Connection interrupted/);
 global.fetch=async()=>stream(JSON.stringify({type:'error',detail:'Revision conflict'})+'\n');
 await assert.rejects(()=>streamProjectOperation(project,'review',()=>{}),/Revision conflict/);
 global.fetch=async()=>stream(JSON.stringify({type:'result',project:{...project,id:'other'}})+'\n');
 await assert.rejects(()=>streamProjectOperation(project,'review',()=>{},'en'),/Invalid response/);
 global.fetch=async()=>{throw new Error('offline')};
 await assert.rejects(()=>streamProjectOperation(project,'review',()=>{},'en'),/Your edits are preserved/);
 assert.equal(JSON.stringify(project),snapshot);
 for (const invalid of ['null', '{bad json', '[]']) {
   global.fetch=async()=>stream(invalid+'\n');
   await assert.rejects(()=>streamProjectOperation(project,'review',()=>{},'en'),/Invalid response/);
 }
 // Deterministic timer: advance only the 45-second inactivity deadline, no real waiting.
 const realSetTimeout = global.setTimeout;
 const realClearTimeout = global.clearTimeout;
 let deadline, cleared=0, cancellations=0;
 global.setTimeout = (callback, ms) => { assert.equal(ms,45000); deadline=callback; return 1; };
 global.clearTimeout = () => { cleared++; };
 try {
   global.fetch=(_url,{signal})=>new Promise((_resolve,reject)=>{
     signal.addEventListener('abort',()=>reject(new Error('aborted')));
   });
   let run=streamProjectOperation(project,'review',()=>{},'en');
   deadline();
   await assert.rejects(()=>run,/Connection interrupted/);
   let body;
   global.fetch=async(_url,{signal})=>{
     const response=new Response(new ReadableStream({
       start(controller){body=controller;signal.addEventListener('abort',()=>{cancellations++;controller.error(new Error('aborted'));});}
     }));
     return response;
   };
   run=streamProjectOperation(project,'review',()=>{},'en');
   await Promise.resolve(); await Promise.resolve();
   const beforeHeartbeat=deadline;
   body.enqueue(new TextEncoder().encode('\n'));
   for(let i=0;i<5;i++) await Promise.resolve();
   assert.notEqual(deadline,beforeHeartbeat,'heartbeat resets inactivity deadline');
   deadline();
   await assert.rejects(()=>run,/Connection interrupted/);
   assert.equal(cancellations,1);
   assert.ok(cleared>=3);
 } finally { global.setTimeout=realSetTimeout; global.clearTimeout=realClearTimeout; }
 const update=(completed_excerpts,total_excerpts=23)=>({
   type:'progress',stage:'screenplay_review_validation',status:'completed',completed_excerpts,total_excerpts
 });
 const stepsIn=[update(0),update(20),update(4),update(21,100),update('21'),update(-1),update(24),update(21.5),
   {type:'progress',stage:'screenplay_review',status:'active'},update(23)];
 const events=[];
 global.fetch=async()=>stream([...stepsIn,{type:'result',project}].map(e=>JSON.stringify(e)).join('\n'));
 await streamProjectOperation(project,'screenplay-reviews',e=>events.push(e),'vi',undefined,undefined,false,{version:1});
 assert.deepEqual(events.map(e=>e.completed_excerpts),[0,20,...Array(7).fill(undefined),23]);
 const {SceneProgress,advanceSceneTask}=require(process.argv[2]+'/SceneProgress.js');
 const {UiLanguageProvider}=require(process.argv[2]+'/UiLanguage.js');
 const h=require('react').createElement;
 const render=(task,folded=false,initial='vi')=>require('react-dom/server').renderToStaticMarkup(
   h(UiLanguageProvider,{initial,enabled:true},h(SceneProgress,{task,folded,number:3})));
 const first={tool:'feedback',stage:'submitted',input:{request_id:'one'},status:'running'};
 const part=events.slice(0,-1).reduce(advanceSceneTask,first);
 assert.match(render(part),/20\/23/);
 assert.match(render(part,true),/20\/23/);
 assert.doesNotMatch(render(first),/20\/23/);
 assert.ok(render(part,true,'en').includes('Checked 20/23 excerpts'));
 assert.ok(render({...part,status:'failed'}).includes('20/23'));
 assert.ok(render(advanceSceneTask(first,{stage:'screenplay_review',status:'active'})).includes('Đang đọc Cảnh 3'));
 const full=advanceSceneTask(part,events.at(-1));
 assert.match(render(full),/Đang tổng hợp/);
 assert.match(render(advanceSceneTask(full,{status:'active',stage:'screenplay_review_save'})),/Đang lưu góp ý/);
 assert.doesNotMatch(render(full),/Xem góp ý/);
 const contextProject = { ...project, author_context: { idea: project.idea, constraints: [],
   clarifications: [{ question: 'Saved question', answer: 'Chưa quyết định', input_index: null }], pending_questions: [] },
   feedback_source: null };
 global.fetch=async()=>Response.json(contextProject);
 assert.deepEqual(await projectRequest('/p1'), contextProject);
 assert.equal('author_context' in editableProject(contextProject), false, 'read projection is never submitted as an edit');
 assert.equal('feedback_source' in editableProject(contextProject), false, 'feedback source cannot be rebound by an edit');
 global.fetch=async()=>Response.json({ ...contextProject, author_context: { ...contextProject.author_context,
   pending_questions: [{ question: 'Cannot navigate here', input_index: -1 }] } });
 await assert.rejects(()=>projectRequest('/p1'), /Nội dung đang sửa được giữ nguyên/);
 global.fetch=async()=>Response.json({ ...contextProject, feedback_source: { artifact_id: 'missing snapshot' } });
 await assert.rejects(()=>projectRequest('/p1'), /Nội dung đang sửa được giữ nguyên/);
 const generation = { id: 'g1', created_at: 'now', source_revision: 1, source_content: 'saved source',
   context: contextProject.author_context, draft: { title: 'Recovered plan', logline: '',
     sections: [{ title: 'Ending', purpose: '', content: 'The fan stops.' }] },
   critic_status: 'failed', applied_revision: null, feedback: null, feedback_source: null };
 const recovered = { ...contextProject, plan_generations: [generation], applicable_plan_ids: ['g1'] };
 global.fetch=async()=>Response.json(recovered);
 assert.deepEqual(await projectRequest('/p1'), recovered);
 assert.equal('plan_generations' in editableProject(recovered), false);
 assert.equal('applicable_plan_ids' in editableProject(recovered), false);
 for (const patch of [{ critic_status: 'passed' }, { source_revision: -1 }, { applied_revision: -1 },
   { draft: null }, { context: null }, { feedback: { passed: true } }]) {
   global.fetch=async()=>Response.json({ ...recovered, plan_generations: [{ ...generation, ...patch }] });
   await assert.rejects(()=>projectRequest('/p1'), /Nội dung đang sửa được giữ nguyên/);
 }
 assert.equal(generation.critic_status, 'failed', 'validation never changes recovery data');
 const originalTimeout=AbortSignal.timeout;
 const saveController=new AbortController();
 AbortSignal.timeout=(ms)=>{assert.equal(ms,45000);return saveController.signal;};
 try {
   global.fetch=(_url,{signal})=>new Promise((_resolve,reject)=>signal.addEventListener('abort',()=>reject(new Error('aborted'))));
   const save=projectRequest('/p1','PUT',project);
   saveController.abort();
   await assert.rejects(()=>save,/Bản đang sửa vẫn được giữ/);
   assert.equal(JSON.stringify(project),snapshot);
 } finally { AbortSignal.timeout=originalTimeout; }
 console.log('Progress state, repeated/skipped stages, locale, UTF-8 stream, disconnect, conflict and immutable input checks passed');
})().catch(error=>{console.error(error);process.exitCode=1});
const React = require('react');
const { renderToStaticMarkup } = require('react-dom/server');
const { OperationProgress } = require(process.argv[2] + '/OperationProgress.js');
const timing = {kind:'review',startedAt:0,finishedAt:2000};
const render = (language, steps, failed, dirty = false) => renderToStaticMarkup(React.createElement(OperationProgress,{language,steps,failed,timing,dirty}));
const unsaved = render('en',[{stage:'prepare',occurrence:1,status:'failed'}],true);
assert.match(unsaved,/Changes could not be saved/);
assert.doesNotMatch(unsaved,/reopen the project before retrying/);
const saved = render('vi',[{stage:'prepare',occurrence:1,status:'completed'},{stage:'fidelity',occurrence:1,status:'failed'}],true);
assert.match(saved,/Nội dung đã lưu trước khi gọi Firstframe/);
assert.doesNotMatch(saved,/Đã hoàn tất và lưu/);
assert.match(render('en',steps,false),/Completed and saved/);
assert.match(render('en',steps,false),/Check the evidence and proposed revision.*\(2\)/);
console.log('Rendered progress: unsaved/saved failures, success, repeated audit and bilingual labels passed');

const dirtyFailure = render('en',[{stage:'prepare',occurrence:1,status:'completed'}],true,true);
assert.match(dirtyFailure,/You have unsaved edits/);
assert.match(dirtyFailure,/Save or download a JSON backup before reloading/);
assert.doesNotMatch(dirtyFailure,/Content saved before the request to Firstframe/);
assert.match(render('vi',steps,false,true),/Các thay đổi mới trên màn hình chưa được lưu/);

const { planProgressGroups } = require(process.argv[2] + '/progressState.js');
let pipeline = [{ stage: 'prepare', status: 'completed', occurrence: 1 }];
let groups = planProgressGroups(pipeline);
assert.equal(groups.length, 3);
assert.equal(groups[1].children.find(s => s.stage === 'planning').status, 'pending');
pipeline = applyProgress(pipeline, {stage:'plan_choices',status:'active'});
pipeline = applyProgress(pipeline, {stage:'plan_choices',status:'failed'});
groups = planProgressGroups(pipeline);
assert.equal(groups[0].status, 'failed');
assert.equal(groups[1].children.every(s => s.status === 'pending'), true, 'failed checks never imply AI ran');
for (const stage of ['planning_context','planning','planning_structure','plan_checkpoint','evaluation','plan_save']) {
 pipeline = applyProgress(pipeline, {stage,status:'active'});
 pipeline = applyProgress(pipeline, {stage,status:'completed'});
}
groups = planProgressGroups(pipeline);
assert.equal(groups[0].status, 'failed', 'later events cannot erase a failed child');
assert.equal(groups[1].status, 'completed');
assert.equal(groups[2].status, 'completed');
console.log('Nested plan progress checks passed: planned/pending children, real status events, failure preservation and checkpoints.');

const retry = ['plan_checkpoint','evaluation','fidelity_audit','evaluation','fidelity_audit','plan_save'].map((stage,i)=>({stage,status:'completed',occurrence:i+1}));
assert.deepEqual(planProgressGroups(retry)[2].children.map(step=>step.stage), retry.map(step=>step.stage), 'nested progress keeps real critic/audit retry order');

const { operationProgressGroups, processTitles } = require(process.argv[2] + '/progressState.js');
const workflows = {
 analyze: ['prepare','reasoning_context','reasoning','reasoning_validation','saving'],
 plan: ['prepare','plan_choices','planning_context','planning','planning_structure','plan_checkpoint','evaluation','plan_save'],
 review: ['prepare','fidelity','fidelity_audit','evaluation','fidelity_audit','saving'],
 'scene-suggestions': ['prepare','scene_source','scene_checkpoint','staging_generation','staging_validation','scene_proposal_save'],
 'scene-sketches': ['prepare','sketch_checkpoint','sketch_generation','sketch_validation','sketch_save'],
 'screenplay-proposals': ['prepare','screenplay_source','screenplay_checkpoint','screenplay_generation','screenplay_validation','screenplay_proposal_save'],
 'screenplay-reviews': ['prepare','screenplay_review_source','screenplay_review_checkpoint','screenplay_review','screenplay_review_validation','screenplay_review_save'],
};
for (const [kind, stages] of Object.entries(workflows)) {
 let events=[];
 for(const stage of stages) {
  events=applyProgress(events,{stage,status:'active'});
  const running=operationProgressGroups(kind,events);
  assert.equal(running.some(g=>g.status==='active'),true,kind);
  events=applyProgress(events,{stage,status:'completed'});
 }
 const done=operationProgressGroups(kind,events,'completed');
 assert.equal(done.every(g=>g.status==='completed'),true,kind);
 assert.equal(done.flatMap(g=>g.children).length,events.length,`${kind}: no phantom/skipped stages after success`);
 assert.equal(done.every(g=>processTitles.vi[kind][['prepare','develop','review'].indexOf(g.id)]),true);
 const failed=operationProgressGroups(kind,[{stage:'prepare',status:'failed',occurrence:1}],'failed');
 assert.equal(failed[0].status,'failed');
 assert.equal(failed.slice(1).flatMap(g=>g.children).every(s=>s.status==='pending'),true);
 const interrupted=operationProgressGroups(kind,[{stage:stages[2],status:'active',occurrence:1}],'failed');
 assert.equal(interrupted.flatMap(g=>g.children).some(s=>s.status==='active'),false,`${kind}: interrupted operations must stop spinning`);
 assert.equal(interrupted.some(g=>g.status==='interrupted'),true);
}
const unknown=operationProgressGroups('scene-suggestions',[{stage:'future_backend_step',status:'active',occurrence:1}]);
assert.equal(unknown[1].children[0].stage,'future_backend_step');
assert.equal(operationProgressGroups('review',[]).flatMap(g=>g.children).some(s=>s.stage==='evaluation'),false,'optional critic is never invented');
console.log('All seven workflows: real stage grouping, conditional/skipped steps, failure, interruption and unknown events passed.');
