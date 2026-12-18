const assert = require('node:assert/strict');
const { screenplaySourceChanges, storySourceChanges } = require(process.argv[2] + '/sourceChanges.js');

const context = {
  idea: 'Hai chị em chờ xe',
  constraints: [],
  clarifications: [{ question: 'Ai đến trước?', answer: 'Chị', input_index: 0 }],
  pending_questions: [],
};
const draft = { title: 'Bến cuối', logline: 'Chị chờ em.', sections: [{ title: 'Beginning', content: 'Chị đến bến.' }] };
const source = { id: 'story-source', context, draft, response_language: 'vi', project_revision: 1 };
const scene = (id, title) => ({ id, title, action: 'Chờ xe.', staging_choices: {} });
const terminal = scene('terminal', 'Bến xe');
const bus = scene('bus', 'Trên xe');
const outline = { id: 'outline', version: 1, source, scenes: [terminal, bus] };
const script = { source_outline: outline, scenes: [
  { id: 'first', source_scene_id: terminal.id },
  { id: 'second', source_scene_id: bus.id },
] };
const project = { ...context, author_context: context, draft, response_language: 'vi',
  analysis: { missing_information: ['Ai đến trước?'] }, answers: ['Chị'], scene_outline: outline };
const compare = overrides => screenplaySourceChanges({ ...project, ...overrides }, script);

assert.deepEqual(compare({ revision: 15, scene_outline: { ...outline, version: 5,
  source: { ...source, project_revision: 10 } } }), { changes: [], whole: false, affectedSceneIds: new Set() });
const replaced = compare({ scene_outline: { ...outline, source: { ...source, id: 'new-story-source' } } });
assert.equal(replaced.changes[0].label, 'Dàn cảnh · Bản nguồn đã đổi');
assert.equal(replaced.whole, true);
assert.deepEqual([...replaced.affectedSceneIds], ['first', 'second']);
const added = compare({ scene_outline: { ...outline, scenes: [scene('new', 'Ngoài cổng'), terminal, bus] } });
assert.match(added.changes[0].label, /Ngoài cổng · Cảnh mới/);
assert.equal(added.changes[0].target.target.sceneId, 'new');
assert.equal(added.affectedSceneIds.size, 0);
const removed = compare({ scene_outline: { ...outline, scenes: [bus] } });
assert.match(removed.changes[0].label, /Bến xe · Đã bỏ/);
assert.equal(removed.changes[0].target, undefined);
assert.deepEqual([...removed.affectedSceneIds], ['first']);
const moved = compare({ scene_outline: { ...outline, scenes: [bus, terminal] } });
assert.deepEqual([...moved.affectedSceneIds], ['first', 'second']);
assert.ok(moved.changes.every(change => change.label.includes('Thứ tự')));
const staging = compare({ scene_outline: { ...outline, scenes: [terminal, { ...bus, staging_choices: { shot: 'Cận cảnh' } }] } });
assert.equal(staging.changes[0].target.target.field, 'staging:shot');
assert.deepEqual([...staging.affectedSceneIds], ['second']);

const answered = compare({ answers: ['Em'] });
assert.equal(answered.whole, true);
assert.equal(answered.changes[0].label, 'Làm rõ · Ai đến trước?');
assert.equal(answered.changes[0].target.id, 'answer-0');
const changedBrief = compare({ idea: 'Chị đến ga tàu' });
assert.equal(changedBrief.changes.find(change => change.label.startsWith('Làm rõ')).target, undefined);
const removedSection = storySourceChanges({ ...project, draft: { ...draft, sections: [] } }, source);
assert.ok(removedSection.some(change => change.label === 'Story plan · Mở đầu đã bỏ' && !change.target));
console.log('PASS source changes: stable scene IDs, add/remove/reorder, staging, current and expired author answers, section removal and metadata');

const edit = {...project, scene_outline: {...outline, scenes: [{...terminal, action:'Chờ tàu.'}, bus]}};
const englishChanges = screenplaySourceChanges(edit, script, 'en');
assert.equal(englishChanges.changes[0].label, 'Outline · Bến xe · Action');
assert.deepEqual(englishChanges.affectedSceneIds, screenplaySourceChanges(edit,script).affectedSceneIds);
assert.equal(englishChanges.changes[0].target.target.sceneId, 'terminal');
