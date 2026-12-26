const assert = require('node:assert/strict');
const { setup, project } = require('./onboarding.browser.cjs');

const fruit = { ...project('fruit'), title: 'Vải đầu mùa', idea: 'Mẹ nhắc muốn ăn vải đầu mùa. Huy đạp xe đi mua.' };
const partial = {
  id: 'run', project_id: fruit.id, status: 'partial', step: 'plan', source_revision: 0,
  candidate_revision: 1, completed_scenes: 0, total_scenes: 0, sending: false, cancel_requested: false,
  error: null, review_error: null, adopted_revision: null,
};

async function assertUncovered(locator, name) {
  const box = await locator.evaluate(el => {
    const {left, right, top, bottom} = el.getBoundingClientRect();
    const clear = [top + 3, (top + bottom) / 2, bottom - 3].every(y =>
      [0.1, 0.3, 0.5, 0.7, 0.9].every(x => el.contains(document.elementFromPoint(left + (right - left) * x, y))));
    return {top, bottom, visible: clear && left >= 0 && top >= 0 && right <= innerWidth && bottom <= innerHeight};
  });
  assert.ok(box.visible, name + ' bị che hoặc ngoài màn hình ' + JSON.stringify(box));
}

async function checkOpenRun(browser, width, height, {en = false, direct = false, rotate = false, mobile = false} = {}) {
  const {page, mock, close} = await setup(browser, {
    projects: [fruit], viewport: {width, height}, mobile, mock: {draftRun: partial},
  });
  let release;
  const pending = new Promise(resolve => { release = resolve; });
  try {
    const button = name => page.getByRole('button', {name, exact: true});
    const action = page.locator('[data-tour-action="analyze"]');
    await page.locator('#draft-run .draft-run-picker').waitFor({state: 'attached'});
    if (en) await page.locator('#ui-language').selectOption('en');
    await button(en ? 'View unfinished run' : 'Xem lượt tạo chưa hoàn tất').waitFor();
    if (direct) {
      const picker = page.locator('.project-switcher[open] > summary');
      if (await picker.isVisible()) await picker.press('Enter');
    } else {
      await page.locator('#tour-help').press('Space');
      await button(en ? 'Take the 7-step tour' : 'Xem tour 7 bước').press('Enter');
      await page.locator('#tour-title:focus').waitFor();
      await button(en ? 'Next' : 'Tiếp').press('Enter');
      await page.getByText(en ? 'Step 2/7' : 'Bước 2/7', {exact: true}).waitFor();
      await page.locator('#tour-title:focus').waitFor();
      await button(en ? 'Practice' : 'Thực hành').press('Enter');
      await page.locator('[data-tour-action="analyze"]:focus').waitFor();
    }
    // Hold the detail GET so even a cached run exposes its loading announcement.
    const path = '/api/projects/fruit/draft-runs/run';
    assert.ok(!mock.calls.some(c => c.pathname === path), 'Do not load details before opening the draft stage');
    await page.route('**' + path, async route => { await pending; await route.fallback(); });
    const request = page.waitForRequest(r => r.method() === 'GET' && r.url().endsWith(path));
    if (mobile) await action.tap();
    else if (direct) await action.click();
    else await page.keyboard.press('Enter');
    await request;
    const status = page.locator('.operation-status[role=status]');
    await status.waitFor();
    const loading = await status.innerText();
    const resume = button(en ? 'Resume tour' : 'Tiếp tục hướng dẫn');
    if (!direct) assert.ok(await resume.isDisabled());
    const pendingMessage = !direct && await page.locator('#tour-progress').innerText();
    release();
    await page.locator('#draft-run:focus').waitFor();
    await page.locator('#draft-run .draft-run-status').waitFor();
    const settle = () => page.evaluate(() => new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve))));
    await settle();
    // Measure before any Playwright action can scroll the controls back into view.
    const heading = page.locator('#draft-run > h2');
    await assertUncovered(heading, en ? 'Create draft' : 'Tạo bản nháp');
    assert.equal(await page.locator('.draft-run-picker select').inputValue(), partial.id);
    if (direct) {
      assert.equal(await page.locator('#tour-progress').count(), 0);
    } else {
      const progress = page.locator('#tour-progress');
      await assertUncovered(progress, 'Lời nhắc sau khi mở');
      await assertUncovered(resume, 'Tiếp tục hướng dẫn sau khi mở');
      assert.ok(await resume.isEnabled());
      assert.match(await progress.innerText(), en ? /Story idea/ : /Chất liệu/);
      if (rotate) {
        await page.setViewportSize({width: height, height: width});
        await settle();
        await assertUncovered(heading, 'Tiêu đề sau khi xoay sang dọc');
        await assertUncovered(progress, 'Lời nhắc sau khi xoay');
        await assertUncovered(resume, 'Tiếp tục sau khi xoay');
        assert.equal(await page.locator('#draft-run:focus').count(), 1);
        assert.equal(await page.locator('.draft-run-picker select').inputValue(), partial.id);
      }
      if (rotate && !mobile) {
        // Once the reader has moved, rotating back must not pull them to the run.
        await page.keyboard.press('Home');
        await page.waitForFunction(() => window.scrollY === 0);
        await page.setViewportSize({width, height});
        await settle();
        assert.equal(await page.evaluate(() => window.scrollY), 0);
      }
      if (mobile) await resume.tap();
      else await resume.click();
      const dialog = page.getByRole('dialog');
      await dialog.getByText(en ? 'Step 2/7' : 'Bước 2/7', {exact: true}).waitFor();
      await dialog.locator('#tour-title:focus').waitFor();
      assert.equal(await dialog.getByRole('heading').innerText(), en ? 'Story idea' : 'Chất liệu');
      await page.keyboard.press('Escape');
      await dialog.waitFor({state: 'hidden'});
      assert.equal(await page.locator('#tour-progress').count(), 0);
    }
    assert.equal(loading, en ? 'Opening saved draft run…' : 'Đang mở lượt nháp đã lưu…');
    if (!direct) assert.equal(pendingMessage, loading);
    assert.deepEqual(mock.projects, [fruit]);
    assert.ok(mock.calls.every(c => c.method === 'GET'));
  } finally { release(); await close(); }
}

module.exports = { fruit, partial, assertUncovered, checkOpenRun };
