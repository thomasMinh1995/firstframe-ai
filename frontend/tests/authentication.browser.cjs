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

const headers = { 'access-control-allow-origin': '*', 'access-control-allow-headers': 'authorization',
  'access-control-allow-methods': 'GET, POST, OPTIONS' };

async function mockFirebase(page) {
  await page.route('https://www.gstatic.com/firebasejs/**', route => route.fulfill({
    contentType: 'text/javascript', headers, body: route.request().url().endsWith('firebase-auth.js')
      ? sdk : 'export const getApps=()=>[]; export const initializeApp=()=>({});',
  }));
}

async function checkProjectAccount(browser, width) {
  const page = await browser.newPage({ viewport: { width, height: 900 }, isMobile: true, hasTouch: true });
  const name = 'Nguyễn-Bảo-Khánh-Tên-Tài-Khoản-Thử-Rất-Dài'.repeat(3);
  const freshProject = {
    id: randomUUID(), title: 'Dự án chưa đặt tên', updated_at: project.updated_at, revision: 1,
    idea: '', constraints: [], answers: [], response_language: 'auto', analysis: null, draft: null,
    feedback: null, feedback_is_current: false, versions: [], clarification_history: [],
  };
  let created = false;
  try {
    await mockFirebase(page);
    await page.route('**/api/**', route => {
      const request = route.request();
      if (request.method() === 'OPTIONS') return route.fulfill({ status: 204, headers });
      const uid = request.headers().authorization?.slice(7);
      const path = new URL(request.url()).pathname;
      if (path === '/api/projects' && request.method() === 'POST') {
        assert.equal(uid, 'alice');
        created = true;
        return route.fulfill({ status: 201, headers, json: freshProject });
      }
      const json = path === '/api/auth/me' ? { uid, name, is_admin: uid === 'admin' }
        : path === '/api/projects' ? (created ? [freshProject, project] : [project])
          : path.endsWith('/draft-runs') ? []
            : path === `/api/projects/${freshProject.id}` ? freshProject : project;
      return route.fulfill({ headers, json });
    });
    const login = () => page.getByRole('button', { name: 'Tiếp tục với Google' }).click();
    const account = page.getByRole('complementary', { name: 'Tài khoản' });
    const tools = page.getByRole('link', { name: 'Công cụ', exact: true });
    await page.goto(`${endpoint}/library?project=${project.id}`);
    await login();
    await account.getByText(name, { exact: true }).waitFor();
    const projects = page.getByRole('navigation', { name: 'Dự án', exact: true });
    assert.match(await projects.innerText(), /Dự án lưu theo tài khoản Google/);
    for (const panel of [account, projects]) {
      assert.ok(await panel.evaluate(el => {
        const box = el.getBoundingClientRect();
        return box.right <= innerWidth && el.scrollWidth <= el.clientWidth;
      }), 'Account and project controls fit the phone width');
    }
    assert.equal(await page.evaluate(() => innerWidth), width);
    await account.getByRole('button', { name: 'Đăng xuất' }).waitFor();
    assert.equal(await tools.count(), 0);
    await page.goto(`${endpoint}/sample`);
    await login();
    await page.getByRole('heading', { name: 'Vải đầu mùa' }).waitFor();

    await page.goto(`${endpoint}/tools`);
    await login();
    await page.getByRole('heading', { name: 'Trang dành cho quản trị viên' }).waitFor();
    await page.evaluate(() => window.changeTestAccount('admin'));
    await page.getByRole('link', { name: 'Đánh giá chất lượng dataset' }).waitFor();

    await page.goto(`${endpoint}/`);
    await login();
    await page.locator('.project-switcher > summary').click();
    await projects.getByText('Dự án lưu theo tài khoản Google.', { exact: true }).waitFor();
    assert.equal(await tools.count(), 0);
    await page.evaluate(() => window.changeTestAccount('admin'));
    await tools.waitFor();
    assert.equal(await tools.getAttribute('href'), '/tools');
    console.log(`PASS Google project and tools at ${width}px`);

    const readIdeaBounds = async () => {
      const idea = page.getByRole('textbox', { name: 'Khoảnh khắc, kỷ niệm hoặc tình huống của bạn', exact: true });
      await idea.waitFor();
      assert.equal(await idea.inputValue(), '');
      return idea.evaluate(async node => {
        await document.fonts.ready;
        window.scrollTo(0, 0);
        await new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)));
        const { top, bottom, left, right } = node.getBoundingClientRect();
        return { top, bottom, left, right, width: innerWidth, height: innerHeight, scrollY, pageWidth: document.documentElement.scrollWidth };
      });
    };

    await page.evaluate(() => window.changeTestAccount('alice'));
    await tools.waitFor({ state: 'hidden' });
    const switcher = page.locator('.project-switcher');
    const summary = switcher.locator(':scope > summary');
    await summary.click();
    await page.getByRole('button', { name: 'Dự án mới', exact: true }).press('Enter');
    await page.getByText('Dự án chưa đặt tên · Đổi hoặc tạo dự án', { exact: true }).waitFor();
    const createdBounds = await readIdeaBounds();
    const closedWithFocus = await switcher.evaluate(node => !node.open && document.activeElement === node.firstElementChild);
    await page.goto(`${endpoint}/?project=${freshProject.id}`);
    await login();
    const reopenedBounds = await readIdeaBounds();
    const positions = { created: createdBounds, reopened: reopenedBounds };
    assert.ok(Object.values(positions).every(box => box.width === width && box.height === 900 && box.scrollY === 0
      && box.top >= 0 && box.bottom <= box.height && box.left >= 0 && box.right <= box.width && box.pageWidth <= box.width),
    `The new project's idea field must fit without scrolling at ${width}×900: ${JSON.stringify(positions)}`);
    assert.ok(closedWithFocus, 'Closing the project switcher after keyboard creation returns focus to its summary.');
    await page.getByRole('button', { name: 'Hướng dẫn sử dụng', exact: true }).waitFor();
    await account.getByRole('button', { name: 'Đăng xuất' }).waitFor();
    console.log(`PASS Google new project at ${width}×900 ${JSON.stringify(positions)}`);
  } finally { await page.close(); }
}

(async () => {
  const browser = await chromium.launch({ channel: 'chrome', headless: true });
  try {
    const page = await browser.newPage({ viewport: { width: 390, height: 900 } });
    await mockFirebase(page);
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
    const projectAccountFailures = [];
    for (const width of [320, 390]) {
      try { await checkProjectAccount(browser, width); }
      catch (error) { projectAccountFailures.push(new Error(`Google project and tools at ${width}px: ${error.message}`, { cause: error })); }
    }
    if (projectAccountFailures.length) throw new AggregateError(projectAccountFailures, 'Google project and tools checks failed');
    console.log('PASS Google auth browser with fixtures: CDN modules and load failure, private image, reauth, account switch, logout');
  } finally { await browser.close(); }
})().catch(error => { console.error(error); process.exitCode = 1; });
