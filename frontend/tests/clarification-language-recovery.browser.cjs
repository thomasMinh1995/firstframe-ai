const assert = require('node:assert/strict');
const { chromium } = require('playwright');

const app = 'http://127.0.0.1:3034';
const api = 'http://127.0.0.1:8034';
const idea = 'Hương đứng trước bến xe sắp đóng, tay siết lá thư của mẹ. Thay vì lên xe, cô quyết định quay lại để ngồi cạnh mẹ dưới mái hiên.';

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
        const recover = page.locator('.save-toolbar').getByRole('button', { name: 'Chọn ngôn ngữ đầu ra', exact: true });
        assert.equal(await recover.count(), 1, 'A language selection error must offer direct recovery');
        await recover.press('Enter');
        await page.waitForFunction(() => {
          const choice = document.querySelector('#response-language');
          if (choice !== document.activeElement || !choice.closest('details')?.open) return false;
          const rect = choice.getBoundingClientRect();
          return document.elementFromPoint(rect.left + rect.width / 2, rect.top + rect.height / 2) === choice;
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
        console.log(`PASS ${width}×900 language recovery keeps the idea and waits for the author to retry`);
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
