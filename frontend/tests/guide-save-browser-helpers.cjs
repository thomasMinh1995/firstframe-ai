const assert = require('node:assert/strict');
const { setup, fullProject, analysis } = require('./onboarding.browser.cjs');
const { fruit, assertUncovered } = require('./guide-draft-run-browser-helpers.cjs');

const story = require('../../docs/evaluations/m3-scene-review-qwen7b-2026-10-27/inputs.json')[0].project;

async function atSave(browser, width, height, en, data, check, mobile = width <= 390) {
  const {page, mock, close} = await setup(browser, {
    projects: [data], viewport: {width, height}, mobile,
  });
  try {
    if (en) await page.locator('#ui-language').selectOption('en');
    const button = name => page.getByRole('button', {name, exact: true});
    await page.locator('#tour-help').press('Space');
    await button(en ? 'Take the 7-step tour' : 'Xem tour 7 bước').press('Enter');
    for (let step = 1; step <= 7; step++) {
      await page.getByRole('dialog').getByText(`${en ? 'Step' : 'Bước'} ${step}/7`, {exact: true}).waitFor();
      await page.locator('#tour-title:focus').waitFor();
      if (step < 7) await button(en ? 'Next' : 'Tiếp').press('Enter');
    }
    await check(page, button);
    assert.deepEqual(mock.projects, [data]);
    assert.ok(mock.calls.every(call => call.method === 'GET'));
  } finally { await close(); }
}

// Measure after layout, before any locator action can scroll the control into view.
async function settle(page) {
  await page.evaluate(() => new Promise(resolve =>
    requestAnimationFrame(() => requestAnimationFrame(() => requestAnimationFrame(resolve)))));
}

function checkSaveRotation(browser, width, height, en = false) {
  const data = {...fullProject(fruit.id), title: fruit.title, idea: fruit.idea};
  return atSave(browser, width, height, en, data, async (page, button) => {
    const actions = en ? ['Skip tour', 'Finish tour', 'Previous']
      : ['Bỏ qua hướng dẫn', 'Hoàn tất hướng dẫn', 'Trước'];
    for (const name of actions) {
      await page.keyboard.press('Shift+Tab');
      const control = button(name);
      for (const viewport of [{width: height, height: width}, {width, height}]) {
        await page.setViewportSize(viewport);
        await settle(page);
        assert.ok(await control.evaluate(el => {
          const card = el.closest('.tour-card');
          const box = el.getBoundingClientRect();
          const top = card.getBoundingClientRect().top + card.clientTop;
          const style = getComputedStyle(el);
          const ring = parseFloat(style.outlineWidth) + parseFloat(style.outlineOffset);
          return el.matches(':focus-visible') && ring > 0 && box.top - ring >= top
            && box.bottom + ring <= top + card.clientHeight;
        }), name + ' giữ cả viền tiêu điểm trong thẻ');
        await assertUncovered(control, name);
        if (viewport.height === width) {
          const card = page.locator('.tour-card');
          const before = await card.evaluate(el => el.scrollTop);
          if (before > 0) {
            await card.evaluate(el => { el.scrollTop = 0; });
            await settle(page);
            assert.equal(await card.evaluate(el => el.scrollTop), 0, 'Có thể cuộn lại để đọc');
            await card.evaluate((el, y) => { el.scrollTop = y; }, before);
          }
        }
      }
    }
    await page.keyboard.press('Enter');
    await page.getByRole('dialog').getByText(/6\/7/).waitFor();
  });
}

async function resumeByKeyboard(page, resume) {
  const stops = await page.locator('.workspace-content :is(button, summary, input, select, textarea, a, [tabindex]):visible').count();
  for (let i = 0; i < stops; i++) {
    await page.keyboard.press('Shift+Tab');
    const stop = await resume.evaluate(button => {
      const el = document.activeElement;
      const {left, top, width, height} = el.getBoundingClientRect();
      const hit = document.elementFromPoint(left + width / 2, top + height / 2);
      return {reached: el === button, visible: el.matches(':focus-visible') && el.contains(hit), label: el.innerText};
    });
    assert.ok(stop.visible, 'Bị che khi trở lại tour bằng Shift+Tab · ' + stop.label);
    if (stop.reached) {
      await page.keyboard.press('Enter');
      return;
    }
  }
  assert.fail('Shift+Tab không tới được nút tiếp tục');
}

async function checkTurn(page, target, resume, history, width, height) {
  for (const viewport of [{width: height, height: width}, {width, height}]) {
    await page.setViewportSize(viewport);
    await settle(page);
    const label = (history ? 'Lịch sử' : 'Thông tin dàn cảnh') + ' ' + viewport.width + '×' + viewport.height;
    assert.equal(await target.count(), 1, label + ' giữ tiêu điểm');
    await assertUncovered(target, label);
    const range = await target.evaluate(el => {
      const style = getComputedStyle(el);
      const ring = parseFloat(style.outlineWidth) + parseFloat(style.outlineOffset);
      const box = el.getBoundingClientRect();
      const pinned = document.querySelector('.workspace-controls > .tour-notice').getBoundingClientRect();
      return {top: box.top - ring, bottom: box.bottom + ring, clear: pinned.bottom,
        focused: el.matches(':focus-visible') && ring > 0};
    });
    assert.ok(range.focused && range.top >= range.clear && range.bottom <= viewport.height,
      label + ' hiện đủ viền ' + JSON.stringify(range));
    if (history) {
      await assertUncovered(page.locator('#workspace-history'), 'Tiêu đề lịch sử sau xoay');
      assert.equal(await page.locator('.workspace-library[open]').count(), 1);
    } else {
      assert.equal(await target.getAttribute('aria-expanded'), 'true');
    }
    await assertUncovered(page.locator('#tour-progress'), 'Lời nhắc sau xoay');
    await assertUncovered(resume, 'Tiếp tục sau xoay');
  }
}

function checkExplore(browser, width, height, destination, en = false, {rotate = false, mobile = width <= 390} = {}) {
  // A screenplay moves the tools below the editor. Opening history moves them back above the target.
  const data = {...story, analysis: analysis(), screenplay_versions: [], scene_versions: []};
  const history = destination === 'history';
  return atSave(browser, width, height, en, data, async (page, button) => {
    const action = history ? (en ? 'Explore proposals and history' : 'Khám phá đề xuất và lịch sử')
      : (en ? 'Explore the scene outline' : 'Khám phá dàn cảnh');
    for (let i = 0; i < (history ? 2 : 3); i++) await page.keyboard.press('Tab');
    assert.ok(await button(action).evaluate(el => el.matches(':focus-visible')), action);
    await page.keyboard.press('Enter');
    const target = page.locator(history ? '.workspace-library > summary:focus' : '.scene-outline .scene-info:focus');
    await target.waitFor();
    await settle(page);
    await assertUncovered(target, action);
    if (history) {
      await assertUncovered(page.locator('#workspace-history'), 'Các phiên bản đã giữ');
      assert.ok(await page.locator('.workspace-library[open]').count());
    } else {
      assert.equal(await target.getAttribute('aria-expanded'), 'true');
    }
    const resume = button(en ? 'Resume tour' : 'Tiếp tục hướng dẫn');
    await assertUncovered(page.locator('#tour-progress'), 'Tiến độ hướng dẫn');
    await assertUncovered(resume, 'Tiếp tục hướng dẫn');
    assert.ok(await resume.isEnabled());
    if (rotate) {
      await checkTurn(page, target, resume, history, width, height);
      if (!mobile) {
        // Once the reader moves on, rotating must not follow the old target.
        if (!history) await page.keyboard.press('Shift+Tab');
        const focused = await page.locator(':focus').elementHandle();
        await page.keyboard.press('Home');
        await page.waitForFunction(() => scrollY === 0);
        await settle(page);
        assert.equal(await target.count(), history ? 1 : 0);
        await page.setViewportSize({width: height, height: width});
        await settle(page);
        assert.equal(await page.evaluate(() => scrollY), 0, 'Giữ vị trí cuộn của người đọc');
        assert.ok(await focused.evaluate(el => document.activeElement === el), 'Không lấy lại tiêu điểm');
      }
    }
    if (mobile && en) await resume.tap();
    else await resumeByKeyboard(page, resume);
    await page.locator('.tour-card[data-step="save"] #tour-title:focus').waitFor();
    await page.getByRole('dialog').getByText(/7\/7/).waitFor();
    await assertUncovered(page.locator('#tour-title'), 'Lưu');
  }, mobile);
}

function checkExploreAfterScroll(browser) {
  const data = {...story, analysis: analysis(), screenplay_versions: [], scene_versions: []};
  return atSave(browser, 375, 667, true, data, async (page, button) => {
    const edge = () => page.evaluate(() => getComputedStyle(document.documentElement).overscrollBehaviorY);
    const original = await edge();
    const resume = button('Resume tour');
    await button('Explore proposals and history').click();
    await page.locator('.workspace-library > summary:focus').waitFor();
    await settle(page);
    const historyEdge = await edge();
    assert.ok(await page.evaluate(() => scrollY > 0));
    // Reopen the tour while the browser would still be bouncing at the top edge.
    await page.mouse.move(180, 560);
    await page.mouse.wheel(0, -3000);
    await page.waitForFunction(() => scrollY === 0);
    await resume.click();
    await page.locator('.tour-card[data-step="save"] #tour-title:focus').waitFor();
    assert.equal(await edge(), original);
    await button('Explore the scene outline').press('Enter');
    const target = page.locator('.scene-outline .scene-info:focus');
    await target.waitFor();
    await settle(page);
    await checkTurn(page, target, resume, false, 375, 667);
    // Check the boundary policy even on hosts without a visible bounce.
    assert.equal(historyEdge, 'none');
    assert.equal(await edge(), 'none');
    await resume.click();
    await page.locator('.tour-card[data-step="save"] #tour-title:focus').waitFor();
    assert.equal(await edge(), original);
  }, false);
}

module.exports = { checkSaveRotation, checkExplore, checkExploreAfterScroll };
