const assert=require("node:assert/strict");
const {isProject,editableProject,streamProjectOperation}=require(process.argv[2]+"/projectsApi.js");
const {isDraftRun}=require(process.argv[2]+"/draftRunsApi.js");
const run={id:"r",project_id:"p",status:"running",step:"write",source_revision:3,completed_scenes:0,total_scenes:1,
  candidate_revision:2,sending:true,cancel_requested:false,adopted_revision:null,error:null,review_error:null};
const snapshot=require("../../docs/evaluations/m3-scene-review-qwen7b-2026-10-27/inputs.json")[0].project;
const targets={project:"vi",outline:"en",screenplay:"en"};
const legacy=structuredClone(snapshot);
const p={...structuredClone(legacy),response_language:"auto",writing_targets:targets};
assert.equal(isProject({...p,response_language:"vi"}),false);
assert.equal(isProject({...p,response_language:"en"}),false);
assert.ok(isDraftRun(run)&&isProject(legacy)&&isProject(p));
assert.deepEqual(editableProject(p),editableProject({...legacy,response_language:"auto"}));
for(const bad of ["auto",["en"],"fr",42,false]){
  assert.equal(isDraftRun({...run,target_language:bad}),false);
  assert.equal(isProject({...p,analysis:{artifact_id:"a",summary:"A",notes:[],missing_information:[],target_language:bad}}),false);
  assert.equal(isProject({...p,feedback:{passed:true,rubric_scores:{},findings:[],target_language:bad}}),false);
  assert.equal(isProject({...p,writing_targets:{...targets,project:bad}}),false);
  assert.equal(isProject({...p,screenplay:{...p.screenplay,writing_language:bad}}),false);
}
assert.ok(isProject({...p,writing_targets:{project:null,outline:"vi",screenplay:"en"}}));
assert.equal(isProject({...p,writing_targets:{project:"vi"}}),false);
assert.equal(isProject({...p,response_language:["vi"]}),false);
assert.ok(isProject({...p,screenplay:{...p.screenplay,writing_language:"en"}}));

(async()=>{
  const idea="Mẹ muốn ăn vải đầu mùa.";
  const context={idea,constraints:[],clarifications:[],pending_questions:[]};
  const source={idea,constraints:[],answers:[],questions:[],clarifications:{},draft:null};
  const start={...source,id:"p",title:"Tựa",updated_at:"now",revision:3,response_language:"auto",
    analysis:null,feedback:null,feedback_is_current:false,versions:[],clarification_history:[],
    author_context:context,writing_targets:{...targets,outline:null,screenplay:null}};
  const draft={title:"Bếp",logline:"Mẹ kéo ghế.",sections:[{title:"End",purpose:"End",content:"Mẹ mời con."}]};
  const snapshot=(code,done)=>({...start,revision:done?5:4,draft,plan_generations:[{id:"g",created_at:"now",
    source_revision:3,applied_revision:4,context,draft,source_content:JSON.stringify(source),target_language:code,
    critic_status:done?"failed":"pending",feedback:null,feedback_source:null}]});
  const withCode=(code,done=true)=>{
    const project=snapshot("vi",done);
    project.plan_generations[0].critic_error_code=code;
    return isProject(project);
  };
  assert.ok(withCode("unsafe_suggestion"));
  assert.equal(withCode("timeout",false),false);
  for(const bad of [null,42,["timeout"],"private input"])assert.equal(withCode(bad),false);
  for(const [first,last] of [["vi","vi"],["en","vi"],["vi","en"],["auto","auto"],["vi",undefined]]){
    const events=[{type:"checkpoint",stage:"plan_checkpoint",generation_id:"g",project:snapshot(first,false)},
      {type:"result",project:snapshot(last,true)}];
    global.fetch=async()=>new Response(events.map(x=>JSON.stringify(x)+"\n").join(""));
    let seen=0;
    const send=()=>streamProjectOperation(start,"plan",()=>{},"en",undefined,()=>seen++);
    if(first==="vi"&&last==="vi")assert.deepEqual(await send(),events[1].project);
    else await assert.rejects(send);
    assert.equal(seen,first==="vi"?1:0);
  }
})().catch(e=>{console.error(e);process.exitCode=1});
