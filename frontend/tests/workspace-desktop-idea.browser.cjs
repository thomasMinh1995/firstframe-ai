const assert = require('node:assert/strict');
const { readFile } = require('node:fs/promises');
const path = require('node:path');
const { chromium } = require('playwright');
const { readIdeaBounds, assertIdeaWithinViewport } = require('./workspace-browser-helpers.cjs');

const app = 'http://127.0.0.1:3034';
const projects = 'http://127.0.0.1:8034/api/projects';
const width = 1440;

async function checkWorkspaceDesktopIdea() {
  const directory = process.env.FIRSTFRAME_QA_DIRECTORY;
  assert.ok(directory && path.basename(directory).startsWith('firstframe-workspace-'));
  const seed = JSON.parse(await readFile(path.join(directory, 'seed.json'), 'utf8'));
  const browser = await chromium.launch({ channel: 'chrome', headless: true });
  try {
    const page = await browser.newPage({ viewport: { width, height: 900 }, reducedMotion: 'reduce' });
    await page.route('**/api/**', route => route.request().url().startsWith(projects) ? route.continue() : route.abort());
    await page.goto(app + '/?project=' + seed.id);
    const switcher = page.locator('.project-switcher');
    const summary = switcher.locator(':scope > summary');
    await summary.press('Enter');
    await page.getByText('Dự án lưu trên máy đang chạy FirstFrame.', { exact: true }).waitFor();
    const [response] = await Promise.all([
      page.waitForResponse(response => response.url() === projects && response.request().method() === 'POST'),
      page.getByRole('button', { name: 'Dự án mới', exact: true }).press('Enter'),
    ]);
    assert.ok(response.ok(), await response.text());
    const { id } = await response.json();
    await page.waitForFunction(id => document.querySelector('#project-picker')?.value === id
      && !!document.querySelector('.project-fields:not([inert])'), id);
    const created = await readIdeaBounds(page);
    const closedWithFocus = await switcher.evaluate(node => !node.open && document.activeElement === node.firstElementChild);
    await page.goto(app + '/?project=' + id);
    const reopened = await readIdeaBounds(page);
    const positions = { created, reopened };
    assertIdeaWithinViewport(positions, width);
    assert.ok(closedWithFocus, 'Closing the project switcher after keyboard creation returns focus to its summary.');
    await page.getByRole('link', { name: 'Xem dự án mẫu (mở trong thẻ mới)', exact: true }).waitFor();
    await page.getByRole('button', { name: 'Hướng dẫn sử dụng', exact: true }).waitFor();
    console.log(`PASS local new project at ${width}×900 ${JSON.stringify(positions)}`);
  } finally {
    await browser.close();
  }
}

module.exports = { checkWorkspaceDesktopIdea };
if (require.main === module) {
  checkWorkspaceDesktopIdea().catch(error => { console.error(error); process.exitCode = 1; });
}
