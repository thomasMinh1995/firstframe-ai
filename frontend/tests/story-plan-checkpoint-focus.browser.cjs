const assert = require('node:assert/strict');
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

async function main() {
  const browser = await chromium.launch({ channel: 'chrome', headless: true });
  try {
    for (const width of [320, 390, 1440]) {
      const context = await browser.newContext({ viewport: { width, height: 900 }, isMobile: width < 761, hasTouch: width < 761, reducedMotion: 'reduce' });
      try {
        await context.addInitScript(() => localStorage.setItem('firstframe:onboarding', JSON.stringify({
          version: 1, status: 'dismissed', stepId: 'save', projectId: null,
        })));
        const page = await context.newPage();
        page.setDefaultTimeout(9000);
        await check(context, page);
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
