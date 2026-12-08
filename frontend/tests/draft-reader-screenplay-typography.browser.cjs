const assert = require('node:assert/strict');
const { chromium } = require('playwright');
const { openWorkspaceNavigation } = require('./workspace-browser-helpers.cjs');
const { readFile } = require('node:fs/promises');
const path = require('node:path');
const { seedScreenplay } = require('./screenplay-browser-helpers.cjs');
const { randomUUID } = require('node:crypto');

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

async function check(context, page) {
  const project = await seed(context);
  const root = '/api/projects/' + project.id + '/draft-runs';
  let run = await send(context, root, 'POST', { revision: project.revision, request_id: randomUUID() });
  const route = root + '/' + run.id;
  const waitFor = async target => {
    for (let count = 0; count < 80; count++) {
      run = await send(context, route);
      if (run.status === target) return;
      assert.ok(!['failed', 'interrupted', 'cancelled'].includes(run.status), JSON.stringify(run));
      await new Promise(resolve => setTimeout(resolve, 100));
    }
    assert.equal(run.status, target);
  };
  await waitFor('needs_input');
  await send(context, route + '/continue', 'POST', { candidate_revision: run.candidate_revision });
  await waitFor('ready');
  const candidate = await send(context, route + '/candidate');
  const spoken = candidate.project.screenplay.scenes.flatMap(scene => scene.blocks).find(block => block.kind === 'dialogue');
  assert.ok(spoken);
  await visit(page, project.id);
  await openWorkspaceNavigation(page);
  await button(page, 'Tùy chọn: tạo nháp tự động').press('Enter');
  const panel = page.locator('#draft-run');
  await panel.getByLabel('Xem thử tiến độ dạng card').check();
  await button(panel, 'Đọc nháp').press('Enter');
  const reader = panel.getByRole('region', { name: 'Đọc và sửa bản nháp', exact: true });
  await reader.locator('.candidate-scene').first().waitFor();
  assert.ok(await reader.locator('.candidate-scene .script-heading').count(), 'Draft scenes must reuse the screenplay heading typography');
  const speaker = reader.locator('.script-speaker').filter({ hasText: spoken.speaker }).first();
  await speaker.waitFor();
  assert.equal(await speaker.evaluate(node => getComputedStyle(node).textAlign), 'center');
  const line = speaker.locator('..').locator('.script-copy');
  assert.equal(await line.textContent(), spoken.text);
  assert.match(await line.evaluate(node => getComputedStyle(node).fontFamily), /Courier New/);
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
        console.log(`PASS ${width}×900 draft-reader-screenplay-typography`);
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
