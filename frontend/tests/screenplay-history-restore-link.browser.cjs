const assert = require('node:assert/strict');
const { randomUUID } = require('node:crypto');
const { readFile } = require('node:fs/promises');
const path = require('node:path');
const { chromium } = require('playwright');
const { seedScreenplay } = require('./screenplay-browser-helpers.cjs');

const app = 'http://127.0.0.1:3034';
const api = 'http://127.0.0.1:8034';

async function seedHistory(context, seed) {
  const original = await seedScreenplay(context, seed, true);
  const projectUrl = api + '/api/projects/' + original.id;
  async function write(suffix, method, data) {
    const response = await context.request.fetch(projectUrl + suffix, { method, data });
    assert.ok(response.ok(), await response.text());
    return response.json();
  }
  const start = revision => write('/screenplay', 'POST', { revision, request_id: randomUUID() });
  const alternate = await start(original.revision);
  const { revision, title, idea, constraints, answers, draft, response_language, screenplay } = alternate;
  const edited = await write('', 'PUT', {
    revision, title, idea, constraints, answers, draft, response_language,
    screenplay: {
      id: screenplay.id, version: screenplay.version,
      scenes: screenplay.scenes.map(scene => ({
        ...scene, blocks: [{ id: randomUUID(), kind: 'action', speaker: '', text: 'Một bản khác đã viết xong.' }],
      })),
    },
  });
  const project = await start(edited.revision);
  const target = project.screenplay_versions.find(version => version.screenplay.id === original.screenplay.id
    && version.screenplay.version === original.screenplay.version);
  assert.ok(target, 'The unfinished version must exist in history');
  assert.ok(project.screenplay_versions.some(version => version.id !== target.id
    && version.screenplay.version === target.screenplay.version), 'The fixture must contain duplicate version numbers');
  return { project, projectUrl, target };
}

async function checkHistoryRestoreLink() {
  const directory = process.env.FIRSTFRAME_QA_DIRECTORY;
  assert.ok(directory && path.basename(directory).startsWith('firstframe-workspace-'));
  const seed = JSON.parse(await readFile(path.join(directory, 'seed.json'), 'utf8'));
  const browser = await chromium.launch({ channel: 'chrome', headless: true });
  const failures = [];
  try {
    for (const width of [320, 390, 1440]) {
      const mobile = width < 760;
      const context = await browser.newContext({ viewport: { width, height: 900 }, isMobile: mobile, hasTouch: mobile, reducedMotion: 'reduce' });
      try {
        await context.addInitScript(() => localStorage.setItem('firstframe:onboarding', JSON.stringify({
          version: 1, status: 'dismissed', stepId: 'save', projectId: null,
        })));
        const { project, projectUrl, target } = await seedHistory(context, seed);
        const page = await context.newPage();
        page.setDefaultTimeout(6500);
        await page.goto(app + '/?project=' + project.id);
        if (mobile) await page.locator('.save-toolbar').getByRole('button', { name: /Đổi bước/ }).press('Enter');
        await page.locator('.workspace-stage-nav button[aria-controls="workspace-export"]:enabled:visible').press('Enter');
        await page.waitForFunction(() => document.activeElement?.id === 'workspace-export');
        const reading = page.locator('.screenplay-reading');
        const pickerName = 'Bản để đọc và đối chiếu';
        await reading.getByLabel(pickerName).selectOption(target.id);
        await reading.getByText(/^Chưa chọn được nguồn:/).waitFor();
        assert.ok(await reading.locator('#workspace-export-choice').isDisabled());
        const link = reading.getByRole('link', { name: 'Mở bản lịch sử trong Bản đã lưu', exact: true });
        assert.equal(await link.count(), 1, 'The blocked history needs a direct link to its saved version');

        await page.locator('.workspace-next button').press('Enter');
        await page.keyboard.press('Tab');
        assert.ok(await link.evaluate(node => node === document.activeElement), 'Tab from the export blocker must reach the library link');
        await page.keyboard.press('Enter');
        await page.waitForURL(url => url.pathname === '/library'
          && url.searchParams.get('project') === project.id && url.searchParams.get('screenplayVersion') === target.id);
        const library = page.locator('.saved-library');
        const versions = library.getByLabel(pickerName);
        const heading = library.locator('.library-document-heading');
        const restore = library.getByRole('button', { name: 'Khôi phục kịch bản này', exact: true });
        assert.equal(await versions.inputValue(), target.id, 'Select by archived ID even when displayed numbers match');
        assert.match(await heading.innerText(), /Bản lịch sử/);
        assert.equal(await library.getByText('Cảnh chưa viết.', { exact: true }).count(), 1);
        await page.waitForFunction(() => document.activeElement?.classList.contains('library-document-heading'));
        assert.ok(await heading.evaluate(node => {
          const box = node.getBoundingClientRect();
          return box.top >= 0 && box.bottom <= innerHeight
            && node.contains(document.elementFromPoint(box.left + box.width / 2, box.top + box.height / 2));
        }), 'The focused version information must be visible');
        assert.equal(await page.evaluate(() => document.documentElement.scrollWidth), width);

        await page.reload();
        assert.equal(await versions.inputValue(), target.id, 'Refresh must keep the linked version');
        assert.ok(await restore.isEnabled());
        const before = await (await context.request.get(projectUrl)).json();
        assert.equal(before.revision, project.revision, 'Opening and reading must not restore or write');
        assert.deepEqual(before.screenplay, project.screenplay);

        await restore.press('Enter');
        await library.getByText(/^Đã khôi phục kịch bản/).waitFor();
        assert.equal(await versions.inputValue(), 'current');
        assert.equal(new URL(page.url()).searchParams.get('screenplayVersion'), null);
        const restored = await (await context.request.get(projectUrl)).json();
        assert.equal(restored.screenplay.id, target.screenplay.id);
        assert.deepEqual(restored.screenplay.scenes, target.screenplay.scenes);
        assert.ok(restored.screenplay_versions.some(version => version.screenplay.id === project.screenplay.id));

        await page.goto(app + '/library?' + new URLSearchParams({ project: project.id, screenplayVersion: randomUUID() }));
        assert.equal(await versions.inputValue(), 'current', 'An unknown version must open the current script');
        assert.equal(await restore.count(), 0);
        console.log(`PASS ${width}×900: exact history link, visible focus, read-only navigation, explicit restore and stale link fallback`);
      } catch (error) {
        failures.push(width);
        console.error(`FAIL ${width}×900`, error);
      } finally {
        await context.close();
      }
    }
  } finally {
    await browser.close();
  }
  assert.deepEqual(failures, [], 'History restore link widths with failures');
}

module.exports = { checkHistoryRestoreLink };
if (require.main === module) checkHistoryRestoreLink().catch(error => {
  console.error(error);
  process.exitCode = 1;
});
