const assert = require('node:assert/strict');
const { chromium } = require('playwright');
const { setup, draft, fullProject } = require('./onboarding.browser.cjs');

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
    await page.locator('[data-tour="new-project"]').click();
    await resume().click();
    await practice();
    await page.locator('#idea').fill('Một người thợ sửa xe gặp lại người bạn cũ.');
    assert.ok(await resume().isDisabled());
    await button('Cùng làm rõ ý tưởng').click();
    await resume().click();

    await dialog.getByText('Bước 3/7', {exact: true}).waitFor();
    const instructions = dialog.getByRole('list', {name: 'Cách thực hiện'});
    assert.match(await instructions.innerText(), /Bỏ trống để AI đề xuất/);
    assert.match(await instructions.innerText(), /Chọn Tạo khung truyện/);
    await practice();
    await page.waitForFunction(() => document.activeElement?.id === 'answer-0');
    await page.locator('#answer-0').fill('Người thợ sửa xe và bạn cũ.');
    assert.equal(await page.locator('#answer-1').inputValue(), '');
    assert.ok(await resume().isDisabled());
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

(async () => {
  const browser = await chromium.launch({channel: 'chrome', headless: true});
  try {
    for (const width of [320, 390, 1280, 1440]) {
      await check(browser, width);
      await checkClarificationPractice(browser, width);
    }
  } finally {
    await browser.close();
  }
})().catch(error => { console.error(error); process.exitCode = 1; });
