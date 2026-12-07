// Disposable SQLite/API fixture. No real projects or AI calls.
const assert = require('node:assert/strict');
const { randomUUID } = require('node:crypto');
const fs = require('node:fs/promises');
const path = require('node:path');
const { chromium, request } = require('playwright');
const { openWorkspaceNavigation } = require('./workspace-browser-helpers.cjs');

const api = 'http://127.0.0.1:8034';
const app = 'http://127.0.0.1:3034';
const payload = project => Object.fromEntries(
  ['revision', 'title', 'idea', 'constraints', 'answers', 'draft', 'response_language'].map(key => [key, project[key]]),
);

async function seedOutline(client, seed, width, count) {
  async function send(route, method, data, status = 200) {
    const response = await client.fetch(api + route, { method, data });
    assert.equal(response.status(), status, await response.text());
    return response.json();
  }
  let project = await send('/api/projects', 'POST', undefined, 201);
  const url = '/api/projects/' + project.id;
  project = await send(url, 'PUT', { ...payload(project), title: `QA Hoàn tác ${width} / ${count}`, idea: seed.idea, draft: seed.draft });
  project = await send(url + '/scene-outline', 'POST', { revision: project.revision, source_version_id: 'current' });
  const scenes = Array.from({ length: count }, (_, index) => ({
    id: randomUUID(),
    title: `Bến xe ${index + 1}`,
    action: `Hương chờ người thân ở bến ${index + 1}.`,
    goal: 'Giữ khoảng lặng khi nhân vật đợi.',
    keep_or_avoid: 'Lá thư vẫn còn nguyên.',
  }));
  const { id, version } = project.scene_outline;
  return send(url, 'PUT', { ...payload(project), scene_outline: { id, version, scenes } });
}

async function openOutline(page, project) {
  await page.goto(`${app}/?project=${project.id}`);
  await page.waitForFunction(id => {
    const picker = document.querySelector('#project-picker');
    const workspaceReady = !!document.querySelector('.project-fields:not([inert])');
    // Wait for the mobile menu to move into the loaded project's save toolbar.
    const navigationReady = !matchMedia('(max-width: 760px)').matches
      || !!document.querySelector('.save-toolbar .workspace-mobile-toggle');
    return picker?.value === id && workspaceReady && navigationReady;
  }, project.id);
  const navigation = await openWorkspaceNavigation(page);
  await navigation.locator('button[aria-controls="workspace-outline"]').click();
  const area = page.locator('.scene-outline');
  await area.locator('[data-scene-id]').first().waitFor();
  return area;
}

async function removeAndUndo(page, outline, scenes, index, key, snapshot) {
  const scene = scenes[index];
  const item = outline.locator(`[data-scene-id="${scene.id}"]`);
  const visibleSceneIds = () => outline.locator('[data-scene-id]').evaluateAll(items => items.map(el => el.dataset.sceneId));
  const deleteButton = item.getByRole('button', { name: /^Xóa cảnh/ });
  await deleteButton.press(key);
  const undo = outline.getByRole('button', { name: 'Hoàn tác thao tác cảnh', exact: true });
  await undo.waitFor();
  const placement = await undo.evaluate(el => {
    const box = el.getBoundingClientRect();
    const bar = document.querySelector('.save-toolbar')?.getBoundingClientRect();
    return {
      anchor: el.closest('[data-scene-id]')?.dataset.sceneId ?? null,
      focus: el === document.activeElement,
      activeTag: document.activeElement?.tagName,
      inView: box.top >= (bar?.bottom ?? 0) && box.bottom <= innerHeight,
      y: Math.round(box.top),
      viewport: innerHeight,
    };
  });
  assert.ok(placement.focus && placement.inView, `Undo must keep keyboard focus in view after deleting scene ${index + 1}: ${JSON.stringify(placement)}`);
  assert.equal(placement.anchor, (scenes[index + 1] ?? scenes[index - 1])?.id ?? null, 'Undo belongs beside the removed slot');
  assert.deepEqual(await visibleSceneIds(), scenes.filter(other => other.id !== scene.id).map(other => other.id));
  if (snapshot) await page.screenshot({ path: snapshot });

  await page.keyboard.press('Enter');
  const restored = item.locator('[data-select-scene]');
  await restored.waitFor();
  const activeScene = await page.evaluate(() => document.activeElement?.getAttribute('data-select-scene'));
  assert.equal(activeScene, scene.id, `Undo must focus restored scene ${index + 1}`);
  assert.deepEqual(await visibleSceneIds(), scenes.map(other => other.id), 'Undo restores the exact ID order');
  assert.match(await restored.innerText(), /Giữ khoảng lặng/);
  await page.keyboard.press('Enter');
  const editor = page.getByRole('dialog', { name: `Chi tiết cảnh ${index + 1}`, exact: true });
  assert.equal(await editor.getByLabel('Chuyện gì xảy ra trong cảnh này?', { exact: true }).inputValue(), scene.action);
  await editor.getByRole('button', { name: 'Đóng', exact: true }).click();
  await page.waitForFunction(id => document.activeElement?.getAttribute('data-select-scene') === id, scene.id);
}

async function checkLaterEdit(page, outline, scenes) {
  const [removed, remaining] = scenes;
  const laterText = 'Giữ nội dung tác giả vừa sửa sau khi xóa cảnh.';
  await outline.locator(`[data-scene-id="${removed.id}"]`).getByRole('button', { name: /^Xóa cảnh/ }).press('Enter');
  const next = outline.locator(`[data-select-scene="${remaining.id}"]`);
  await next.press('Enter');
  const editor = page.getByRole('dialog', { name: 'Chi tiết cảnh 1', exact: true });
  await editor.getByLabel('Chuyện gì xảy ra trong cảnh này?', { exact: true }).fill(laterText);
  await editor.getByRole('button', { name: 'Đóng', exact: true }).click();
  await outline.getByRole('button', { name: 'Hoàn tác thao tác cảnh', exact: true }).press('Enter');
  await outline.getByText('Bạn đã sửa tiếp. Không tự ghi đè phần mới để hoàn tác.', { exact: true }).waitFor();
  assert.equal(await outline.locator(`[data-scene-id="${removed.id}"]`).count(), 0);
  await next.press('Enter');
  assert.equal(await editor.getByLabel('Chuyện gì xảy ra trong cảnh này?', { exact: true }).inputValue(), laterText);
  await editor.getByRole('button', { name: 'Đóng', exact: true }).click();
}

async function main() {
  const directory = process.env.FIRSTFRAME_QA_DIRECTORY;
  assert.ok(directory && path.basename(directory).startsWith('firstframe-workspace-'), 'Run with the disposable fixture');
  const seed = JSON.parse(await fs.readFile(path.join(directory, 'seed.json'), 'utf8'));
  const browser = await chromium.launch({ channel: 'chrome', headless: true });
  const client = await request.newContext();
  const failures = [];
  try {
    for (const width of [1440, 320, 390]) {
      const context = await browser.newContext({ viewport: { width, height: 900 }, isMobile: width < 761, hasTouch: width < 761, reducedMotion: 'reduce' });
      try {
        await context.addInitScript(() => localStorage.setItem('firstframe:onboarding', JSON.stringify({ version: 1, status: 'dismissed', stepId: 'save', projectId: null })));
        const page = await context.newPage();
        page.setDefaultTimeout(10000);
        const multiple = await seedOutline(client, seed, width, 8);
        const outline = await openOutline(page, multiple);
        for (const [index, key] of [[0, 'Enter'], [3, 'Space'], [7, 'Enter']]) {
          const snapshot = index === 0 ? path.join(directory, `outline-undo-${width}.png`) : null;
          await removeAndUndo(page, outline, multiple.scene_outline.scenes, index, key, snapshot);
        }
        if (width === 1440) await checkLaterEdit(page, outline, multiple.scene_outline.scenes);
        const only = await seedOutline(client, seed, width, 1);
        await removeAndUndo(page, await openOutline(page, only), only.scene_outline.scenes, 0, 'Space');
        assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1));
        console.log(`PASS ${width}px outline undo: first, middle, last and only scene, focus, IDs and content`);
      } catch (error) {
        failures.push(new Error(`${width}px: ${error.message}`, { cause: error }));
      } finally {
        await context.close();
      }
    }
    if (failures.length) throw new AggregateError(failures, 'Outline undo keyboard checks failed');
  } finally {
    await client.dispose();
    await browser.close();
  }
}
main().catch(error => { console.error(error); process.exitCode = 1; });
