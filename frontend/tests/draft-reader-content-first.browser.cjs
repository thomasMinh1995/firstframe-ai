// Run against ui_workspace_fixture.py and the production frontend on port 3034.
const assert = require('node:assert/strict');
const { randomUUID } = require('node:crypto');
const fs = require('node:fs/promises');
const path = require('node:path');
const { setTimeout: delay } = require('node:timers/promises');
const { chromium } = require('playwright');

const api = 'http://127.0.0.1:8034';
const app = 'http://127.0.0.1:3034';
const button = (root, name) => root.getByRole('button', { name, exact: true });

async function checkDraftReaderContentFirst() {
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
      const panel = page.locator('#draft-run');
      const reader = panel.getByRole('region', { name: 'Đọc và sửa bản nháp', exact: true });
      const comparison = reader.getByRole('group', { name: 'Chọn nhận bản nháp', exact: true });
      const readButton = button(panel, 'Đọc nháp');
      const pickPart = reader.getByLabel('Phần cần xem hoặc sửa', { exact: true });
      const visibleScenes = reader.locator('.candidate-scene:visible');

      async function req(route, method = 'GET', data) {
        const response = await context.request.fetch(api + route, { method, data });
        assert.ok(response.ok(), await response.text());
        return response.json();
      }

      async function waitForRun(route, expected) {
        for (let attempts = 0; attempts < 100; attempts++) {
          const run = await req(route);
          if (run.status === expected) return run;
          assert.ok(!['failed', 'interrupted', 'cancelled'].includes(run.status), run.error ?? run.status);
          await delay(80);
        }
        assert.fail('Draft run did not reach ' + expected);
      }

      async function checkReading(scenes, focusedId) {
        const script = reader.locator('.candidate-scenes');
        await script.waitFor();
        await comparison.waitFor();
        for (const label of ['Bản nháp Firstframe', 'Bản đang viết']) {
          await comparison.getByText(label, { exact: true }).waitFor();
        }
        assert.match(await comparison.innerText(), /Phiên bản .*Bản đã lưu/s);
        assert.ok(await comparison.getByRole('button', { name: /^Nhận toàn bộ nháp/ }).isEnabled());
        const before = await script.evaluate(node => {
          const comparison = node.closest('.draft-candidate-reader').querySelector('.draft-adoption');
          return !!(node.compareDocumentPosition(comparison) & Node.DOCUMENT_POSITION_FOLLOWING)
            && node.getBoundingClientRect().bottom <= comparison.getBoundingClientRect().top;
        });
        assert.ok(before, 'Screenplay content must precede the comparison and the adopt button');
        assert.deepEqual(await visibleScenes.evaluateAll(nodes => nodes.map(node => node.dataset.candidateScene)),
          scenes.map(scene => scene.id));
        const first = scenes[0];
        const firstLine = visibleScenes.first().locator('.script-copy').first();
        assert.equal(await firstLine.textContent(), first.blocks[0].text);
        assert.ok(await firstLine.evaluate(node => {
          const { left, top, width, height } = node.getBoundingClientRect();
          const hit = document.elementFromPoint(left + width / 2, top + Math.min(8, height / 2));
          return top >= 0 && node.contains(hit);
        }), 'The first line must be visible when the reader opens');
        await page.waitForFunction(id => document.activeElement?.id === id, focusedId);
      }

      try {
        const fresh = await req('/api/projects', 'POST');
        const route = '/api/projects/' + fresh.id;
        const brief = {
          revision: fresh.revision, title: 'QA · Đọc bản nháp', idea: seed.idea, constraints: seed.constraints,
          draft: seed.draft, answers: [], response_language: 'vi',
        };
        let project = await req(route, 'PUT', brief);
        project = await req(route + '/scene-outline', 'POST', { revision: project.revision, source_version_id: 'current' });
        project = await req(route, 'PUT', {
          ...brief, revision: project.revision,
          scene_outline: {
            id: project.scene_outline.id, version: project.scene_outline.version,
            scenes: [{ id: randomUUID(), title: 'NỘI. BẾP NHÀ – ĐÊM', action: 'Hương đặt lá thư xuống bàn.' }],
          },
        });
        project = await req(route + '/screenplay', 'POST', { revision: project.revision, request_id: randomUUID() });
        const runId = randomUUID();
        const runPath = route + '/draft-runs/' + runId;
        await req(route + '/draft-runs', 'POST', { revision: project.revision, request_id: runId });
        const waiting = await waitForRun(runPath, 'needs_input');
        await req(runPath + '/continue', 'POST', { candidate_revision: waiting.candidate_revision });
        await waitForRun(runPath, 'ready');
        const candidate = await req(runPath + '/candidate');
        const scenes = candidate.project.screenplay.scenes;
        assert.ok(scenes.length >= 2);
        const writes = async () => (await req('/__test/state')).calls
          .filter(call => call.method !== 'GET' && call.path.startsWith(route))
          .map(call => [call.method, call.path]);

        await page.goto(app + '/?project=' + project.id);
        await page.waitForFunction(id => document.querySelector('#project-picker')?.value === id
          && !!document.querySelector('.project-fields:not([inert])'), project.id);
        if (mobile) await page.locator('.save-toolbar').getByRole('button', { name: /Đổi bước/ }).press('Enter');
        await button(page, 'Tùy chọn: tạo nháp tự động').press('Enter');
        await panel.getByLabel('Xem thử tiến độ dạng card').check();
        await panel.locator('.draft-workflow').getByRole('group', { name: 'Chọn nhận bản nháp' }).waitFor();
        const before = await writes();
        await readButton.press('Enter');
        await checkReading(scenes, `run-${runId}-script`);
        const last = scenes.at(-1);
        await pickPart.selectOption('scene:' + last.id);
        await page.waitForFunction(id => document.activeElement?.id === id, `run-${runId}-scene:${last.id}`);
        await checkReading([last], `run-${runId}-scene:${last.id}`);

        await button(reader, 'Quay lại card').press('Enter');
        await reader.waitFor({ state: 'hidden' });
        assert.ok(await readButton.evaluate(node => {
          const rect = node.getBoundingClientRect();
          const hit = document.elementFromPoint(rect.left + rect.width / 2, rect.top + rect.height / 2);
          return node === document.activeElement && node.contains(hit);
        }), 'Returning to the card must restore visible focus to Đọc nháp');
        async function reloadAndReturn(opener, expectedPart, label) {
          await page.reload();
          await reader.waitFor();
          assert.equal(await pickPart.inputValue(), expectedPart, 'Reload must restore the selected part');
          await button(reader, 'Quay lại card').press('Enter');
          await reader.waitFor({ state: 'hidden' });
          const focus = await opener.evaluate(node => {
            const rect = node.getBoundingClientRect();
            const hit = document.elementFromPoint(rect.left + rect.width / 2, rect.top + rect.height / 2);
            const active = document.activeElement;
            return {
              matches: node === active, visible: node.contains(hit),
              active: active?.textContent?.trim().slice(0, 60),
              card: active?.closest('[data-workflow-id]')?.dataset.workflowId,
            };
          });
          assert.ok(focus.matches && focus.visible, `Reload must return visible focus to ${label}: ${JSON.stringify(focus)}`);
        }

        await readButton.press('Enter');
        await reader.waitFor();
        await reloadAndReturn(readButton, 'script', 'Đọc nháp');

        await readButton.press('Enter');
        await pickPart.selectOption('scene:' + last.id);
        await page.waitForFunction(id => document.activeElement?.id === id, `run-${runId}-scene:${last.id}`);
        await reloadAndReturn(readButton, 'scene:' + last.id, 'Đọc nháp after changing the part');

        const cardOpener = button(panel.locator('[data-workflow-id="draft"]'), 'Đọc nội dung');
        await cardOpener.press('Enter');
        await reader.waitFor();
        await reloadAndReturn(cardOpener, 'script', 'Đọc nội dung on the draft card');
        assert.deepEqual(await writes(), before);
        assert.deepEqual((await req(route)).screenplay, project.screenplay);
        assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
        console.log(`PASS ${width}px: draft text first, exact keyboard return after reload from both openers, no writes`);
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
  assert.deepEqual(failures, [], 'Draft reader widths with failures');
}

module.exports = { checkDraftReaderContentFirst };
if (require.main === module) {
  checkDraftReaderContentFirst().catch(error => {
    console.error(error);
    process.exitCode = 1;
  });
}
