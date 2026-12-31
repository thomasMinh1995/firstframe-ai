const assert = require('node:assert/strict');
const { chromium } = require('playwright');
const { setup, fullProject, project, analysis } = require('./onboarding.browser.cjs');
const { openWorkspaceNavigation } = require('./workspace-browser-helpers.cjs');

async function check(browser, width) {
  const fruit = { ...fullProject('fruit'), title: 'Vải đầu mùa', idea: 'Mẹ nhắc muốn ăn vải đầu mùa. Huy đạp xe đi mua.' };
  fruit.draft.title = fruit.title;
  const brief = { ...project('brief'), analysis: analysis() };
  const { page, mock, close } = await setup(browser, { projects: [fruit, brief], viewport: {width, height: 900} });
  const help = page.locator('#tour-help');
  const guide = page.getByRole('region', {name: 'Trợ lý FirstFrame'});
  const press = key => page.keyboard.press(key);
  const focus = selector => page.waitForFunction(s => document.activeElement?.matches(s), selector);
  const go = async stage => {
    await (await openWorkspaceNavigation(page)).locator('[aria-controls="workspace-' + stage + '"]').press('Enter');
    await page.waitForFunction(s => document.querySelector('main').dataset.desktopStage === 'workspace-' + s, stage);
  };
  try {
    await go('outline');
    await page.locator('#workspace-outline').waitFor();
    await help.press('Enter');
    assert.equal(await guide.isVisible(), true, 'Dàn cảnh should open contextual help instead of restarting at Dự án mới');
    assert.match(await guide.innerText(), /Story plan/);
    assert.equal(await page.locator('dialog:modal').count(), 0);
    assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
    await press('Tab');
    const point = guide.getByRole('button', {name: 'Chỉ chỗ chọn nguồn'});
    assert.ok(await point.evaluate(b => b.matches(':focus-visible')));
    await press('Space');
    await focus('.scene-outline .scene-start select');
    await press('Escape');
    await focus('#tour-help');
    assert.equal(await guide.isVisible(), false);
    await press('Enter');
    await guide.getByText('Vì sao chưa viết được?', {exact:true}).press('Enter');
    assert.match(await guide.innerText(), /tên và diễn tiến/);
    await go('choices');
    await guide.getByText(/đủ thông tin/i).first().waitFor();
    assert.match(await guide.innerText(), /Tạo đề xuất khung truyện/);
    if (!await page.locator('#project-picker').isVisible()) await page.locator('.project-switcher > summary').press('Enter');
    await page.locator('#project-picker').selectOption('brief');
    await page.waitForFunction(() => document.querySelector('#project-picker').value === 'brief' && !document.querySelector('#tour-help').disabled);
    await go('choices');
    await guide.getByText(/Tạo khung truyện/).first().waitFor();
    await guide.getByRole('button', {name:'Chỉ chỗ tạo khung'}).click();
    await focus('[data-tour-action="plan"]');
    assert.equal(await page.evaluate(() => localStorage.getItem('firstframe:onboarding:v2')), null);
    assert.deepEqual(mock.projects, [fruit, brief]);
    assert.ok(mock.calls.every(c => c.method === 'GET'));
    console.log('PASS contextual guide, keyboard and project switch at', width);
  } finally { await close(); }
}

async function checkManual(browser, width) {
  const story = {...fullProject('manual'), analysis:null, answers:[], title:'Vải đầu mùa'};
  story.draft.sections = [{title:'Beginning', purpose:'', content:'Huy đạp xe đi mua vải.'}];
  const storage = JSON.stringify({version:3, status:'paused', stepId:'draft-run', projectId:story.id});
  const {page, mock, close} = await setup(browser,{projects:[story], storage, viewport:{width,height:900}});
  try {
    const nav = await openWorkspaceNavigation(page);
    const choices = nav.locator('[aria-controls="workspace-choices"]');
    assert.equal(await nav.locator('button').count(), 6);
    assert.match(await choices.innerText(), /Làm rõ · Tùy chọn/);
    assert.ok(await choices.isDisabled());
    await nav.locator('[aria-controls="workspace-idea"]').press('Enter');
    await page.locator('#workspace-idea:focus').waitFor();
    const next = page.locator('.workspace-next button');
    assert.match(await next.innerText(), /Tiếp tục ở Story plan/);
    await next.press('Enter');
    await page.locator('#workspace-draft:focus').waitFor();
    await (await openWorkspaceNavigation(page)).locator('[aria-controls="workspace-idea"]').press('Enter');
    await page.locator('#workspace-idea:focus').waitFor();
    await page.locator('#tour-help').press('Enter');
    const guide = page.locator('#workspace-guide');
    await guide.getByRole('button', {name:'Mở Story plan',exact:true}).press('Enter');
    await page.locator('#workspace-draft:focus').waitFor();
    await page.keyboard.press('Escape');
    await page.locator('#tour-help:focus').waitFor();
    await page.getByRole('button',{name:'Tiếp tục hướng dẫn',exact:true}).press('Enter');
    const dialog = page.getByRole('dialog');
    for (const step of [4,5,6,7]) {
      await dialog.getByText('Bước ' + step + '/7',{exact:true}).waitFor();
      await dialog.locator('#tour-title:focus').waitFor();
      await dialog.getByRole('button',{name:step === 7 ? 'Hoàn tất hướng dẫn' : 'Tiếp',exact:true}).press('Enter');
    }
    await page.locator('#save-status:focus').waitFor();
    assert.equal(await page.evaluate(() => JSON.parse(localStorage.getItem('firstframe:onboarding:v2')).status), 'completed');
    assert.deepEqual(mock.projects,[story]);
    assert.ok(mock.calls.every(c=>c.method==='GET'), 'Navigation and the tour must stay read-only');
    assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
    console.log('PASS manual draft and legacy tour',width);
  } finally { await close(); }
}

async function checkPractice(browser) {
  const record = {version:4, status:'paused', stepId:'script', projectId:'fruit'};
  const {page, mock, close} = await setup(browser, {projects:[fullProject('fruit')], storage:JSON.stringify(record), viewport:{width:320,height:900}});
  try {
    const button = name => page.getByRole('button', {name, exact:true});
    await button('Tiếp tục hướng dẫn').press('Enter');
    await page.getByText('Bước 6/7').waitFor();
    await button('Thực hành').click();
    await button('Chỉ chỗ chọn nguồn').click();
    await page.waitForFunction(() => document.activeElement?.matches('.scene-outline .scene-start select'));
    assert.deepEqual(await page.evaluate(() => JSON.parse(localStorage.getItem('firstframe:onboarding:v2'))), record);
    await button('Tiếp tục hướng dẫn').click();
    await page.getByText('Bước 6/7').waitFor();
    assert.ok(mock.calls.every(c => c.method === 'GET'));
    console.log('PASS practice redirects to missing source and preserves step 6');
  } finally { await close(); }
}

(async () => {
  const browser = await chromium.launch({channel:'chrome', headless:true});
  try {
    for (const width of [1280, 390, 320]) await check(browser, width);
    for (const width of [320,390,1440]) await checkManual(browser,width);
    await checkPractice(browser);
  }
  finally { await browser.close(); }
})().catch(error => {console.error(error); process.exitCode = 1;});
