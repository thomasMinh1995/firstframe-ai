const assert = require("node:assert/strict");
const { problemText, problemOf } = require(process.argv[2]+"/uiProblems.js");
const { streamProjectOperation, projectRequest } = require(process.argv[2]+"/projectsApi.js");
const { generateStoryPlan } = require(process.argv[2]+"/apiClient.js");
const code = "generated_language_mismatch";
const detail = "Private provider detail";
const error = {detail,code,params:{stage:"reasoning",field:"summary",target:"en"}};
function mismatch(e) {
  const issue = problemOf(e);
  assert.deepEqual(issue,{code});
  const vi=problemText(issue,"vi"), en=problemText(issue,"en");
  assert.match(vi,/ngôn ngữ/);
  assert.match(en,/language/);
  assert.ok(!vi.includes(detail)&&!en.includes(detail));
  return true;
}

(async()=>{
  const {apiProblem} = require(process.argv[2]+"/uiProblems.js");
  const atScene = scene => apiProblem(502,{code, detail, params:{scene, field:detail, stage:detail}});
  assert.deepEqual(atScene(2),{code,scene:2});
  for(const invalid of [0,"1",-1,61,1.5,detail,null]) assert.deepEqual(atScene(invalid),{code});
  for(const language of ["vi","en"]) {
    const message = problemText(atScene(2),language);
    assert.match(message, language==="vi" ? /Cảnh 2/ : /Scene 2/);
    assert.ok(!message.includes(detail));
  }
  global.fetch = async () => new Response(JSON.stringify(error),{status:502});
  await assert.rejects(()=>projectRequest("/draft/analyze","POST",{}),mismatch);
  global.fetch = async () => new Response(JSON.stringify({...error,type:"error"})+"\n");
  await assert.rejects(()=>streamProjectOperation({id:"draft",revision:1},"analyze",()=>{}),mismatch);
  global.fetch = async () => new Response(JSON.stringify({detail}),{status:502,headers:{"X-FirstFrame-Error":code}});
  await assert.rejects(()=>generateStoryPlan("Test","en"),mismatch);
})().catch(e=>{console.error(e);process.exitCode=1});
