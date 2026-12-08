const assert = require('node:assert/strict');
const { randomUUID } = require('node:crypto');

const api = 'http://127.0.0.1:8034';
const editable = project => Object.fromEntries(
  ['revision', 'title', 'idea', 'constraints', 'answers', 'draft', 'response_language'].map(key => [key, project[key]]),
);

async function seedScreenplay(context, seed, incomplete = false) {
  async function req(endpoint, method, data) {
    const response = await context.request.fetch(api + endpoint, { method, data });
    assert.ok(response.ok(), await response.text());
    return response.json();
  }
  let project = await req('/api/projects', 'POST');
  const endpoint = '/api/projects/' + project.id;
  project = await req(endpoint, 'PUT', { ...editable(project), title: 'QA · Lá thư ngày mưa', idea: seed.idea, draft: seed.draft });
  project = await req(endpoint + '/scene-outline', 'POST', { revision: project.revision, source_version_id: 'current' });
  const outlineScenes = [{ id: randomUUID(), title: 'NỘI. BẾP NHÀ – ĐÊM', action: 'Mẹ đặt lá thư xuống bàn.' }];
  if (incomplete) outlineScenes.push({ id: randomUUID(), title: 'NGOẠI. MÁI HIÊN – SÁNG', action: 'Hương nhìn ra ngõ.' });
  project = await req(endpoint, 'PUT', {
    ...editable(project), scene_outline: {
      id: project.scene_outline.id, version: project.scene_outline.version,
      scenes: outlineScenes,
    },
  });
  project = await req(endpoint + '/screenplay', 'POST', { revision: project.revision, request_id: randomUUID() });
  return req(endpoint, 'PUT', {
    ...editable(project), screenplay: {
      id: project.screenplay.id, version: project.screenplay.version, scenes: project.screenplay.scenes.map((scene, index) => ({
        ...scene, blocks: index === 0 ? [{
          id: randomUUID(), kind: 'action', speaker: '',
          text: incomplete ? 'Mẹ đặt lá thư xuống bàn. Hương nhìn ra cửa.\n'.repeat(30) : 'Mẹ đặt lá thư xuống bàn.',
        }] : [],
      })),
    },
  });
}


// Explicit selection replaces the former automatic first scene; legacy suites keep testing the block editor.
async function openScriptScene(area, index = 0, {legacy = false} = {}) {
  await area.getByRole('navigation', {name: 'Các cảnh kịch bản'}).getByRole('button').nth(index).click();
  if (legacy) {
    // Existing workflow suites exercise the controls inside the optional support panels.
    for (const cls of ['screenplay-source','screenplay-writing-tools','screenplay-feedback-tools']) {
      const details=area.locator(`.screenplay-tools > .${cls}`);
      if (!await details.evaluate(e=>e.open)) await details.locator(':scope > summary').click();
    }
    const toggle = area.getByRole('button', {name: 'Dùng editor dạng khối', exact: true});
    if (await toggle.count()) await toggle.click();
  }
}
async function checkExportKeyboardNavigation(page, opener) {
  const heading = page.locator('#workspace-export');
  const picker = page.locator('.screenplay-export').getByLabel('Bản để đọc và đối chiếu', { exact: true });
  const position = locator => locator.evaluate(node => {
    const rect = node.getBoundingClientRect();
    const bar = document.querySelector('.save-toolbar')?.getBoundingClientRect();
    const covered = !!bar && rect.top < bar.bottom && rect.bottom > bar.top
      && rect.left < bar.right && rect.right > bar.left;
    return {
      top: Math.round(rect.top), bottom: Math.round(rect.bottom),
      visible: rect.height > 0 && rect.top >= 0 && rect.bottom <= innerHeight && !covered,
      covered, focused: node === document.activeElement,
    };
  });

  await opener.press('Enter');
  await heading.waitFor();
  await page.evaluate(() => new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve))));
  const title = await position(heading);
  const beforeTab = await position(picker);
  await page.keyboard.press('Tab');
  const afterTab = await position(picker);
  const positions = JSON.stringify({ title, beforeTab, afterTab });
  assert.ok(title.focused && title.visible, `The focused export heading must be visible: ${positions}`);
  assert.ok(beforeTab.visible && afterTab.focused && afterTab.visible, `Tab must reach the unobscured version picker: ${positions}`);
}
module.exports = {openScriptScene, checkExportKeyboardNavigation, seedScreenplay};
