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
  await failedRepair(context, project, run, candidate);
  await rejectedOutline(context, project, run, candidate);
  await rejectedOutline(context, project, run, candidate, true);
  await providerRecovery(context, project, run, candidate);
}

// Reuse the fixture and simulate the public, redacted checkpoint returned before Writer.
async function rejectedOutline(context, project, run, candidate, speaker = false) {
  const page = await context.newPage();
  page.setDefaultTimeout(7000);
  const root = '/api/projects/' + project.id + '/draft-runs';
  const rejected = {
    ...run, status: 'partial', step: 'outline', total_scenes: 0, completed_scenes: 0,
    can_continue: false, continue_block_reason: 'outline_rejected',
    continue_block_message: 'Bạn có thể đọc Story plan đã lưu. Để thử lại, hãy kết thúc lượt này rồi tạo lượt mới.',
    error: 'Cảnh 1 chưa qua kiểm tra dàn cảnh. Đối chiếu người thực hiện, thứ tự hành động và điểm dừng với Story plan.',
    workflow_items: run.workflow_items.filter(item => item.kind !== 'write').map(item => {
      if (item.kind === 'outline') return { ...item, result: null, status: 'failed', error_code: 'outline_rejected' };
      if (['review', 'draft'].includes(item.kind)) return { ...item, result: null, status: 'pending', children: [] };
      return item;
    }),
  };
  if (speaker) {
    rejected.error_code = 'outline_rejected';
    rejected.outline_speaker_issue = { scene: 2, code: 'speaker_cue' };
    rejected.error = 'Cảnh 2 cần kiểm lại. Kiểm tra lời dẫn và người nói câu cuối. Đối chiếu thứ tự hành động và điểm dừng với Story plan.';
  }
  const saved = { ...candidate, project: { ...candidate.project, screenplay: null, screenplay_reviews: [],
    scene_outline: { ...candidate.project.scene_outline, scenes: [], scene_budgets: [] } } };
  const writes = [];
  await page.route('**' + root + '**', route => {
    if (route.request().method() !== 'GET') {
      writes.push(route.request().method());
      return route.abort();
    }
    const path = new URL(route.request().url()).pathname;
    return route.fulfill({ json: path === root ? [rejected] : path.endsWith('/candidate') ? saved : rejected });
  });
  const go = async control => {
    await control.waitFor();
    for (let step = 0; step < 85; step++) {
      if (await control.evaluate(node => node === document.activeElement)) {
        assert.ok(await control.evaluate(node => parseFloat(getComputedStyle(node).outlineWidth) >= 2));
        return;
      }
      await page.keyboard.press('Tab');
    }
    assert.fail('Control was unreachable by keyboard: ' + String(control));
  };
  await visit(page, project.id);
  const mobile = page.locator('.workspace-mobile-toggle[aria-expanded="false"]:visible');
  if (await mobile.count()) {
    await go(mobile);
    await page.keyboard.press('Enter');
  }
  await go(button(page, 'Tùy chọn: tạo nháp tự động'));
  await page.keyboard.press('Enter');
  const panel = page.locator('#draft-run');
  const status = panel.locator('.draft-run-status');
  await status.getByText(/Đã lưu trong lượt này.*Story plan/).waitFor();
  const toggle = panel.getByLabel('Xem thử tiến độ dạng card');
  for (const cards of [false, true]) {
    if (await toggle.isChecked() !== cards) {
      await go(toggle);
      await page.keyboard.press('Space');
    }
    assert.equal(await toggle.isChecked(), cards);
    const copy = await panel.innerText();
    assert.doesNotMatch(copy, /Đã lưu trong lượt này[^\n]*Dàn cảnh|Đã viết 0\/|Dàn cảnh · 0|0 cảnh đã lưu/);
    assert.match(await status.innerText(), /Chưa chuyển sang viết cảnh/);
    assert.match(await status.innerText(), speaker ? /Cảnh 2.*lời dẫn.*điểm dừng/ : /Cảnh 1.*điểm dừng/);
    assert.match(await status.innerText(), /lượt mới/);
    assert.equal(await panel.locator('[data-read-target="outline"],[id$="-outline"] summary:visible').count(), 0);
    assert.equal(await panel.getByRole('progressbar').count(), 0);
    assert.equal(await button(panel, 'Kết thúc lượt này').isEnabled(), true);
    assert.equal(await panel.evaluate(n => n.scrollWidth <= n.clientWidth + 1), true);
  }
  await go(panel.locator('[data-read-target="plan"]'));
  await page.keyboard.press('Enter');
  const select = panel.getByLabel('Phần cần xem hoặc sửa', { exact: true });
  await select.waitFor();
  assert.equal(await select.inputValue(), 'plan');
  assert.equal(await select.locator('option[value=outline]').count(), 0);
  assert.deepEqual(writes, []);
  console.log('PASS outline rejection, overview, cards and keyboard at ' + page.viewportSize().width, { speaker });
  await page.close();
}


// Pause before Writer, then reject a stale retry by revision and accept one explicit retry.
async function providerRecovery(context, project, run, candidate) {
  const page = await context.newPage();
  page.setDefaultTimeout(8000);
  const root = '/api/projects/' + project.id + '/draft-runs';
  const restored = { ...candidate, project: { ...candidate.project, screenplay: null, screenplay_reviews: [] } };
  const writes = [];
  let state = {
    ...run, status: 'partial', step: 'write', completed_scenes: 0, can_continue: true,
    continue_block_reason: null, continue_block_message: null, provider_rejection: 'rate_limited',
    error: 'Gemini đã đạt hạn mức (429). Phần đã lưu vẫn được giữ.',
    workflow_items: run.workflow_items.filter(item => item.kind !== 'write').map(item =>
      ['review', 'draft'].includes(item.kind) ? { ...item, result: null, status: 'pending', children: [] } : item),
  };
  await page.route('**' + root + '**', route => {
    const req = route.request();
    const path = new URL(req.url()).pathname;
    if (req.method() === 'POST') {
      writes.push([path, req.postDataJSON()]);
      state = { ...state, candidate_revision: state.candidate_revision + 1, can_continue: false,
        continue_block_reason: 'unknown_result', continue_block_message: 'Chưa rõ kết quả, không gửi lại.',
        provider_rejection: null, status: 'interrupted', error: 'Chưa nhận được kết quả.' };
      restored.revision = state.candidate_revision;
    }
    return route.fulfill({ json: path === root ? [state] : path.endsWith('/candidate') ? restored : state });
  });
  await visit(page, project.id);
  await openWorkspaceNavigation(page);
  await button(page, 'Tùy chọn: tạo nháp tự động').press('Enter');
  const panel = page.locator('.draft-run-status');
  await panel.getByText(/429/).waitFor();
  const retry = button(panel, 'Thử lại bước bị từ chối');
  await retry.waitFor();
  await page.waitForFunction(() => document.querySelector('.draft-run-status button:enabled'));
  assert.equal(await panel.evaluate(n => n.scrollWidth <= n.clientWidth + 1), true);
  assert.deepEqual(writes, []);
  state = { ...state, candidate_revision: state.candidate_revision + 1,
    provider_rejection: 'unavailable', error: 'Gemini tạm thời quá tải (503). Phần đã lưu vẫn được giữ.' };
  restored.revision = state.candidate_revision;
  await retry.press('Enter');
  await panel.getByText(/503/).waitFor();
  await page.getByText(/Bản nháp đã đổi/).first().waitFor();
  assert.deepEqual(writes, []);
  const revision = state.candidate_revision;
  await page.waitForFunction(() => document.querySelector('.draft-run-status button:enabled'));
  await retry.press('Enter');
  await panel.getByText(/Chưa rõ kết quả/).waitFor();
  assert.equal(await retry.count(), 0);
  assert.equal(await panel.getByRole('button').count(), 0);
  const manual = button(page.locator('#draft-run'), 'Tiếp tục tự viết');
  await manual.press('Enter');
  await page.waitForFunction(() => document.activeElement?.id === 'workspace-script');
  assert.deepEqual((await send(context, '/api/projects/' + project.id)).screenplay, project.screenplay);
  assert.deepEqual(writes, [[root + '/' + run.id + '/continue', { candidate_revision: revision }]]);
  console.log('PASS provider checkpoint and retry at ' + page.viewportSize().width);
  await page.close();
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


async function failedRepair(context, project, run, candidate) {
  const page = await context.newPage();
  page.setDefaultTimeout(8000);
  const root = '/api/projects/' + project.id + '/draft-runs';
  const state = { ...run, status: 'partial', step: 'write', completed_scenes: 1, total_scenes: 2,
    can_continue: false, continue_block_reason: 'repair_unchanged', continue_block_message: 'Cảnh lặp.',
    error: 'Lượt tạo gặp lỗi.' };
  const saved = structuredClone(candidate);
  const scenes = saved.project.screenplay.scenes;
  scenes[0].heading = 'Quầy vé';
  scenes[0].blocks = [{ ...scenes[0].blocks[0], kind: 'action', speaker: '', text: 'Mai đặt tiền lẻ lên quầy.' }];
  for (const scene of scenes.slice(1)) scene.blocks = [];
  saved.project.screenplay_reviews = [];
  const writes = [];
  await page.route('**' + root + '**', route => {
    const req = route.request();
    if (req.method() !== 'GET') writes.push(req.method());
    const path = new URL(req.url()).pathname;
    return route.fulfill({ json: path === root ? [state] : path.endsWith('/candidate') ? saved : state });
  });
  await visit(page, project.id);
  await openWorkspaceNavigation(page);
  await button(page, 'Tùy chọn: tạo nháp tự động').press('Enter');
  const panel = page.locator('#draft-run');
  const status = panel.locator('.draft-run-status');
  await status.waitFor();
  await status.getByText(/Đã lưu 1\/2 cảnh.*lặp/).waitFor();
  assert.equal(await status.getByRole('button', { name: /Tiếp tục/ }).count(), 0);
  assert.ok(await status.evaluate(n => n.scrollWidth <= n.clientWidth + 1));
  await panel.getByLabel('Xem thử tiến độ dạng card').check();
  await button(panel, 'Đọc nháp').press('Enter');
  await panel.locator('.candidate-scene').getByText('Mai đặt tiền lẻ lên quầy.').first().waitFor();
  assert.deepEqual(writes, []);
  await page.close();
}
