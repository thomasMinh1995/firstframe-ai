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
  if (page.viewportSize().width <= 760) await page.locator('.save-toolbar .workspace-mobile-toggle').waitFor();
  const navigation = await openWorkspaceNavigation(page);
  await navigation.locator('button[aria-controls="workspace-' + id + '"]').press('Enter');
  await page.waitForFunction(id => document.querySelector('.story-workspace')?.dataset.desktopStage === 'workspace-' + id, id);
}

async function checkManual(context, page, width) {
  const title = width === 320 ? 'Dự án chưa đặt tên' : 'Bên kia bến xe';
  const project = await brief(context, title);
  const route = '/api/projects/' + project.id;
  const before = await send(context, '/__test/state');
  const starts = [];
  const track = request => {
    if (request.method() === 'POST' && request.url().endsWith(route + '/scene-outline'))
      starts.push(request.postDataJSON());
  };
  page.on('request', track);
  await visit(page, project.id);
  const start = button(page, 'Tự viết khung truyện');
  const proceed = button(page, 'Lưu và dàn cảnh');
  const first = page.locator('#section-0');
  if (width === 320) {
    await page.locator('#idea').focus();
    await page.keyboard.press('Tab');
    assert.ok(await start.evaluate(node => node.matches(':focus-visible')));
    await page.keyboard.press('Enter');
  } else await start.click();
  await first.waitFor();
  assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
  assert.deepEqual(await page.locator('.story-draft-path h3').allTextContents(), ['Mở đầu', 'Phần giữa', 'Kết thúc']);
  await proceed.press('Enter');
  assert.ok(await first.evaluate(node => node === document.activeElement));
  await first.press('Escape');
  await step(page, 'idea');
  await start.press('Enter');
  await first.waitFor();
  assert.equal((await send(context, route)).revision, project.revision, 'Opening or cancelling must not save a draft');
  const input = await first.elementHandle();
  const saved = page.waitForResponse(r => r.request().method() === 'PUT' && r.url().endsWith(route));
  const cdp = await context.newCDPSession(page);
  await cdp.send('Input.imeSetComposition', {text: 'Đ', selectionStart: 1, selectionEnd: 1});
  await cdp.send('Input.insertText', {text: 'Đ'});
  await page.keyboard.insertText('êm');
  assert.deepEqual(await input.evaluate(node => [node === document.activeElement, node.value, node.selectionStart]),
    [true, 'Đêm', 3], 'Keep the same focused input and caret on the first edit');
  const draft = {title: width === 320 ? '' : title, logline: '', sections:
    ['Beginning', 'Middle', 'Ending'].map((name, i) => ({title: name, purpose: '', content: i ? '' : 'Đêm'}))};
  const result = await (await saved).json();
  assert.deepEqual(result.draft, draft);
  assert.equal(result.analysis, null);
  assert.deepEqual(result.answers, []);
  assert.deepEqual(result.plan_generations, []);
  await visit(page, project.id);
  await step(page, 'idea');
  await button(page, 'Tiếp tục viết khung').press('Enter');
  await button(page, 'Sửa mở đầu').press('Enter');
  assert.equal(await first.inputValue(), 'Đêm');
  if (width === 390) {
    await page.route('**' + route, intercepted => intercepted.abort(), {times: 1});
    await first.fill('Bản chưa lưu');
    await proceed.press('Enter');
    await page.locator('#save-error').waitFor();
    assert.equal(await first.inputValue(), 'Bản chưa lưu');
    assert.equal(starts.length, 0);
    await button(page, 'Thử lưu lại').click();
    await page.locator('#save-status').filter({hasText: /^Đã lưu$/}).waitFor();
  }
  await first.fill('Đêm xuống, mẹ đứng đợi.');
  await proceed.press('Enter');
  await button(page, 'Tự thêm cảnh').waitFor();
  const outlined = await send(context, route);
  assert.equal(outlined.draft.sections[0].content, 'Đêm xuống, mẹ đứng đợi.');
  assert.deepEqual(outlined.scene_outline.source.draft, outlined.draft);
  assert.deepEqual(starts, [{revision: outlined.revision - 1, source_version_id: 'current'}]);
  await step(page, 'draft');
  await first.fill('Mẹ quay về.');
  await proceed.press('Enter');
  await button(page, 'Tự thêm cảnh').waitFor();
  await page.getByText('Cần đối chiếu · Cả bản dàn cảnh', {exact: true}).waitFor();
  const reopened = await send(context, route);
  assert.equal(reopened.draft.sections[0].content, 'Mẹ quay về.');
  assert.deepEqual(reopened.scene_outline, outlined.scene_outline);
  assert.equal(starts.length, 1);
  const after = await send(context, '/__test/state');
  for (const key of ['provider_stages', 'review_requests', 'writing_requests', 'image_requests'])
    assert.deepEqual(after[key], before[key]);
  page.off('request', track);
  console.log('PASS manual story plan', width);
}

async function check(context, page, fullDraft) {
  const moment = Boolean(fullDraft);
  let project = await brief(context);
  if (moment) {
    const {revision, title, response_language, constraints, answers, draft} = project;
    project = await send(context, '/api/projects/' + project.id, 'PUT', {
      revision, title, response_language, constraints, answers, draft, idea: 'Một khoảnh khắc. ' + project.idea,
    });
  }
  const route = '/api/projects/' + project.id;
  await send(context, route + '/analyze', 'POST', { revision: project.revision });
  await visit(page, project.id);
  await step(page, 'choices');
  await page.locator('#answer-0').fill('Lá thư vẫn chưa mở.');
  const reader = page.locator('.plan-checkpoint-reader');
  const reopened = await context.newPage();
  reopened.setDefaultTimeout(9000);
  await send(context, '/__test/control', 'POST', { hold_provider_stage: 'evaluation', moment });
  try {
    await button(page, 'Tạo khung truyện').press('Enter');
    await reader.getByText('Đang góp ý', { exact: true }).waitFor();
    await visit(reopened, project.id);
    await step(reopened, 'draft');
    const saved = reopened.getByRole('region', { name: 'Các bản do Firstframe tạo', exact: true });
    await saved.locator(':scope > details > summary').first().click();
    assert.equal(await saved.getByRole('status').filter({ hasText: 'Đang góp ý' }).count(), 1,
      'Opening the saved proposal during review must show that review is still in progress');
    assert.ok(await button(saved, 'Dùng khung này').isDisabled());
  } finally {
    await send(context, '/__test/control', 'POST', { release: true, hold_provider_stage: null });
  }
  await reader.getByText('Góp ý đã lưu', { exact: true }).waitFor();
  const refresh = button(reopened, 'Cập nhật góp ý đã lưu');
  await refresh.press('Enter');
  await reopened.waitForFunction(() => Array.from(document.querySelectorAll('button'))
    .some(button => button.innerText.trim() === 'Dùng khung này' && !button.disabled));
  await step(reopened, 'idea');
  await button(reopened, 'Tự viết khung truyện').click();
  assert.equal(await reopened.locator('#section-0').inputValue(), '');
  await reopened.locator('.working-draft .version-history summary').first().click();
  assert.ok(await button(reopened, 'Dùng khung này').isEnabled());
  await reopened.close();
  const before = await send(context, route);
  assert.equal(before.draft, null, 'The first AI plan must remain separate until the author accepts it');
  const candidate = before.plan_generations.at(-1);
  assert.equal(candidate.draft.sections.length, moment ? 3 : 10);
  assert.equal(candidate.applied_revision, null);
  assert.equal(candidate.context.clarifications[0].answer, "Lá thư vẫn chưa mở.");
  assert.ok(before.applicable_plan_ids.includes(candidate.id));
  await reader.getByText('Lá thư vẫn chưa mở.', { exact: true }).waitFor();
  await reader.getByText('Bạn đã quyết', { exact: true }).waitFor();
  await reader.getByText('Để Firstframe đề xuất', { exact: true }).waitFor();
  await page.reload();
  await step(page, 'draft');
  await page.locator('summary').filter({ hasText: candidate.draft.title + ' · Bản đề xuất' }).first().click();
  await button(page, 'Dùng khung này').press('Enter');
  await page.locator('.working-draft').waitFor();
  const accepted = await send(context, route);
  assert.equal(accepted.draft.title, candidate.draft.title);
  assert.equal(accepted.answers[0], 'Lá thư vẫn chưa mở.');
  assert.notEqual(accepted.plan_generations.at(-1).applied_revision, null);
  assert.deepEqual(accepted.draft, candidate.draft);
  await verifyCards(page, accepted.draft);
  if (moment) {
    const {revision, title, idea, response_language, constraints, answers} = accepted;
    const source = {title, idea, response_language, constraints, answers};
    const full = await send(context, route, 'PUT', {...source, revision, draft: fullDraft});
    await verifyCards(page, fullDraft);
    const old = full.versions.find(v => v.draft?.title === accepted.draft.title);
    const restored = await send(context, route, 'PUT', {...source, revision: full.revision,
      draft: accepted.draft, restore_draft_id: old.id});
    assert.deepEqual(restored.draft, candidate.draft);
    await verifyCards(page, restored.draft);
  }
  return accepted.draft;
}

async function verifyCards(page, draft) {
  await page.reload();
  await step(page, 'draft');
  for (const title of ['Beginning', 'Middle', 'Ending']) {
    const index = draft.sections.findIndex(s => s.title === title);
    const card = page.locator('.working-draft [data-card-id="section-' + index + '"]');
    await card.waitFor({state: 'attached'});
    const visible = (await card.locator('.story-field-value').first().textContent()).trim();
    assert.ok(visible && draft.sections[index].content.includes(visible));
  }
}

async function checkBlockedFeedback(context, page) {
  const project = await brief(context);
  const route = '/api/projects/' + project.id;
  await send(context, route + '/analyze', 'POST', {revision: project.revision});
  await visit(page, project.id);
  await step(page, 'choices');
  const reason = /mọi lựa chọn của bạn/;
  await send(context, '/__test/control', 'POST', {unsafe_suggestion: true});
  try {
    await button(page, 'Tạo khung truyện').press('Enter');
    const reader = page.locator('.plan-checkpoint-reader');
    await reader.getByRole('status').filter({hasText: reason}).waitFor();
    const saved = await send(context, route);
    const generation = saved.plan_generations.at(-1);
    assert.equal(generation.critic_error_code, 'unsafe_suggestion');
    assert.equal(saved.draft, null);
    assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
    await page.reload();
    await step(page, 'draft');
    const history = page.locator('.version-history details').filter({hasText: generation.draft.title}).first();
    await history.locator('summary').first().press('Enter');
    await history.locator('.form-message').filter({hasText: reason}).waitFor();
    await button(history, 'Dùng khung này').press('Enter');
    await page.locator('.working-draft').waitFor();
    await page.locator('[data-tour-review]').focus();
    const before = await send(context, route);
    assert.deepEqual(before.draft, generation.draft);
    await page.evaluate(() => new Promise(resolve => requestAnimationFrame(resolve)));
    assert.equal(await page.locator('[data-tour-review]:focus').count(), 1);
    await page.keyboard.press('Enter');
    await page.locator('#workspace-error').filter({hasText: reason}).waitFor();
    assert.deepEqual(await send(context, route), before);
    assert.ok(!(await page.locator('body').innerText()).includes('private rejected suggestion'));
  } finally {
    await send(context, '/__test/control', 'POST', {unsafe_suggestion: false});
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
        await checkManual(context, page, width);
        const fullDraft = await check(context, page);
        try {
          await check(context, page, fullDraft);
        } finally {
          await send(context, '/__test/control', 'POST', {moment: false});
        }
        await checkBlockedFeedback(context, page);
        console.log(`PASS ${width}×900 first-story-plan-adoption`);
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
