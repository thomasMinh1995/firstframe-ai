const assert = require('node:assert/strict');
const { chromium } = require('playwright');
const { test } = require('node:test');
const { setup, project, analysis, draft, fullProject } = require('./onboarding.browser.cjs');

const titles = ['Dự án mới', 'Chất liệu', 'Làm rõ', 'Story plan', 'Dàn cảnh', 'Viết & sửa', 'Lưu'];

async function check(browser, width) {
  const { page, mock, close } = await setup(browser, {
    projects: [fullProject('p1')], viewport: {width, height: 900},
  });
  const data = structuredClone(mock.projects);
  const requests = structuredClone(mock.calls);
  const dialog = page.getByRole('dialog');
  const click = name => dialog.getByRole('button', {name, exact: true}).click();
  await page.getByRole('button', {name: 'Hướng dẫn sử dụng', exact: true}).click();
  await page.getByRole('button', {name: 'Xem tour 7 bước'}).click();
  for (const [i, title] of titles.entries()) {
    await dialog.getByText(`Bước ${i + 1}/7`, {exact: true}).waitFor();
    assert.equal(await dialog.getByRole('heading').innerText(), title);
    if (i === 2) {
      const instructions = dialog.getByRole('list', {name: 'Cách thực hiện'});
      assert.match(await instructions.innerText(), /Chọn Tạo đề xuất khung truyện/);
    }
    if (i < titles.length - 1) await click('Tiếp');
  }
  await click('Khám phá đề xuất và lịch sử');
  await page.waitForFunction(() => document.activeElement?.matches('.workspace-library > summary'));
  await page.getByRole('button', {name: 'Tiếp tục hướng dẫn', exact: true}).click();
  await click('Hoàn tất hướng dẫn');
  await page.waitForFunction(() => document.activeElement?.id === 'save-status');
  const stored = await page.evaluate(() => JSON.parse(localStorage.getItem('firstframe:onboarding:v2')));
  assert.equal(stored.status, 'completed');
  assert.deepEqual(mock.projects, data);
  assert.deepEqual(mock.calls, requests, 'tour navigation must not save or request AI');
  await close();
  console.log(`PASS seven-step onboarding at ${width}px`);
}

async function checkClarificationPractice(browser, width) {
  const {page, mock, close} = await setup(browser, {
    viewport: {width, height: 900},
    mock: {clarifyQuestions: ['Ai xuất hiện?', 'Câu chuyện kết thúc thế nào?']},
  });
  try {
    const button = name => page.getByRole('button', {name, exact: true});
    const dialog = page.getByRole('dialog');
    const practice = () => dialog.getByRole('button', {name: 'Thực hành', exact: true}).click();
    const resume = () => button('Tiếp tục hướng dẫn');
    const planCalls = () => mock.calls.filter(call => call.method === 'POST' && call.pathname.endsWith('/plan/stream'));

    await button('Bắt đầu hướng dẫn').click();
    await button('Xem tour 7 bước').click();
    await practice();
    const progress = page.getByRole('region', {name: 'Tiến độ hướng dẫn'});
    assert.match(await progress.innerText(), /Dự án mới/);
    await page.locator('[data-tour="new-project"]').click();
    await resume().click();
    await practice();
    assert.match(await progress.innerText(), /[Nn]hập|[Vv]iết/);
    await page.locator('#idea').fill('Một người thợ sửa xe gặp lại người bạn cũ.');
    assert.ok(await resume().isDisabled());
    assert.match(await progress.innerText(), /Cùng làm rõ ý tưởng/);
    await button('Cùng làm rõ ý tưởng').click();
    await resume().click();

    await dialog.getByText('Bước 3/7', {exact: true}).waitFor();
    const instructions = dialog.getByRole('list', {name: 'Cách thực hiện'});
    assert.match(await instructions.innerText(), /Bỏ trống để Firstframe đề xuất/);
    assert.match(await instructions.innerText(), /Chọn Tạo khung truyện/);
    await practice();
    await page.waitForFunction(() => document.activeElement?.id === 'answer-0');
    await page.locator('#answer-0').fill('Người thợ sửa xe và bạn cũ.');
    assert.equal(await page.locator('#answer-1').inputValue(), '');
    assert.ok(await resume().isDisabled());
    assert.match(await progress.innerText(), /Tạo khung truyện/);
    assert.equal(planCalls().length, 0, 'practice and typing must not create a story plan');

    const candidate = { ...draft(), title: 'Khung đầu tay' };
    mock.planPatch = {
      draft: null, applicable_plan_ids: ['tour-plan'],
      plan_generations: [{ id: 'tour-plan', created_at: '2026-12-08T00:00:00Z',
        source_revision: mock.projects[0].revision, source_content: 'verified by backend',
        applied_revision: null, critic_status: 'reviewed', feedback: null, feedback_source: null,
        draft: candidate, context: { idea: 'Một người thợ sửa xe gặp lại người bạn cũ.', constraints: [],
          clarifications: [], pending_questions: [] } }],
    };
    await button('Tạo khung truyện').click();
    await page.getByText('Khung đầu tay · Bản đề xuất', {exact: false}).waitFor({state: 'attached'});
    assert.equal(mock.projects[0].draft, null);
    await resume().click();
    await dialog.getByText('Bước 4/7', {exact: true}).waitFor();
    assert.match(await dialog.innerText(), /Dùng khung này/);
    await practice();
    await page.waitForFunction(() => document.activeElement?.id === 'workspace-draft');
    assert.ok(await resume().isDisabled(), 'the author must choose before continuing to scene outline');
    assert.equal(mock.calls.filter(c => c.pathname.endsWith('/accept')).length, 0);
    await page.locator('summary').filter({hasText: 'Khung đầu tay · Bản đề xuất'}).click();
    await button('Dùng khung này').click();
    await page.locator('.working-draft').waitFor();
    await resume().click();
    await dialog.getByText('Bước 5/7', {exact: true}).waitFor();
    assert.deepEqual(mock.projects[0].draft, candidate);
    assert.equal(mock.calls.filter(c => c.pathname.endsWith('/accept')).length, 1);
    assert.equal(planCalls().length, 1);
    assert.deepEqual(mock.projects[0].answers, ['Người thợ sửa xe và bạn cũ.', '']);
    console.log(`PASS seven-step clarification practice at ${width}px`);
  } finally {
    await close();
  }
}

const fruit = { ...project('fruit'), title: 'Vải đầu mùa', idea: 'Mẹ nhắc muốn ăn vải đầu mùa. Huy đạp xe đi mua.' };
const partial = {
  id: 'run', project_id: fruit.id, status: 'partial', step: 'plan', source_revision: 0,
  candidate_revision: 1, completed_scenes: 0, total_scenes: 0, sending: false, cancel_requested: false,
  error: null, review_error: null, adopted_revision: null,
};

async function waitForStep(page, number) {
  const dialog = page.getByRole('dialog');
  await dialog.getByText(`Bước ${number}/7`, {exact: true}).waitFor();
  await dialog.locator('#tour-title:focus').waitFor();
  assert.equal(await dialog.getByRole('heading').innerText(), titles[number - 1]);
}

async function tabAndActivate(page, name) {
  const dialog = page.getByRole('dialog');
  const target = dialog.getByRole('button', {name, exact: true});
  const stops = await dialog.locator('button:enabled').count();
  for (let i = 0; i < stops; i++) {
    await page.keyboard.press('Tab');
    if (await target.evaluate(el => el.matches(':focus-visible'))) {
      await page.keyboard.press('Enter');
      return;
    }
  }
  assert.fail(`Tab did not reach ${name}`);
}

async function checkIdea(browser, data, label, draftRun) {
  const {page, close, mock} = await setup(browser, {projects: [data], mock: {draftRun}});
  try {
    const button = name => page.getByRole('button', {name, exact: true});
    await button(label).waitFor();
    await button('Hướng dẫn sử dụng').press('Enter');
    await button('Xem tour 7 bước').press('Enter');
    await waitForStep(page, 1);
    await tabAndActivate(page, 'Tiếp');
    await waitForStep(page, 2);
    const text = await page.getByRole('dialog').innerText();
    assert.ok(text.includes(label), `Missing "${label}" in ${text}`);
    assert.doesNotMatch(text, /Cùng làm rõ ý tưởng/);
    await tabAndActivate(page, 'Thực hành');
    const resume = button('Tiếp tục hướng dẫn');
    if (draftRun && !data.analysis) {
      assert.ok(await resume.isDisabled());
      assert.ok((await page.locator('.tour-notice').innerText()).includes(label));
      await page.waitForFunction(() => document.activeElement?.matches('[data-tour-action="analyze"]'));
    } else {
      await page.locator('#idea:focus').waitFor();
      assert.ok(await resume.isEnabled());
      await resume.press('Enter');
      await waitForStep(page, 3);
    }
    assert.deepEqual(mock.projects, [data]);
    assert.ok(mock.calls.every(c => c.method === 'GET'));
  } finally { await close(); }
}

async function checkWaiting(browser) {
  const {page, mock, close} = await setup(browser, {projects: [{...fruit, analysis: analysis()}]});
  try {
    const button = name => page.getByRole('button', {name, exact: true});
    for (const name of ['Hướng dẫn sử dụng', 'Xem tour 7 bước', 'Tiếp', 'Tiếp', 'Thực hành']) await button(name).click();
    const notice = page.locator('.tour-notice [role=status]');
    const resume = button('Tiếp tục hướng dẫn');
    assert.ok(await resume.isDisabled());
    assert.match(await notice.innerText(), /Tạo khung truyện/);
    assert.ok(await notice.getAttribute('id'));
    assert.equal(await resume.getAttribute('aria-describedby'), await notice.getAttribute('id'));
    await page.reload();
    await page.locator('.tour-notice button:enabled:not(.secondary)').waitFor();
    assert.match(await notice.innerText(), /xem lại.*Làm rõ/i);
    await resume.press('Enter');
    await page.getByText('Bước 3/7').waitFor();
    assert.equal(await button('Tiếp').count(), 0);
    assert.ok(mock.calls.every(c => c.method === 'GET'));
  } finally { await close(); }
}

async function checkRetry(browser, step) {
  const data = step === 2 ? fruit : {...fruit, analysis: analysis()};
  const action = step === 2 ? 'Cùng làm rõ ý tưởng' : 'Tạo khung truyện';
  let release;
  const hold = new Promise(resolve => { release = resolve; });
  const {page, mock, close} = await setup(browser, {
    projects: [data], viewport: {width: 390, height: 844}, mock: {failAI: true, hold},
  });
  try {
    const button = name => page.getByRole('button', {name, exact: true});
    const resume = button('Tiếp tục hướng dẫn');
    const notice = page.locator('.tour-notice [role=status]');
    await button('Hướng dẫn sử dụng').click();
    await button('Xem tour 7 bước').click();
    for (let n = 1; n < step; n++) await button('Tiếp').click();
    await button('Thực hành').click();
    await page.locator(step === 2 ? '#idea:focus' : '#clarification-complete:focus').waitFor();
    assert.ok(mock.calls.every(c => c.method === 'GET'));
    const pending = page.waitForRequest(r => r.method() === 'POST' && r.url().includes('/api/projects/'));
    await button(action).click();
    await pending;
    assert.match(await notice.innerText(), step === 2 ? /Đang xử lý/ : /Đang tạo khung truyện/);
    assert.ok(await resume.isDisabled());
    release();
    await notice.filter({hasText: /xem lại/i}).waitFor();
    assert.deepEqual(mock.projects, [data]);
    await resume.click();
    await waitForStep(page, step);
    assert.equal(await button('Tiếp').count(), 0);
    assert.equal(mock.calls.filter(c => c.method === 'POST').length, 1);
    mock.failAI = false;
    await button('Thực hành').click();
    await button(action).click();
    await notice.filter({hasText: /sang bước/}).waitFor();
    await resume.click();
    await waitForStep(page, step + 1);
    assert.equal(mock.calls.filter(c => c.method === 'POST').length, 2);
  } finally { release(); await close(); }
}

async function checkSave(browser, width, height, wideLabel = false) {
  const {page, close, mock} = await setup(browser, {projects: [fullProject('fruit')], viewport: {width, height}});
  try {
    if (wideLabel) await page.addStyleTag({content: '.project-switcher > summary { letter-spacing: .12em; }'});
    const button = name => page.getByRole('button', {name, exact: true});
    await button('Hướng dẫn sử dụng').press('Enter');
    await button('Xem tour 7 bước').press('Enter');
    await waitForStep(page, 1);
    assert.ok(await page.locator('.project-switcher[open]').count());
    for (let n = 2; n <= 7; n++) {
      await tabAndActivate(page, 'Tiếp');
      await waitForStep(page, n);
    }
    const spotlight = page.locator('.tour-spotlight');
    await spotlight.waitFor();
    const card = await page.locator('.tour-card').boundingBox();
    assert.ok(await spotlight.isVisible(), 'Step 7 must highlight the save controls');
    const light = await spotlight.boundingBox();
    const heading = await page.locator('#tour-title').boundingBox();
    assert.ok(heading.y >= card.y && heading.y + heading.height <= card.y + card.height, 'Keep the title visible after scrolling step 6');
    assert.equal(await page.locator('.project-switcher[open]').count(), 0);
    for (const selector of ['#save-status', '.save-more > summary']) {
      const r = await page.locator(selector).boundingBox();
      assert.ok(r.x >= 0 && r.y >= 0 && r.x + r.width <= width && r.y + r.height <= height);
      assert.ok(r.x >= light.x && r.y >= light.y && r.x + r.width <= light.x + light.width && r.y + r.height <= light.y + light.height);
      assert.ok(r.y + r.height <= card.y || r.y >= card.y + card.height || r.x + r.width <= card.x || r.x >= card.x + card.width);
    }
    await tabAndActivate(page, 'Hoàn tất hướng dẫn');
    await page.waitForFunction(() => document.activeElement?.id === 'save-status');
    assert.ok(mock.calls.every(c => c.method === 'GET'));
  } finally { await close(); }
}

test('Tour 7 bước', async t => {
  const browser = await chromium.launch({channel: 'chrome', headless: true});
  try {
    await t.test('Đã làm rõ', () => checkIdea(browser, {...fruit, analysis: analysis()}, 'Xem lại phần Làm rõ'));
    await t.test('Có câu hỏi', () => checkIdea(browser, {...fruit, analysis: {...analysis(), missing_information: ['Huy đi đâu?']}}, 'Xem các lựa chọn ở Làm rõ'));
    await t.test('Lượt dở', () => checkIdea(browser, fruit, 'Xem lượt tạo chưa hoàn tất', partial));
    await t.test('Lượt dở sau khi làm rõ', () => checkIdea(browser, {...fruit, analysis: analysis()}, 'Mở lượt tự động đang có', partial));
    await t.test('Chờ tạo khung và tải lại', () => checkWaiting(browser));
    for (const step of [2, 3]) await t.test(`Chờ, lỗi và thử lại ở bước ${step}`, () => checkRetry(browser, step));
    for (const [w,h] of [[1470,780], [390,844], [320,640], [320,260]]) {
      await t.test(`Thanh lưu ${w}×${h}`, () => checkSave(browser, w, h));
    }
    await t.test('Thanh lưu xuống dòng ở 320×260', () => checkSave(browser, 320, 260, true));
    for (const width of [320, 390, 1280, 1440]) {
      await t.test(`Đủ 7 bước ${width}`, () => check(browser, width));
      await t.test(`Thực hành ${width}`, () => checkClarificationPractice(browser, width));
    }
  } finally {
    await browser.close();
  }
});
