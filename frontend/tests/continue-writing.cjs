const assert = require('node:assert/strict');
const React = require('react');
const {renderToStaticMarkup} = require('react-dom/server');
require.extensions['.css'] = () => {};
const {SceneProgress} = require(process.argv[2]+'/SceneProgress.js');
const {UiLanguageProvider} = require(process.argv[2]+'/UiLanguage.js');
function render(status, initial='vi') {
  const task={tool:'writing', status, input:{request_id:'one'}, stage:'submitted'};
  return renderToStaticMarkup(React.createElement(UiLanguageProvider,{enabled:true,initial},
    React.createElement(SceneProgress,{number:2,task,folded:false,onContinue:()=>assert.fail('navigation during render')})));
}
for(const status of ['failed','cancelled','lost','absent']) {
  assert.match(render(status),/>Tiếp tục tự viết<\/button>/,status);
  assert.match(render(status,'en'),/>Continue writing<\/button>/);
}
for(const status of ['checking','pending','running','stopping','ready'])
  assert.doesNotMatch(render(status),/Tiếp tục tự viết/);
assert.match(render('lost'),/Kiểm tra kết quả/);
assert.doesNotMatch(render('lost'),/Đã dừng/);
const {aiInterruption,apiProblem,UiError}=require(process.argv[2]+'/uiProblems.js');
const {writingTarget}=require(process.argv[2]+'/ContinueWriting.js');
const api=status=>new UiError('fixture',apiProblem(status,{}));
for(const status of [429,502,503,504]) assert.equal(aiInterruption(api(status)),'failed');
for(const status of [401,403,409,422]) assert.equal(aiInterruption(api(status)),undefined);
assert.equal(aiInterruption(new UiError('',{code:'provider_not_configured'})),'failed');
assert.equal(aiInterruption(new UiError('',{code:'connection'})),'lost');
const project={analysis:{},draft:{},scene_outline:{},screenplay:{}};
for(const [kind,target] of Object.entries({clarify:'workspace-choices',plan:'workspace-draft',
  review:'workspace-draft','scene-suggestions':'workspace-outline','scene-sketches':'workspace-outline',
  'screenplay-sketches':'workspace-script',assistant:'workspace-script',draft:'workspace-script'})) {
  assert.equal(writingTarget(project,kind,false),target);
  assert.equal(writingTarget({},kind,false),'idea');
}
assert.equal(writingTarget(project,'clarify',true),'idea');
assert.equal(writingTarget({analysis:{}},'plan',false),'workspace-choices');
console.log('PASS manual return, failure codes, scene states and languages');
