const assert = require('node:assert/strict');
const { chromium } = require('playwright');

const app = 'http://127.0.0.1:3034';
const api = 'http://127.0.0.1:8034';
// The accented version is now recognized. Keep recovery coverage with ambiguous input.
const idea = 'Huong dung truoc ben xe sap dong, tay siet la thu cua me. Thay vi len xe, co quyet dinh quay lai de ngoi canh me duoi mai hien.';
const clearIdea = 'Mẹ nhắc muốn ăn vải đầu mùa. Huy đạp xe đi mua, nhưng mua nhiều quá. Hai túi vải cứ nghiêng sang hai bên. Cậu dừng lại, buộc lại, rồi kiên nhẫn đưa món quà về nhà.';

async function checkClearBrief(context, page) {
  const created = await context.request.post(api + '/api/projects');
  assert.ok(created.ok(), await created.text());
  const { id } = await created.json();
  const prefix = '/api/projects/' + id + '/';
  const posts = async () => (await (await context.request.get(api + '/__test/state')).json())
    .calls.filter(c => c.method === 'POST' && c.path.startsWith(prefix)).map(c => c.path.slice(prefix.length));
  const setSummary = async value => {
    const response = await context.request.post(api + '/__test/control', { data: { clear_brief_summary: value } });
    assert.ok(response.ok(), await response.text());
  };
  await page.goto(app + '/workspace?project=' + id);
  await page.waitForFunction(id => document.querySelector('#project-picker')?.value === id, id);
  assert.equal(await page.locator('#response-language').inputValue(), 'auto');
  await page.locator('#idea').fill(clearIdea);
  await page.keyboard.press('Tab');
  const manual = page.getByRole('button', {name: 'Tự viết khung truyện', exact: true});
  assert.ok(await manual.evaluate(node => node.matches(':focus-visible')));
  assert.deepEqual(await posts(), [], 'Tabbing through the manual option must not call AI');
  await page.keyboard.press('Tab');
  assert.equal(await page.locator('[data-tour-action="analyze"]:focus-visible').count(), 1);
  await setSummary(clearIdea);
  try {
    await page.keyboard.press('Enter');
    await page.locator('#understanding-title:focus').waitFor();
  } finally {
    await setSummary(null);
  }
  const next = page.locator('.workspace-next');
  assert.equal(await next.locator('p').textContent(), 'Ý tưởng đã đủ rõ để tạo khung truyện.');
  assert.equal(await page.locator('#clarification-complete [role=status]').textContent(), 'Đã đủ thông tin để tiếp tục.');
  assert.equal(await page.locator('.clarification-thread').count(), 0);
  assert.equal(await page.locator('#idea').inputValue(), clearIdea);
  await next.getByRole('button', { name: 'Đến phần tạo khung truyện' }).press('Enter');
  await page.locator('#clarification-complete:focus').waitFor();
  await page.keyboard.press('Tab');
  await page.locator('[data-tour-action="plan"]:focus-visible').waitFor();
  assert.deepEqual(await posts(), ['clarify/stream']);
  assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
  const notice = page.locator('.workspace-content > .operation-status');
  assert.equal(await notice.count(), 0, 'First clarification must not refer to previous choices');
  await setSummary(clearIdea);
  try {
    await page.getByRole('button', { name: 'Làm rõ thêm nếu cần' }).press('Enter');
    await notice.waitFor();
    assert.equal(await notice.textContent(), 'Không có câu hỏi mới.');
    assert.deepEqual(await posts(), ['clarify/stream', 'clarify/stream']);
  } finally {
    await setSummary(null);
  }
}

async function checkClarificationLanguageRecovery() {
  const browser = await chromium.launch({ channel: 'chrome', headless: true });
  try {
    for (const width of [320, 390, 1440]) {
      const context = await browser.newContext({ viewport: { width, height: 900 }, isMobile: width < 761, hasTouch: width < 761, reducedMotion: 'reduce' });
      try {
        await context.addInitScript(() => localStorage.setItem('firstframe:onboarding', JSON.stringify({
          version: 1, status: 'dismissed', stepId: 'save', projectId: null,
        })));
        const created = await context.request.post(api + '/api/projects');
        assert.ok(created.ok(), await created.text());
        const { id } = await created.json();
        const page = await context.newPage();
        page.setDefaultTimeout(8000);
        await page.goto(app + '/?project=' + id);
        await page.waitForFunction(id => document.querySelector('#project-picker')?.value === id && document.querySelector('.project-fields:not([inert])'), id);
        const analyze = page.locator('[data-tour-action="analyze"]');
        await page.locator('#idea').fill(idea);
        await analyze.press('Enter');
        const error = page.locator('.save-toolbar').getByRole('alert').filter({ hasText: 'Chưa xác định chắc chắn ngôn ngữ' });
        await error.waitFor();
        const recover = page.locator('.save-toolbar').getByRole('button', { name: await page.locator('#ui-language').count() ? 'Chọn ngôn ngữ sáng tác' : 'Chọn ngôn ngữ đầu ra', exact: true });
        assert.equal(await recover.count(), 1, 'A language selection error must offer direct recovery');
        await recover.press('Enter');
        await page.waitForFunction(() => {
          const choice = document.querySelector('#response-language');
          if (choice !== document.activeElement || !choice.closest('details')?.open) return false;
          const rect = choice.getBoundingClientRect();
          return [rect.top + 4, rect.top + rect.height / 2, rect.bottom - 4].every(y =>
            document.elementFromPoint(rect.left + rect.width / 2, y) === choice);
        });
        assert.equal(await page.locator('#idea').inputValue(), idea);
        const calls = async () => (await (await context.request.get(api + '/__test/state')).json())
          .calls.filter(call => call.method === 'POST' && call.path === '/api/projects/' + id + '/clarify/stream').length;
        assert.equal(await calls(), 1, 'Opening recovery must not send a second request');
        await page.locator('#response-language').selectOption('vi');
        assert.equal(await calls(), 1, 'Choosing a language leaves the next request to the author');
        await analyze.press('Enter');
        await page.locator('.clarification-conversation').waitFor();
        assert.equal(await calls(), 2);
        assert.equal(await page.locator('#idea').inputValue(), idea);
        assert.equal(await page.locator('.workspace-next p').textContent(), 'Trả lời hoặc để mở câu hỏi trước khi tạo khung truyện.');
        await checkClearBrief(context, page);
        console.log(`PASS ${width}×900 recovery, automatic Vietnamese, no questions and keyboard navigation without generation`);
      } finally {
        await context.close();
      }
    }
  } finally {
    await browser.close();
  }
}

module.exports = { checkClarificationLanguageRecovery };
if (require.main === module) checkClarificationLanguageRecovery().catch(error => {
  console.error(error);
  process.exitCode = 1;
});
