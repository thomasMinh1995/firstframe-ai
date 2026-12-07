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
  const navigation = await openWorkspaceNavigation(page);
  await navigation.locator('button[aria-controls="workspace-' + id + '"]').press('Enter');
  await page.waitForFunction(id => document.querySelector('.story-workspace')?.dataset.desktopStage === 'workspace-' + id, id);
}

async function check(context, page) {
  const project = await brief(context);
  const route = '/api/projects/' + project.id;
  await send(context, route + '/analyze', 'POST', { revision: project.revision });
  await visit(page, project.id);
  await step(page, 'choices');
  await page.locator('#answer-0').fill('Lá thư vẫn chưa mở.');
  await button(page, 'Tạo khung truyện').press('Enter');
  const reader = page.locator('.plan-checkpoint-reader');
  await reader.getByText('Góp ý đã lưu', { exact: true }).waitFor();
  const before = await send(context, route);
  assert.equal(before.draft, null, 'The first AI plan must remain separate until the author accepts it');
  const candidate = before.plan_generations.at(-1);
  assert.equal(candidate.applied_revision, null);
  assert.equal(candidate.context.clarifications[0].answer, "Lá thư vẫn chưa mở.");
  assert.ok(before.applicable_plan_ids.includes(candidate.id));
  await reader.getByText('Lá thư vẫn chưa mở.', { exact: true }).waitFor();
  await reader.getByText('Bạn đã quyết', { exact: true }).waitFor();
  await reader.getByText('AI được đề xuất', { exact: true }).waitFor();
  await page.reload();
  await step(page, 'draft');
  await page.locator('summary').filter({ hasText: candidate.draft.title + ' · Bản đề xuất' }).first().click();
  await button(page, 'Dùng khung này').press('Enter');
  await page.locator('.working-draft').waitFor();
  const accepted = await send(context, route);
  assert.equal(accepted.draft.title, candidate.draft.title);
  assert.equal(accepted.answers[0], 'Lá thư vẫn chưa mở.');
  assert.notEqual(accepted.plan_generations.at(-1).applied_revision, null);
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
