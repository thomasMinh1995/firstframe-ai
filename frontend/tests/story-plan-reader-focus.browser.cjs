const assert = require('node:assert/strict');
const { readFile } = require('node:fs/promises');
const path = require('node:path');
const { chromium } = require('playwright');

const api = 'http://127.0.0.1:8034';
const app = 'http://127.0.0.1:3034';
const button = (scope, name) => scope.getByRole('button', { name, exact: true });

function hasVisibleFocus(locator) {
  return locator.evaluate(async node => {
    await new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)));
    const box = node.getBoundingClientRect();
    const hit = document.elementFromPoint(box.left + box.width / 2, box.top + Math.min(12, box.height / 2));
    return document.activeElement === node && box.top >= 0 && box.bottom <= innerHeight && node.contains(hit);
  });
}

async function checkStoryPlanReaderFocus() {
  const directory = process.env.FIRSTFRAME_QA_DIRECTORY;
  assert.ok(directory && path.basename(directory).startsWith('firstframe-workspace-'));
  const seed = JSON.parse(await readFile(path.join(directory, 'seed.json'), 'utf8'));
  const browser = await chromium.launch({ channel: 'chrome', headless: true });
  const failures = [];
  try {
    for (const width of [320, 390, 1440]) {
      const mobile = width < 760;
      const context = await browser.newContext({
        viewport: { width, height: 900 }, isMobile: mobile, hasTouch: mobile, reducedMotion: 'reduce',
      });
      context.setDefaultTimeout(7000);
      try {
        await context.addInitScript(() => localStorage.setItem('firstframe:onboarding:v2', JSON.stringify({
          version: 3, status: 'dismissed', stepId: 'new-project', projectId: null,
        })));
        const req = async (endpoint, method = 'GET', data) => {
          const response = await context.request.fetch(api + endpoint, { method, data });
          assert.ok(response.ok(), await response.text());
          return response.json();
        };
        const control = data => req('/__test/control', 'POST', data);
        const fresh = await req('/api/projects', 'POST');
        const route = '/api/projects/' + fresh.id;
        const payload = project => Object.fromEntries(
          ['revision', 'title', 'idea', 'constraints', 'answers', 'draft', 'response_language'].map(key => [key, project[key]]),
        );
        const material = await req(route, 'PUT', {
          ...payload(fresh), title: 'QA · Chuyến xe cuối', response_language: 'vi', idea: seed.idea,
        });
        const analyzed = await req(route + '/analyze', 'POST', { revision: material.revision });
        const planned = await req(route, 'PUT', { ...payload(analyzed), draft: seed.draft });
        const project = await req(route + '/scene-outline', 'POST', { revision: planned.revision, source_version_id: 'current' });
        const writes = async () => (await req('/__test/state')).calls
          .filter(call => call.method !== 'GET' && call.path.startsWith(route)).map(call => call.path);
        const before = await writes();
        const page = await context.newPage();
        const toolbar = page.locator('.save-toolbar');
        const navigation = page.getByRole('navigation', { name: 'Hành trình câu chuyện' });
        const reader = page.locator('.plan-checkpoint-reader');
        const reopen = button(page, 'Mở bản đọc sớm');
        const close = reader.getByRole('button', { name: /^Đóng bản đọc sớm/ });
        const progress = button(toolbar, 'Xem tiến độ');
        const stage = () => page.locator('main').getAttribute('data-desktop-stage');
        async function selectStep(id) {
          if (mobile) await toolbar.getByRole('button', { name: /Đổi bước/ }).press('Enter');
          await navigation.locator(`button[aria-controls="${id}"]:enabled:visible`).press('Enter');
          await page.waitForFunction(id => document.querySelector('main')?.dataset.desktopStage === id, id);
        }

        await page.goto(app + '/?project=' + project.id);
        await toolbar.waitFor();
        await selectStep('workspace-choices');
        await control({ hold_provider_stage: 'evaluation' });
        let hiddenWhilePending;
        try {
          await button(page, 'Tạo đề xuất khung truyện').press('Enter');
          await reader.getByText('Đang góp ý', { exact: true }).waitFor();
          assert.equal(await stage(), 'workspace-draft');
          await selectStep('workspace-script');
          await progress.waitFor();
          hiddenWhilePending = !(await reader.isVisible());
        } finally {
          await control({ release: true });
        }
        await progress.waitFor({ state: 'hidden' });
        await page.locator('.project-fields:not([inert])').waitFor();
        assert.equal(await stage(), 'workspace-script', 'Completing the preview must keep the selected step');
        const hiddenAfterFinish = !(await reader.isVisible());

        await selectStep('workspace-draft');
        await reader.getByText('Góp ý đã lưu', { exact: true }).waitFor();
        const title = reader.getByRole('heading', { name: 'Đề xuất Story plan đã lưu', exact: true });
        const focusedOnReturn = await hasVisibleFocus(title);
        const originalPlan = await reader.locator('h3').first().innerText();
        await close.press('Enter');
        await reader.waitFor({ state: 'hidden' });
        const closedToOpener = await reopen.count() === 1 && await hasVisibleFocus(reopen);
        assert.deepEqual({ hiddenWhilePending, hiddenAfterFinish, focusedOnReturn, closedToOpener }, {
          hiddenWhilePending: true, hiddenAfterFinish: true, focusedOnReturn: true, closedToOpener: true,
        }, 'Story plan reader must stay in its step and return visible keyboard focus to the opener');

        const openerNode = await reopen.elementHandle();
        await page.keyboard.press('Enter');
        await title.waitFor();
        await reader.getByText('Góp ý đã lưu', { exact: true }).waitFor();
        assert.equal(await hasVisibleFocus(title), true);
        assert.equal(await reader.locator('h3').first().innerText(), originalPlan);
        await close.press('Enter');
        await reader.waitFor({ state: 'hidden' });
        assert.equal(await hasVisibleFocus(reopen), true);
        assert.ok(await openerNode.evaluate(node => document.activeElement === node), 'Closing must return focus to the same button');
        await page.locator('.working-draft').waitFor();
        assert.equal(await stage(), 'workspace-draft');
        const saved = await req(route);
        assert.deepEqual(saved.draft, project.draft, 'The proposal must keep the working plan');
        assert.deepEqual((await writes()).slice(before.length), [route + '/plan/stream']);
        console.log(`PASS ${width}px: reader scoped to Story plan, same preview after navigation, open and close focus, one plan request`);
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
  assert.deepEqual(failures, [], 'Story plan reader widths with failures');
}

module.exports = { checkStoryPlanReaderFocus };
if (require.main === module) {
  checkStoryPlanReaderFocus().catch(error => {
    console.error(error);
    process.exitCode = 1;
  });
}
