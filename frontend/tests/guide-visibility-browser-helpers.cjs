const assert = require('node:assert/strict');
const { randomUUID } = require('node:crypto');
const { assertUncovered } = require('./guide-draft-run-browser-helpers.cjs');
const { openWorkspaceNavigation } = require('./workspace-browser-helpers.cjs');

const settle = page => page.evaluate(() => new Promise(resolve =>
  requestAnimationFrame(() => requestAnimationFrame(resolve))));

async function checkFocus(control) {
  const box = await control.evaluate(el => {
    const style = getComputedStyle(el);
    const thickness = parseFloat(style.outlineWidth);
    const ring = parseFloat(style.outlineOffset) + thickness;
    const {top, bottom, left, right} = el.getBoundingClientRect();
    return {top, bottom, ring, visible: el.matches(':focus-visible') && thickness > 0 &&
      top >= ring && bottom + ring <= innerHeight && left >= ring && right + ring <= innerWidth};
  });
  assert.ok(box.visible, 'Focus ring ' + JSON.stringify(box));
  return box.bottom + box.ring;
}

async function openDownloadQuestion(page, guide, en, input) {
  const question = guide.getByText(en ? 'Where can I download a PDF again?' : 'Tải lại PDF ở đâu?', {exact: true});
  if (input === 'keyboard') {
    // From the tour button, tab past the export question to the download question.
    await page.keyboard.press('Tab');
    await page.keyboard.press('Tab');
    await checkFocus(question);
    await page.keyboard.press('Enter');
  } else {
    // Use screen coordinates so Playwright doesn't scroll the answer into view.
    await assertUncovered(question, 'PDF question before opening');
    const {x, y, width, height} = await question.boundingBox();
    if (input === 'touch') await page.touchscreen.tap(x + width / 2, y + height / 2);
    else await page.mouse.click(x + width / 2, y + height / 2);
  }
  const answer = guide.locator('details[open] > p');
  await answer.waitFor();
  await settle(page);
  await assertUncovered(question, 'PDF question');
  await assertUncovered(answer, 'PDF answer');
  if (input === 'keyboard') {
    const ringBottom = await checkFocus(question);
    assert.ok((await answer.boundingBox()).y > ringBottom, 'Separate the focus ring from the answer');
  }
  return {question, answer};
}

async function checkWritingLink(page, picker, go, height) {
  await page.keyboard.press('Tab');
  assert.ok(await go.evaluate(el => el === document.activeElement));
  await page.keyboard.press('Enter');
  const scene = page.locator('[data-script-scene].guide-highlight:focus');
  await scene.waitFor();
  await settle(page);
  await assertUncovered(scene, 'First scene after Write & revise');
  await checkFocus(scene);
  if (height >= 568) assert.ok(await picker.evaluate(el => el.open), 'Preserve the picker when it fits');
}

async function checkActionsAndAnswer(page, guide, help, go, en, {width, height, input, scenario}) {
  const tour = guide.getByRole('button', {name: en ? 'Take the 7-step tour' : 'Xem tour 7 bước'});
  const press = key => page.keyboard.press(key);
  const turn = async () => {
    await page.setViewportSize({width: height, height: width});
    await settle(page);
  };
  if (scenario === 'rotate actions') await turn();
  // Measure before Tab or a locator click can scroll an offscreen action into view.
  await assertUncovered(go, 'Write & revise');
  await assertUncovered(tour, 'Tour');
  if (input === 'keyboard') {
    await checkFocus(help);
    await press('Tab');
    await checkFocus(go);
    await press('Tab');
    await checkFocus(tour);
  }
  const {question, answer} = await openDownloadQuestion(page, guide, en, input);
  if (height >= 720) assert.equal(await page.evaluate(() => scrollY), 0, 'Already fits');
  if (scenario === 'rotate answer') {
    await turn();
    await checkFocus(question);
    await assertUncovered(answer, 'PDF answer after rotation');
    await press('Home');
    await page.waitForFunction(() => scrollY === 0);
    await settle(page);
    await page.setViewportSize({width, height});
    await settle(page);
    assert.equal(await page.evaluate(() => scrollY), 0, 'Keep the reader’s scroll position');
  }
}

async function checkView(browser, data, openProject, en, options) {
  const {width, height, input, scenario} = options;
  const page = await browser.newPage({
    viewport: {width, height}, isMobile: input === 'touch', hasTouch: input === 'touch',
    reducedMotion: 'reduce',
  });
  page.setDefaultTimeout(10000);
  const writes = [];
  page.on('request', req => {
    if (req.url().includes('/api/') && !['GET', 'OPTIONS'].includes(req.method())) writes.push(req.method());
  });
  try {
    await openProject(page, data);
    const help = page.locator('#tour-help');
    await page.locator('[aria-controls="workspace-outline"]:enabled').waitFor({state: 'attached'});
    const nav = await openWorkspaceNavigation(page);
    await nav.locator('[aria-controls="workspace-outline"]:enabled').press('Enter');
    await page.locator('#workspace-outline:focus').waitFor();
    if (en) await page.locator('#ui-language').selectOption('en');
    const picker = page.locator('.save-toolbar > .project-switcher');
    if (scenario === 'open picker') {
      await picker.locator(':scope > summary').press('Enter');
      await page.locator('.save-toolbar > .project-switcher[open]').waitFor();
    }
    await page.evaluate(async () => { await document.fonts.ready; window.scrollTo(0, 0); });
    await settle(page);
    const guide = page.locator('#workspace-guide');
    if (input === 'touch') await help.tap();
    else if (input === 'mouse') await help.click();
    else await help.press('Space');
    const go = guide.getByRole('button', {name: en ? 'Go to Write & revise' : 'Sang Viết & sửa'});
    await go.waitFor();
    await settle(page);
    if (scenario === 'open picker') await checkWritingLink(page, picker, go, height);
    else await checkActionsAndAnswer(page, guide, help, go, en, options);
    assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
    await page.keyboard.press('Escape');
    await page.locator('#tour-help:focus').waitFor();
    assert.equal(await guide.count(), 0);
    assert.equal(await page.locator('#project-picker').inputValue(), data.id);
    assert.deepEqual(writes, []);
  } finally { await page.close(); }
}

async function checkGuideVisibility(browser, project, openProject) {
  const selected = {id: randomUUID(), created_at: project.updated_at, source_revision: project.revision,
    source_version_id: 'current', screenplay: project.screenplay};
  const data = {...project, screenplay_selections: [selected], screenplay_handoff: selected};
  const failures = [];
  for (const en of [false, true]) {
    for (const [width, height, input, scenario] of [
      [568, 320, 'keyboard'], [320, 568, 'keyboard'], [320, 568, 'mouse'], [320, 568, 'touch'],
      [390, 844, 'keyboard'], [1280, 720, 'keyboard'],
      [320, 568, 'keyboard', 'rotate actions'], [320, 568, 'keyboard', 'rotate answer'],
      [568, 320, 'keyboard', 'open picker'], [320, 568, 'keyboard', 'open picker'],
      [1280, 720, 'keyboard', 'open picker'],
    ]) {
      const name = `Guide ${en ? 'EN' : 'VI'} ${width}×${height} ${input}${scenario ? ' ' + scenario : ''}`;
      try {
        await checkView(browser, data, openProject, en, {width, height, input, scenario});
        console.log('PASS', name);
      } catch (error) {
        failures.push(new Error(name + ' ' + error.message, {cause: error}));
      }
    }
  }
  if (failures.length) throw new AggregateError(failures, 'Guide viewport');
}

module.exports = { checkGuideVisibility };
