const assert = require('node:assert/strict');
const { readFile } = require('node:fs/promises');
const path = require('node:path');
const { chromium } = require('playwright');
const { seedScreenplay } = require('./screenplay-browser-helpers.cjs');
const { openWorkspaceNavigation } = require('./workspace-browser-helpers.cjs');

const app = 'http://127.0.0.1:3034';
const api = 'http://127.0.0.1:8034';

async function openOutline(page, project) {
  await page.goto(app + '/?project=' + project.id);
  await page.waitForFunction(id => document.querySelector('#project-picker')?.value === id
    && document.querySelector('.project-fields:not([inert])')
    && (!matchMedia('(max-width: 760px)').matches || document.querySelector('.save-toolbar .workspace-mobile-toggle')), project.id);
  const nav = await openWorkspaceNavigation(page);
  await nav.locator('button[aria-controls="workspace-outline"]').press('Enter');
  await page.waitForFunction(() => document.activeElement?.id === 'workspace-outline');
  return page.locator('.workspace-tool-process').filter({ has: page.getByText(/^Tiến trình · Dàn cảnh/) });
}

async function checkOutlineProgressCollapse() {
  const directory = process.env.FIRSTFRAME_QA_DIRECTORY;
  assert.ok(directory && path.basename(directory).startsWith('firstframe-workspace-'));
  const seed = JSON.parse(await readFile(path.join(directory, 'seed.json'), 'utf8'));
  const browser = await chromium.launch({ channel: 'chrome', headless: true });
  const failures = [];
  try {
    for (const width of [320, 390, 1440]) {
      const mobile = width <= 760;
      const context = await browser.newContext({ viewport: { width, height: 900 }, isMobile: mobile, hasTouch: mobile, reducedMotion: 'reduce' });
      try {
        await context.addInitScript(() => localStorage.setItem('firstframe:onboarding', JSON.stringify({
          version: 1, status: 'dismissed', stepId: 'save', projectId: null,
        })));
        const project = await seedScreenplay(context, seed);
        const page = await context.newPage();
        page.setDefaultTimeout(6500);
        const progress = await openOutline(page, project);
        const summary = progress.locator(':scope > summary');
        const steps = progress.locator(':scope > ol > li');
        const scene = page.getByRole('list', { name: 'Danh sách cảnh', exact: true }).locator('.scene-select').first();
        await scene.waitFor();
        assert.deepEqual(await steps.evaluateAll(nodes => nodes.map(node => node.dataset.state)), Array(3).fill('available'));
        assert.equal(await progress.evaluate(node => node.open), false, 'Completed outline progress must start collapsed');

        const before = await scene.evaluate(node => {
          const box = node.getBoundingClientRect();
          const hit = document.elementFromPoint(box.left + box.width / 2, box.top + box.height / 2);
          return { y: box.top + scrollY, inView: box.top >= 0 && box.bottom <= innerHeight && node.contains(hit) };
        });
        if (!mobile) assert.ok(before.inView, 'The first desktop scene must fit in the viewport');
        await summary.press('Enter');
        await steps.first().waitFor();
        assert.deepEqual(await steps.locator('em').allTextContents(), ['Đã có', 'Đã có', 'Đã có']);
        const expandedY = await scene.evaluate(node => node.getBoundingClientRect().top + scrollY);
        assert.ok(expandedY > before.y, 'The scene list must begin earlier with the finished progress collapsed');
        await summary.press('Enter');
        await steps.first().waitFor({ state: 'hidden' });

        if (!mobile) {
          const streamUrl = api + '/api/projects/' + project.id + '/scene-suggestions/stream';
          let releaseResponse;
          const heldResponse = new Promise(resolve => { releaseResponse = resolve; });
          await page.route(streamUrl, async route => {
            if (route.request().method() !== 'POST') return route.continue();
            await heldResponse;
            await route.fulfill({
              status: 503, headers: { 'access-control-allow-origin': app },
              json: { detail: 'QA · Máy chủ gợi ý chưa sẵn sàng.' },
            });
          });
          const suggestions = page.locator('.scene-suggestions');
          await suggestions.locator(':scope > summary').click();
          await suggestions.getByLabel('Loại gợi ý', { exact: true }).selectOption('append');
          try {
            const request = page.waitForRequest(req => req.url() === streamUrl && req.method() === 'POST');
            await suggestions.getByRole('button', { name: 'Gợi ý thêm một cảnh', exact: true }).click();
            await request;
            await page.locator('.operation-details[open] > summary').filter({ hasText: 'Đang xử lý…' }).waitFor();
            assert.equal(await progress.evaluate(node => node.open), true, 'Outline progress must stay open while awaiting the response');
            releaseResponse();
            await page.locator('.save-toolbar .error').waitFor();
            assert.equal(await progress.evaluate(node => node.open), true, 'Failed outline progress must remain visible');
          } finally {
            releaseResponse();
          }

          const created = await context.request.post(api + '/api/projects');
          assert.ok(created.ok(), await created.text());
          const fresh = await created.json();
          const saved = await context.request.put(api + '/api/projects/' + fresh.id, { data: {
            revision: fresh.revision, title: 'QA · Chưa có dàn cảnh', idea: seed.idea, constraints: seed.constraints,
            draft: seed.draft, answers: [], response_language: 'vi',
          } });
          assert.ok(saved.ok(), await saved.text());
          const incomplete = await openOutline(page, await saved.json());
          await page.getByLabel('Story plan nguồn', { exact: true }).waitFor();
          assert.ok(await incomplete.locator(':scope > ol > li[data-state="missing"]').count());
          assert.equal(await incomplete.evaluate(node => node.open), true, 'Incomplete desktop progress must start open');
        }
        console.log(`PASS ${width}×900: finished outline progress, keyboard reopen and scene position saved ${Math.round(expandedY - before.y)} px`);
      } catch (error) {
        failures.push(width);
        console.error(`FAIL ${width}×900`, error);
      } finally {
        await context.close();
      }
    }
  } finally {
    await browser.close();
  }
  assert.deepEqual(failures, [], 'Outline progress widths with failures');
}

module.exports = { checkOutlineProgressCollapse };
if (require.main === module) checkOutlineProgressCollapse().catch(error => {
  console.error(error);
  process.exitCode = 1;
});
