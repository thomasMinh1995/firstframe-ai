const assert = require('node:assert/strict');
const { randomUUID } = require('node:crypto');
const { readFile } = require('node:fs/promises');
const path = require('node:path');
const { chromium } = require('playwright');
const { openScriptScene } = require('./screenplay-browser-helpers.cjs');

const app = 'http://127.0.0.1:3034';
const api = 'http://127.0.0.1:8034';
const errorText = 'QA · Máy chủ đang bận, thử lưu lại sau.';
const retryErrorText = 'QA · Lần thử lưu lại vẫn thất bại.';
const editable = project => Object.fromEntries(
  ['revision', 'title', 'idea', 'constraints', 'answers', 'draft', 'response_language'].map(key => [key, project[key]]),
);

async function checkVisibleFocus(target, message) {
  const state = await target.evaluate(node => {
    const { left, right, top, bottom, width, height } = node.getBoundingClientRect();
    const hit = document.elementFromPoint(left + width / 2, top + height / 2);
    const active = document.activeElement;
    return {
      visible: top >= 0 && bottom <= innerHeight && left >= 0 && right <= innerWidth && node.contains(hit),
      focused: node === active, active: active?.textContent?.trim().slice(0, 100),
      activeTop: Math.round(active?.getBoundingClientRect().top),
    };
  });
  assert.ok(state.visible && state.focused, `${message}: ${JSON.stringify(state)}`);
}

async function seedScreenplay(context, seed, incomplete = false) {
  async function req(endpoint, method, data) {
    const response = await context.request.fetch(api + endpoint, { method, data });
    assert.ok(response.ok(), await response.text());
    return response.json();
  }
  let project = await req('/api/projects', 'POST');
  const endpoint = '/api/projects/' + project.id;
  project = await req(endpoint, 'PUT', { ...editable(project), title: 'QA · Lá thư ngày mưa', idea: seed.idea, draft: seed.draft });
  project = await req(endpoint + '/scene-outline', 'POST', { revision: project.revision, source_version_id: 'current' });
  const outlineScenes = [{ id: randomUUID(), title: 'NỘI. BẾP NHÀ – ĐÊM', action: 'Mẹ đặt lá thư xuống bàn.' }];
  if (incomplete) outlineScenes.push({ id: randomUUID(), title: 'NGOẠI. MÁI HIÊN – SÁNG', action: 'Hương nhìn ra ngõ.' });
  project = await req(endpoint, 'PUT', {
    ...editable(project), scene_outline: {
      id: project.scene_outline.id, version: project.scene_outline.version,
      scenes: outlineScenes,
    },
  });
  project = await req(endpoint + '/screenplay', 'POST', { revision: project.revision, request_id: randomUUID() });
  return req(endpoint, 'PUT', {
    ...editable(project), screenplay: {
      id: project.screenplay.id, version: project.screenplay.version, scenes: project.screenplay.scenes.map((scene, index) => ({
        ...scene, blocks: index === 0 ? [{
          id: randomUUID(), kind: 'action', speaker: '',
          text: incomplete ? 'Mẹ đặt lá thư xuống bàn. Hương nhìn ra cửa.\n'.repeat(30) : 'Mẹ đặt lá thư xuống bàn.',
        }] : [],
      })),
    },
  });
}

async function checkExportSaveFocus({ retryFails = false } = {}) {
  const directory = process.env.FIRSTFRAME_QA_DIRECTORY;
  assert.ok(directory && path.basename(directory).startsWith('firstframe-workspace-'));
  const seed = JSON.parse(await readFile(path.join(directory, 'seed.json'), 'utf8'));
  const browser = await chromium.launch({ headless: true, channel: 'chrome' });
  const failures = [];
  try {
    for (const width of [320, 390, 1440]) {
      const mobile = width < 760;
      const context = await browser.newContext({ viewport: { width, height: 900 }, isMobile: mobile, hasTouch: mobile, reducedMotion: 'reduce' });
      try {
        await context.addInitScript(() => localStorage.setItem('firstframe:onboarding', JSON.stringify({
          version: 1, status: 'dismissed', stepId: 'save', projectId: null,
        })));
        const project = await seedScreenplay(context, seed);
        const page = await context.newPage();
        page.setDefaultTimeout(6500);
        const updatedHeading = 'NỘI. BẾP NHÀ – ĐÊM · MẸ ĐỌC THƯ';
        const writing = page.locator('.screenplay');
        const toolbar = page.locator('.save-toolbar');
        const alert = toolbar.getByRole('alert').filter({ hasText: errorText });
        const retry = toolbar.getByRole('button', { name: 'Thử lưu lại', exact: true });
        const shortcut = page.locator('.workspace-next button');
        const choice = page.locator('#workspace-export-choice');
        let rejectSave = true;
        let saveAttempts = 0;
        const projectUrl = api + '/api/projects/' + project.id;
        await page.route(projectUrl, route => {
          if (route.request().method() !== 'PUT') return route.continue();
          saveAttempts++;
          const detail = retryFails && saveAttempts > 1 ? retryErrorText : errorText;
          return rejectSave ? route.fulfill({
            status: 503, headers: { 'access-control-allow-origin': app }, json: { detail },
          }) : route.continue();
        });
        await page.goto(app + '/?project=' + project.id);
        if (mobile) await toolbar.getByRole('button', { name: /Đổi bước/ }).press('Enter');
        await page.locator('.workspace-stage-nav button[aria-controls="workspace-script"]:enabled:visible').press('Enter');
        await openScriptScene(writing);
        await writing.getByLabel('Tiêu đề cảnh', { exact: true }).fill(updatedHeading);
        await alert.waitFor();
        await writing.getByRole('button', { name: 'Đọc & xuất PDF', exact: true }).press('Enter');
        await choice.waitFor();
        assert.equal(await choice.isDisabled(), true, 'A dirty project cannot select a new export');

        await shortcut.press('Enter');
        await checkVisibleFocus(alert, 'The export shortcut must focus the visible save error');
        await page.keyboard.press('Tab');
        await checkVisibleFocus(retry, 'Tab from the save error must reach the visible retry button');

        await page.getByLabel('Phần cần xem', { exact: true }).selectOption('selection');
        await checkVisibleFocus(alert, 'The export tool picker must focus the same save error');
        await page.keyboard.press('Tab');
        await checkVisibleFocus(retry, 'Retry must follow the error from either shortcut');
        assert.equal(saveAttempts, 1, 'Moving to the error must not retry automatically');

        if (retryFails) {
          await page.keyboard.press('Enter');
          await toolbar.getByRole('alert').filter({ hasText: retryErrorText }).waitFor();
          await retry.and(page.locator(':enabled')).waitFor();
          const status = toolbar.getByRole('status').filter({ hasText: 'Chưa lưu được' });
          await checkVisibleFocus(status, 'A failed retry must keep visible focus on the save status');
          assert.notEqual(await status.evaluate(node => getComputedStyle(node).outlineStyle), 'none');
          assert.equal(await choice.isDisabled(), true);
          assert.equal(saveAttempts, 2, 'One retry must send one write');
          const stillSaved = await (await context.request.get(projectUrl)).json();
          assert.equal(stillSaved.revision, project.revision);
          assert.equal(stillSaved.screenplay.scenes[0].heading, project.screenplay.scenes[0].heading);
          await page.keyboard.press('Tab');
          await checkVisibleFocus(retry, 'Tab after a failed retry must return to the visible retry button');
        }

        rejectSave = false;
        await page.keyboard.press('Enter');
        await page.waitForFunction(() => document.activeElement?.id === 'save-status'
          && document.activeElement.textContent.trim() === 'Đã lưu');
        assert.equal(saveAttempts, retryFails ? 3 : 2);
        const saved = await (await context.request.get(projectUrl)).json();
        assert.equal(saved.screenplay.scenes[0].heading, updatedHeading);
        assert.equal(saved.screenplay_selections.length, 0, 'Retry must not choose an export version');
        await page.locator('.screenplay-reading').getByRole('heading', { name: '1. ' + updatedHeading }).waitFor();
        assert.equal(await choice.isEnabled(), true);
        await shortcut.press('Enter');
        await checkVisibleFocus(choice, 'After recovery the shortcut must return to choosing an export');
        const result = retryFails
          ? 'failed retry focus, Tab to retry, saved edits and normal export shortcut'
          : 'export save error, Tab to retry, explicit save and normal export shortcut';
        console.log(`PASS ${width}px: ${result}`);
      } catch (error) {
        failures.push(width);
        console.error(`FAIL ${width}px`, error);
      } finally {
        await context.close();
      }
    }
  } finally {
    await browser.close();
  }
  assert.deepEqual(failures, [], 'Export save recovery widths with failures');
}

async function checkIncompleteExportFocus() {
  const directory = process.env.FIRSTFRAME_QA_DIRECTORY;
  assert.ok(directory && path.basename(directory).startsWith('firstframe-workspace-'));
  const seed = JSON.parse(await readFile(path.join(directory, 'seed.json'), 'utf8'));
  const browser = await chromium.launch({ headless: true, channel: 'chrome' });
  const failures = [];
  try {
    for (const width of [320, 390, 1440]) {
      const mobile = width < 760;
      const context = await browser.newContext({ viewport: { width, height: 900 }, isMobile: mobile, hasTouch: mobile, reducedMotion: 'reduce' });
      try {
        await context.addInitScript(() => localStorage.setItem('firstframe:onboarding', JSON.stringify({
          version: 1, status: 'dismissed', stepId: 'save', projectId: null,
        })));
        const project = await seedScreenplay(context, seed, true);
        const page = await context.newPage();
        page.setDefaultTimeout(6500);
        await page.goto(app + '/?project=' + project.id);
        if (mobile) await page.locator('.save-toolbar').getByRole('button', { name: /Đổi bước/ }).press('Enter');
        await page.locator('.workspace-stage-nav button[aria-controls="workspace-export"]:enabled:visible').press('Enter');
        await page.waitForFunction(() => document.activeElement?.id === 'workspace-export');
        const reading = page.locator('.screenplay-reading');
        const blocker = reading.getByText(/^Chưa chọn được nguồn:/);
        const edit = reading.getByRole('button', { name: 'Quay lại sửa cảnh 2', exact: true });
        const choice = reading.locator('#workspace-export-choice');
        assert.equal(await choice.isDisabled(), true, 'The unfinished scene must block export');

        await page.locator('.workspace-next button').press('Enter');
        await checkVisibleFocus(blocker, 'The export shortcut must focus the visible reason export is blocked');
        assert.notEqual(await blocker.evaluate(node => getComputedStyle(node).outlineStyle), 'none');
        await page.keyboard.press('Tab');
        await checkVisibleFocus(edit, 'Tab from the blocker must reach the unfinished scene action');

        await page.getByLabel('Phần cần xem', { exact: true }).selectOption('selection');
        await checkVisibleFocus(blocker, 'The export tool picker must focus the same blocker');
        await page.keyboard.press('Tab');
        await checkVisibleFocus(edit, 'The scene action must follow the blocker from either shortcut');
        await page.keyboard.press('Enter');
        const heading = page.locator('.screenplay').getByLabel('Tiêu đề cảnh', { exact: true });
        await heading.waitFor();
        assert.equal(await heading.inputValue(), project.screenplay.scenes[1].heading);
        await checkVisibleFocus(heading, 'The scene action must focus the unfinished scene editor');

        const saved = await (await context.request.get(api + '/api/projects/' + project.id)).json();
        assert.equal(saved.revision, project.revision, 'The shortcut and scene navigation must not save or select an export');
        assert.deepEqual(saved.screenplay_selections, []);
        console.log(`PASS ${width}px: incomplete export reason, Tab to scene action and Enter to the exact scene`);
      } catch (error) {
        failures.push(width);
        console.error(`FAIL ${width}px`, error);
      } finally {
        await context.close();
      }
    }
  } finally {
    await browser.close();
  }
  assert.deepEqual(failures, [], 'Incomplete export focus widths with failures');
}

module.exports = { checkExportSaveFocus, checkIncompleteExportFocus };
if (require.main === module) {
  const check = process.argv.includes('--incomplete') ? checkIncompleteExportFocus : checkExportSaveFocus;
  check({ retryFails: process.argv.includes('--retry-failure') }).catch(error => {
    console.error(error);
    process.exitCode = 1;
  });
}
