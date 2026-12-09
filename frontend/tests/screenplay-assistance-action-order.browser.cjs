const assert = require('node:assert/strict');
const { chromium } = require('playwright');
const { openWorkspaceNavigation } = require('./workspace-browser-helpers.cjs');
const { readFile } = require('node:fs/promises');
const path = require('node:path');
const { seedScreenplay } = require('./screenplay-browser-helpers.cjs');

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

async function seed(context) {
  const directory = process.env.FIRSTFRAME_QA_DIRECTORY;
  assert.ok(directory && path.basename(directory).startsWith('firstframe-workspace-'));
  return seedScreenplay(context, JSON.parse(await readFile(path.join(directory, 'seed.json'), 'utf8')));
}

async function step(page, id) {
  const navigation = await openWorkspaceNavigation(page);
  await navigation.locator('button[aria-controls="workspace-' + id + '"]').press('Enter');
  await page.waitForFunction(id => document.querySelector('.story-workspace')?.dataset.desktopStage === 'workspace-' + id, id);
}

async function check(context, page) {
  const project = await seed(context);
  await visit(page, project.id);
  await step(page, 'script');
  await page.locator('.screenplay-scene-list button').first().click();
  await button(page, 'Dàn cảnh & góp ý').press('Enter');
  const panel = page.getByRole('dialog', { name: 'Góp ý và phương án sửa', exact: true });
  const source = panel.locator('.screenplay-source');
  assert.equal(await source.evaluate(node => node.open), false, 'Source must not occupy the first feedback view');
  const request = button(panel, 'Nhận góp ý cảnh này');
  await request.waitFor();
  assert.equal(await request.evaluate(node => {
    const r = node.getBoundingClientRect();
    return node.contains(document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2));
  }), true, 'Request feedback must be reachable without extra scrolling');
  assert.equal((await send(context, '/api/projects/' + project.id)).screenplay_reviews?.length ?? 0, 0);
  await source.locator(':scope > summary').press('Enter');
  assert.equal(await source.evaluate(node => node.open), true);
  await button(panel, 'Đóng panel góp ý').press('Enter');
  await button(page, 'Phương án sửa').press('Enter');
  await button(panel, 'Xem phạm vi sửa').waitFor();
  assert.equal(await panel.locator('.screenplay-feedback-tools').evaluate(node => node.open), false);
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
        console.log(`PASS ${width}×900 screenplay-assistance-action-order`);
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
