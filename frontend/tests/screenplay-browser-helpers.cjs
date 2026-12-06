const assert = require('node:assert/strict');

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
module.exports = {openScriptScene, checkExportKeyboardNavigation};
