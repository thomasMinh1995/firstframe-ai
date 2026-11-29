const assert = require('node:assert/strict');
const { randomUUID } = require('node:crypto');
const fs = require('node:fs/promises');
const path = require('node:path');
const { chromium } = require('playwright');
const { openScriptScene } = require('./screenplay-browser-helpers.cjs');

(async () => {
  const directory = process.env.FIRSTFRAME_QA_DIRECTORY;
  assert.ok(directory && path.basename(directory).startsWith('firstframe-workspace-'));
  const seed = JSON.parse(await fs.readFile(path.join(directory, 'seed.json'), 'utf8'));
  const browser = await chromium.launch({ channel: 'chrome', headless: true });
  try {
    const context = await browser.newContext({ viewport: { width: 1440, height: 1000 } });
    await context.addInitScript(() => localStorage.setItem('firstframe:onboarding', JSON.stringify({version:1,status:'dismissed',stepId:'save',projectId:null})));
    const api = 'http://127.0.0.1:8034';
    async function request(route, method = 'GET', data, status = 200) {
      const response = await context.request.fetch(api + route, {method, data});
      assert.equal(response.status(), status, await response.text());
      return response;
    }
    const json = async (...args) => (await request(...args)).json();
    const payload = p => Object.fromEntries(['revision','title','idea','constraints','answers','draft','response_language'].map(key => [key, p[key]]));
    let project = await json('/api/projects', 'POST', undefined, 201);
    const url = '/api/projects/' + project.id;
    project = await json(url, 'PUT', {...payload(project), title:'Phác hình lá thư', idea:seed.idea, constraints:seed.constraints, draft:seed.draft});
    project = await json(url + '/scene-outline', 'POST', {revision:project.revision, source_version_id:'current'});
    const outline = project.scene_outline;
    const scenes = [0, 1].map(() => ({id:randomUUID(), title:'Lá thư', action:'Dàn cảnh: An mở thư.'}));
    project = await json(url, 'PUT', {...payload(project), scene_outline:{id:outline.id, version:outline.version, scenes}});
    const m2 = randomUUID();
    project = await json(url + '/scene-sketches', 'POST', {revision:project.revision, request_id:m2, scene_id:scenes[0].id});
    project = await json(`${url}/scene-sketches/${m2}/keep`, 'POST', {revision:project.revision});
    project = await json(url + '/screenplay', 'POST', {revision:project.revision, request_id:randomUUID()});
    function edit(p, text) {
      const { id, version, scenes: current } = structuredClone(p.screenplay);
      current[0].blocks = [{id:current[0].blocks[0]?.id ?? randomUUID(), kind:'action', speaker:'', text}];
      return {...payload(p), screenplay:{id, version, scenes:current}};
    }
    const original = 'An để thư nguyên niêm phong.';
    project = await json(url, 'PUT', edit(project, original));
    const sceneId = project.screenplay.scenes[0].id;
    const attempts = [randomUUID(), randomUUID()];
    for (const id of attempts) {
      const response = await request(url + '/screenplay-sketches/stream', 'POST', {revision:project.revision, request_id:id, scene_id:sceneId});
      const result = (await response.text()).trim().split('\n').filter(Boolean).map(line => JSON.parse(line)).at(-1);
      assert.equal(result.type, 'result', JSON.stringify(result));
      project = result.project;
    }
    const startCount = (await json('/__test/state')).image_requests;
    const page = await context.newPage();
    const area = page.locator('.screenplay');
    const panel = area.getByRole('region', { name:'Phác hình từ kịch bản' });
    const attempt = id => panel.locator(`[data-screenplay-sketch="${id}"]`);
    async function open() {
      await page.goto(`http://127.0.0.1:3034/?project=${project.id}`);
      await page.locator('.workspace-stage-nav button[aria-controls="workspace-script"]').click();
      await openScriptScene(area);
      await panel.locator('summary').click({timeout:5000});
    }
    const show = id => attempt(id).getByRole('button', {name:'Xem hình phác', exact:true}).click();
    await open();
    assert.equal(await panel.getByRole('img').count(), 0, 'previews load only when asked');
    await show(attempts[0]);
    const image = attempt(attempts[0]).getByRole('img');
    await image.waitFor();
    await page.waitForFunction(() => document.querySelector('[data-screenplay-sketch] img')?.naturalWidth === 768);
    assert.ok((await image.getAttribute('src')).includes(`/screenplay-sketches/${attempts[0]}/image`));
    await attempt(attempts[0]).getByText(original, {exact:true}).waitFor();
    await attempt(attempts[0]).getByRole('button', {name:'Giữ hình phác này'}).click();
    await attempt(attempts[0]).getByText(/Đang giữ/).waitFor();
    await show(attempts[1]);
    await attempt(attempts[1]).getByRole('button', {name:'Bỏ hình phác này'}).click();
    await attempt(attempts[1]).getByText(/Đã bỏ/).waitFor();
    let latest = await json(url);
    assert.deepEqual(latest.selected_screenplay_sketches, {[sceneId]:attempts[0]});
    assert.deepEqual(latest.selected_scene_sketches, {[scenes[0].id]:m2});
    assert.deepEqual(latest.screenplay, project.screenplay);
    await openScriptScene(area, 1);
    assert.equal(await panel.count(), 0, 'same heading does not share a scene ID');

    await open();
    await attempt(attempts[0]).getByText(/Đang giữ/).waitFor();
    latest = await json(url, 'PUT', edit(latest, 'An cất lá thư vào tủ.'));
    await open();
    await attempt(attempts[0]).getByText(/Nguồn đã đổi/).waitFor();
    await show(attempts[0]);
    await image.waitFor();
    assert.ok(await attempt(attempts[0]).getByRole('button', {name:'Giữ hình phác này'}).isDisabled());
    await attempt(attempts[0]).getByText(original, {exact:true}).waitFor();
    assert.equal((await json('/__test/state')).image_requests, startCount);

    const requests = [];
    let release, received, dropResponse = false;
    const held = new Promise(resolve => { release = resolve; });
    const stored = new Promise(resolve => { received = resolve; });
    await page.route('**/screenplay-sketches/stream', async route => {
      if (route.request().method() !== 'POST') return route.continue();
      requests.push(route.request().postDataJSON());
      const response = await route.fetch();
      assert.equal(response.status(), 200);
      if (dropResponse) { await route.abort(); return; }
      await response.body();
      received();
      await held;
      await route.fulfill({response});
    });
    const editor = area.getByLabel('Editor liền mạch', {exact:true}).locator('textarea');
    const create = panel.getByRole('button', {name:'Tạo một hình phác', exact:true});
    const sceneA = 'An đặt thư còn kín lên bàn.';
    const sceneB = 'Bình đứng ở cửa và chờ.';
    try {
      await editor.fill(sceneA);
      await create.click({timeout:5000});
      await Promise.race([stored, new Promise((_,reject) => {
        setTimeout(() => reject(new Error('Image stream did not reach the fixture')), 10000).unref();
      })]);
      const entry = (await json(url)).screenplay_sketches.at(-1);
      assert.equal(requests[0].revision, entry.source.source_revision);
      assert.ok(requests[0].revision > latest.revision, 'save text before generating');
      assert.equal(entry.source.target_scene_id, sceneId);
      assert.equal(entry.source.source_screenplay.scenes[0].blocks[0].text, sceneA);
      await openScriptScene(area, 1);
      await editor.fill(sceneB);
      await page.waitForFunction(async ({api,url,text}) => {
        const remote = await fetch(api + url).then(response => response.json());
        return remote.screenplay.scenes[1].blocks[0]?.text === text;
      }, {api,url,text:sceneB}, {timeout:10000});
      assert.equal((await json(url)).selected_screenplay_sketches[sceneId], attempts[0]);
      assert.equal(await editor.inputValue(), sceneB);
      assert.equal(requests.length, 1);
    } finally { release(); }
    await openScriptScene(area);
    await panel.locator('summary').click();
    await attempt(requests[0].request_id).getByRole('button', {name:'Xem hình phác'}).waitFor();
    dropResponse = true;
    await create.click();
    await panel.getByText(/Chưa rõ kết quả/).waitFor();
    assert.ok(await create.isDisabled());
    await panel.getByRole('button', {name:'Kiểm tra ảnh đã lưu'}).click();
    await attempt(requests[1].request_id).getByRole('button', {name:'Xem hình phác'}).waitFor();
    assert.equal(requests.length, 2, 'one POST per explicit request');
    assert.equal((await json('/__test/state')).image_requests, startCount + 2);
    console.log('PASS screenplay images: view/keep/discard, stale source, concurrent scene autosave and lost stream recovery');
  } finally { await browser.close(); }
})().catch(error => { console.error(error); process.exitCode = 1; });
