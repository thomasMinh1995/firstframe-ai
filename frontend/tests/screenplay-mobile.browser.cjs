// Local SQLite/API fixture and fake providers. Run with npm run test:browser:screenplay-mobile.
const { openWorkspaceNavigation } = require('./workspace-browser-helpers.cjs');
const { chromium, request } = require('playwright');
const { openScriptScene, checkExportKeyboardNavigation } = require('./screenplay-browser-helpers.cjs');
const assert = require('node:assert/strict');
const fs = require('node:fs/promises');
const os = require('node:os');
const path = require('node:path');
const { setTimeout: delay } = require('node:timers/promises');
const { randomUUID: uuid } = require('node:crypto');
const APP_ORIGIN = 'http://127.0.0.1:3034';
const API_ORIGIN = 'http://127.0.0.1:8034';
const VIEWPORT_HEIGHT = 900;
const ACTION_TIMEOUT = 10_000;
const formatVersionTime = stamp => new Date(stamp).toLocaleString('vi-VN');
const DIALOGUE = 'Con muốn đọc cùng mẹ.\nCon sẽ đợi khi mưa tạnh.';
const ACTION = 'Hương đặt lá thư lên bàn.\nMẹ dừng tay, lắng nghe mưa ngoài hiên.';
const KITCHEN_HEADING = 'NỘI. BẾP NHÀ – ĐÊM';
const PORCH_HEADING = 'NGOẠI. MÁI HIÊN SAU CĂN NHÀ CŨ – RẠNG SÁNG';
const block = (text, speaker = '') => ({ id: uuid(), kind: speaker ? 'dialogue' : 'action', text, speaker });
let client;
async function apiRequest(route, method = 'GET', data, status = 200) {
  const response = await client.fetch(API_ORIGIN + route, { method, data });
  if (response.status() !== status) {
    assert.fail(`${method} ${route}: expected ${status}, received ${response.status()}
${await response.text()}`);
  }
  return response.json();
}
async function waitForAssistant(page, pathname) {
  const response = await page.waitForResponse(r => r.request().method() === 'POST'
    && new URL(r.url()).origin === API_ORIGIN && new URL(r.url()).pathname === pathname);
  const query = new URL(response.url()).searchParams;
  if (query.has('stream_version')) {
    assert.equal(query.get('stream_version'), '2');
    assert.equal(query.get('request_id'), response.request().postDataJSON().request_id);
  }
  return response;
}
function edit(project) {
  return Object.fromEntries(['revision', 'title', 'idea', 'constraints', 'answers', 'draft', 'response_language'].map(k => [k, project[k]]));
}
function scriptEdit(project, scenes) {
  return { ...edit(project), screenplay: { id: project.screenplay.id, version: project.screenplay.version, scenes } };
}
async function seedProject(seed, width, label) {
  let project = await apiRequest('/api/projects', 'POST', undefined, 201);
  const projectPath = '/api/projects/' + project.id;
  if (label === 'viet-canh-dau') return {project,projectPath};
  project = await apiRequest(projectPath, 'PUT', {
    ...edit(project),
    title: `QA ${width} ${label}`,
    idea: seed.idea,
    draft: { ...seed.draft, title: 'Lá thư ngày mưa' },
    ...(label === 'quay-lai-nguon' && { constraints: ['Mẹ không mở lá thư.'] }),
    response_language: 'vi',
  });
  if (['quay-lai-nguon', 'ten-buoc-va-trang-thai-luu'].includes(label)) {
    project = await apiRequest(projectPath + '/analyze', 'POST', { revision: project.revision });
    project = await apiRequest(projectPath, 'PUT', {
      ...edit(project),
      answers: project.analysis.missing_information.map((_, i) => i === 0 ? 'Đây là lần cuối Hương ở nhà trước khi đi.' : ''),
      draft: { ...seed.draft, title: 'Lá thư ngày mưa' },
    });
  }
  project = await apiRequest(projectPath + '/scene-outline', 'POST', { revision: project.revision, source_version_id: 'current' });
  project = await apiRequest(projectPath, 'PUT', {
    ...edit(project),
    scene_outline: {
      id: project.scene_outline.id,
      version: project.scene_outline.version,
      scenes: [
        { id: uuid(), title: 'Bếp nhà', action: 'Hương đặt lá thư xuống. Mẹ nghe mưa.', keep_or_avoid: 'Giữ khoảng lặng.' },
        { id: uuid(), title: 'Mái hiên', action: 'Mưa đã tạnh. Hương mở cửa đón mẹ.', ...(label === 'quay-lai-nguon' && { characters: 'Hương, Mẹ' }) },
      ],
    },
  });
  project = await apiRequest(projectPath + '/screenplay', 'POST', { revision: project.revision, request_id: uuid() });
  const [first, second] = project.screenplay.scenes;
  project = await apiRequest(projectPath, 'PUT', scriptEdit(project, [
    { ...first, heading: KITCHEN_HEADING, blocks: [block(DIALOGUE, 'HƯƠNG'), block(ACTION)] },
    { ...second, heading: PORCH_HEADING, blocks: [block(label === 'quay-lai-nguon' ? 'Mẹ mở lá thư.' : 'Mẹ bước ra, chờ Hương hỏi trước.')] },
  ]));
  return { project, projectPath };
}
function button(scope, name) { return scope.getByRole('button', { name, exact: true }); }
function field(scope, name) { return scope.getByLabel(name, { exact: true }); }
const writes = state => state.calls.filter(call => call.method !== 'GET');
const fixtureState = () => apiRequest('/__test/state');
async function sameWrites(older) { assert.equal(writes(await fixtureState()).length, writes(older).length); }
async function wait(locator) { await locator.waitFor({ state: 'visible' }); return locator; }
async function checkFit(page, width, selectors) {
  const fits = await page.evaluate(({ selectors, width }) => {
    const details = selectors.map(selector => {
      const node = document.querySelector(selector);
      if (!node)
        return { selector, missing: true };
      const el = node.getBoundingClientRect();
      return { selector, left: el.left, right: el.right, w: el.width, overflow: node.scrollWidth - node.clientWidth };
    });
    return { width: innerWidth, expected: width, overflow: document.documentElement.scrollWidth - innerWidth, details };
  }, { selectors, width });
  assert.equal(fits.width, width);
  assert.ok(fits.overflow <= 1, JSON.stringify(fits));
  for (const row of fits.details)
    assert.ok(row.w > 0 && row.left >= -1 && row.right <= width + 1 && row.overflow <= 1, JSON.stringify(row));
}
async function checkTypography(locator, text = DIALOGUE, { input = false } = {}) {
  const metrics = await locator.evaluate((root, input) => {
    const measure = el => {
      const s = getComputedStyle(el);
      return { font: s.fontFamily, weight: s.fontWeight, align: s.textAlign, size: s.fontSize, white: s.whiteSpace, content: el.value ?? el.textContent };
    };
    const title = root.querySelector(input ? '.script-heading-input' : '.script-heading');
    const speaker = root.querySelector(input ? '.script-speaker-input' : '.script-speaker');
    const copy = root.querySelector(input ? '.script-dialogue .script-copy-input' : '.script-dialogue .script-copy');
    return { title: measure(title), speaker: measure(speaker), copy: measure(copy), indent: getComputedStyle(speaker.closest('.script-dialogue')).marginInlineStart };
  }, input);
  for (const name of ['title', 'speaker', 'copy'])
    assert.match(metrics[name].font, /Courier New/);
  assert.equal(metrics.title.weight, '600');
  assert.equal(metrics.title.size, input ? '16px' : '15px');
  assert.equal(metrics.speaker.weight, '700');
  assert.equal(metrics.speaker.align, 'center');
  assert.equal(metrics.speaker.content, 'HƯƠNG');
  assert.equal(metrics.copy.content, text);
  assert.equal(metrics.copy.size, '16px');
  assert.equal(metrics.indent, '0px');
  if (!input)
    assert.equal(metrics.copy.white, 'pre-wrap');
}
async function openProject(page, id, { library = false } = {}) {
  await page.goto(library ? APP_ORIGIN + '/library?project=' + id : APP_ORIGIN + '/workspace', { waitUntil: 'domcontentloaded' });
  const picker = page.locator('#project-picker');
  await page.waitForFunction(id => [...(document.querySelector('#project-picker')?.options ?? [])].some(o => o.value === id), id);
  if (await picker.inputValue() !== id)
    await picker.selectOption(id);
  await page.waitForFunction(id => document.querySelector('#project-picker')?.value === id, id);
}
async function writerFocus(page, area, width) {
  const heading = area.locator('.script-heading-input');
  await area.locator('.screenplay-scene-list button').first().press('Enter');
  await page.waitForFunction(() => document.activeElement?.matches('.script-heading-input'));
  const layout = await area.evaluate(async root => {
    await document.fonts.ready;
    window.scrollTo({ top: 0, behavior: 'instant' });
    await new Promise(requestAnimationFrame);
    const box = selector => root.querySelector(selector).getBoundingClientRect();
    const list = box('.screenplay-scene-list');
    const text = box('.script-copy-input');
    const selected = box('button[data-script-scene][aria-pressed="true"]');
    return {
      scenes: list.height, text: text.top, firstLine: text.top + 36, height: innerHeight,
      editorBeforeRestart: text.bottom < box('.screenplay-start').top,
      selectedInView: selected.left >= list.left && selected.right <= list.right,
    };
  });
  assert.ok(layout.editorBeforeRestart && layout.firstLine <= layout.height && layout.selectedInView,
    'Show the selected scene and first dialogue line before controls for restarting: ' + JSON.stringify(layout));
  assert.ok(await heading.evaluate(node => node.matches(':focus-visible') && getComputedStyle(node).outlineStyle !== 'none'));
  await page.keyboard.press('Tab');
  assert.ok(await area.locator('.continuous-toolbar select').evaluate(node => node === document.activeElement));
  await page.keyboard.press('Shift+Tab');
  assert.ok(await heading.evaluate(node => node === document.activeElement));
  // Shift+Tab back through the scene buttons must clear the sticky save bar.
  const feedback = button(area, 'Dàn cảnh & góp ý');
  await heading.evaluate(node => node.scrollIntoView({ block: 'center' }));
  for (let i = 0; i < 10 && !await feedback.evaluate(node => node === document.activeElement); i++)
    await page.keyboard.press('Shift+Tab');
  assert.ok(await feedback.evaluate(node => {
    const box = node.getBoundingClientRect();
    return node === document.activeElement && node.contains(document.elementFromPoint(box.left + box.width / 2, box.top + 4));
  }));
  console.log('PASS writerFocus', width, JSON.stringify(layout));
}

async function openWriter(page, num = 0) {
  await page.locator('.workspace-stage-nav button[aria-controls="workspace-script"]:enabled').waitFor({ state: 'attached' });
  const nav = await openWorkspaceNavigation(page);
  await nav.locator('button[aria-controls="workspace-script"]').click();
  const area = page.getByRole('region', { name: 'Kịch bản', exact: true });
  await openScriptScene(area, num);
  await wait(area.getByLabel('Editor liền mạch', { exact: true }));
  return area;
}
async function openSupportPanel(page, area, name) {
  await button(area, 'Dàn cảnh & góp ý').click();
  const dialog = await wait(page.getByRole('dialog', { name: 'Góp ý và phương án sửa', exact: true }));
  const details = dialog.locator(name);
  if (!await details.evaluate(node => node.open))
    await details.locator(':scope > summary').click();
  return { dialog, details };
}
async function checkScope(cta, expected) {
  await wait(cta);
  const scope = await cta.evaluate(node => {
    const scope = document.getElementById(node.getAttribute('aria-describedby'));
    return scope && {
      text: scope.innerText,
      above: scope.nextElementSibling === node,
      buttonHeight: node.getBoundingClientRect().height,
      overflow: scope.scrollWidth - scope.clientWidth,
    };
  });
  assert.ok(scope, 'The create button must describe its revision scope.');
  assert.ok(scope.above && scope.buttonHeight >= 44 && scope.overflow <= 1, JSON.stringify(scope));
  assert.match(scope.text, expected);
}
async function save(page, area, projectPath) {
  await button(area, 'Lưu kịch bản').click();
  await wait(page.getByText('Đã lưu kịch bản và mọi sửa đang chờ.', { exact: true }));
  return apiRequest(projectPath);
}
async function eventual(check) {
  let problem;
  const deadline = Date.now() + ACTION_TIMEOUT;
  do {
    try {
      return await check();
    } catch (error) {
      if (!(error instanceof assert.AssertionError))
        throw error;
      problem = error;
    }
    await delay(100);
  } while (Date.now() < deadline);
  throw problem;
}
async function checkOptionLabels(locator) {
  const values = await locator.evaluate(select => {
    const css = getComputedStyle(select);
    const context = document.createElement('canvas').getContext('2d');
    context.font = css.fontSize + ' ' + css.fontFamily;
    const available = select.clientWidth - parseFloat(css.paddingLeft) - parseFloat(css.paddingRight) - 16;
    return [...select.options].map(o => [o.text, context.measureText(o.text).width, available]);
  });
  for (const [text, actual, available] of values)
    assert.ok(actual <= available + 1, `Nhãn "${text}" cần ${actual.toFixed(1)} px, chỉ có ${available} px`);
}
async function downloadPdf(page, button) {
  const [download] = await Promise.all([page.waitForEvent('download'), button.click()]);
  assert.match(download.suggestedFilename(), /\.pdf$/i);
  const bytes = await fs.readFile(await download.path());
  assert.equal(bytes.subarray(0, 4).toString(), '%PDF');
  return bytes;
}
const cases = [
  ['viet-canh-dau', async ({page, width, project, projectPath}) => {
    const posts = [];
    page.on('request', req => {
      if (req.method() === 'POST') posts.push(new URL(req.url()).pathname);
    });
    const reopen = async () => {
      await page.goto(APP_ORIGIN + '/workspace?project=' + project.id);
      await wait(page.locator('#idea'));
    };
    await reopen();
    const idea = page.locator('#idea');
    const entry = page.locator('#first-scene-entry');
    const action = page.locator('#first-scene-action');
    const title = page.locator('#first-scene-title');
    const film = page.locator('#first-scene-film');
    const enter = async locator => {
      await locator.focus();
      await locator.press('Enter');
    };
    await idea.fill('Lan mang ô về tiệm.');
    await wait(button(page, 'Viết cảnh đầu'));
    await enter(entry);
    await page.waitForFunction(() => document.activeElement?.id === 'first-scene-action');
    await action.press('Escape');
    assert.ok(await entry.evaluate(el => el === document.activeElement));
    assert.equal((await apiRequest(projectPath)).draft, null);
    await enter(entry);
    await action.dispatchEvent('compositionstart');
    await action.fill('Lan mở ô.');
    await delay(1150);
    assert.equal((await apiRequest(projectPath)).draft, null);
    const text = 'Lan mở ô.\n' + 'a'.repeat(9990);
    await action.fill(text);
    await action.dispatchEvent('compositionend');
    assert.equal(await action.inputValue(), text);
    await action.press('Tab');
    assert.ok(await film.evaluate(el => el === document.activeElement && el.matches(':focus-visible')));
    assert.equal(await film.inputValue(), '');
    await film.fill('Chiếc ô cũ');
    await film.press('Tab');
    const confirm = button(page, 'Đặt tên cảnh');
    assert.ok(await confirm.evaluate(el => el === document.activeElement));
    await page.keyboard.press('Enter');
    const create = button(page,'Lưu cảnh đầu');
    await wait(create);
    const saved = await apiRequest(projectPath);
    assert.equal(saved.title, project.title);
    assert.equal(saved.draft.title, 'Chiếc ô cũ');
    assert.deepEqual(saved.draft.sections.map(s => s.content), [text,'','']);
    assert.equal(saved.scene_outline, null);
    if (width !== 390) {
      await reopen();
      await enter(entry);
      await enter(confirm);
      await wait(create);
      assert.ok(await film.evaluate(el => el.readOnly));
    }
    await page.waitForFunction(() => document.activeElement?.id === 'first-scene-film');
    const expected = structuredClone(saved.draft);
    if (width === 390) {
      await film.fill('');
      expected.title = '';
    }
    await apiRequest('/__test/control','POST',{lose_response_suffix:projectPath + '/scene-outline'});
    if (width === 320) await create.evaluate(el => { el.click(); el.click(); });
    else {
      await page.keyboard.press('Tab');
      assert.ok(await create.evaluate(el => el === document.activeElement && el.matches(':focus-visible')));
      await page.keyboard.press('Enter');
    }
    await page.waitForFunction(() => document.activeElement?.id === 'first-scene-title');
    assert.ok(await title.evaluate(el => {
      const box = el.getBoundingClientRect();
      return box.top >= 0 && box.bottom <= innerHeight &&
        document.elementFromPoint(box.left + box.width / 2, box.top + box.height / 2) === el;
    }));
    const current = await apiRequest(projectPath);
    const [scene] = current.scene_outline.scenes;
    assert.equal(current.scene_outline.scenes.length, 1);
    assert.equal(scene.action, text);
    assert.equal(scene.title, '');
    assert.deepEqual(current.scene_outline.source.draft, expected);
    assert.deepEqual(posts,[projectPath+'/scene-outline']);
    await reopen();
    await enter(entry);
    await wait(title);
    const put = page.waitForResponse(r=>r.request().method()==='PUT' && r.url().endsWith(projectPath));
    await title.fill(KITCHEN_HEADING);
    assert.equal((await put).status(),200);
    const final = await apiRequest(projectPath);
    assert.deepEqual(final.scene_outline.scenes,[{...scene,title:KITCHEN_HEADING}]);
    assert.deepEqual(final.draft,expected);
    assert.equal(final.screenplay,null);
    const update = page.waitForResponse(r=>r.request().method()==='PUT' && r.url().endsWith(projectPath));
    await action.fill('Lan gấp ô.');
    assert.equal((await update).status(),200);
    const revised = await apiRequest(projectPath);
    assert.equal(revised.scene_outline.scenes[0].action,'Lan gấp ô.');
    assert.equal(revised.scene_outline.scenes[0].id,scene.id);
    assert.deepEqual(revised.draft,expected);
    assert.deepEqual(posts,[projectPath+'/scene-outline']);
    await enter(button(page,'Mở dàn cảnh'));
    await wait(page.locator('#workspace-outline:focus'));
    assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth > innerWidth),false);
  }],
  ...['write','outline'].map(step=>['canh-cho-'+step, args=>require('./pending-scene.browser.cjs')({...args,step})]),
  ['canh-cho-xung-dot',args=>require('./pending-scene.browser.cjs')({...args,step:'write',discard:true})],
  ...['feedback', 'writing'].map(tool => ['tro-ly-' + tool, async ({ page, project, projectPath, width }) => {
    await openProject(page, project.id);
    const area = await openWriter(page);
    const { dialog, details } = await openSupportPanel(page, area, '.screenplay-' + tool + '-tools');
    const review = tool === 'feedback';
    const path = projectPath + (review ? '/screenplay-reviews/stream' : '/screenplay-proposals/stream');
    const send = button(details, review ? 'Nhận góp ý cảnh này' : 'Tạo phương án sửa trong phạm vi này');
    if (!review) await button(details, 'Xem phạm vi sửa').click();
    await eventual(async () => assert.ok(await send.isEnabled()));
    const control = values => apiRequest('/__test/control', 'POST', values);
    await control({ hold_suffix: path });
    const y = async () => (await area.locator('.screenplay-author-fields').boundingBox()).y;
    try {
      await send.focus();
      // Closing a native dialog can refocus the opener above the visible page.
      if (width <= 1000) await area.locator('.screenplay-writing-heading').evaluate(node =>
        window.scrollBy({top: node.getBoundingClientRect().top - 110, behavior: 'instant'}));
      const before = await y();
      await send.press('Enter');
      await eventual(async () => assert.ok((await fixtureState()).held));
      assert.doesNotMatch(await dialog.innerText(), /Chưa rõ kết quả|Kiểm tra .*đã lưu/);
      assert.equal(await page.locator('.operation-details[open]').count(), 0);
      await button(dialog, 'Xem chi tiết').press('Enter');
      await wait(dialog.getByText(review ? 'Đối chiếu trích dẫn' : 'Kiểm tra phạm vi sửa', { exact: true }));
      await checkFit(page, width, ['.scene-progress']);
      assert.ok(Math.abs(await y() - before) < 2, 'Progress moved the screenplay');
      await page.keyboard.press('Escape');
      await wait(button(dialog, 'Xem chi tiết'));
      await page.keyboard.press('Escape');
      await dialog.waitFor({ state: 'hidden' });
      const mini = await wait(area.locator('.scene-progress-mini'));
      await eventual(async () => assert.ok(await mini.evaluate(node => node === document.activeElement)));
      assert.ok(Math.abs(await y() - before) < 2, 'Minimizing the assistant moved the screenplay');
      await page.keyboard.press('Enter');
      await wait(button(dialog, 'Xem chi tiết'));
    } finally {
      await control({ release: true, hold_suffix: null });
    }
    const view = await wait(button(dialog, review ? 'Xem góp ý' : 'Xem phương án'));
    await view.press('Enter');
    await wait(details.locator(review ? '.script-review-note' : '.screenplay-proposal-text').first());
    assert.deepEqual((await apiRequest(projectPath)).screenplay, project.screenplay);
  }]),
  ['trang-viet-tap-trung', async ({ page, project, width }) => {
    await openProject(page, project.id);
    const area = await openWriter(page);
    const list = area.locator('.screenplay-scene-list');
    const field = area.locator('.continuous-block textarea').first();
    await field.fill('Mẹ mở lá thư.');
    await field.evaluate(el => el.setSelectionRange(1, 1));
    const focus = button(area, 'Tập trung');
    assert.equal(await focus.count(), 1, 'Thiếu chế độ Tập trung trong trang viết');
    await focus.press('Enter');
    assert.ok(await list.isHidden());
    assert.equal(await field.inputValue(), 'Mẹ mở lá thư.');
    assert.ok(await field.evaluate(el => document.activeElement === el && el.selectionStart === 1));
    await field.press('Escape');
    await wait(list);
    const saved = page.waitForResponse(r => r.request().method() === 'PUT' && r.url().endsWith('/api/projects/'+project.id)
      && r.request().postDataJSON().screenplay?.scenes[0]?.blocks.length === 3);
    await button(area, 'Thêm lời thoại').press('Enter');
    await page.waitForFunction(() => document.activeElement?.dataset.scriptField === 'speaker');
    assert.equal(await area.locator('.continuous-block').count(), 3);
    assert.ok((await saved).ok());
    await page.locator('#save-status').filter({hasText:/^Đã lưu$/}).waitFor();
    await button(area, 'Hoàn tác thao tác đoạn').click();
    assert.equal(await area.locator('.continuous-block').count(), 2);
    await button(area, 'Làm lại thao tác đoạn').click();
    assert.equal(await area.locator('.continuous-block').count(), 3);
    await button(area, 'Hoàn tác thao tác đoạn').click();
    await button(area, 'Cảnh sau').click();
    await wait(area.getByText('Cảnh 2 / 2', { exact: true }));
    await button(area, 'Cảnh trước').click();
    assert.equal(await field.inputValue(), 'Mẹ mở lá thư.');
    await checkFit(page, width, ['.screenplay', '.continuous-page', '.writing-footer']);
    await page.setViewportSize({ width: 1440, height: VIEWPORT_HEIGHT });
    const panel = area.locator('.review-side-panel[open]');
    await wait(panel);
    const [scenes, paper, tools] = await Promise.all([list, field, panel].map(el => el.boundingBox()));
    assert.ok(scenes.x + scenes.width <= paper.x && paper.x + paper.width <= tools.x, 'Ba vùng riêng khi viết');
    await page.setViewportSize({ width, height: VIEWPORT_HEIGHT });
  }],
  ['doi-buoc-khi-cuon-sau', async ({ page, project, projectPath, width }) => {
    const [first, ...otherScenes] = project.screenplay.scenes;
    const text = Array.from({ length: 65 }, (_, index) => `${index + 1}. Hương đặt lá thư xuống, chờ mẹ bước tới.`).join('\n');
    await apiRequest(projectPath, 'PUT', scriptEdit(project, [
      { ...first, blocks: [{ ...first.blocks[0], text }, ...first.blocks.slice(1)] }, ...otherScenes,
    ]));
    await openProject(page, project.id);
    const before = await fixtureState();
    await button(await openWriter(page), 'Đọc & xuất PDF').click();
    await wait(page.locator('.screenplay-reading'));
    await page.evaluate(() => window.scrollTo(0, document.documentElement.scrollHeight));
    const toggle = page.getByRole('button', { name: /Đọc & xuất.*Đổi bước/ });
    const position = await toggle.evaluate(node => {
      const box = node.getBoundingClientRect();
      const hit = document.elementFromPoint(box.left + box.width / 2, box.top + box.height / 2);
      return { top: box.top, bottom: box.bottom, viewport: innerHeight, scroll: scrollY, reachable: !!hit && node.contains(hit) };
    });
    assert.ok(position.scroll > 900, 'Expected to have scrolled deep into a saved script.');
    assert.ok(position.top >= 0 && position.bottom <= position.viewport && position.reachable,
      `Đổi bước must stay usable while reading: ${JSON.stringify(position)}`);

    await toggle.press('Enter');
    const nav = await wait(page.getByRole('navigation', { name: 'Hành trình câu chuyện' }));
    assert.equal(await nav.getByRole('button').count(), 6);

    const closeWithEscape = async () => {
      await page.keyboard.press('Escape');
      const state = await toggle.evaluate(node => {
        const box = node.getBoundingClientRect();
        const hit = document.elementFromPoint(box.left + box.width / 2, box.top + box.height / 2);
        return { expanded: node.getAttribute('aria-expanded'), focused: node === document.activeElement, reachable: node.contains(hit) };
      });
      assert.deepEqual(state, { expanded: 'false', focused: true, reachable: true }, 'Escape must collapse the menu and return visible focus to Đổi bước.');
      assert.equal(await nav.isVisible(), false);
      assert.ok(await page.locator('.screenplay-reading').isVisible(), 'Closing the menu must keep the current step.');
    };
    await page.keyboard.press('Tab');
    assert.ok(await nav.evaluate(node => node.contains(document.activeElement)), 'Tab must enter the step list before testing Escape.');
    await closeWithEscape();
    await page.keyboard.press('Enter');
    await wait(nav);
    await closeWithEscape();
    await page.keyboard.press('Enter');
    await wait(nav);

    async function tabOut(from, key, destination) {
      await from.focus();
      assert.equal(await toggle.getAttribute('aria-expanded'), 'true', 'Focus within the navigation must keep it open.');
      await page.keyboard.press(key);
      const landing = await destination.evaluate(async node => {
        await new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)));
        const box = node.getBoundingClientRect();
        const hit = document.elementFromPoint(box.left + box.width / 2, box.top + box.height / 2);
        return { focused: node === document.activeElement, reachable: node.contains(hit) };
      });
      return { expanded: await toggle.getAttribute('aria-expanded'), menuVisible: await nav.isVisible(), ...landing };
    }

    const lastMenuItem = button(page.locator('.workspace-rail'), 'Các phiên bản đã giữ');
    const forward = await tabOut(lastMenuItem, 'Tab', page.locator('.save-more > summary'));
    if (forward.expanded === 'true') {
      await toggle.focus();
      await closeWithEscape();
    }
    await toggle.press('Enter');
    await wait(nav);
    const backward = await tabOut(toggle, 'Shift+Tab', page.locator('.project-switcher > summary'));
    const closed = { expanded: 'false', menuVisible: false, focused: true, reachable: true };
    assert.deepEqual({ forward, backward }, { forward: closed, backward: closed },
      'Leaving the menu in either Tab direction must collapse it and keep visible focus on the native destination.');
    await page.evaluate(() => window.scrollTo(0, document.documentElement.scrollHeight));
    await toggle.press('Enter');
    await wait(nav);

    await nav.locator('[aria-controls="workspace-outline"]').press('Enter');
    await page.waitForFunction(() => document.activeElement?.id === 'workspace-outline');
    assert.equal(await nav.isVisible(), false);
    await checkFit(page, width, ['.workspace-mobile-toggle', '.save-toolbar']);
    await sameWrites(before);
  }],
  ['mo-lai-gop-y', async ({ page, project }) => {
    await openProject(page, project.id);
    const area = await openWriter(page);
    const picker = page.getByLabel('Phần cần sửa', { exact: true });
    const dialog = page.getByRole('dialog', { name: 'Góp ý và phương án sửa' });
    const close = button(dialog, 'Đóng panel góp ý');
    const before = await fixtureState();
    const waitForClose = async () => {
      await dialog.waitFor({ state: 'hidden' });
      await page.evaluate(() => new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve))));
    };
    await picker.selectOption('review');
    await wait(dialog);
    await close.click();
    await waitForClose();
    const pickerState = await picker.evaluate(node => ({ focused: document.activeElement === node, value: node.value }));
    assert.deepEqual(pickerState, { focused: true, value: 'write' }, 'The picker must regain focus and allow Góp ý AI to be selected again.');

    await page.keyboard.press('ArrowDown');
    await wait(dialog);
    await page.keyboard.press('Escape');
    await waitForClose();
    assert.ok(await picker.evaluate(node => document.activeElement === node));

    const direct = button(area, 'Dàn cảnh & góp ý');
    await direct.press('Enter');
    await wait(dialog);
    await close.click();
    await waitForClose();
    assert.ok(await direct.evaluate(node => document.activeElement === node));
    await sameWrites(before);
  }],
  ['du-an-va-cong-cu', async ({ page, project, width }) => {
    const listUrl = API_ORIGIN + '/api/projects';
    await page.route(listUrl, route => route.fulfill({ json: [], headers: { 'access-control-allow-origin': APP_ORIGIN } }));
    await page.goto(APP_ORIGIN + '/workspace');
    const welcome = await wait(page.getByRole('heading', { name: 'Ghi lại khoảnh khắc của bạn' }));
    const localStorageNote = 'Dự án lưu trên máy đang chạy FirstFrame.';
    assert.match(await page.getByRole('navigation', { name: 'Dự án', exact: true }).innerText(), /Dự án lưu trên máy đang chạy FirstFrame/);
    await wait(welcome.locator('..').getByRole('link', { name: /^Xem dự án mẫu/ }));

    await page.unroute(listUrl);
    const fresh = await apiRequest('/api/projects', 'POST', undefined, 201);
    await openProject(page, fresh.id);
    await wait(page.locator('#idea'));
    const older = await fixtureState();
    const [sample] = await Promise.all([
      page.waitForEvent('popup'),
      page.locator('[data-workspace-stage="workspace-idea"]').getByRole('link', { name: /^Xem dự án mẫu/ }).click(),
    ]);
    await wait(sample.getByRole('heading', { name: 'Vải đầu mùa' }));
    await wait(sample.getByRole('heading', { name: 'Kịch bản mẫu' }));
    await checkFit(sample, width, ['.sample-project', '.sample-project .script-copy']);
    await sample.close();
    assert.equal(await page.locator('#project-picker').inputValue(), fresh.id);
    await sameWrites(older);

    await openProject(page, project.id, { library: true });
    await wait(page.getByText(localStorageNote, { exact: true }));
    await checkFit(page, width, ['.project-toolbar', '#project-picker', '#project-storage']);
    assert.equal(await page.locator('header a[href="/tools"], header a[href="/datasets"]').count(), 0);
    await page.getByRole('link', { name: 'Công cụ', exact: true }).click();
    const tools = page.getByRole('navigation', { name: 'Công cụ FirstFrame' });
    for (const name of ['Demo nội bộ', 'Đánh giá chất lượng dataset', 'Prototype tương tác']) {
      await wait(tools.getByRole('link', { name, exact: true }));
    }
    await checkFit(page, width, ['.tools-index']);
    await sameWrites(older);
  }],
  ['phien-ban-nhat-quan', async ({ page, project, projectPath, width }) => {
    const rewrite = (base, text) => {
      const [first, ...remaining] = base.screenplay.scenes;
      return scriptEdit(base, [{ ...first, blocks: [{ ...first.blocks[0], text }, ...first.blocks.slice(1)] }, ...remaining]);
    };
    const current = await apiRequest(projectPath, 'PUT', rewrite(project, 'Mẹ nhắc Hương đợi mưa tạnh.'));
    const historic = current.screenplay_versions.find(version => version.screenplay.scenes[0]?.blocks[0]?.text === DIALOGUE);
    assert.ok(historic);
    const read = async (fromNavigation = false) => {
      await openProject(page, project.id);
      const opener = fromNavigation
        ? (await openWorkspaceNavigation(page)).locator('button[aria-controls="workspace-export"]')
        : button(await openWriter(page), 'Đọc & xuất PDF');
      await checkExportKeyboardNavigation(page, opener);
      return wait(page.getByRole('region', { name: 'Đọc bản đã lưu và chọn bản để xuất', exact: true }));
    };
    let reader = await read(true);
    const before = await fixtureState();
    const currentInfo = reader.locator('.screenplay-version-info').first();
    const currentText = await currentInfo.innerText();
    assert.match(currentText, new RegExp(`Bản hiện tại · Phiên bản ${current.screenplay.version}`));
    assert.equal(await currentInfo.locator('time').getAttribute('datetime'), current.updated_at);
    await field(reader, 'Bản để đọc và đối chiếu').selectOption(historic.id);
    const historicText = await currentInfo.innerText();
    assert.match(historicText, new RegExp(`Bản lịch sử · Phiên bản ${historic.screenplay.version}`));
    assert.equal(await currentInfo.locator('time').getAttribute('datetime'), historic.created_at);

    await openProject(page, project.id, { library: true });
    const library = await wait(page.getByRole('group', { name: 'Quản lý bản đã lưu', exact: true }));
    const picker = field(library, 'Bản để đọc và đối chiếu');
    const libraryInfo = library.locator('.screenplay-version-info');
    assert.equal(await libraryInfo.innerText(), currentText);
    await checkOptionLabels(picker);
    await picker.selectOption(historic.id);
    assert.equal(await libraryInfo.innerText(), historicText);
    await checkFit(page, width, ['.library-version-select select', '.library-document .screenplay-version-info']);
    const scene = library.locator('.library-scene').nth(1);
    const copy = scene.locator('.script-copy').first();
    assert.ok(await copy.evaluate(node => !node.closest('button') && getComputedStyle(node).userSelect !== 'none'));
    await copy.click();
    assert.equal(await scene.locator('.library-mobile-source').count(), 0);
    await scene.getByRole('button', { name: /Xem dàn cảnh nguồn của cảnh 2/ }).click();
    assert.match(await scene.locator('.library-mobile-source').innerText(), /Mái hiên/);
    await sameWrites(before);

    reader = await read();
    await field(reader, 'Bản để đọc và đối chiếu').selectOption(historic.id);
    const originalPdf = await downloadPdf(page, button(reader, 'Chọn bản đã đọc & tải PDF'));
    const pinned = await apiRequest(projectPath);
    const selection = pinned.screenplay_handoff;
    assert.deepEqual(selection.screenplay, historic.screenplay);
    const edited = await apiRequest(projectPath, 'PUT', rewrite(pinned, 'Chỉ bản đang viết có lời thoại này.'));
    assert.notEqual(edited.screenplay.version, selection.screenplay.version);
    reader = await read();
    const handoff = reader.locator('.screenplay-handoff');
    await handoff.locator(':scope > summary').click();
    assert.equal(await field(handoff, 'Bản đã chọn để tải lại').inputValue(), selection.id);
    assert.equal(await handoff.locator('.screenplay-version-info time').getAttribute('datetime'), selection.created_at);
    assert.deepEqual(await downloadPdf(page, button(handoff, 'Tải lại PDF bản đã chọn')), originalPdf);
  }],
  ['chon-luot-tao-nhap', async ({ page, project, projectPath, width }) => {
    const runsPath = projectPath + '/draft-runs';
    async function createReadyRun() {
      const id = uuid();
      const runUrl = `${runsPath}/${id}`;
      await apiRequest(runsPath, 'POST', { revision: project.revision, request_id: id });
      let run;
      await eventual(async () => {
        run = await apiRequest(runUrl);
        assert.equal(run.status, 'needs_input');
      });
      await apiRequest(runUrl + '/continue', 'POST', { candidate_revision: run.candidate_revision });
      await eventual(async () => {
        run = await apiRequest(runUrl);
        assert.equal(run.status, 'ready');
      });
      return run;
    }
    const first = await createReadyRun();
    await delay(1050); // Give the two runs distinct times at the displayed second precision.
    const second = await createReadyRun();
    const olderDraft = await apiRequest(`${runsPath}/${first.id}/candidate`);
    const before = await fixtureState();

    await openProject(page, project.id);
    async function openRuns() {
      await openWorkspaceNavigation(page);
      await button(page, 'Tùy chọn: tạo nháp tự động').click();
      return wait(page.locator('#draft-run').getByLabel(/^Lượt tạo đã lưu/));
    }
    const expectedLabels = ['Nháp 2 · Sẵn sàng', 'Nháp 1 · Sẵn sàng'];
    const picker = await openRuns();
    await checkOptionLabels(picker);
    assert.deepEqual(await picker.locator('option').allTextContents(), expectedLabels);
    const createdAt = page.locator('.draft-run-created-at');
    async function checkSelection(run) {
      assert.equal(await picker.inputValue(), run.id);
      const time = await wait(createdAt.locator('time'));
      assert.equal(await time.getAttribute('datetime'), run.created_at);
      assert.equal(await time.textContent(), formatVersionTime(run.created_at));
      assert.equal(await picker.getAttribute('aria-describedby'), await createdAt.getAttribute('id'));
      assert.ok(await createdAt.evaluate(node => node.previousElementSibling?.querySelector('select')?.getBoundingClientRect().bottom <= node.getBoundingClientRect().top));
      await checkFit(page, width, ['.draft-run-panel select', '.draft-run-created-at']);
    }
    await checkSelection(second);
    await picker.selectOption(first.id);
    const adoption = page.getByRole('group', { name: 'Chọn nhận bản nháp', exact: true });
    await wait(adoption.getByText(olderDraft.project.draft.title, { exact: true }));
    await checkSelection(first);

    await page.reload();
    // Workspace restores the draft stage on reload; wait for its picker to mount.
    await picker.waitFor();
    assert.deepEqual(await picker.locator('option').allTextContents(), expectedLabels);
    await checkSelection(first);
    await sameWrites(before);
  }],
  ['tien-do-tao-nhap', async ({ page, project, projectPath, width }) => {
    const runId = uuid();
    const runPath = projectPath + '/draft-runs/' + runId;
    const readRun = () => apiRequest(runPath);
    const controls = values => apiRequest('/__test/control', 'POST', values);
    await apiRequest(projectPath + '/draft-runs', 'POST', { revision: project.revision, request_id: runId });
    await eventual(async () => assert.equal((await readRun()).status, 'needs_input'));
    await openProject(page, project.id);
    await openWorkspaceNavigation(page);
    await button(page, 'Tùy chọn: tạo nháp tự động').click();
    const panel = page.locator('#draft-run');
    const form = await wait(panel.locator('.clarification-conversation'));
    const status = panel.getByRole('region', { name: 'Tiến độ lượt tạo', exact: true });
    assert.equal(await status.count(), 1, 'The draft run needs one status region with its next action.');
    await wait(status.getByText('Chờ bạn xem câu hỏi làm rõ', { exact: true }));
    assert.match(await status.innerText(), /Đã lưu trong lượt này · Làm rõ/);
    await checkFit(page, width, ['.draft-run-status']);
    const before = await fixtureState();
    await button(status, 'Tiếp tục làm rõ').click();
    const answer = form.locator('textarea').first();
    assert.ok(await answer.evaluate(node => node === document.activeElement));
    await sameWrites(before);

    await controls({ hold_provider_stage: 'planning' });
    try {
      await button(form, 'Tiếp tục tạo bản nháp').click();
      await wait(status.getByText('Đang chạy · Tạo story plan', { exact: true }));
      assert.match(await status.innerText(), /Đã lưu trong lượt này · Làm rõ/);
      assert.deepEqual((await apiRequest(projectPath)).screenplay, project.screenplay);
      await (await openWorkspaceNavigation(page)).locator('button[aria-controls="workspace-draft"]').click();
      const planProgress = page.locator('.workspace-tool-process').filter({ hasText: 'Tiến trình · Story plan' });
      await wait(planProgress.getByText('Đang xử lý', { exact: true }).first());
      assert.equal(await planProgress.evaluate(node => node.open), true, 'An active Story plan run must stay expanded.');
      assert.ok(await planProgress.evaluate(node =>
        node.compareDocumentPosition(document.querySelector('.story-draft-overview')) & Node.DOCUMENT_POSITION_FOLLOWING));
      await openWorkspaceNavigation(page);
      await button(page, 'Tùy chọn: tạo nháp tự động').click();
    } finally {
      await controls({ hold_provider_stage: null, release: true });
    }

    await eventual(async () => {
      const run = await readRun();
      assert.equal(run.status, 'ready', JSON.stringify({ status: run.status, error: run.error, review: run.review_error }));
    });
    const candidate = await apiRequest(runPath + '/candidate');
    await wait(status.getByText(/Đã lưu trong lượt này · .*Story plan.*Dàn cảnh/));
    const choice = panel.getByRole('group', { name: 'Chọn nhận bản nháp', exact: true });
    await wait(choice.getByText('Bản nháp Firstframe', { exact: true }));
    await wait(choice.getByText('Bản đang viết', { exact: true }));
    assert.match(await choice.innerText(), /Phiên bản .*Bản đã lưu/s);
    await checkFit(page, width, ['.draft-adoption', '.draft-adoption-versions']);
    await field(panel, 'Xem thử tiến độ dạng card').check();
    await wait(button(panel, 'Đọc nháp'));
    await button(panel, 'Đọc nháp').click();
    const reader = await wait(panel.getByRole('region', { name: 'Đọc và sửa bản nháp', exact: true }));
    const readerChoice = reader.getByRole('group', { name: 'Chọn nhận bản nháp', exact: true });
    await wait(reader.getByText('Bản nháp riêng đã lưu', { exact: true }));
    assert.equal(await panel.getByText('Bản nháp riêng đã lưu', { exact: true }).count(), 1);
    await wait(readerChoice.getByText('Bản nháp Firstframe', { exact: true }));
    await wait(readerChoice.getByText('Bản đang viết', { exact: true }));
    assert.deepEqual((await apiRequest(projectPath)).screenplay, project.screenplay);
    await readerChoice.getByRole('button', { name: /Nhận toàn bộ nháp/ }).click();
    await eventual(async () => assert.notEqual((await readRun()).adopted_revision, null));
    const saved = await apiRequest(projectPath);
    assert.deepEqual(saved.screenplay, candidate.project.screenplay);
    assert.ok(saved.screenplay_versions.some(version => version.screenplay.id === project.screenplay.id));
  }],
  ['danh-sach-canh-truoc', async ({ page, project, projectPath, width }) => {
    const outline = project.scene_outline;
    const [first, ...remaining] = outline.scenes;
    const goal = 'Hương muốn trao lá thư mà không làm Mẹ lo.';
    const revised = await apiRequest(projectPath, 'PUT', {
      ...edit(project),
      scene_outline: { id: outline.id, version: outline.version, scenes: [{ ...first, goal }, ...remaining] },
    });
    const imageId = uuid();
    const sketched = await apiRequest(projectPath + '/scene-sketches', 'POST', {
      revision: revised.revision, request_id: imageId, scene_id: first.id,
    });
    await apiRequest(projectPath + '/scene-sketches/' + imageId + '/keep', 'POST', { revision: sketched.revision });
    await openProject(page, project.id);
    await (await openWorkspaceNavigation(page)).locator('button[aria-controls="workspace-outline"]').click();
    const stage = page.locator('.scene-outline');
    const scenes = await wait(stage.getByRole('list', { name: 'Danh sách cảnh', exact: true }));
    assert.ok(await scenes.evaluate(node => node.compareDocumentPosition(
      node.closest('.scene-outline').querySelector('.scene-suggestions')) & Node.DOCUMENT_POSITION_FOLLOWING),
    'The scene list must precede the suggestion form.');
    const card = scenes.getByRole('listitem').first().locator('.scene-select');
    assert.match(await card.innerText(), /Bếp nhà[\s\S]*Mục tiêu.*Hương muốn trao lá thư[\s\S]*Giữ hoặc tránh.*Giữ khoảng lặng/);
    const before = await fixtureState();
    const suggestions = stage.locator('.scene-suggestions');
    const instructions = field(suggestions, 'Bạn muốn gợi ý thêm điều gì? · tùy chọn');
    assert.equal(await instructions.isVisible(), false);
    await checkFit(page, width, ['.scene-path', '.scene-suggestions']);
    await suggestions.locator(':scope > summary').click();
    await instructions.fill('Giữ khoảng lặng của cảnh.');
    await suggestions.locator(':scope > summary').click();
    await suggestions.locator(':scope > summary').click();
    assert.equal(await instructions.inputValue(), 'Giữ khoảng lặng của cảnh.');

    assert.equal(await card.locator('img').count(), 0);
    const images = button(stage, 'Hiện hình phác');
    await images.click();
    await wait(card.getByRole('img', { name: 'Hình phác đã giữ: Bếp nhà', exact: true }));
    await images.click();
    assert.equal(await card.locator('img').count(), 0);
    await card.click();
    const dialog = page.getByRole('dialog', { name: 'Chi tiết cảnh 1', exact: true });
    assert.equal(await field(dialog, 'Nhân vật muốn gì?').inputValue(), goal);
    await button(dialog, 'Đóng').click();
    assert.ok(await card.evaluate(node => node === document.activeElement));
    await sameWrites(before);
  }],
  ['chon-story-plan-nguon', async ({ page, project, width }) => {
    const blank = await apiRequest('/api/projects', 'POST', undefined, 201);
    const projectPath = '/api/projects/' + blank.id;
    const longTitle = 'Lá thư ngày mưa bên mái hiên căn nhà cũ, trước khi Hương đi xa';
    const draft = await apiRequest(projectPath, 'PUT', {
      ...edit(blank), idea: project.idea, draft: { ...project.draft, title: longTitle }, response_language: 'vi',
    });
    const reviewed = await apiRequest(projectPath + '/review', 'POST', { revision: draft.revision });
    const historic = reviewed.versions[0];
    const current = await apiRequest(projectPath, 'PUT', {
      ...edit(reviewed), draft: { ...reviewed.draft, title: 'Một buổi sáng trước chuyến đi' },
    });
    await openProject(page, current.id);
    await (await openWorkspaceNavigation(page)).locator('button[aria-controls="workspace-outline"]').click();
    const picker = await wait(field(page, 'Story plan nguồn'));
    await checkOptionLabels(picker);
    assert.deepEqual(await picker.locator('option').allTextContents(), ['Bản đang lưu', 'Bản lịch sử 1']);
    const sourceInfo = page.locator('.scene-start-source');
    await wait(sourceInfo.getByText(current.draft.title, { exact: true }));
    assert.equal(await sourceInfo.locator('time').textContent(), formatVersionTime(current.updated_at));
    await picker.selectOption(historic.id);
    await wait(sourceInfo.getByText(longTitle, { exact: true }));
    await wait(sourceInfo.getByText('Bản lịch sử 1', { exact: true }));
    assert.equal(await sourceInfo.locator('time').textContent(), formatVersionTime(historic.created_at));
    await checkFit(page, width, ['.scene-start select', '.scene-start-source']);
    await button(page, 'Bắt đầu dàn cảnh từ bản đã chọn').click();
    await wait(button(page, 'Tự thêm cảnh'));
    await wait(page.getByText(/Chưa có cảnh nào\./));
    const stored = await apiRequest(projectPath);
    assert.equal(stored.scene_outline.source.version_id, historic.id);
    assert.deepEqual(stored.scene_outline.scenes, []);
    const suggestions = page.locator('.scene-outline .scene-suggestions');
    await suggestions.locator(':scope > summary').click();
    await button(suggestions, 'Gợi ý danh sách cảnh ban đầu').click();
    await wait(button(suggestions, 'Dùng danh sách này'));
    assert.deepEqual((await apiRequest(projectPath)).scene_outline.scenes, []);
  }],
  ['noi-dung-khung-truyen-truoc-tien-trinh', async ({ page, project, width }) => {
    await openProject(page, project.id);
    const before = await fixtureState();
    const nav = await openWorkspaceNavigation(page);
    await nav.locator('button[aria-controls="workspace-draft"]').press('Enter');

    const draft = await wait(page.locator('.working-draft'));
    const overview = await wait(draft.locator('.story-draft-overview'));
    await wait(overview.getByText(project.draft.logline, { exact: true }));
    const milestones = draft.locator('.story-draft-path');
    for (const part of ['Mở đầu', 'Phần giữa', 'Kết thúc']) {
      await wait(milestones.getByRole('heading', { name: new RegExp(`^${part}(?: · |$)`) }).first());
    }
    const progress = page.locator('.workspace-tool-process').filter({ hasText: 'Tiến trình · Story plan' });
    const summary = await wait(progress.locator(':scope > summary'));
    assert.ok(await progress.evaluate(node =>
      ['.story-draft-overview', '.story-draft-path'].every(selector =>
        node.compareDocumentPosition(document.querySelector(selector)) & Node.DOCUMENT_POSITION_PRECEDING)),
    'Saved Story plan summary and milestones must precede the progress disclosure.');
    assert.equal(await progress.evaluate(node => node.open), false);
    await summary.press('Enter');
    await wait(progress.getByText('Nguồn đã lưu cùng dự án.', { exact: true }));
    await summary.press('Enter');
    assert.equal(await progress.evaluate(node => node.open), false);
    await checkFit(page, width, ['.story-draft-overview', '.story-draft-path', '.workspace-tool-process']);
    await sameWrites(before);
  }],
  ['doi-thoi-luong-va-giu-ban-cu', async ({ page, project, projectPath }) => {
    const changed = await apiRequest(projectPath, 'PUT', { ...edit(project), constraints: ['Thời lượng mục tiêu: 300 giây.'] });
    const fresh = await apiRequest(projectPath, 'PUT', { ...edit(changed), draft: { ...project.draft, title: 'Chuyến đi đầu tiên' } });
    await openProject(page, fresh.id);
    await (await openWorkspaceNavigation(page)).locator('button[aria-controls="workspace-outline"]').press('Enter');
    const restart = await wait(button(page, 'Tạo lại dàn cảnh theo thời lượng mới'));
    await restart.focus();
    assert.ok(await restart.evaluate(el=>el.matches(':focus-visible')));
    page.once('dialog', d => d.dismiss());
    await restart.press('Enter');
    assert.equal((await apiRequest(projectPath)).scene_outline.id, project.scene_outline.id);
    page.once('dialog', d => d.accept());
    // The add button exists on both outlines. Wait for the replacement to be saved before reading it.
    const [replacement] = await Promise.all([
      page.waitForResponse(r => r.request().method() === 'POST' && r.url().endsWith(projectPath + '/scene-outline')),
      restart.press('Enter'),
    ]);
    assert.equal(replacement.status(), 200);
    await wait(button(page, 'Tự thêm cảnh'));
    const saved = await apiRequest(projectPath);
    assert.equal(saved.scene_versions.at(-1).outline.id, project.scene_outline.id);
    assert.equal(saved.screenplay_versions.at(-1).screenplay.id, project.screenplay.id);
    assert.notEqual(saved.scene_outline.id, project.scene_outline.id);
    assert.deepEqual(saved.scene_outline.source.context.constraints, fresh.constraints);
  }],
  ['luu-thoi-luong-brief', async ({ page, width, project, projectPath }) => {
    await openProject(page, project.id);
    const nav = await openWorkspaceNavigation(page);
    await nav.locator('button[aria-controls="workspace-idea"]').click();
    await page.locator('.idea-settings > summary').click();
    const duration = field(page, 'Thời lượng mục tiêu (giây)');
    await duration.fill('135');
    await duration.blur();
    await eventual(async () => {
      assert.ok((await apiRequest(projectPath)).constraints.includes('Thời lượng mục tiêu: 135 giây.'));
    });
    await checkFit(page, width, ['#brief-duration']);
    await page.reload();
    await openProject(page, project.id);
    const reopened = await openWorkspaceNavigation(page);
    await reopened.locator('button[aria-controls="workspace-idea"]').click();
    await page.locator('.idea-settings > summary').click();
    assert.equal(await duration.inputValue(), '135');
    await duration.fill('421');
    assert.equal(await duration.getAttribute('aria-invalid'), 'true');
    await duration.fill('240-300');
    await duration.press('Tab');
    await eventual(async () => {
      assert.ok((await apiRequest(projectPath)).constraints.includes('Thời lượng mục tiêu: 240-300 giây.'));
    });
    await checkFit(page, width, ['#brief-duration']);
    await duration.fill('');
    await eventual(async () => {
      assert.ok(!(await apiRequest(projectPath)).constraints.some(c => c.startsWith('Thời lượng mục tiêu:')));
    });
  }],
  ['lam-ro-va-khung-truyen', async ({ page, width }) => {
    const blank = await apiRequest('/api/projects', 'POST', undefined, 201);
    const projectPath = '/api/projects/' + blank.id;
    const material = await apiRequest(projectPath, 'PUT', { ...edit(blank),
      idea: 'Minh đến tiễn Linh. Anh trả chiếc móc khóa cũ cho con trước lúc cô lên xe.',
      response_language: 'vi',
    });
    const analyzed = await apiRequest(projectPath + '/analyze', 'POST', { revision: material.revision });
    await apiRequest(projectPath, 'PUT', { ...edit(analyzed), answers: ['Linh đi xa sáng nay.', ''] });
    await openProject(page, blank.id);
    await (await openWorkspaceNavigation(page)).locator('button[aria-controls="workspace-choices"]').click();

    const questions = page.getByRole('list', { name: 'Các câu hỏi làm rõ' }).getByRole('listitem');
    await wait(questions.first());
    assert.equal(await questions.first().getByText('Bạn đã quyết', { exact: true }).count(), 1, 'A saved answer is marked as the author’s decision.');
    await wait(questions.nth(1).getByText('Còn mở cho Firstframe đề xuất', { exact: true }));
    const answer = questions.nth(1).locator('textarea');
    await answer.fill('Anh muốn nói lời xin lỗi.');
    await wait(questions.nth(1).getByText('Bạn đã quyết', { exact: true }));
    assert.ok(await answer.evaluate(node => node === document.activeElement));
    await answer.fill('');

    const completion = page.locator('#clarification-complete');
    assert.match(await completion.getByRole('status').textContent(), /1 đã quyết.*1 còn mở/);
    await checkFit(page, width, ['#clarification-complete', '#answer-1']);
    await button(completion, 'Tạo khung truyện').click();
    const reader = await wait(page.getByRole('region', { name: 'Story plan đã lưu' }));
    await wait(reader.getByText('Góp ý đã lưu', { exact: true }));
    const progress = page.locator('.operation-details');
    for (const milestone of ['Mở đầu', 'Phần giữa', 'Kết thúc']) {
      await wait(reader.getByRole('heading', { name: milestone, exact: true }));
    }
    assert.ok(await reader.evaluate(node =>
      node.compareDocumentPosition(document.querySelector('.operation-details')) & Node.DOCUMENT_POSITION_FOLLOWING));
    assert.equal(await progress.evaluate(node => node.open), false);
    await progress.locator(':scope > summary').click();
    assert.equal(await progress.evaluate(node => node.open), true);

    await button(reader, 'Đóng bản đọc sớm · Xem bản đang viết và đề xuất đã lưu').click();
    const savedPlan = page.getByRole('region', { name: 'Các bản do Firstframe tạo', exact: true });
    await savedPlan.locator(':scope > details > summary').first().click();
    await button(savedPlan, 'Dùng khung này').click();
    const draft = await wait(page.locator('.working-draft'));
    assert.ok(await draft.locator('.story-draft-path').evaluate(node =>
      node.compareDocumentPosition(document.querySelector('.operation-details')) & Node.DOCUMENT_POSITION_FOLLOWING));
    await checkFit(page, width, ['.story-draft-overview', '.story-draft-path']);
    assert.deepEqual((await apiRequest(projectPath)).answers, ['Linh đi xa sáng nay.', '']);
  }],
  ['ten-buoc-va-trang-thai-luu', async ({ page, project, width }) => {
    const steps = [
      ['idea', 'Chất liệu'], ['choices', 'Làm rõ'], ['draft', 'Story plan'],
      ['outline', 'Dàn cảnh'], ['script', 'Viết & sửa'], ['export', 'Đọc & xuất'],
    ];
    await openProject(page, project.id);
    const before = await fixtureState();
    const headings = [];
    const toolNames = [];
    const repeats = new Set();
    for (const [step, name] of steps) {
      const id = 'workspace-' + step;
      const nav = await openWorkspaceNavigation(page);
      const destination = nav.locator(`button[aria-controls="${id}"]`);
      assert.ok((await destination.innerText()).includes(name));
      await destination.press('Enter');
      await page.waitForFunction(id => document.activeElement?.id === id, id);
      headings.push(await page.locator('#' + id).innerText());
      const picker = page.locator('.workspace-tool-picker select');
      toolNames.push(await picker.locator('option:checked').textContent());
      assert.equal(await page.locator('#save-status').innerText(), 'Đã lưu');

      const stage = page.locator(`[data-workspace-stage="${id}"]`);
      if (step === 'outline') {
        const hint = button(stage, 'Thông tin: Viết tiếp từ bản đã lưu');
        await hint.click();
        await wait(stage.getByText(/Sang Viết & sửa để viết từng cảnh/));
        await hint.click();
      }
      const process = await page.locator('.workspace-tool-process:visible').allTextContents();
      const copy = [await stage.innerText(), ...process].join('\n');
      for (const text of ['Bản đang viết · Đã lưu', 'Đang xem bản đã lưu', 'Nội dung đã lưu', 'Đã đồng bộ với bản lưu hiện tại.']) {
        if (copy.includes(text)) repeats.add(text);
      }
      await checkFit(page, width, ['#' + id, '.workspace-tool-picker select']);
    }
    const expectedNames = steps.map(([, name]) => name);
    assert.deepEqual({ headings, toolNames, repeats: [...repeats] },
      { headings: expectedNames, toolNames: expectedNames, repeats: [] });
    await sameWrites(before);
  }],
  ['dieu-huong-workspace', async ({ page, project, width }) => {
    await openProject(page, project.id);
    const before = await fixtureState();
    const toggle = page.getByRole('button', { name: /Chất liệu.*Đổi bước/ });
    const currentStep = page.locator('.workspace-mobile-toggle');
    const nav = page.getByRole('navigation', { name: 'Hành trình câu chuyện', exact: true });
    assert.equal(await toggle.count(), 1, 'Mobile needs one collapsed control naming the current step.');
    assert.equal(await toggle.getAttribute('aria-expanded'), 'false');
    assert.equal(await nav.isVisible(), false);
    await checkFit(page, width, ['.workspace-mobile-toggle']);

    await toggle.click();
    await wait(nav);
    assert.equal(await currentStep.getAttribute('aria-expanded'), 'true');
    const stages = nav.locator('button');
    assert.equal(await stages.count(), 6);
    assert.ok((await stages.allTextContents()).every((text, index) =>
      text.includes(['Chất liệu', 'Làm rõ', 'Story plan', 'Dàn cảnh', 'Viết & sửa', 'Đọc & xuất'][index])));
    assert.equal(await nav.locator('[aria-current="step"]').getAttribute('aria-controls'), 'workspace-idea');
    await checkFit(page, width, ['.workspace-stage-nav']);
    assert.ok(await button(page, 'Tùy chọn: tạo nháp tự động').isVisible());
    assert.ok(await button(page, 'Các phiên bản đã giữ').isVisible());
    const outline = nav.locator('[aria-controls="workspace-outline"]');
    await outline.click();
    await wait(page.getByRole('button', { name: /Dàn cảnh.*Đổi bước/ }));
    assert.equal(await currentStep.getAttribute('aria-expanded'), 'false');
    assert.equal(await nav.isVisible(), false);
    assert.equal(await page.evaluate(() => document.activeElement.id), 'workspace-outline');

    const tools = page.getByRole('region', { name: 'Công cụ trong workspace', exact: true });
    const picker = field(tools, 'Phần cần sửa');
    assert.equal(await picker.inputValue(), 'outline');
    assert.equal(await button(tools, 'Mở Dàn cảnh').isVisible(), false);
    await checkFit(page, width, ['.workspace-tool-picker select']);
    const process = tools.locator('.workspace-tool-process');
    assert.equal(await process.evaluate(element => element.open), false);
    await process.locator(':scope > summary').click();
    assert.equal(await process.evaluate(element => element.open), true);
    await picker.selectOption('write');
    await wait(page.getByRole('button', { name: /Viết & sửa.*Đổi bước/ }));
    assert.equal(await page.evaluate(() => document.activeElement.id), 'workspace-script');
    await sameWrites(before);

    const blank = await apiRequest('/api/projects', 'POST', undefined, 201);
    await openProject(page, blank.id);
    await wait(page.getByRole('button', { name: /Chất liệu.*Đổi bước/ }));
    const idea = await wait(page.locator('#idea'));
    const box = await idea.boundingBox();
    assert.ok(box.y >= 0 && box.y + box.height <= VIEWPORT_HEIGHT, JSON.stringify(box));
    await checkFit(page, width, ['.workspace-mobile-toggle', '#idea']);
    await toggle.click();
    await wait(nav);
    assert.equal(await nav.locator('button:disabled').count(), 5);
  }],
  ['xac-nhan-phuong-an', async ({ page, project, projectPath, width }) => {
    await openProject(page, project.id);
    const area = await openWriter(page);
    const { details } = await openSupportPanel(page, area, '.screenplay-writing-tools');
    const scope = details.getByRole('combobox', { name: /Phạm vi sửa/ });
    await scope.selectOption('dialogue');
    await details.getByRole('checkbox').first().check();
    const makeProposal = async () => {
      await button(details, 'Xem phạm vi sửa').click();
      await button(details, 'Tạo phương án sửa trong phạm vi này').click();
      const proposal = details.locator('.screenplay-proposal').first();
      await wait(proposal.locator('.screenplay-proposal-text'));
      return proposal;
    };
    const proposal = await makeProposal();
    assert.equal(await button(proposal, 'Dùng phương án và lưu').count(), 0, 'Chỉ hiện nút áp dụng sau khi mở bước xem trước');
    const beforeReview = await fixtureState();
    const openPreview = button(proposal, 'Xem trước khi áp dụng');
    await openPreview.click();
    const review = proposal.getByRole('region', { name: 'Xem trước phần thay đổi', exact: true });
    await page.waitForFunction(() => document.activeElement?.textContent === 'Xem trước phần thay đổi');
    assert.match(await review.innerText(), /Cảnh 1.*BẾP NHÀ/);
    assert.match(await review.innerText(), /1 khối thoại/);
    assert.deepEqual(await review.locator('.revision-before .script-copy').allTextContents(), [DIALOGUE]);
    assert.deepEqual(await review.locator('.screenplay-proposal-text .script-copy').allTextContents(), ['Khoảng lặng vẫn được giữ.']);
    await checkFit(page, width, ['.revision-confirmation', '.revision-confirmation .script-copy']);
    const context = review.getByText('Xem trong mạch cảnh', { exact: true });
    await context.press('Enter');
    assert.deepEqual(await review.locator('.scene-in-context .script-copy').allTextContents(), ['Khoảng lặng vẫn được giữ.', ACTION]);
    assert.equal(await review.locator('.scene-in-context [data-changed=true]').count(), 1);

    await button(review, 'Quay lại').click();
    await page.waitForFunction(() => document.activeElement?.textContent === 'Xem trước khi áp dụng');
    assert.equal(await button(proposal, 'Dùng phương án và lưu').count(), 0);
    assert.deepEqual((await apiRequest(projectPath)).screenplay, project.screenplay);
    await openPreview.click();
    await sameWrites(beforeReview);
    const [applied] = await Promise.all([
      page.waitForResponse(response => response.url().endsWith('/apply') && response.request().method() === 'POST'),
      button(review, 'Dùng phương án và lưu').click(),
    ]);
    assert.equal(applied.status(), 200);
    const current = await applied.json();
    const [first, second] = project.screenplay.scenes;
    const revisedLine = { ...first.blocks[0], text: 'Khoảng lặng vẫn được giữ.' };
    assert.deepEqual(current.screenplay.scenes, [{ ...first, blocks: [revisedLine, first.blocks[1]] }, second]);
    await scope.selectOption('scene');
    const whole = await makeProposal();
    await button(whole, 'Xem trước khi áp dụng').click();
    const wholeReview = whole.getByRole('region', { name: 'Xem trước phần thay đổi', exact: true });
    assert.match(await wholeReview.innerText(), /toàn bộ cảnh đã chọn/);
    assert.deepEqual(await wholeReview.locator('.revision-before .script-copy').allTextContents(), [revisedLine.text, ACTION]);
    const latest = await apiRequest(projectPath);
    await apiRequest(projectPath, 'PUT', { ...edit(latest), constraints: ['Giữ bối cảnh ở bếp.'] });
    await button(details, 'Kiểm tra phương án đã lưu').click();
    await wait(wholeReview.getByText(/Nguồn hoặc phương án đã đổi/));
    assert.ok(await button(wholeReview, 'Dùng phương án và lưu').isDisabled());
    await button(wholeReview, 'Quay lại').click();
    assert.deepEqual((await apiRequest(projectPath)).screenplay.scenes, current.screenplay.scenes);
  }],
  ['cau-truc-gop-y', async ({ page, project, projectPath, width }) => {
    await openProject(page, project.id);
    const area = await openWriter(page);
    const { details } = await openSupportPanel(page, area, '.screenplay-feedback-tools');
    await button(details, 'Nhận góp ý cảnh này').click();
    const note = await wait(details.locator('.script-review-note').first());
    assert.deepEqual(await note.getByRole('heading', { level: 5 }).allTextContents(),
      ['Nhận xét', 'Trích dẫn', 'Tác động có thể có', 'Hướng xử lý'],
      'Thẻ góp ý cần tách rõ bốn mục theo thứ tự đọc');
    const current = await apiRequest(projectPath);
    const saved = current.screenplay_reviews.at(-1).notes[0];
    const region = (scope, name) => scope.getByRole('region', { name, exact: true });
    const citations = region(note, 'Trích dẫn');
    assert.equal(await region(note, 'Nhận xét').locator('p').textContent(), saved.observation);
    assert.equal(await citations.locator('blockquote .script-copy').textContent(), saved.evidence[0].quote);
    assert.equal(await citations.locator('blockquote .script-speaker').textContent(), 'HƯƠNG');
    assert.equal(await region(note, 'Tác động có thể có').locator('p').textContent(), saved.impact);

    assert.equal(saved.suggestion, '');
    const next = region(note, 'Hướng xử lý');
    await wait(next.getByText(/Tự sửa đoạn đã trích/));
    await checkScope(button(next, 'Đề xuất cách sửa phần được trích dẫn'), /Đoạn 1 · Lời thoại · HƯƠNG/);
    await checkFit(page, width, ['.script-review-note', '.script-review-note [aria-labelledby]']);
    await apiRequest(projectPath, 'PUT', { ...edit(current), constraints: ['Giữ cuộc gặp ở bếp.'] });
    await openProject(page, project.id);
    const staleArea = await openWriter(page);
    const stalePanel = await openSupportPanel(page, staleArea, '.screenplay-feedback-tools');
    const stale = await wait(stalePanel.details.locator('.script-review-note').first());
    const staleNext = region(stale, 'Hướng xử lý');
    await wait(staleNext.getByText(/Đọc nguồn đã giữ/));
    assert.equal(await button(stale, 'Đến phần đang viết').count(), 0);
    assert.equal(await button(staleNext, 'Đề xuất cách sửa phần được trích dẫn').count(), 0);
    const beforeReading = await fixtureState();
    await button(region(stale, 'Trích dẫn'), 'Đọc nguồn đã giữ').click();
    const source = await wait(region(stalePanel.details, 'Nguồn góp ý đã giữ'));
    assert.equal(await source.locator('p.preserve-lines').textContent(), DIALOGUE);
    await sameWrites(beforeReading);
    assert.deepEqual((await apiRequest(projectPath)).screenplay, project.screenplay);
  }],
  ['nguon-can-doi-chieu', async ({ page, project, projectPath, width }) => {
    const [kitchen, porch] = project.scene_outline.scenes;
    const [first, second] = project.screenplay.scenes;
    await openProject(page, project.id);
    let area = await openWriter(page, 1);
    assert.equal(await area.locator('.source-comparison').count(), 0, 'Nguồn khớp kịch bản lúc bắt đầu');

    const changedAction = 'Hương mở cửa nhưng Mẹ vẫn đứng dưới mưa.';
    const changed = await apiRequest(projectPath, 'PUT', {
      ...edit(project),
      scene_outline: { id: project.scene_outline.id, version: project.scene_outline.version,
        scenes: [kitchen, { ...porch, action: changedAction }] },
    });
    assert.equal(changed.screenplay_source_is_current, false);
    await openProject(page, project.id);
    area = await openWriter(page, 1);
    let comparison = area.locator('.source-comparison');
    assert.equal(await comparison.count(), 1, 'Cần chỉ rõ nguồn nào làm cảnh kịch bản cần đối chiếu');
    await comparison.getByText('Cần đối chiếu · 1 cảnh kịch bản', { exact: true }).click();
    assert.match(await comparison.innerText(), /Dàn cảnh · Mái hiên.*Diễn tiến/);
    assert.doesNotMatch(await area.locator(`[data-script-scene="${first.id}"]`).innerText(), /Cần đối chiếu/);
    assert.match(await area.locator(`[data-script-scene="${second.id}"]`).innerText(), /Cần đối chiếu/);
    await checkFit(page, width, ['.screenplay .source-comparison']);
    const beforeRoute = await fixtureState();
    await button(comparison, 'Mở cảnh trong Dàn cảnh').click();
    await page.waitForFunction(value => document.activeElement?.value === value, changedAction);
    await button(page.getByRole('dialog', { name: 'Chi tiết cảnh 2' }), 'Về cảnh đang viết').click();
    assert.match(await area.locator('.screenplay-writing-heading').innerText(), /Cảnh 2 \/ 2/);
    await sameWrites(beforeRoute);

    const revised = await apiRequest(projectPath, 'PUT', {
      ...edit(changed),
      constraints: ['Quay toàn bộ trong một ngày.'],
      draft: { ...changed.draft, logline: 'Hai mẹ con chờ mưa tạnh để đọc một lá thư.' },
    });
    await openProject(page, project.id);
    area = await openWriter(page, 1);
    comparison = area.locator('.source-comparison');
    await comparison.getByText('Cần đối chiếu · Cả bản kịch bản', { exact: true }).click();
    assert.match(await comparison.innerText(), /Chất liệu · Điều muốn giữ/);
    assert.match(await comparison.innerText(), /Story plan · Tóm tắt/);
    await button(comparison, 'Mở điều muốn giữ trong Chất liệu').click();
    await page.waitForFunction(() => document.activeElement?.id === 'constraints');
    await (await openWorkspaceNavigation(page)).locator('button[aria-controls="workspace-outline"]').click();
    const outline = page.locator('.scene-outline .source-comparison');
    await outline.getByText('Cần đối chiếu · Cả bản dàn cảnh', { exact: true }).click();
    assert.match(await outline.innerText(), /Story plan · Tóm tắt/);
    assert.doesNotMatch(await outline.innerText(), /Dàn cảnh · Mái hiên/);
    await button(outline, 'Mở tóm tắt trong Story plan').click();
    await page.waitForFunction(value => document.activeElement?.value === value, revised.draft.logline);
    assert.deepEqual((await apiRequest(projectPath)).screenplay, project.screenplay);
  }],
  ['quay-lai-nguon', async ({ page, project, projectPath }) => {
    await openProject(page, project.id);
    const area = await openWriter(page, 1);
    const baseline = await fixtureState();
    assert.equal(await button(area, 'Mở cảnh trong Dàn cảnh').count(), 1, 'Cảnh đang viết cần nút mở đúng cảnh trong Dàn cảnh');
    await button(area, 'Mở cảnh trong Dàn cảnh').click();
    const outline = page.getByRole('dialog', { name: 'Chi tiết cảnh 2' });
    const action = field(outline, 'Chuyện gì xảy ra trong cảnh này?');
    await page.waitForFunction(() => document.activeElement?.value === 'Mưa đã tạnh. Hương mở cửa đón mẹ.');
    assert.equal(await action.inputValue(), 'Mưa đã tạnh. Hương mở cửa đón mẹ.');
    await button(outline, 'Về cảnh đang viết').click();
    await wait(area.getByLabel('Editor liền mạch', { exact: true }));
    assert.match(await area.locator('.screenplay-writing-heading').innerText(), /Cảnh 2 \/ 2/);

    for (const [name, target, index] of [
      ['Mở câu trả lời trong Làm rõ', '#answer-0', 0],
      ['Mở mục trong Story plan', '[data-revision-target="section-2"] textarea', 2],
    ]) {
      const { details } = await openSupportPanel(page, area, '.screenplay-source');
      const context = details.locator('details').filter({ hasText: 'Story plan và ý đồ đi cùng nguồn' });
      if (!await context.evaluate(node => node.open)) await context.locator('summary').click();
      await button(details, name).nth(index).click();
      await page.waitForFunction(selector => document.activeElement?.matches(selector), target);
      await button(page.locator('.save-toolbar'), 'Về cảnh đang viết').click();
      assert.match(await area.locator('.screenplay-writing-heading').innerText(), /Cảnh 2 \/ 2/);
    }
    await sameWrites(baseline);

    const { details } = await openSupportPanel(page, area, '.screenplay-feedback-tools');
    await button(details, 'Nhận góp ý cảnh này').click();
    const note = await wait(details.locator('.script-review-note').first());
    assert.match(await note.innerText(), /Mẹ không mở lá thư/);
    const reviewed = await fixtureState();
    await button(note, 'Mở điều muốn giữ trong Chất liệu').click();
    await page.waitForFunction(() => document.activeElement?.id === 'constraints');
    const selectedConstraint = await page.locator('#constraints').evaluate(node => node.value.slice(node.selectionStart, node.selectionEnd));
    assert.equal(selectedConstraint, 'Mẹ không mở lá thư.');
    await button(page.locator('.save-toolbar'), 'Về cảnh đang viết').click();
    await sameWrites(reviewed);
    const current = await apiRequest(projectPath);
    await apiRequest(projectPath, 'PUT', { ...edit(current), constraints: ['Giữ bối cảnh ở mái hiên.'] });
    await openProject(page, project.id);
    const reopened = await openWriter(page, 1);
    const savedReview = await openSupportPanel(page, reopened, '.screenplay-feedback-tools');
    const oldNote = await wait(savedReview.details.locator('.script-review-note').first());
    assert.equal(await button(oldNote, 'Mở điều muốn giữ trong Chất liệu').count(), 0);
    await button(oldNote, 'Đọc nguồn đã giữ').last().click();
    await wait(savedReview.details.getByRole('region', { name: 'Nguồn góp ý đã giữ' }).getByText('Mẹ không mở lá thư.'));
    }],
  ['viet', async ({ page, project, projectPath, width }) => {
    const baseline = await fixtureState();
    await openProject(page, project.id);
    const area = await openWriter(page);
    const editor = area.locator('.continuous-scene');
    const speaker = editor.locator('.script-speaker-input');
    await writerFocus(page, area, width);
    await checkTypography(editor, DIALOGUE, { input: true });
    await speaker.press('Enter');
    assert.equal(await page.evaluate(() => document.activeElement.dataset.scriptField), 'text');
    const speech = editor.locator('.script-dialogue textarea');
    const newSpoken = '  Mẹ ơi, con về rồi.\n\nCon đặt thư ở đây.  ';
    await speech.fill(newSpoken);
    const actionField = editor.locator('.continuous-block:not(.script-dialogue) textarea');
    await actionField.focus();
    const index = ACTION.indexOf('Mẹ');
    await actionField.evaluate((e, i) => e.setSelectionRange(i, i), index);
    await actionField.press('Enter');
    assert.equal(await editor.locator('[data-script-block]').count(), 3);
    const secondPart = editor.locator('.continuous-block:not(.script-dialogue) textarea').last();
    await secondPart.evaluate(e => e.setSelectionRange(0, 0));
    await secondPart.press('Backspace');
    assert.equal(await actionField.inputValue(), ACTION);
    const saved = await save(page, area, projectPath);
    assert.equal(saved.screenplay.scenes[0].blocks[0].text, newSpoken);
    assert.equal(saved.screenplay.scenes[0].blocks[1].id, project.screenplay.scenes[0].blocks[1].id);
    assert.deepEqual(saved.screenplay.scenes[1], project.screenplay.scenes[1]);
    await page.reload({ waitUntil: 'domcontentloaded' });
    const restored = await openWriter(page);
    await checkTypography(restored.locator('.continuous-scene'), newSpoken, { input: true });
    await checkFit(page, width, ['.continuous-page', '.script-speaker-input']);
    const after = await fixtureState();
    assert.equal(after.review_requests, baseline.review_requests);
    assert.equal(after.writing_requests, baseline.writing_requests);
    }],
  ['gop-y', async ({ page, project, projectPath, width }) => {
    await openProject(page, project.id);
    const area = await openWriter(page);
    const { dialog, details } = await openSupportPanel(page, area, '.screenplay-feedback-tools');
    await button(details, 'Nhận góp ý cảnh này').click();
    const note = await wait(details.locator('.script-review-note').first());
    const quote = note.locator('blockquote .script-copy');
    assert.equal(await quote.textContent(), DIALOGUE);
    assert.equal(await note.locator('blockquote .script-speaker').textContent(), 'HƯƠNG');
    const older = await fixtureState();
    await note.getByRole('button', { name: 'Đọc nguồn đã giữ', exact: true }).click();
    const proof = await wait(details.getByRole('region', { name: 'Nguồn góp ý đã giữ', exact: true }));
    assert.equal(await proof.locator('p.preserve-lines').textContent(), DIALOGUE);
    await button(proof, 'Đóng nguồn góp ý').click();
    await sameWrites(older);
    const create = button(note, 'Đề xuất cách sửa phần được trích dẫn');
    await checkScope(create, /Cảnh 1 · NỘI\. BẾP NHÀ – ĐÊM\s+Đoạn 1 · Lời thoại · HƯƠNG/);
    await checkFit(page, width, ['.script-review-note .revision-scope']);
    const [response] = await Promise.all([waitForAssistant(page, projectPath + '/screenplay-proposals/stream'), create.click()]);
    assert.equal(response.status(), 200);
    const sent = response.request().postDataJSON();
    assert.equal(sent.scope, 'blocks');
    assert.deepEqual(sent.block_ids, [project.screenplay.scenes[0].blocks[0].id]);
    assert.ok(sent.review_id && sent.note_id);
    const proposal = await wait(dialog.locator('.screenplay-proposal-text').first());
    await checkTypography(proposal, 'Khoảng lặng vẫn được giữ.');
    assert.deepEqual((await apiRequest(projectPath)).screenplay, project.screenplay);
    await page.keyboard.press('Escape');
    await dialog.waitFor({ state: 'hidden' });
    await page.waitForFunction(() => document.activeElement.textContent.trim() === 'Dàn cảnh & góp ý');
    const proofPanel = await openSupportPanel(page, area, '.screenplay-feedback-tools');
    await proofPanel.details.getByRole('button', { name: 'Đến phần đang viết', exact: true }).first().click();
    await proofPanel.dialog.waitFor({ state: 'hidden' });
    await page.waitForFunction(id => document.activeElement?.tagName === 'TEXTAREA' && document.activeElement?.closest('[data-script-block]')?.dataset.scriptBlock === id, project.screenplay.scenes[0].blocks[0].id);
    const focused = await page.locator('.screenplay-author-fields .review-highlight textarea').boundingBox();
    assert.ok(focused && focused.y >= 0 && focused.y + focused.height <= VIEWPORT_HEIGHT, JSON.stringify(focused));
    }],
  ['pham-vi-phuong-an', async ({ page, project, projectPath, width }) => {
    await openProject(page, project.id);
    const area = await openWriter(page);
    const { details } = await openSupportPanel(page, area, '.screenplay-writing-tools');
    const create = details.locator('.revision-create');
    const check = button(details, 'Xem phạm vi sửa');
    const filter = details.getByRole('combobox', { name: /Phạm vi sửa/ });
    const instruction = field(details, 'Bạn muốn sửa điều gì? · tùy chọn');
    assert.ok(await create.isDisabled());
    const verify = async () => {
      const [response] = await Promise.all([page.waitForResponse(response => response.url().endsWith('/screenplay-revision-target')), check.click()]);
      assert.equal(response.status(), 200);
    };
    await verify();
    await eventual(() => checkScope(create, /Cảnh 1 · NỘI\. BẾP NHÀ – ĐÊM\s+Toàn cảnh/));
    await instruction.fill('Thử sửa cảnh 2');
    await verify();
    await eventual(() => checkScope(create, /Cảnh 2 · NGOẠI\. MÁI HIÊN SAU CĂN NHÀ CŨ – RẠNG SÁNG\s+Toàn cảnh/));
    assert.equal(await create.textContent(), 'Tạo phương án cho cảnh đã nêu');
    await instruction.fill('Sửa cảnh 99');
    await verify();
    await eventual(() => checkScope(create, /Số cảnh không có/));
    assert.ok(await create.isDisabled());
    await instruction.fill('Đổi kết');
    await verify();
    await eventual(() => checkScope(create, /Có thể ảnh hưởng 2 cảnh/));
    await instruction.fill('Thử sửa cảnh 2');
    await filter.selectOption('blocks');
    await details.getByRole('checkbox').first().check();
    await verify();
    await eventual(() => checkScope(create, /Chọn Cảnh 2/));
    assert.ok(await create.isDisabled());
    await instruction.fill('Giữ lời thoại ngắn');
    // Deliver the first scope response only after the author changes the instructions.
    const { promise: hold, resolve: release } = Promise.withResolvers();
    const pattern = '**/screenplay-revision-target';
    const delayScope = async (route) => {
      const response = await route.fetch();
      await hold;
      await route.fulfill({ response });
    };
    await page.route(pattern, delayScope);
    try {
      const requested = page.waitForRequest(request => request.url().endsWith('/screenplay-revision-target'));
      await check.click();
      await requested;
      await instruction.fill('Giữ hai nhịp im lặng');
      const late = page.waitForResponse(response => response.url().endsWith('/screenplay-revision-target'));
      release();
      await (await late).finished();
      await page.evaluate(() => new Promise(requestAnimationFrame));
      await checkScope(create, /Xem phạm vi sửa/);
    } finally {
      release();
      await page.unroute(pattern, delayScope);
    }
    assert.ok(await create.isDisabled());
    await verify();
    await eventual(() => checkScope(create, /Cảnh 1 · NỘI\. BẾP NHÀ – ĐÊM\s+Đoạn 1 · Lời thoại · HƯƠNG/));
    await checkFit(page, width, ['.screenplay-proposals .revision-scope']);
    const [response] = await Promise.all([waitForAssistant(page, projectPath + '/screenplay-proposals/stream'), create.click()]);
    assert.equal(response.status(), 200);
    assert.deepEqual(response.request().postDataJSON().block_ids, [project.screenplay.scenes[0].blocks[0].id]);
    await wait(details.locator('.revision-before .script-speaker'));
    await button(details, 'Xem trước khi áp dụng').first().click();
    const apply = button(details, 'Dùng phương án và lưu').first();
    await eventual(async () => assert.ok(await apply.isEnabled()));
    await apply.click();
    await eventual(async () => {
      const current = await apiRequest(projectPath);
      assert.equal(current.screenplay_proposals.at(-1).status, 'applied');
      assert.equal(current.screenplay.scenes[0].blocks[0].text, 'Khoảng lặng vẫn được giữ.');
      assert.deepEqual(current.screenplay.scenes[0].blocks[1], project.screenplay.scenes[0].blocks[1]);
      assert.deepEqual(current.screenplay.scenes[1], project.screenplay.scenes[1]);
    });
    }],
  ['doc-va-xuat-pdf', async ({ page, project, projectPath, width }) => {
    const [first, second] = project.screenplay.scenes;
    const current = await apiRequest(projectPath, 'PUT', scriptEdit(project, [{ ...first, blocks: [{ ...first.blocks[0], text: 'Lời thoại ở bản mới.' }, first.blocks[1]] }, second]));
    const historic = current.screenplay_versions.find(v => v.screenplay.scenes[0].blocks[0]?.text === DIALOGUE);
    assert.ok(historic, 'fixture has an actual historical script');
    const older = await fixtureState();
    await openProject(page, project.id);
    const area = await openWriter(page);
    await button(area, 'Đọc & xuất PDF').click();
    const reader = await wait(page.getByRole('region', { name: 'Đọc bản đã lưu và chọn bản để xuất', exact: true }));
    const choices = field(reader, 'Bản để đọc và đối chiếu');
    await checkOptionLabels(choices);
    assert.match(await reader.locator('.screenplay-full-text').first().innerText(), /Lời thoại ở bản mới/);
    await choices.selectOption(historic.id);
    const info = reader.locator('.screenplay-version-info').first();
    assert.match(await info.innerText(), /Đang đọc · Bản lịch sử/);
    assert.equal(await info.locator('p').nth(1).textContent(), formatVersionTime(historic.created_at));
    await checkTypography(reader.locator('[data-reading-scene]').first());
    await checkFit(page, width, ['.screenplay-reading', '.screenplay-reading [data-reading-scene]:nth-of-type(2) .script-heading']);
    await sameWrites(older);
    const pdf = await downloadPdf(page, button(reader, 'Chọn bản đã đọc & tải PDF'));
    const selected = (await apiRequest(projectPath)).screenplay_handoff;
    assert.equal(selected.source_version_id, historic.id);
    assert.deepEqual(selected.screenplay, historic.screenplay);
    const handoff = reader.locator('.screenplay-handoff');
    await handoff.locator(':scope > summary').click();
    assert.equal(await handoff.locator('.screenplay-version-info p').nth(1).textContent(), formatVersionTime(selected.created_at));
    await checkOptionLabels(field(handoff, 'Bản đã chọn để tải lại'));
    const [reloaded, response] = await Promise.all([
      downloadPdf(page, button(handoff, 'Tải lại PDF bản đã chọn')),
      page.waitForResponse(response => response.request().method() === 'GET' && response.url().includes(selected.id) && response.headers()['content-type']?.includes('application/pdf')),
    ]);
    assert.equal(response.status(), 200);
    assert.deepEqual(reloaded, pdf);
    assert.equal((await fixtureState()).writing_requests, older.writing_requests);
    assert.equal((await fixtureState()).review_requests, older.review_requests);
    }],
  ['ban-da-luu', async ({ page, project, width }) => {
    const older = await fixtureState();
    await openProject(page, project.id, { library: true });
    const library = await wait(page.getByRole('group', { name: 'Quản lý bản đã lưu', exact: true }));
    const scenes = library.locator('.library-scene');
    await checkTypography(scenes.first());
    await checkFit(page, width, ['.library-script-text', '.library-script-text .script-copy']);
    const opener = scenes.nth(1).getByRole('button', { name: /Xem dàn cảnh nguồn của cảnh 2/ });
    await opener.press('Enter');
    const close = scenes.nth(1).locator('.library-mobile-source').getByRole('button', { name: 'Đóng Dàn cảnh', exact: true });
    await wait(close);
    await page.waitForFunction(() => document.activeElement?.getAttribute('aria-label') === 'Đóng Dàn cảnh');
    const box = await close.boundingBox();
    assert.ok(box && box.y >= 0 && box.y + box.height <= VIEWPORT_HEIGHT, JSON.stringify(box));
    assert.match(await scenes.nth(1).locator('.library-mobile-source').innerText(), /Mái hiên/);
    await page.keyboard.press('Escape');
    await close.waitFor({ state: 'hidden' });
    assert.ok(await opener.evaluate(e => e === document.activeElement));
    await sameWrites(older);
    }],
  ['loi-gop-y-va-thu-lai', async ({ page, project, projectPath }) => {
    await openProject(page, project.id);
    const area = await openWriter(page);
    const { details } = await openSupportPanel(page, area, '.screenplay-feedback-tools');
    const control = (values) => apiRequest('/__test/control', 'POST', values);
    const review = button(details, 'Nhận góp ý cảnh này');
    const reviews = async () => writes(await fixtureState()).filter(call => call.path === projectPath + '/screenplay-reviews/stream');
    const older = await fixtureState();
    try {
      await control({ fail_review: true });
      await review.click();
      await eventual(async () => assert.equal((await apiRequest(projectPath)).screenplay_reviews.at(-1)?.status, 'failed'));
      await button(details, 'Kiểm tra góp ý đã lưu').click();
      const failed = details.locator('.script-review').first();
      await failed.locator(':scope > summary').waitFor();
      if (!await failed.evaluate(e => e.open))
        await failed.locator(':scope > summary').click();
      assert.equal((await apiRequest(projectPath)).screenplay_reviews.at(-1).error, 'ProviderTimeoutError');
      await wait(failed.getByText(/Lượt góp ý lỗi \(quá thời gian\)/));
      assert.doesNotMatch(await failed.innerText(), /ProviderTimeoutError/);
      assert.equal(await failed.locator('.script-review-note').count(), 0);
      assert.deepEqual((await apiRequest(projectPath)).screenplay, project.screenplay);
      assert.equal((await fixtureState()).review_requests, older.review_requests + 1);
      await control({ fail_review: false });
      await review.click();
      await wait(details.locator('.script-review').first().locator('.script-review-note').first());
      const posts = await reviews();
      assert.equal(posts.length, 2);
      assert.notEqual(posts[0].body.request_id, posts[1].body.request_id);
      // The failed call stops at the first block. The successful retry checks each block once.
      assert.equal((await fixtureState()).review_requests, older.review_requests + 1 + project.screenplay.scenes[0].blocks.length);
    } finally {
      await control({ fail_review: false });
    }
    }],
  ['mat-phan-hoi-gop-y', async ({ page, project, projectPath }) => {
    await openProject(page, project.id);
    const area = await openWriter(page);
    const { details } = await openSupportPanel(page, area, '.screenplay-feedback-tools');
    const controls = values => apiRequest('/__test/control', 'POST', values);
    const review = button(details, 'Nhận góp ý cảnh này');
    const suffix = projectPath + '/screenplay-reviews/stream';
    const reviewPosts = async () => writes(await fixtureState()).filter(call => call.path === suffix);
    try {
      await controls({ lose_response_suffix: suffix });
      const [response] = await Promise.all([waitForAssistant(page, suffix), review.click()]);
      assert.equal(response.status(), 503);
      await wait(details.getByText(/Chưa rõ kết quả/));
      assert.ok(await review.isDisabled());
      await eventual(async () => assert.equal((await apiRequest(projectPath)).screenplay_reviews.at(-1)?.status, 'ready'));
      assert.equal((await reviewPosts()).length, 1);
      await button(details, 'Kiểm tra góp ý đã lưu').click();
      const note = await wait(details.locator('.script-review').first().locator('.script-review-note').first());
      assert.equal(await note.locator('blockquote .script-copy').textContent(), DIALOGUE);
      assert.ok(await review.isEnabled());
      assert.equal((await reviewPosts()).length, 1);
      assert.deepEqual((await apiRequest(projectPath)).screenplay, project.screenplay);
    } finally {
      await controls({ lose_response_suffix: null });
    }
    }],
];
async function main() {
  const directory = process.env.FIRSTFRAME_QA_DIRECTORY;
  assert.ok(directory && path.basename(directory).startsWith('firstframe-workspace-'), 'Start backend/tests/ui_workspace_fixture.py and set FIRSTFRAME_QA_DIRECTORY to its printed directory.');
  const seed = JSON.parse(await fs.readFile(path.join(directory, 'seed.json'), 'utf8'));
  client = await request.newContext({ timeout: ACTION_TIMEOUT });
  try {
    const state = await fixtureState();
    assert.ok(Array.isArray(state.calls) && Number.isInteger(state.review_requests), 'Expected the disposable API fixture on port 8034.');
    await apiRequest('/api/projects/' + seed.id);
    const artifacts = await fs.mkdtemp(path.join(os.tmpdir(), 'firstframe-screenplay-mobile-'));
    const browser = await chromium.launch({ headless: true, channel: 'chrome', args: ['--disable-background-networking'] });
    let failed = 0;
    let total = 0;
    console.log(`Chrome ${browser.version()}`);
    try {
      for (const width of [320, 390]) {
        for (const [name, check] of cases) {
          total++;
          const context = await browser.newContext({
            viewport: { width, height: VIEWPORT_HEIGHT },
            locale: 'vi-VN',
            reducedMotion: 'reduce',
            acceptDownloads: true,
            hasTouch: true,
            isMobile: true,
          });
          try {
            // A QA build must send every app API request to the disposable fixture.
            await context.route('**/api/**', route => new URL(route.request().url()).origin === API_ORIGIN ? route.continue() : route.abort());
            await context.addInitScript(() => {
              localStorage.setItem('firstframe:onboarding', JSON.stringify({
                version: 1, status: 'dismissed', stepId: 'save', projectId: null,
              }));
            });
            const page = await context.newPage();
            page.setDefaultTimeout(ACTION_TIMEOUT);
            const pageErrors = [];
            page.on('pageerror', error => pageErrors.push(error.message));
            try {
              await check({ page, width, api: API_ORIGIN, host: APP_ORIGIN, ...await seedProject(seed, width, name) });
              assert.equal(await page.evaluate(() => innerWidth), width);
              assert.deepEqual(pageErrors, []);
              console.log(`PASS ${width}px ${name}`);
            } catch (error) {
              failed++;
              console.error(`FAIL ${width}px ${name}\n${error.stack}`);
              await page.screenshot({ path: path.join(artifacts, `${width}-${name}.png`), timeout: 3000 })
                .catch(error => console.error(`Screenshot unavailable: ${error.message}`));
            }
          } finally {
            await context.close();
          }
        }
      }
    } finally {
      await browser.close();
    }
    console.log(`${total - failed}/${total} mobile screenplay browser tests passed`);
    if (failed) {
      console.error(`Failure screenshots: ${artifacts}`);
      process.exitCode = 1;
    } else {
      await fs.rmdir(artifacts);
    }
  } finally {
    await client.dispose();
  }
}
main().catch(error => {
  console.error(error);
  process.exitCode = 1;
});
