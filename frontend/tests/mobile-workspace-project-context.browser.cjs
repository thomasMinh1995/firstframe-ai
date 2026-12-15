const assert = require('node:assert/strict');
const { chromium } = require('playwright');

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

async function check(context, page, width) {
  const project = await brief(context);
  await visit(page, project.id);
  await page.locator('#constraints').focus();
  const toolbar = page.locator('.save-toolbar');
  if (width < 761) {
    const target = toolbar.locator('.save-project-context > summary');
    assert.equal(await target.count(), 1, 'Mobile must show the current project in its persistent toolbar');
    await target.waitFor();
    assert.equal(await target.getAttribute('title'), project.title);
    await target.press('Enter');
    await toolbar.locator('.save-project-context > p').getByText(project.title, { exact: true }).waitFor();
    await target.press('Enter');
  } else {
    await toolbar.getByText(project.title, { exact: true }).first().waitFor();
  }
  assert.equal(await page.evaluate(() => document.documentElement.scrollWidth), width);
  const next = await brief(context, 'Dự án QA mới đang mở');
  await page.reload();
  await page.locator('.project-switcher > summary').click();
  await page.locator('#project-picker').focus();
  await page.locator('#project-picker').selectOption(next.id);
  await page.waitForFunction(id => document.querySelector('#project-picker')?.value === id && document.querySelector('.project-fields:not([inert])'), next.id);
  const visibleTitle = toolbar.locator(width < 761 ? '.save-project-context > summary' : '.save-project-title');
  await visibleTitle.waitFor();
  assert.equal(await visibleTitle.innerText(), next.title);
  assert.ok(await page.locator('.project-switcher').evaluate(node =>
    !node.open && document.activeElement === node.firstElementChild),
    'After a successful switch, close the picker and return keyboard focus to the project summary');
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
        await check(context, page, width);
        console.log(`PASS ${width}×900 mobile-workspace-project-context`);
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
