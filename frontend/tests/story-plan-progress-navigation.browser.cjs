// Run against ui_workspace_fixture.py and the local production build on port 3034.
const assert = require('node:assert/strict');
const path = require('node:path');
const { chromium } = require('playwright');

const api = 'http://127.0.0.1:8034';
const app = 'http://127.0.0.1:3034';
const button = (root, name) => root.getByRole('button', { name, exact: true });

async function focusPosition(locator) {
  return locator.evaluate(node => {
    const rect = node.getBoundingClientRect();
    const hit = document.elementFromPoint(rect.left + rect.width / 2, rect.top + Math.min(16, rect.height / 2));
    return { focused: document.activeElement === node, visible: !!hit && node.contains(hit) };
  });
}

async function checkStoryPlanProgressNavigation() {
  const directory = process.env.FIRSTFRAME_QA_DIRECTORY;
  assert.ok(directory && path.basename(directory).startsWith('firstframe-workspace-'));
  const browser = await chromium.launch({ channel: 'chrome', headless: true });
  const failures = [];
  try {
    for (const width of [320, 390, 1440]) {
      const mobile = width < 760;
      const context = await browser.newContext({
        viewport: { width, height: 900 }, isMobile: mobile, hasTouch: mobile, reducedMotion: 'reduce',
      });
      context.setDefaultTimeout(5000);
      const page = await context.newPage();
      const req = async (route, method = 'GET', data) => {
        const response = await context.request.fetch(api + route, { method, data });
        assert.ok(response.ok(), await response.text());
        return response.json();
      };
      const control = data => req('/__test/control', 'POST', data);
      const nav = page.getByRole('navigation', { name: 'Hành trình câu chuyện' });
      const toolbar = page.locator('.save-toolbar');
      const toggle = toolbar.getByRole('button', { name: /Đổi bước/ });
      const progress = page.locator('#workspace-operation');
      const status = toolbar.getByRole('status').filter({ hasText: 'Đang tạo Story plan' });
      const view = button(toolbar, 'Xem tiến độ');

      async function selectStep(id) {
        if (mobile) await toggle.press('Enter');
        const step = nav.locator(`button[aria-controls="workspace-${id}"]`);
        await step.press('Enter');
        await page.waitForFunction(id => document.querySelector('[data-desktop-stage]')?.dataset.desktopStage === 'workspace-' + id, id);
        return mobile ? toggle : step;
      }

      try {
        const fresh = await req('/api/projects', 'POST');
        const route = '/api/projects/' + fresh.id;
        const project = await req(route, 'PUT', {
          revision: fresh.revision, title: 'Chuyến xe cuối', response_language: 'vi',
          idea: 'Hương cầm lá thư của mẹ trước cửa bến xe và muốn quay lại gặp mẹ trước khi đi.',
          constraints: [], answers: [], draft: fresh.draft,
        });
        await req(route + '/analyze', 'POST', { revision: project.revision });
        await page.goto(app + '/?project=' + fresh.id);
        // The rail moves into the save toolbar when the project loads.
        await toolbar.waitFor();
        await selectStep('choices');
        const state = () => req('/__test/state');
        const writes = info => info.calls.filter(call => call.method !== 'GET' && call.path.startsWith(route));
        const baseline = writes(await state()).length;
        await control({ hold_provider_stage: 'planning' });
        try {
          await Promise.all([
            page.waitForRequest(request => request.method() === 'POST' && new URL(request.url()).pathname === route + '/plan/stream'),
            button(page, 'Tạo khung truyện').press('Enter'),
          ]);
          await progress.waitFor();
          const activeRequest = writes(await state()).slice(baseline);
          assert.deepEqual(activeRequest.map(call => call.path), [route + '/plan/stream']);

          const focus = await selectStep('idea');
          const position = await focusPosition(focus);
          const result = { status: await status.isVisible(), view: await view.isVisible(), ...position };
          assert.deepEqual(result, { status: true, view: true, focused: true, visible: true }, 'Changing steps while planning must keep the live status and visible keyboard focus');
          assert.equal(await page.locator('.project-fields').evaluate(node => node.inert), true);

          await view.press('Enter');
          await progress.waitFor();
          assert.deepEqual(await focusPosition(progress), { focused: true, visible: true }, 'View progress must focus the unobscured progress panel');
          assert.equal(await status.isVisible(), true);
          assert.deepEqual(writes(await state()).slice(baseline).map(call => call.path), [route + '/plan/stream']);
          assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
          await page.screenshot({ path: path.join(directory, `story-plan-progress-${width}.png`) });
          await view.focus();
        } finally {
          await control({ release: true });
          await page.locator('.plan-checkpoint-reader').getByText('Góp ý đã lưu', { exact: true }).waitFor();
        }
        await view.waitFor({ state: 'hidden' });
        assert.deepEqual(await focusPosition(toolbar.locator('#save-status')), { focused: true, visible: true });
        assert.equal(await page.locator('.project-fields').evaluate(node => node.inert), false);
        console.log(`PASS ${width}px: live Story plan status, visible keyboard focus and one plan request`);
      } catch (error) {
        console.error(`FAIL ${width}px`, error);
        failures.push(width);
      } finally {
        await context.close();
      }
    }
  } finally {
    await browser.close();
  }
  assert.deepEqual(failures, [], 'Story plan progress widths with failures');
}

module.exports = { checkStoryPlanProgressNavigation };
if (require.main === module) {
  checkStoryPlanProgressNavigation().catch(error => {
    console.error(error);
    process.exitCode = 1;
  });
}
