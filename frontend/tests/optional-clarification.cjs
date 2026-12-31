const assert = require('node:assert/strict');
const {entryStep, nextStep, previousStep, continuation, reduceTour, initialTour} = require(process.argv[2] + '/onboardingState.js');
const {workspaceNextStep} = require(process.argv[2] + '/workspaceToolState.js');
const {guideFacts, suggestNext} = require(process.argv[2] + '/guideRules.js');

const manual = {projectId:'fruit', hasAnalysis:false, hasDraft:true, briefChanged:false};
assert.equal(entryStep(manual), 'draft', 'A manual draft does not require analysis');
assert.equal(nextStep('idea', manual), 'draft');
const complete = {...manual, hasOutline:true, hasScreenplay:true};
assert.equal(entryStep(complete), 'script', 'Resume at the latest work');
assert.equal(nextStep(previousStep('draft', complete), complete), 'draft', 'Replay visits the steps in order');
assert.equal(previousStep('draft', manual), 'idea');
assert.equal(nextStep('draft', manual), 'outline');
assert.equal(nextStep('outline', manual), 'script');
assert.equal(nextStep('script', manual), 'save');
const stored = (version, stepId) => reduceTour(initialTour, {type:'load', raw:JSON.stringify({
  version, status:'waiting', stepId, projectId:'fruit',
})});
for (const [version, step, expected] of [[2,'choices','draft'],[3,'draft-run','draft'],[3,'export','save'],[4,'outline','outline']])
  assert.equal(continuation(stored(version, step), manual), expected);
const saving = reduceTour(stored(4,'save'), {type:'open',resume:true,context:manual});
assert.equal(reduceTour(saving, {type:'complete',context:manual}).record.status, 'completed');
const blank = {...manual, hasDraft:false};
let waiting = reduceTour(stored(4,'idea'), {type:'open',resume:true,context:blank});
waiting = reduceTour(waiting,{type:'practice',context:blank});
assert.equal(continuation(waiting, blank), null);
assert.equal(continuation(waiting, manual), 'draft');
assert.equal(continuation(waiting, {...blank, projectId:'different'}), 'idea');

for (const language of ['vi','en']) {
  for (const [step, data] of [['draft',{}],['outline',{scene_outline:{scenes:[]}}],
    ['script',{scene_outline:{scenes:[]},screenplay:{}}]]) {
    const p = {id:'fruit', idea:'Vải đầu mùa', draft:{}, ...data};
    const facts = guideFacts(p,{...manual, hasOutline:!!p.scene_outline,hasScreenplay:!!p.screenplay});
    const next = workspaceNextStep('workspace-idea', p, false, false, language);
    assert.equal(next.target, 'workspace-' + step);
    assert.equal(suggestNext({...facts, stage:'workspace-idea',runStatus:'ready'},language).target,step);
    assert.equal(suggestNext({...facts, stage:'workspace-idea',saveError:true},language).target,'retry');
  }
}
console.log('PASS optional clarification, manual tour, legacy progress and VI/EN navigation');
