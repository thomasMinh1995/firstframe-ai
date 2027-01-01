const assert = require('node:assert/strict');
const api = require(process.argv[2] + '/projectsApi.js');
const {firstDraft, saveFirstScene} = require(process.argv[2] + '/firstScene.js');

async function check() {
  assert.equal(firstDraft('Dự án chưa đặt tên').title, '');
  const draft = firstDraft('Tên riêng');
  assert.equal(draft.title, 'Tên riêng');
  assert.equal(draft.logline, '');
  assert.deepEqual(draft.sections.map(s => s.title), ['Beginning','Middle','Ending']);
  draft.sections[0].content = 'Lan mở ô.';
  const source = {project_revision: 5, version_id: 'current', draft, response_language: 'vi', context:{idea:'Lan'}};
  const before = {id:'p', revision:5, response_language:'vi', author_context:source.context, draft};
  const outline = {id:'o', source, scenes:[]};
  const after = {...before, revision:6, scene_outline:outline};
  let project;
  const accept = p => { project = p; };
  const queue = {flush:async () => project, getSnapshot:() => ({project}), setProject:accept};
  const calls = [];
  api.projectRequest = async (path, method) => {
    calls.push(method ?? 'GET');
    if (method === 'POST') throw new Error('lost');
    return project;
  };
  project = {...after, draft: firstDraft('Khung đã đổi')};
  await saveFirstScene(queue,project,accept,true);
  assert.equal(project.scene_outline.scenes[0].action, 'Lan mở ô.');
  assert.equal(project.draft.title, 'Khung đã đổi');
  await assert.rejects(saveFirstScene(queue,project,accept,true));
  assert.deepEqual(calls, []);
  for (const response of [
    before, {...after, revision:7}, {...after, id:'other'},
    {...after, draft:firstDraft('Tên đổi ở cửa sổ khác')}, {...after, screenplay:{id:'script'}},
    {...after, scene_outline:{...outline, scenes:[{id:'already'}]}},
    ...[{project_revision:4}, {version_id:'history'}, {response_language:'en'}, {context:{}}, {draft:firstDraft('Khác')}]
      .map(change => ({...after,scene_outline:{...outline,source:{...source,...change}}})),
  ]) {
    project = before;
    api.projectRequest = async (_,method) => {
      calls.push(method ?? 'GET');
      if (method === 'POST') throw new Error('lost');
      return response;
    };
    await assert.rejects(saveFirstScene(queue, before, accept, true));
    assert.equal(project, before);
    assert.deepEqual(calls.splice(0), ['POST','GET']);
  }
  // A valid response for the old project must not replace a newly opened project.
  const other = {...before, id:'other'};
  api.projectRequest = async (_,method) => {
    calls.push(method);
    project = other;
    return after;
  };
  await assert.rejects(saveFirstScene(queue,before,accept,true), {problem:{code:'conflict'}});
  assert.equal(project,other);
  assert.deepEqual(calls.splice(0),['POST']);
  project = before;
  api.projectRequest = async (_,method) => {
    calls.push(method);
    throw new api.ProjectRequestError('conflict',409);
  };
  await assert.rejects(saveFirstScene(queue,before,accept,true), {status:409});
  assert.deepEqual(calls,['POST']);
}
check().catch(error => { console.error(error); process.exitCode=1; });
