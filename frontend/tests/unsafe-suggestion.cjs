const {test} = require("node:test");
const assert = require("node:assert/strict");
const React = require("react");
const {renderToStaticMarkup} = require("react-dom/server");
const {apiProblem, problemOf, problemText} = require(process.argv[2]+"/uiProblems.js");
const {projectRequest, streamProjectOperation} = require(process.argv[2]+"/projectsApi.js");
const {runFailure} = require(process.argv[2]+"/runMessages.js");
const {PlanCheckpointReader} = require(process.argv[2]+"/PlanCheckpointReader.js");
const {UiLanguageProvider} = require(process.argv[2]+"/UiLanguage.js");
const code = "unsafe_suggestion", detail = "private feedback";
const plan = {kind:"plan_review", status:"warning", error_code:code};

for (const lang of ["vi", "en"]) {
  const choices = lang === "vi" ? /lựa chọn/ : /choices/;
  test("direct and streamed review preserve the safe code in " + lang, async () => {
    function check(error) {
      const issue = problemOf(error);
      assert.deepEqual(issue, {code});
      assert.match(problemText(issue, lang), choices);
      assert.ok(!problemText(issue, lang).includes(detail));
      return true;
    }
    global.fetch = async () => new Response(JSON.stringify({code, detail}), {status:502});
    await assert.rejects(projectRequest("/p/review","POST",{}), check);
    global.fetch = async () => new Response(JSON.stringify({type:"error", code, detail})+"\n");
    await assert.rejects(streamProjectOperation({id:"p",revision:1},"review",()=>{}), check);
    assert.equal(apiProblem(502,{code:"unknown"}).code, "invalid_provider_response");
    assert.equal(apiProblem(0,{code:"unknown"}).code, "request_failed");
  });

  test("the saved plan owns the warning in " + lang, () => {
    function read(reason) {
      const generation = {critic_status:"failed", critic_error_code:reason, draft:{title:"Nhà",logline:"",sections:[]}};
      return renderToStaticMarkup(React.createElement(UiLanguageProvider, {initial:lang, enabled:true},
        React.createElement(PlanCheckpointReader,{reading:{status:"failed",generation}})));
    }
    assert.match(read(code), choices);
    for (const other of [undefined, "invalid_quote"]) assert.doesNotMatch(read(other), choices);
  });

  test("plan and subsequent scene warnings remain distinct in " + lang, () => {
    const run = {review_error:"Góp ý chưa hoàn tất.", review_error_code:"incomplete", workflow_items:[plan]};
    const message = runFailure(run,lang,true);
    assert.match(message, choices);
    assert.doesNotMatch(message, /chưa hoàn tất|incomplete/);
    const scene = {kind:"review",status:"warning",error_code:"generated_language_mismatch"};
    const both = runFailure({...run,review_error_code:scene.error_code,workflow_items:[plan,scene]},lang,true);
    assert.match(both, choices);
    assert.match(both, lang === "vi" ? /ngôn ngữ/ : /language/);
    for (const item of [{...plan,kind:"review"}, {...plan,status:"cancelled"}, {...plan,error_code:"review_unavailable"}])
      assert.doesNotMatch(runFailure({...run,workflow_items:[item]},lang,true), choices);
  });
}
