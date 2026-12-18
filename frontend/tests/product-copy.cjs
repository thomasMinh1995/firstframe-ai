const assert = require('node:assert/strict');
const {interfaceCopy} = require(process.argv[2] + '/language.js');
const {runFailure, continueMessage} = require(process.argv[2] + '/runMessages.js');
const {suggestNext} = require(process.argv[2] + '/guideRules.js');
const {problemText} = require(process.argv[2] + '/uiProblems.js');

assert.equal(interfaceCopy.vi.title, 'Firstframe');
assert.equal(interfaceCopy.en.title, 'Firstframe · Writing workspace');
for (const language of ['vi', 'en']) {
  for (const code of ['provider_not_configured', 'provider_timeout', 'invalid_provider_response']) {
    const message = problemText({code}, language);
    assert.match(message, /Firstframe/);
    assert.doesNotMatch(message, /\bAI\b/);
  }
  const guide = suggestNext({hasProject:true, hasIdea:true, analyzed:true, stage:'workspace-choices', unanswered:0}, language);
  assert.match(guide.message, /Firstframe/);
}
const run = {error:'AI chưa phản hồi.', review_error:'Mất kết nối với AI.'};
assert.equal(runFailure(run, 'vi'), 'Firstframe chưa phản hồi.');
assert.equal(runFailure(run, 'vi', true), 'Mất kết nối với Firstframe.');
assert.equal(continueMessage(null, 'vi', 'AI, OpenAI, ĐAI, AI_1'), 'Firstframe, OpenAI, ĐAI, AI_1');
assert.equal(continueMessage(null, 'vi', 'FirstFrame AI · AI! AI?'), 'Firstframe · Firstframe! Firstframe?');
assert.equal(runFailure({error:null}, 'vi'), null);
assert.equal(run.error, 'AI chưa phản hồi.');
console.log('PASS Firstframe labels and legacy system messages');
