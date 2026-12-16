const assert = require('node:assert/strict');
const { chromium } = require('playwright');
const { openWorkspaceNavigation } = require('./workspace-browser-helpers.cjs');
const { readFile } = require('node:fs/promises');
const path = require('node:path');
const { seedScreenplay } = require('./screenplay-browser-helpers.cjs');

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

async function seed(context) {
  const directory = process.env.FIRSTFRAME_QA_DIRECTORY;
  assert.ok(directory && path.basename(directory).startsWith('firstframe-workspace-'));
  return seedScreenplay(context, JSON.parse(await readFile(path.join(directory, 'seed.json'), 'utf8')));
}

async function step(page, id) {
  const navigation = await openWorkspaceNavigation(page);
  await navigation.locator('button[aria-controls="workspace-' + id + '"]').press('Enter');
  await page.waitForFunction(id => document.querySelector('.story-workspace')?.dataset.desktopStage === 'workspace-' + id, id);
}

async function check(context, page, width) {
  const project = await seed(context);
  await visit(page, project.id);
  await step(page, 'script');
  await page.locator('.screenplay-scene-list button').first().click();
  const opener = button(page, 'Dàn cảnh & góp ý');
  if (width < 1001 || await opener.getAttribute('aria-expanded') === 'false') await opener.click();
  const panel = page.getByRole('dialog', { name: 'Góp ý và phương án sửa', exact: true });
  await panel.waitFor();
  const header = panel.getByLabel('Cảnh và bản kịch bản đang viết');
  assert.equal(await header.count(), 1, 'The support panel must name the scene and working version up front');
  const content = await header.innerText();
  assert.ok(content.includes(project.screenplay.scenes[0].heading));
  assert.ok(content.includes('Cảnh 1'));
  assert.ok(content.includes('Phiên bản ' + project.screenplay.version));
  const feedback = panel.locator('.screenplay-feedback-tools');
  if (!await feedback.evaluate(n => n.open)) await feedback.locator(':scope > summary').click();
  await button(feedback, 'Nhận góp ý cảnh này').click();
  const openerProof = button(feedback.locator('.script-review-note').first(), 'Đọc nguồn đã giữ');
  await openerProof.press('Enter');
  const proof = panel.getByRole('region', { name: 'Nguồn góp ý đã giữ' });
  await proof.waitFor();
  assert.ok(await proof.evaluate(node => {
    const heading = node.querySelector('h4');
    const box = heading.getBoundingClientRect();
    return node === document.activeElement && node.contains(document.elementFromPoint(box.left + box.width / 2, box.top + 4));
  }), 'Opening a citation must focus the saved source where it is readable');
  await page.keyboard.press('Tab');
  assert.ok(await button(proof, 'Đóng nguồn góp ý').evaluate(node => node === document.activeElement));
  await page.keyboard.press('Enter');
  assert.ok(await openerProof.evaluate(node => node === document.activeElement));
  const note = feedback.locator('.script-review-note').first();
  await button(panel, 'Đóng panel góp ý').press('Enter');
  await panel.waitFor({ state: 'hidden' });
  await button(page, 'Góp ý đoạn 1').press('Enter');
  await page.waitForFunction(() => document.activeElement?.matches('[data-review-note]'));
  assert.ok(await note.evaluate(node => node === document.activeElement));
  await button(feedback.locator('.script-review-note').first(), 'Đề xuất cách sửa phần được trích dẫn').click();
  await button(panel, 'Xem trước khi áp dụng').first().click();
  const preview = panel.locator('.screenplay-proposal').first();
  await preview.getByText('Nguồn · Kịch bản phiên bản ' + project.screenplay.version, { exact: true }).waitFor();
  await preview.getByText(/Phạm vi · 1 khối/).waitFor();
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
        console.log(`PASS ${width}×900 screenplay-assistance-source-context`);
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
