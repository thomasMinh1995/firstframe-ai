const assert = require('node:assert/strict');
const { randomUUID } = require('node:crypto');
const { readFile } = require('node:fs/promises');
const path = require('node:path');
const { chromium } = require('playwright');
const { openWorkspaceNavigation } = require('./workspace-browser-helpers.cjs');

const button = (root, name) => root.getByRole('button', { name, exact: true });

async function send(context, route, method = 'GET', data) {
  const response = await context.request.fetch('http://127.0.0.1:8034' + route, { method, data });
  assert.ok(response.ok(), await response.text());
  return response.json();
}

async function visit(page, id) {
  await page.goto('http://127.0.0.1:3034/?project=' + id);
  await page.waitForFunction(id => document.querySelector('#project-picker')?.value === id
    && document.querySelector('.project-fields:not([inert])')
    && (!matchMedia('(max-width: 760px)').matches || document.querySelector('.save-toolbar .workspace-mobile-toggle')), id);
}

async function brief(context, title = 'Chuyến xe cuối — tên dài để đối chiếu trong thanh điều hướng') {
  const project = await send(context, '/api/projects', 'POST');
  return send(context, '/api/projects/' + project.id, 'PUT', {
    revision: project.revision, title, response_language: 'vi',
    idea: 'Hương quay lại bến xe để ngồi cạnh mẹ. Lá thư vẫn chưa mở.',
    constraints: ['Giữ khoảng lặng.'], answers: [], draft: null,
  });
}

async function step(page, id) {
  const navigation = await openWorkspaceNavigation(page);
  await navigation.locator('button[aria-controls="workspace-' + id + '"]').press('Enter');
  await page.waitForFunction(id => document.querySelector('.story-workspace')?.dataset.desktopStage === 'workspace-' + id, id);
}

async function check(context, page) {
  const project = await brief(context);
  await send(context, '/api/projects/' + project.id + '/analyze', 'POST', { revision: project.revision });
  await visit(page, project.id);
  await step(page, 'choices');
  await send(context, '/__test/control', 'POST', { hold_provider_stage: 'evaluation' });
  try {
    await button(page, 'Tạo khung truyện').press('Enter');
    await page.locator('.plan-checkpoint-reader').waitFor();
    await page.evaluate(() => new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve))));
    assert.equal(await page.evaluate(() => {
      const focus = document.activeElement;
      if (focus === document.body) return false;
      const rect = focus.getBoundingClientRect();
      return focus.contains(document.elementFromPoint(rect.left + rect.width / 2, rect.top + Math.min(12, rect.height / 2)));
    }), true, 'The first reading checkpoint must leave keyboard focus on screen');
    await button(page, 'Xem tiến độ').press('Enter');
    const progress = page.locator('#workspace-operation');
    assert.equal(await progress.evaluate(n => {
      const r = n.getBoundingClientRect();
      return n === document.activeElement && n.contains(document.elementFromPoint(r.left + r.width / 2, r.top + 12));
    }), true);
  } finally {
    await send(context, '/__test/control', 'POST', { release: true, hold_provider_stage: null });
    await page.locator('.save-plan-progress').waitFor({ state: 'hidden' });
  }
}

async function outlineReadingOrder(context, page, width) {
  const project = await brief(context);
  const route = '/api/projects/' + project.id;
  const analysis = await send(context, route + '/analyze', 'POST', { revision: project.revision });
  const dir = process.env.FIRSTFRAME_QA_DIRECTORY;
  assert.ok(dir && path.basename(dir).startsWith('firstframe-workspace-'));
  const { draft } = JSON.parse(await readFile(path.join(dir, 'seed.json'), 'utf8'));
  const data = { title: project.title, idea: project.idea, constraints: project.constraints, answers: ['Giữ khoảng lặng.', ''], response_language: 'vi', draft };
  const plan = await send(context, route, 'PUT', { ...data, revision: analysis.revision });
  const outline = await send(context, route + '/scene-outline', 'POST', { revision: plan.revision, source_version_id: 'current' });
  const { id, version } = outline.scene_outline;
  const scenes = ['Bến xe', 'Sân nhà', 'Bếp', 'Hiên nhà'].map(title => ({
    id: randomUUID(), title, action: 'Hương đặt lá thư xuống. Mẹ nghe mưa.',
  }));
  await send(context, route, 'PUT', { ...data, revision: outline.revision, scene_outline: { id, version, scenes } });
  await visit(page, project.id);
  await step(page, 'choices');
  const decisions = page.locator('.clarification-thread .clarification-decision-state');
  assert.deepEqual(await decisions.allTextContents(), ['Bạn đã quyết', 'Còn mở cho Firstframe đề xuất']);
  const question = await page.locator('.clarification-current label').first().evaluate(n => parseFloat(getComputedStyle(n).fontSize));
  const failures = [];
  if (question < 15) failures.push('question label is only ' + question + 'px');
  for (const [stage, selector] of [['draft', '.story-draft-path'], ['outline', '.scene-path']]) {
    await step(page, stage);
    const rows = page.locator(selector + ' > li');
    const boxes = await rows.evaluateAll(items => items.map(item => {
      const rect = item.getBoundingClientRect();
      return { top: rect.top, bottom: rect.bottom, width: rect.width, left: rect.left, right: rect.right };
    }));
    assert.ok(boxes.length >= 4);
    if (!boxes.every((r, i) => r.left >= 0 && r.right <= width + 1 && (!i || r.top >= boxes[i - 1].bottom - 1))) {
      failures.push(stage + ' items should follow the keyboard order down one column');
    }
    if (stage === 'draft') {
      const contrast = await page.locator('.story-draft-caption').evaluate(node => {
        const luminance = rgb => rgb.match(/\d+/g).slice(0, 3).reduce((total, n, i) => {
          const x = Number(n) / 255;
          return total + [0.2126, 0.7152, 0.0722][i] * (x <= 0.04045 ? x / 12.92 : ((x + 0.055) / 1.055) ** 2.4);
        }, 0);
        let surface = node;
        while (surface.parentElement && getComputedStyle(surface).backgroundColor === 'rgba(0, 0, 0, 0)') surface = surface.parentElement;
        const background = luminance(getComputedStyle(surface).backgroundColor);
        return [...node.children].map(label => {
          const text = luminance(getComputedStyle(label).color);
          return (Math.max(text, background) + 0.05) / (Math.min(text, background) + 0.05);
        });
      });
      console.log('Beat heading contrast', width, contrast);
      if (!contrast.every(ratio => ratio >= 4.5)) failures.push('low contrast on beat heading ' + contrast.join(', '));
      const edit = rows.first().locator('.story-edit-button');
      await edit.press('Enter');
      await rows.first().locator('textarea').press('Escape');
      await page.waitForFunction(() => document.activeElement === document.querySelector('.story-draft-path .story-edit-button'));
    }
    assert.equal(await page.evaluate(() => document.documentElement.scrollWidth), width);
  }
  assert.deepEqual(failures, [], 'Readable questions and sequential milestones at ' + width + 'px');
  console.log('PASS outlineReadingOrder', width);
}

async function main() {
  const browser = await chromium.launch({ channel: 'chrome', headless: true });
  try {
    for (const width of [1440, 320, 390, 768]) {
      const context = await browser.newContext({ viewport: { width, height: 900 }, isMobile: width < 761, hasTouch: width < 761, reducedMotion: 'reduce' });
      try {
        await context.addInitScript(() => localStorage.setItem('firstframe:onboarding', JSON.stringify({
          version: 1, status: 'dismissed', stepId: 'save', projectId: null,
        })));
        const page = await context.newPage();
        page.setDefaultTimeout(9000);
        await check(context, page);
        await outlineReadingOrder(context, page, width);
        console.log(`PASS ${width}×900 story-plan-checkpoint-focus`);
      } finally {
        await context.close();
      }
    }
  } finally {
    await browser.close();
  }
}

main().catch(error => {
  console.error(error);
  process.exitCode = 1;
});
