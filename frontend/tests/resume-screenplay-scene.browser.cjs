// Run against ui_workspace_fixture.py and the local production build on port 3034.
const assert = require('node:assert/strict');
const { randomUUID } = require('node:crypto');
const fs = require('node:fs/promises');
const path = require('node:path');
const { chromium } = require('playwright');

const api = 'http://127.0.0.1:8034';
const app = 'http://127.0.0.1:3034';
const payload = project => Object.fromEntries(
  ['revision', 'title', 'idea', 'constraints', 'answers', 'draft', 'response_language'].map(key => [key, project[key]]),
);

async function checkResumeScreenplayScene() {
  const directory = process.env.FIRSTFRAME_QA_DIRECTORY;
  assert.ok(directory && path.basename(directory).startsWith('firstframe-workspace-'));
  const seed = JSON.parse(await fs.readFile(path.join(directory, 'seed.json'), 'utf8'));
  const browser = await chromium.launch({ channel: 'chrome', headless: true });
  const failures = [];
  try {
    for (const width of [320, 390, 1440]) {
      const mobile = width < 760;
      const context = await browser.newContext({
        viewport: { width, height: 900 }, isMobile: mobile, hasTouch: mobile, reducedMotion: 'reduce',
      });
      const page = await context.newPage();
      page.setDefaultTimeout(5000);
      const projectPath = id => '/api/projects/' + id;
      const picker = page.locator('#project-picker');
      const writing = page.locator('.screenplay');
      const toggle = page.locator('.save-toolbar').getByRole('button', { name: /Đổi bước/ });
      const sceneButton = id => writing.locator(`button[data-script-scene="${id}"]`);
      const headingInput = writing.getByLabel('Tiêu đề cảnh', { exact: true });
      const selectedScene = writing.locator('.screenplay-writing-heading');

      async function req(route, method = 'GET', data) {
        const response = await context.request.fetch(api + route, { method, data });
        assert.ok(response.ok(), await response.text());
        return response.json();
      }

      async function seedProject(title) {
        const fresh = await req('/api/projects', 'POST');
        const route = projectPath(fresh.id);
        let project = await req(route, 'PUT', {
          ...payload(fresh), title, idea: seed.idea, constraints: seed.constraints, draft: seed.draft, response_language: 'vi',
        });
        project = await req(route + '/scene-outline', 'POST', { revision: project.revision, source_version_id: 'current' });
        project = await req(route, 'PUT', {
          ...payload(project),
          scene_outline: {
            id: project.scene_outline.id, version: project.scene_outline.version,
            scenes: [
              { id: randomUUID(), title: 'NỘI. BẾP NHÀ – ĐÊM', action: 'Mẹ đặt lá thư xuống bàn.' },
              { id: randomUUID(), title: 'NGOẠI. MÁI HIÊN – SÁNG', action: 'Hương đợi trời tạnh.' },
            ],
          },
        });
        return req(route + '/screenplay', 'POST', { revision: project.revision, request_id: randomUUID() });
      }

      async function loaded(id) {
        await page.waitForFunction(id => document.querySelector('#project-picker')?.value === id
          && !!document.querySelector('.project-fields:not([inert])'), id);
      }

      async function openWriting() {
        if (mobile) await toggle.press('Enter');
        await page.locator('.workspace-stage-nav button[aria-controls="workspace-script"]:enabled').press('Enter');
        await writing.waitFor();
      }

      async function switchProject(id) {
        const switcher = page.locator('.project-switcher');
        if (!(await switcher.evaluate(node => node.open))) await switcher.locator(':scope > summary').click();
        await picker.selectOption(id);
        await loaded(id);
      }

      async function checkScene(scene) {
        await selectedScene.waitFor();
        assert.equal(await sceneButton(scene.id).getAttribute('aria-pressed'), 'true');
        assert.equal(await headingInput.inputValue(), scene.heading);
      }

      try {
        const first = await seedProject('QA · Lá thư ngày mưa');
        const second = await seedProject('QA · Chuyến xe cuối');
        const wanted = first.screenplay.scenes[1];
        const other = second.screenplay.scenes[0];
        const writes = async () => (await req('/__test/state')).calls
          .filter(call => call.method !== 'GET' && [first, second].some(project => call.path.startsWith(projectPath(project.id))))
          .map(call => [call.method, call.path]);

        await page.goto(app + '/?project=' + first.id + '&qa=keep#qa');
        await loaded(first.id);
        const before = await writes();
        await openWriting();
        const layout = await writing.evaluate(async root => {
          window.scrollTo({ top: 0, behavior: 'instant' });
          await new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)));
          const list = root.querySelector('.screenplay-scene-list');
          const scene = list.querySelector('button');
          const box = scene.getBoundingClientRect();
          const hit = document.elementFromPoint(box.left + box.width / 2, box.top + box.height / 2);
          const before = selector => !!(list.compareDocumentPosition(root.querySelector(selector)) & Node.DOCUMENT_POSITION_FOLLOWING);
          return {
            beforeGuide: before('.scene-help'),
            beforeSource: before('.screenplay-start'),
            firstSceneOnScreen: box.top >= 0 && box.bottom <= innerHeight && scene.contains(hit),
          };
        });
        const exportButtons = page.locator('.workspace-content').getByRole('button', { name: /^Đọc & xuất/ });
        assert.deepEqual({ ...layout, exportButtons: await exportButtons.count() },
          { beforeGuide: true, beforeSource: true, firstSceneOnScreen: true, exportButtons: 1 },
          'Viết & sửa must show the scene list before secondary controls and offer one direct export button');
        await writing.getByRole('heading', { name: 'Chọn một cảnh để viết', exact: true }).waitFor();
        await page.getByRole('button', { name: 'Hướng dẫn sử dụng' }).press('Enter');
        const point = page.getByRole('region', { name: 'Trợ lý FirstFrame' }).getByRole('button').first();
        await point.press('Enter');
        assert.ok(await sceneButton(first.screenplay.scenes[0].id).evaluate(el => el === document.activeElement), 'Focus the first scene without choosing it');
        assert.equal(await selectedScene.count(), 0);
        const sceneList = writing.locator('.scene-picker');
        await sceneList.press('Enter');
        await point.press('Enter');
        assert.ok(await sceneList.evaluate(el => el === document.activeElement && el.getAttribute('aria-expanded') === 'false'));
        await page.keyboard.press('Enter');
        await sceneButton(wanted.id).press('Enter');
        await checkScene(wanted);
        await point.press('Enter');
        assert.ok(await writing.locator('.screenplay-author-fields textarea:focus').count());
        await page.keyboard.press('Escape');
        await page.locator('#tour-help:focus').waitFor();
        await page.reload();
        await loaded(first.id);
        await writing.waitFor();
        await checkScene(wanted);
        await page.waitForFunction(() => {
          const heading = document.querySelector('.screenplay-writing-heading');
          const rect = heading.getBoundingClientRect();
          const hit = document.elementFromPoint(rect.left + rect.width / 2, rect.top + 8);
          return rect.top >= 0 && rect.bottom <= innerHeight && heading.contains(hit);
        });
        assert.equal(await headingInput.evaluate(node => document.activeElement === node), false);

        const historyLength = await page.evaluate(() => history.length);
        await switchProject(second.id);
        await openWriting();
        await writing.getByRole('heading', { name: 'Chọn một cảnh để viết', exact: true }).waitFor();
        await sceneButton(other.id).press('Enter');
        await checkScene(other);
        await page.reload();
        await page.waitForFunction(() => !!document.querySelector('#project-picker')?.value
          && !!document.querySelector('.project-fields:not([inert])'));
        assert.equal(await picker.inputValue(), second.id, 'Reload after switching must keep the newly selected project');
        const switchedUrl = new URL(page.url());
        assert.equal(switchedUrl.searchParams.get('project'), second.id);
        assert.equal(switchedUrl.searchParams.get('qa'), 'keep');
        assert.equal(switchedUrl.hash, '#qa');
        assert.equal(await page.evaluate(() => history.length), historyLength);
        await checkScene(other);

        const failedUrl = api + projectPath(first.id);
        const unavailable = route => route.fulfill({ status: 503, json: { detail: 'QA · Không thể mở dự án' } });
        await page.route(failedUrl, unavailable);
        const failedLoad = page.waitForResponse(response => response.url() === failedUrl && response.status() === 503);
        const switcher = page.locator('.project-switcher');
        await switcher.locator(':scope > summary').click();
        await picker.selectOption(first.id);
        await failedLoad;
        await page.getByRole('alert').filter({ hasText: 'Dịch vụ tạm thời chưa sẵn sàng.' }).waitFor();
        await loaded(second.id);
        assert.equal(page.url(), switchedUrl.href);
        await checkScene(other);
        await page.unroute(failedUrl, unavailable);

        await page.getByRole('link', { name: 'Bản đã lưu', exact: true }).click();
        await page.waitForURL(app + '/library?project=' + second.id);
        await page.waitForFunction(id => {
          const select = document.querySelector('#project-picker');
          return select?.value === id && !select.disabled;
        }, second.id);
        await page.getByRole('link', { name: /Quay lại viết/ }).click();
        await page.waitForURL(app + '/workspace?project=' + second.id);
        await loaded(second.id);
        await checkScene(other);
        await switchProject(first.id);
        await checkScene(wanted);
        await switchProject(second.id);
        await checkScene(other);
        await switchProject(first.id);

        await writing.getByRole('button', { name: 'Đọc & xuất PDF', exact: true }).click();
        await page.locator('#workspace-export').waitFor();
        await page.reload();
        await loaded(first.id);
        await page.locator('#workspace-export').waitFor();
        assert.equal(await writing.isVisible(), false, 'Remembering the scene must not change the current step');
        await openWriting();
        await checkScene(wanted);
        assert.deepEqual(await writes(), before, 'Reopening scenes must not send project writes or generation requests');

        const latest = await req(projectPath(first.id));
        const replacement = await req(projectPath(first.id) + '/screenplay', 'POST', {
          revision: latest.revision, request_id: randomUUID(),
        });
        assert.notEqual(replacement.screenplay.id, first.screenplay.id);
        await page.reload();
        await loaded(first.id);
        await writing.getByRole('heading', { name: 'Chọn một cảnh để viết', exact: true }).waitFor();
        assert.equal(await writing.locator('button[data-script-scene][aria-pressed=true]').count(), 0);
        assert.equal((await writes()).length, before.length + 1);

        if (!(await switcher.evaluate(node => node.open))) await switcher.locator(':scope > summary').click();
        await switcher.getByRole('button', { name: 'Dự án mới', exact: true }).click();
        await page.waitForFunction(id => {
          const selected = document.querySelector('#project-picker')?.value;
          return !!selected && selected !== id && !!document.querySelector('.project-fields:not([inert])');
        }, first.id);
        const newProject = await picker.inputValue();
        await page.reload();
        await loaded(newProject);
        assert.equal(new URL(page.url()).searchParams.get('project'), newProject);
        console.log(`PASS ${width}px: switch or create then reload, exact scene per project, failed switch, library link, reading stage, replaced script, no extra writes, scenes first and one export button`);
      } catch (error) {
        console.error(`FAIL ${width}px`, error);
        failures.push(width);
      } finally {
        await context.close();
      }
    }
  } finally {
    await browser.close();
  }
  assert.deepEqual(failures, [], 'Screenplay scene resume widths with failures');
}

module.exports = { checkResumeScreenplayScene };
if (require.main === module) {
  checkResumeScreenplayScene().catch(error => {
    console.error(error);
    process.exitCode = 1;
  });
}
