const assert = require('node:assert/strict');
const { randomUUID } = require('node:crypto');
const { chromium } = require('playwright');
const { openScriptScene } = require('./screenplay-browser-helpers.cjs');
const endpoint = process.env.AUTH_TEST_URL ?? 'http://127.0.0.1:3036';
const project = structuredClone(require('../../docs/evaluations/m3-scene-review-qwen7b-2026-10-27/inputs.json')[0].project);
const outline = project.screenplay.source_outline;
const scene = outline.scenes[0];
const id = randomUUID();
project.scene_sketches = [{ id, scene_id: scene.id, created_at: project.updated_at, source_revision: project.revision,
  source_content: 'fixture', source_outline: outline, instructions: '', prompt: '', prompt_version: 'v1',
  provider: 'fake', model: 'fake', parameters: {}, status: 'ready', asset_id: randomUUID(), error: null, duration_seconds: 1 }];
project.selected_scene_sketches = { [scene.id]: id };
const { scene_id: _sceneId, source_outline: _outline, source_revision: _revision, source_content: _content, ...sketch } = project.scene_sketches[0];
const screenplayImageId = randomUUID();
project.screenplay_sketches = [{ ...sketch, id: screenplayImageId, asset_id: randomUUID(),
  source: { source_revision: project.revision, target_scene_id: project.screenplay.scenes[0].id, source_screenplay: project.screenplay } }];
project.applicable_screenplay_sketch_ids = [screenplayImageId];
const pixel = Buffer.from('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+a3XcAAAAASUVORK5CYII=', 'base64');
const sdk = `
const auth = {currentUser:null};
const change = uid => auth.currentUser = uid ? {uid,getIdToken:async()=>uid} : null;
export const getAuth = () => auth;
export class GoogleAuthProvider {setCustomParameters(){}}
export const onIdTokenChanged = (_, listen) => {listen(null); window.changeTestAccount = uid=>listen(change(uid)); return ()=>{};};
export const signInWithPopup = async () => ({user:change('alice')});
export const signOut = async () => {change(null);};
export const reauthenticateWithPopup = async user => {window.reauthenticated = user.uid; return {user};};`;

(async () => {
  const browser = await chromium.launch({ channel: 'chrome', headless: true });
  try {
    const page = await browser.newPage({ viewport: { width: 390, height: 900 } });
    const headers = { 'access-control-allow-origin': '*', 'access-control-allow-headers': 'authorization',
      'access-control-allow-methods': 'GET, OPTIONS' };
    await page.route('https://www.gstatic.com/firebasejs/**', route => route.fulfill({
      contentType: 'text/javascript', headers, body: route.request().url().endsWith('firebase-auth.js')
        ? sdk : 'export const getApps=()=>[]; export const initializeApp=()=>({});',
    }));
    const requests = [];
    let expired = false;
    await page.route('**/api/**', route => {
      const request = route.request(), path = new URL(request.url()).pathname;
      if (request.method() === 'OPTIONS') return route.fulfill({ status: 204, headers });
      const bearer = request.headers().authorization;
      requests.push({ path, bearer });
      const json = (data, status = 200) => route.fulfill({ status, headers, json: data });
      if (path === '/api/auth/me') return json({ uid: bearer?.split(' ')[1], name: bearer === 'Bearer bob' ? 'Bob' : 'Alice', is_admin: false });
      if (bearer === 'Bearer bob') return json([]);
      assert.equal(bearer, 'Bearer alice');
      if (path.endsWith('/image')) return expired ? json({}, 401) : route.fulfill({ contentType: 'image/png', headers, body: pixel });
      return json(path.endsWith('/projects') ? [project] : project);
    });
    await page.goto(`${endpoint}/library?project=${project.id}`);
    await page.getByRole('button', { name: 'Tiếp tục với Google' }).waitFor();
    assert.deepEqual(requests, []);
    await page.getByRole('button', { name: 'Tiếp tục với Google' }).click();
    const image = page.locator('.library-attachment img');
    await image.waitFor();
    const blob = await image.getAttribute('src');
    assert.match(blob, /^blob:/);
    expired = true;
    await page.getByRole('button', { name: 'Xem hình phác cảnh 1' }).click();
    const reauth = page.getByRole('button', { name: 'Đăng nhập lại với cùng tài khoản' });
    await reauth.waitFor();
    await page.getByRole('dialog', { name: 'Hình phác · Cảnh 1' }).press('Escape');
    await reauth.click();
    await page.waitForFunction(() => window.reauthenticated === 'alice');
    await reauth.waitFor({ state: 'detached' });
    assert.equal(await image.getAttribute('src'), blob, 'same-account reauthentication keeps the current screen');
    await page.evaluate(() => window.changeTestAccount('bob'));
    await page.getByRole('complementary', { name: 'Tài khoản' }).getByText('Bob').waitFor();
    assert.equal(await image.count(), 0);
    assert.equal(await page.evaluate(url => fetch(url).then(() => true, () => false), blob), false);
    await page.getByRole('button', { name: 'Đăng xuất' }).click();
    await page.getByRole('button', { name: 'Tiếp tục với Google' }).waitFor();

    expired = false;
    await page.setViewportSize({width:1440,height:1000});
    await page.addInitScript(() => localStorage.setItem('firstframe:onboarding', JSON.stringify({version:1,status:'dismissed',stepId:'save',projectId:null})));
    await page.goto(`${endpoint}/?project=${project.id}`);
    await page.getByRole('button', { name: 'Tiếp tục với Google' }).click();
    await page.locator('.workspace-stage-nav button[aria-controls="workspace-script"]').click();
    await openScriptScene(page.locator('.screenplay'));
    const screenplayPanel = page.getByRole('region', {name:'Phác hình từ kịch bản'});
    await screenplayPanel.locator('summary').click();
    await screenplayPanel.getByRole('button', {name:'Xem hình phác',exact:true}).click();
    const screenplayImage = screenplayPanel.getByRole('img');
    await screenplayImage.waitFor();
    const screenplayBlob = await screenplayImage.getAttribute('src');
    assert.match(screenplayBlob, /^blob:/);
    assert.ok(requests.some(r => r.path.endsWith(`/screenplay-sketches/${screenplayImageId}/image`) && r.bearer === 'Bearer alice'));
    await page.evaluate(() => window.changeTestAccount('bob'));
    await page.getByRole('complementary', {name:'Tài khoản'}).getByText('Bob').waitFor();
    assert.equal(await screenplayImage.count(), 0);
    assert.equal(await page.evaluate(url => fetch(url).then(() => true, () => false), screenplayBlob), false);

    const failed = await browser.newPage();
    await failed.route('https://www.gstatic.com/firebasejs/**', route => route.abort());
    await failed.goto(endpoint);
    await failed.getByRole('alert').filter({ hasText: 'Không tải được đăng nhập Google' }).waitFor();
    assert.equal(await failed.getByRole('button', { name: 'Tiếp tục với Google' }).isDisabled(), true);
    console.log('PASS Google auth browser with fixtures: CDN modules and load failure, private image, reauth, account switch, logout');
  } finally { await browser.close(); }
})().catch(error => { console.error(error); process.exitCode = 1; });
