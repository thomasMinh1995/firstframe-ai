const assert = require('node:assert/strict');
const { randomUUID } = require('node:crypto');
const { chromium } = require('playwright');
const { checkGuideVisibility } = require('./guide-visibility-browser-helpers.cjs');
const { openScriptScene } = require('./screenplay-browser-helpers.cjs');
const { readIdeaBounds, assertIdeaWithinViewport } = require('./workspace-browser-helpers.cjs');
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
const fixtureKey = 'firstframe:test-google-account';
const change = uid => {
  if (window.rememberLandingTestAccount) {
    if (uid) sessionStorage.setItem(fixtureKey, uid);
    else sessionStorage.removeItem(fixtureKey);
  }
  return auth.currentUser = uid ? {uid,getIdToken:async()=>uid} : null;
};
if (window.rememberLandingTestAccount) change(sessionStorage.getItem(fixtureKey));
export const getAuth = () => auth;
export class GoogleAuthProvider {setCustomParameters(){}}
export const onIdTokenChanged = (_, listen) => {listen(auth.currentUser); window.changeTestAccount = uid=>listen(change(uid)); return ()=>{};};
export const signInWithPopup = async () => {
  if (window.deferTestGooglePopup) {
    await new Promise((_, reject) => {
      window.rejectTestGooglePopup = code => {
        delete window.rejectTestGooglePopup;
        reject(Object.assign(new Error(code), { code }));
      };
    });
  }
  return {user:change('alice')};
};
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

async function checkPublicTypography(browser) {
  const page = await browser.newPage();
  const fontOrigins = new Set();
  page.on('request', request => {
    if (request.resourceType() === 'font') fontOrigins.add(new URL(request.url()).origin);
  });

  async function checkFace(locator, family, style = 'normal') {
    const actual = await locator.evaluate(async node => {
      const { fontFamily, fontStyle, fontWeight, fontSize } = getComputedStyle(node);
      const name = fontFamily.split(',')[0].replaceAll('"', '');
      const descriptor = fontStyle + ' ' + fontWeight + ' ' + fontSize + ' "' + name + '"';
      const latin = await document.fonts.load(descriptor, 'V');
      const vietnamese = await document.fonts.load(descriptor, 'ệ');
      return { family: name, style: fontStyle, latin: latin.length > 0, vietnamese: vietnamese.length > 0 };
    });
    assert.deepEqual(actual, { family, style, latin: true, vietnamese: true }, locator.toString());
  }

  try {
    await mockFirebase(page);
    await page.route('**/api/**', route => route.abort());
    for (const width of [320, 390, 768, 1440]) {
      await page.setViewportSize({ width, height: 900 });
      await page.goto(new URL('/', endpoint).href);
      await checkFace(page.locator('.landing h1'), 'Source Serif 4 Variable');
      await checkFace(page.locator('.landing-comparison dd').last(), 'Source Serif 4 Variable', 'italic');
      await checkFace(page.getByRole('link', { name: 'Bắt đầu viết' }).first(), 'Be Vietnam Pro');
      assert.match(await page.locator('.landing-script .script-copy').first().evaluate(n => getComputedStyle(n).fontFamily), /monospace/);
      assert.equal(await page.evaluate(() => document.documentElement.scrollWidth), width);

      await page.goto(new URL('/workspace', endpoint).href);
      const login = page.getByRole('button', { name: 'Tiếp tục với Google' });
      await login.waitFor();
      await checkFace(page.locator('.google-sign-in h1'), 'Source Serif 4 Variable');
      await checkFace(login, 'Be Vietnam Pro');
      assert.equal(await page.evaluate(() => document.documentElement.scrollWidth), width);
    }
    assert.deepEqual([...fontOrigins], [new URL(endpoint).origin]);
    console.log('PASS self-hosted Vietnamese public typography and monospace screenplay');
  } finally { await page.close(); }
}

async function checkGoogleLoginMobile(browser, width) {
  const page = await browser.newPage({ viewport: { width, height: 800 }, isMobile: true, hasTouch: true });
  try {
    await page.addInitScript(() => { window.deferTestGooglePopup = true; });
    await mockFirebase(page);
    await page.route('**/api/**', route => route.abort());
    await page.goto(new URL('/workspace', endpoint).href);
    const main = page.getByRole('main');
    const login = main.getByRole('button', { name: 'Tiếp tục với Google', exact: true });
    await login.waitFor();
    const bounds = await main.evaluate(card => {
      const title = card.querySelector('h1');
      const action = card.querySelector('button');
      return {
        left: card.getBoundingClientRect().left,
        right: innerWidth - card.getBoundingClientRect().right,
        titleSize: parseFloat(getComputedStyle(title).fontSize),
        actionHeight: action.getBoundingClientRect().height,
        gap: action.getBoundingClientRect().top - title.getBoundingClientRect().bottom,
      };
    });
    const attempts = [];
    for (const code of ['auth/popup-closed-by-user', 'auth/popup-blocked', 'auth/network-request-failed']) {
      await login.click();
      await page.waitForFunction(() => typeof window.rejectTestGooglePopup === 'function');
      assert.ok(await login.isDisabled(), 'Prevent another popup while Google is pending');
      const waiting = (await main.getByRole('status').allTextContents()).join('');
      await page.evaluate(code => window.rejectTestGooglePopup(code), code);
      await main.locator('button:enabled').waitFor();
      attempts.push({
        waiting,
        notice: (await main.getByRole('status').allTextContents()).join(''),
        error: (await main.getByRole('alert').allTextContents()).join(''),
      });
    }
    const waiting = 'Đang chờ xác thực với Google…';
    assert.deepEqual(attempts, [
      { waiting, notice: 'Bạn đã đóng cửa sổ Google. Bạn có thể thử lại.', error: '' },
      { waiting, notice: '', error: 'Trình duyệt đã chặn cửa sổ Google. Hãy cho phép cửa sổ bật lên rồi thử lại.' },
      { waiting, notice: '', error: 'Chưa đăng nhập được. Hãy thử lại.' },
    ], 'Show progress and distinguish a canceled popup, a blocked popup and a sign-in error');
    const ui = page.locator('#ui-language');
    if (await ui.count()) {
      await ui.selectOption('en');
      assert.equal(await main.getByRole('alert').innerText(),'Sign-in failed. Try again.');
      assert.equal(await main.getByRole('button').innerText(),'Continue with Google');
      await main.getByRole('button').press('Enter');
      await page.waitForFunction(() => typeof window.rejectTestGooglePopup === 'function');
      await ui.selectOption('vi');
      assert.equal(await main.getByRole('status').innerText(),waiting);
      await page.evaluate(()=>window.rejectTestGooglePopup('auth/popup-closed-by-user'));
      await main.getByText('Bạn đã đóng cửa sổ Google. Bạn có thể thử lại.').waitFor();
    }
    assert.ok(bounds.left >= 16 && bounds.right >= 16 && bounds.titleSize <= 36 && bounds.gap >= 12 && bounds.actionHeight >= 44, JSON.stringify(bounds));
    await main.getByText('Đăng nhập để tạo và mở lại kịch bản của bạn.').waitFor();
    await main.getByRole('link', { name: 'Quay lại trang giới thiệu' }).click();
    await page.waitForURL(new URL('/', endpoint).href);
    await page.getByRole('link', { name: 'Xem một ví dụ' }).waitFor();
    console.log(`PASS ${width}px Google layout, waiting, cancel/retry, errors and return to landing`);
  } finally { await page.close(); }
}

async function checkMobileLanding(browser, width) {
  const page = await browser.newPage({ viewport: { width, height: 800 }, isMobile: true, hasTouch: true });
  try {
    await page.goto(new URL('/', endpoint).href);
    const hero = page.locator('.landing-hero');
    const title = hero.getByRole('heading', { level: 1 });
    const phraseLines = await title.evaluate(heading => ['khoảnh khắc', 'phim ngắn'].map(phrase => {
      const document = heading.ownerDocument;
      const text = document.createTreeWalker(heading, NodeFilter.SHOW_TEXT);
      for (let node = text.nextNode(); node; node = text.nextNode()) {
        const start = node.textContent.indexOf(phrase);
        if (start < 0) continue;
        const range = document.createRange();
        range.setStart(node, start);
        range.setEnd(node, start + phrase.length);
        return range.getClientRects().length;
      }
      return 0;
    }));
    assert.deepEqual(phraseLines, [1, 1], 'Keep both Vietnamese phrases together at the default size');

    const excerpt = await hero.locator('.landing-script').evaluate(paper => {
      const style = getComputedStyle(paper);
      const copy = paper.querySelector('.script-copy');
      return {
        textWidth: paper.clientWidth - parseFloat(style.paddingLeft) - parseFloat(style.paddingRight),
        fontSize: parseFloat(getComputedStyle(copy).fontSize),
        whiteSpace: getComputedStyle(copy).whiteSpace,
      };
    });
    assert.ok(excerpt.fontSize >= 16 && excerpt.whiteSpace === 'pre-wrap');
    if (width === 320) assert.ok(excerpt.textWidth >= 262, JSON.stringify(excerpt));
    const actions = hero.getByRole('link');
    for (const action of await actions.or(hero.getByRole('combobox')).all()) {
      await page.keyboard.press('Tab');
      assert.ok(await action.evaluate(link => link === document.activeElement
        && link.getBoundingClientRect().height >= 44 && getComputedStyle(link).outlineStyle === 'solid'));
    }
    await page.addStyleTag({ content: 'html { font-size: 200%; }' });
    const [first, second] = await actions.evaluateAll(links => links.map(link => link.getBoundingClientRect().top));
    assert.ok(second > first, 'Actions wrap as text grows');
    assert.equal(await page.evaluate(() => document.documentElement.scrollWidth), width);
    console.log(`PASS ${width}px landing title phrases, readable script and CTA focus/wrapping at 200%`);
  } finally { await page.close(); }
}

async function openGoogleProject(page, data) {
  await mockFirebase(page);
  await page.route('**/api/**', route => {
    const request = route.request();
    if (request.method() === 'OPTIONS') return route.fulfill({ status: 204, headers });
    assert.equal(request.headers().authorization, 'Bearer alice');
    const path = new URL(request.url()).pathname;
    if (path === '/api/auth/me') return route.fulfill({ headers, json: { uid: 'alice', name: 'Alice', is_admin: false } });
    if (path === '/api/projects') return route.fulfill({ headers, json: [data] });
    if (path === '/api/projects/' + data.id) return route.fulfill({ headers, json: data });
    if (path.endsWith('/draft-runs')) return route.fulfill({ headers, json: [] });
    return route.fulfill({ status: 404, headers, json: {} });
  });
  await page.goto(new URL('/workspace?project=' + data.id, endpoint).href);
  await page.getByRole('button', { name: 'Tiếp tục với Google' }).click();
}

async function checkSavedMaterialMobile(browser, width) {
  const height = width === 320 ? 740 : 844;
  const page = await browser.newPage({ viewport: { width, height }, isMobile: true, hasTouch: true, reducedMotion: 'reduce' });
  const analyzedProject = {
    ...project,
    analysis: { artifact_id: 'material-review', summary: project.idea, missing_information: [], notes: [] },
  };
  page.setDefaultTimeout(8000);
  try {
    await page.addInitScript(() => {
      localStorage.setItem('firstframe:onboarding', JSON.stringify({
        version: 1, status: 'dismissed', stepId: 'save', projectId: null,
      }));
    });
    await openGoogleProject(page, analyzedProject);
    const idea = page.getByRole('textbox', { name: 'Khoảnh khắc, kỷ niệm hoặc tình huống của bạn', exact: true });
    const next = page.getByRole('button', { name: 'Xem lại phần Làm rõ', exact: true });
    await next.waitFor();
    const bounds = await idea.evaluate(async field => {
      await document.fonts.ready;
      const box = field.getBoundingClientRect();
      const style = getComputedStyle(field);
      return {
        width: innerWidth, height: innerHeight, pageWidth: document.documentElement.scrollWidth, scrollY,
        labelTop: field.labels[0].getBoundingClientRect().top, fieldTop: box.top,
        firstLineBottom: box.top + parseFloat(style.borderTopWidth) + parseFloat(style.paddingTop) + parseFloat(style.lineHeight),
      };
    });
    assert.ok(bounds.width === width && bounds.height === height && bounds.pageWidth <= width && bounds.scrollY === 0,
      JSON.stringify(bounds));
    if (await page.locator('#ui-language').count()) {
      assert.equal(await idea.getAttribute('aria-describedby'), 'idea-help');
      assert.ok(await page.locator('#idea-help').evaluate(hint =>
        hint.getBoundingClientRect().top >= document.querySelector('#idea').getBoundingClientRect().bottom));
    }
    if (width === 320) {
      assert.ok(bounds.labelTop >= 0 && bounds.firstLineBottom <= height,
        'Show the label and first editable line without scrolling: ' + JSON.stringify(bounds));
    } else {
      const lines = await page.locator('.workspace-next p').evaluate(copy => {
        const text = copy.firstChild;
        const phrase = 'đời sống.';
        const start = text.textContent.indexOf(phrase);
        if (start < 0) return 0;
        const range = document.createRange();
        range.setStart(text, start);
        range.setEnd(text, start + phrase.length);
        return range.getClientRects().length;
      });
      assert.equal(lines, 1, 'Keep “đời sống.” together in Bước tiếp theo');
    }

    async function tabTo(target, key = 'Tab') {
      for (let stop = 0; stop < 16; stop++) {
        await page.keyboard.press(key);
        if (await target.evaluate(el => el === document.activeElement)) {
          assert.ok(await target.evaluate(el => {
            const style = getComputedStyle(el);
            return el.matches(':focus-visible') && (style.outlineStyle !== 'none' || style.boxShadow !== 'none');
          }), 'Show the keyboard focus ring');
          return;
        }
      }
      assert.fail('Expected control was not reached with ' + key);
    }

    await tabTo(next);
    await tabTo(idea);
    await tabTo(next, 'Shift+Tab');
    await page.keyboard.press('Enter');
    const clarification = page.locator('main[data-desktop-stage="workspace-choices"]');
    await clarification.waitFor();
    assert.match(await clarification.locator('.workspace-next button').innerText(), /Đọc Story plan đang có/);
    assert.doesNotMatch(await clarification.locator('.workspace-next p').textContent(), /câu hỏi/);
    assert.equal(await clarification.locator('#workspace-choices').evaluate(el => el === document.activeElement), true);

    async function returnToMaterial() {
      await page.locator('.workspace-mobile-toggle').tap();
      await page.locator('.workspace-stage-nav button[aria-controls="workspace-idea"]').tap();
      await idea.waitFor();
    }

    await returnToMaterial();
    await next.tap();
    await clarification.waitFor();
    await returnToMaterial();
    await idea.tap();
    await page.keyboard.insertText(' Vải đầu mùa.');
    assert.match(await idea.inputValue(), /Vải đầu mùa\./);
    console.log(`PASS ${width}×${height} saved Material layout, Tab/Enter and touch ${JSON.stringify(bounds)}`);
  } finally { await page.close(); }
}

async function checkLandingEntry(browser) {
  const page = await browser.newPage();
  const origin = new URL(endpoint).origin;
  const requestedProjects = [];
  const foreignProject = randomUUID();
  try {
    await page.addInitScript(() => { window.rememberLandingTestAccount = true; });
    await mockFirebase(page);
    await page.route('**/api/**', route => {
      const request = route.request();
      if (request.method() === 'OPTIONS') return route.fulfill({ status: 204, headers });
      const uid = request.headers().authorization?.slice(7);
      assert.equal(uid, 'alice');
      const path = new URL(request.url()).pathname;
      if (path === '/api/auth/me') return route.fulfill({ headers, json: { uid, name: 'Alice', is_admin: false } });
      if (path === '/api/projects') return route.fulfill({ headers, json: [project] });
      if (path.endsWith('/draft-runs')) return route.fulfill({ headers, json: [] });
      requestedProjects.push(path);
      if (path !== '/api/projects/' + project.id) return route.fulfill({ status: 404, headers, json: {} });
      return route.fulfill({ headers, json: project });
    });

    const sdkRequests = [];
    page.on('request', request => {
      if (request.url().startsWith('https://www.gstatic.com/firebasejs/')) sdkRequests.push(request.url());
    });
    const start = page.getByRole('link', { name: 'Bắt đầu viết', exact: true });
    const login = page.getByRole('button', { name: 'Tiếp tục với Google' });
    const account = page.getByRole('complementary', { name: 'Tài khoản' });
    const picker = () => page.waitForFunction(id => document.querySelector('#project-picker')?.value === id, project.id);

    await page.goto(origin + '/');
    await page.getByRole('heading', { level: 1, name: 'Từ một khoảnh khắc đời thường đến kịch bản phim ngắn đầu tiên' }).waitFor({ timeout: 5000 });
    assert.equal(await start.count(), 2);
    assert.equal(await login.count(), 0);
    assert.equal(sdkRequests.length, 0);
    await page.goto(origin + '/sample/tour');
    await login.waitFor();
    assert.equal(await page.locator('button').filter({hasText:'Dùng ý tưởng mẫu'}).count(), 0);
    await page.goto(origin + '/');
    await start.first().click();
    await page.waitForURL('**/workspace');
    await login.click();
    await account.getByText('Alice').waitFor();
    await picker();

    await page.reload();
    await account.getByText('Alice').waitFor();
    await page.goto(origin + '/');
    await start.last().click();
    await page.waitForURL('**/workspace');
    await account.getByText('Alice').waitFor();
    assert.equal(await login.count(), 0);

    await page.goto(origin + '/?project=' + project.id + '&qa=keep#project');
    await page.waitForURL(url => url.pathname === '/workspace' && url.searchParams.get('project') === project.id
      && url.searchParams.get('qa') === 'keep' && url.hash === '#project');
    await picker();
    await page.getByRole('link', { name: 'Bản đã lưu', exact: true }).click();
    await page.waitForURL('**/library?project=' + project.id);
    await page.getByRole('link', { name: /Quay lại viết/ }).click();
    await page.waitForURL('**/workspace?project=' + project.id);

    await page.goto(origin + '/?project=' + foreignProject);
    await picker();
    assert.ok(!requestedProjects.includes('/api/projects/' + foreignProject));
    // Finish the previous Workspace document before recording sample traffic.
    await page.goto("about:blank");
    const sampleCalls = [];
    const rejectSampleProject = route => {
      sampleCalls.push(route.request().method());
      return route.abort();
    };
    await page.route('**/api/projects**', rejectSampleProject);
    await page.goto(origin + '/sample/tour');
    await page.getByRole('button', { name: 'Dùng ý tưởng mẫu' }).click();
    await page.getByRole('button', { name: 'Cùng làm rõ ý tưởng' }).waitFor();
    assert.deepEqual(sampleCalls, []);
    await page.unroute('**/api/projects**', rejectSampleProject);
    for (const path of ['/demo', '/datasets']) {
      await page.goto(origin + path);
      await page.getByRole('heading', { name: 'Trang dành cho quản trị viên' }).waitFor();
    }
    console.log('PASS public landing, both Google CTA paths, reload, legacy query, library and permissions');
  } finally { await page.close(); }
}

async function projectNavigation(page, width) {
  const idea = page.locator('#idea');
  const analyze = page.locator('[data-tour-action="analyze"]');
  if (width <= 760) {
    const toggle = page.locator('.workspace-mobile-toggle');
    const fits = () => toggle.evaluate(button => {
      const box = button.getBoundingClientRect();
      return [...button.children].every(child => {
        const label = child.getBoundingClientRect();
        return label.left >= box.left && label.right <= box.right;
      });
    });
    assert.ok(await fits(), 'Keep both step labels inside the toggle beside the save controls');
    const switcher = page.locator('.project-switcher > summary');
    await switcher.press('Enter');
    assert.ok(await fits(), 'Opening the project picker must not squeeze Đổi bước');
    await switcher.press('Enter');
  }
  const layout = await page.evaluate(() => {
    const field = document.querySelector('#idea');
    const limits = document.querySelector('label[for="constraints"]');
    const picker = document.querySelector('.workspace-tool-picker');
    const button = document.querySelector('[data-tour-action="analyze"]');
    const rect = element => element.getBoundingClientRect();
    return {
      fieldBottom: rect(field).bottom, actionTop: rect(button).top, actionBottom: rect(button).bottom,
      limitsTop: rect(limits).top, toolsTop: rect(picker).top, toolsLeft: rect(picker).left,
      fieldRight: rect(field).right, viewportHeight: innerHeight,
    };
  });
  assert.ok(layout.actionTop >= layout.fieldBottom && layout.actionBottom <= layout.limitsTop
    && layout.actionBottom <= layout.viewportHeight, 'Show one clarification action right below the idea before optional fields: ' + JSON.stringify(layout));
  assert.ok(width >= 1200 ? layout.toolsLeft > layout.fieldRight : layout.toolsTop >= layout.actionBottom,
    'Keep the tool picker out of the path to the idea: ' + JSON.stringify(layout));
  assert.equal(await page.getByRole('button', { name: /^Cùng làm rõ/ }).count(), 1);
  assert.equal(await page.locator('.workspace-tools-at-hand select:visible').count(), 1);
  assert.ok(await analyze.isDisabled());
  await idea.focus();
  await page.keyboard.insertText('Mẹ nhắc muốn ăn vải đầu mùa.\nHuy đạp xe đi mua.');
  await page.keyboard.press('Tab');
  const manual = page.getByRole('button', {name: 'Tự viết khung truyện', exact: true});
  assert.ok(await manual.evaluate(n => n.matches(':focus-visible') && getComputedStyle(n).outlineStyle !== 'none'));
  await page.keyboard.press('Tab');
  assert.ok(await analyze.evaluate(n => n === document.activeElement && n.matches(':focus-visible')
    && getComputedStyle(n).outlineStyle !== 'none'), 'Tab reaches the enabled action with a visible focus ring');
  await page.keyboard.press('Shift+Tab');
  assert.ok(await manual.evaluate(n => n.matches(':focus-visible')));
  await page.keyboard.press('Shift+Tab');
  assert.ok(await idea.evaluate(n => n === document.activeElement && n.value.includes('\nHuy')));
  console.log('PASS projectNavigation', width, JSON.stringify(layout));
}

async function checkProjectAccount(browser, width) {
  const mobile = width <= 760;
  const page = await browser.newPage({ viewport: { width, height: 900 }, isMobile: mobile, hasTouch: mobile });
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
      }), 'Account and project controls fit the viewport width');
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

    await page.goto(new URL('/workspace', endpoint).href);
    await login();
    await page.locator('.project-switcher > summary').click();
    await projects.getByText('Dự án lưu theo tài khoản Google.', { exact: true }).waitFor();
    assert.equal(await tools.count(), 0);
    await page.evaluate(() => window.changeTestAccount('admin'));
    await tools.waitFor();
    assert.equal(await tools.getAttribute('href'), '/tools');
    console.log(`PASS Google project and tools at ${width}px`);

    await page.evaluate(() => window.changeTestAccount('alice'));
    await tools.waitFor({ state: 'hidden' });
    const switcher = page.locator('.project-switcher');
    const summary = switcher.locator(':scope > summary');
    await summary.click();
    await page.getByRole('button', { name: 'Dự án mới', exact: true }).press('Enter');
    await page.getByText('Dự án chưa đặt tên · Đổi hoặc tạo dự án', { exact: true }).waitFor();
    const createdBounds = await readIdeaBounds(page);
    const closedWithFocus = await switcher.evaluate(node => !node.open && document.activeElement === node.firstElementChild);
    await page.goto(`${endpoint}/?project=${freshProject.id}`);
    await login();
    const reopenedBounds = await readIdeaBounds(page);
    const positions = { created: createdBounds, reopened: reopenedBounds };
    assertIdeaWithinViewport(positions, width);
    assert.ok(closedWithFocus, 'Closing the project switcher after keyboard creation returns focus to its summary.');
    await page.getByRole('button', { name: 'Hướng dẫn sử dụng', exact: true }).waitFor();
    await account.getByRole('button', { name: 'Đăng xuất' }).waitFor();
    await projectNavigation(page, width);
    console.log(`PASS Google new project at ${width}×900 ${JSON.stringify(positions)}`);
  } finally { await page.close(); }
}

(async () => {
  const browser = await chromium.launch({ channel: 'chrome', headless: true });
  try {
    await checkPublicTypography(browser);
    const mobileResults = await Promise.allSettled([320, 390].flatMap(width =>
      [checkGoogleLoginMobile, checkMobileLanding, checkSavedMaterialMobile].map(async check => {
        try { await check(browser, width); }
        catch (error) { throw new Error(`${check.name} at ${width}px: ${error.message}`, { cause: error }); }
      })));
    const mobileFailures = mobileResults.filter(result => result.status === 'rejected').map(result => result.reason);
    if (mobileFailures.length) throw new AggregateError(mobileFailures, 'Mobile entry checks failed');
    await checkLandingEntry(browser);
    await checkGuideVisibility(browser, project, openGoogleProject);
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
    await failed.goto(new URL('/workspace', endpoint).href);
    await failed.getByRole('alert').filter({ hasText: 'Không tải được đăng nhập Google' }).waitFor();
    assert.equal(await failed.getByRole('button', { name: 'Tiếp tục với Google' }).isDisabled(), true);
    const projectAccountFailures = [];
    for (const width of [320, 390, 768, 1440]) {
      try { await checkProjectAccount(browser, width); }
      catch (error) { projectAccountFailures.push(new Error(`Google project and tools at ${width}px: ${error.message}`, { cause: error })); }
    }
    if (projectAccountFailures.length) throw new AggregateError(projectAccountFailures, 'Google project and tools checks failed');
    console.log('PASS Google auth browser with fixtures: CDN modules and load failure, private image, reauth, account switch, logout');
  } finally { await browser.close(); }
})().catch(error => { console.error(error); process.exitCode = 1; });
