const assert=require('node:assert/strict');
const React=require('react'),{renderToStaticMarkup}=require('react-dom/server');
const {streamProjectOperation}=require(process.argv[2]+'/projectsApi.js');
const {PlanCheckpointReader}=require(process.argv[2]+'/PlanCheckpointReader.js');
const {draftRunSummary}=require(process.argv[2]+'/draftWorkflowState.js');
const context={idea:'Ý tưởng của tác giả',constraints:[],clarifications:[],pending_questions:[]};
const project={id:'p',title:'Tên dự án',updated_at:'now',revision:4,response_language:'vi',idea:context.idea,constraints:[],answers:[],analysis:null,draft:null,feedback:null,feedback_is_current:false,versions:[],clarification_history:[],author_context:context,plan_generations:[]};
const draft={title:'Cánh cửa',logline:'Linh đặt lại chiếc ghế.',sections:[{title:'Ending',purpose:'End',content:'Cửa vẫn mở.'}]};
const source={idea:project.idea,response_language:'vi',constraints:[],answers:[],questions:[],clarifications:{},draft:null};
const generation={id:'g',created_at:'now',source_revision:4,source_content:JSON.stringify(source),context,draft,critic_status:'pending',applied_revision:5,feedback:null,feedback_source:null};
const checkpoint={type:'checkpoint',stage:'plan_checkpoint',generation_id:'g',project:{...project,revision:5,draft,plan_generations:[generation]}};
const final={...checkpoint.project,revision:6,plan_generations:[{...generation,critic_status:'failed'}]};
const encode=e=>new TextEncoder().encode(JSON.stringify(e)+'\n');
const clone=x=>JSON.parse(JSON.stringify(x));
function response(events){return new Response(new ReadableStream({start(c){for(const e of events){const bytes=encode(e);for(let i=0;i<bytes.length;i+=3)c.enqueue(bytes.slice(i,i+3));}c.close();}}));}
(async()=>{
 const original=JSON.stringify(project);let body,url,calls=0,received=[],settled=false;
 global.fetch=async(u)=>{url=u;calls++;return new Response(new ReadableStream({start(c){body=c;}}));};
 const task=streamProjectOperation(project,'plan',()=>{},'vi',undefined,e=>received.push(e));
 task.then(()=>{settled=true;});
 for(let i=0;i<5;i++)await Promise.resolve();
 body.enqueue(encode(checkpoint));
 for(let i=0;i<15;i++)await Promise.resolve();
 assert.equal(received.length,1);assert.equal(settled,false,'checkpoint must arrive before terminal');
 assert.match(url,/plan\/stream\?checkpoints=true$/);
 body.enqueue(encode(checkpoint));body.enqueue(encode({type:'result',project:final}));body.close();
 assert.deepEqual(await task,final);assert.equal(received.length,1);assert.equal(calls,1);
 assert.equal(JSON.stringify(project),original,'preview never mutates input');
 // V2 checkpoints are provisional until the critic and the final transaction finish.
 const v2={version:2,requestId:'op'};
 const meta={type:'meta',version:2,sequence:0,request_id:'op',operation:'plan',source_revision:4,project_id:'p',capabilities:['cancel','checkpoint']};
 const held={...checkpoint,request_id:'op',sequence:1,project:{...checkpoint.project,draft:null,plan_generations:[{...generation,applied_revision:null}]}};
 const done={type:'result',request_id:'op',sequence:2,project:{...final,plan_generations:[{...final.plan_generations[0],applied_revision:6}]}};
 const manual={...project,draft:{...draft,title:'Bản tay'}};
 const proposal={...generation,source_content:JSON.stringify({...source,draft:manual.draft}),applied_revision:null};
 const preview={...held,project:{...manual,revision:5,plan_generations:[proposal]}};
 const saved={...manual,revision:6,plan_generations:[{...proposal,critic_status:'failed'}]};
 for(const [options,prefix] of [[{},[]],[v2,[meta]],[v2,[]]]){
  const ask=(value,early=true)=>{
   global.fetch=async u=>{
    assert.equal(new URL(u).searchParams.get('proposal_only'),'true');
    const events=[...(early?[preview]:[]),{...done,project:value}];
    return response(prefix.length?[meta,...events]:events.map(({sequence,request_id,...event})=>event));
   };
   return streamProjectOperation(manual,'plan',()=>{},'en',undefined,()=>{},true,options);
  };
  assert.deepEqual(await ask(saved),saved);
  for(const change of [p=>p.draft=draft,p=>p.plan_generations[0].draft=manual.draft,
    p=>p.plan_generations[0].applied_revision=6,p=>p.plan_generations[0].source_revision=3]){
   const bad=clone(saved);change(bad);
   await assert.rejects(()=>ask(bad),/Invalid response/);
  }
  if(!prefix.length) await assert.rejects(()=>ask({...saved,plan_generations:[]},false),/Invalid response/);
 }
 global.fetch=async()=>response([meta,held,done]);
 const seen=[];
 assert.deepEqual(await streamProjectOperation(project,'plan',()=>{},'en',undefined,e=>seen.push(e),false,v2),done.project);
 assert.deepEqual(seen,[held]);
 global.fetch=async()=>response([meta,{...held,project:checkpoint.project},done]);
 await assert.rejects(()=>streamProjectOperation(project,'plan',()=>{},'en',undefined,()=>{},false,v2),/Invalid response/);
 for(const mutate of [e=>e.project.id='other',e=>e.generation_id='other',e=>e.project.revision=4,e=>e.project.plan_generations[0].source_revision=3,e=>e.project.plan_generations[0].critic_status='reviewed',e=>e.project.plan_generations[0].source_content='{}',e=>e.project.plan_generations[0].context.idea='AI choice',e=>e.project.draft={...draft,title:'Wrong draft'}]){
  const bad=clone(checkpoint);mutate(bad);global.fetch=async()=>response([bad]);
  await assert.rejects(()=>streamProjectOperation(project,'plan',()=>{},'en',undefined,()=>{}),/Invalid response/);
 }
 const other=clone(checkpoint);other.generation_id='g2';other.project.plan_generations[0].id='g2';
 global.fetch=async()=>response([checkpoint,other]);
 await assert.rejects(()=>streamProjectOperation(project,'plan',()=>{},'en',undefined,()=>{}),/Invalid response/);
 global.fetch=async()=>response([checkpoint,{type:'result',project:{...final,plan_generations:[]}}]);
 await assert.rejects(()=>streamProjectOperation(project,'plan',()=>{},'en',undefined,()=>{}),/Invalid response/);
 received=[];global.fetch=async()=>response([checkpoint]);
 await assert.rejects(()=>streamProjectOperation(project,'plan',()=>{},'en',undefined,e=>received.push(e)),/Connection interrupted/);
 assert.equal(received.length,1,'lost terminal preserves last checkpoint for recovery');
 global.fetch=async()=>response([{type:'result',project:final}]);
 assert.deepEqual(await streamProjectOperation(project,'plan',()=>{},'vi',undefined,()=>assert.fail('old backend sends no checkpoint')),final);
 global.fetch=async()=>response([checkpoint]);
 await assert.rejects(()=>streamProjectOperation(project,'review',()=>{},'en'),/Invalid response/);
 // Heartbeat + multiple events in one chunk, including a terminal line without newline.
 const batched='\n'+JSON.stringify(checkpoint)+'\n\n'+JSON.stringify({type:'result',project:final});
 global.fetch=async()=>new Response(new ReadableStream({start(c){c.enqueue(new TextEncoder().encode(batched));c.close();}}));
 let batchCount=0;assert.deepEqual(await streamProjectOperation(project,'plan',()=>{},'vi',undefined,()=>batchCount++),final);assert.equal(batchCount,1);
 const altered=clone(checkpoint);altered.project.plan_generations[0].draft.logline='Different saved content';altered.project.draft.logline='Different saved content';
 global.fetch=async()=>response([checkpoint,altered]);
 await assert.rejects(()=>streamProjectOperation(project,'plan',()=>{},'en',undefined,()=>{}),/Invalid response/);
 for(const terminal of [{...final,revision:4},{...final,plan_generations:[generation]}]){
  global.fetch=async()=>response([checkpoint,{type:'result',project:terminal}]);
  await assert.rejects(()=>streamProjectOperation(project,'plan',()=>{},'en',undefined,()=>{}),/Invalid response/);
 }
 for(const kind of ['analyze','review','scene-suggestions','scene-sketches','screenplay-proposals','screenplay-reviews']){
  let requested;global.fetch=async u=>{requested=u;return response([{type:'progress',stage:'saving',status:'completed'},{type:'result',project}]);};
  assert.deepEqual(await streamProjectOperation(project,kind,()=>{},'vi',undefined,undefined,false,{version:1}),project);assert.doesNotMatch(requested,/checkpoints=/);
  if(kind==='analyze')assert.match(requested,/clarify\/stream$/);
 }
 const feedback={artifact_id:'f',passed:null,rubric_scores:{},findings:[]};
 const reviewed={...generation,critic_status:'reviewed',feedback,feedback_source:{project_id:'p',artifact_id:'f',revision:5,content_key:'source',context,draft}};
 const assessed={...manual,revision:5,feedback,feedback_is_current:true,
  feedback_source:{...reviewed.feedback_source,revision:4,draft:manual.draft}};
 const review=value=>{
  global.fetch=async()=>response([{type:'result',project:value}]);
  return streamProjectOperation(manual,'review',()=>{},'en');
 };
 assert.deepEqual(await review(assessed),assessed);
 for(const patch of [{revision:3},{project_id:'other'},{artifact_id:'other'},{draft},{context:{...context,idea:'Other'}}]){
  await assert.rejects(()=>review({...assessed,feedback_source:{...assessed.feedback_source,...patch}}),/Invalid response/);
 }
 for(const status of ['pending','reviewed','failed','unknown']){
  const markup=renderToStaticMarkup(React.createElement(PlanCheckpointReader,{reading:{projectId:'p',generation:status==='reviewed'?reviewed:generation,status},onClose(){}}));
  assert.match(markup,/Cửa vẫn mở/);assert.match(markup,/aria-live="polite"/);assert.doesNotMatch(markup,/<fieldset|<input|<textarea|autofocus/i);
  assert.match(markup,status==='pending'?/Đang góp ý/:status==='reviewed'?/Góp ý đã lưu/:status==='failed'?/Chưa có góp ý hợp lệ/:/Chưa rõ kết quả góp ý/);
 }
 const run={status:'running',step:'plan_review',completed_scenes:0,total_scenes:3,adopted_revision:null,candidate_revision:3};
 assert.equal(draftRunSummary(run),'Story plan đã lưu · Đang góp ý');
 assert.match(draftRunSummary({...run,step:'write',completed_scenes:1}),/1 cảnh đã lưu · Đang viết cảnh 2/);
 assert.doesNotMatch(draftRunSummary({...run,status:'ready'},null),/sẵn sàng/);
 assert.match(draftRunSummary({...run,status:'ready'},{revision:3}),/Toàn bộ nháp sẵn sàng/);
 console.log('Streaming checkpoint: incremental delivery, immutable input, protocol guards, compatibility, retained preview and reader states passed.');
})().catch(e=>{console.error(e);process.exitCode=1;});
