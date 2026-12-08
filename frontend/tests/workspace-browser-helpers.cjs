const assert = require('node:assert/strict');

async function openWorkspaceNavigation(page) {
  const nav = page.getByRole('navigation', { name: 'Hành trình câu chuyện', exact: true });
  const collapsed = page.locator('.workspace-mobile-toggle[aria-expanded="false"]:visible');
  if (await collapsed.count())
    await collapsed.click();
  await nav.waitFor();
  return nav;
}

async function readIdeaBounds(page) {
  const idea = page.getByRole('textbox', { name: 'Khoảnh khắc, kỷ niệm hoặc tình huống của bạn', exact: true });
  await idea.waitFor();
  assert.equal(await idea.inputValue(), '');
  return idea.evaluate(async node => {
    await document.fonts.ready;
    window.scrollTo(0, 0);
    await new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)));
    const { top, bottom, left, right } = node.getBoundingClientRect();
    return { top, bottom, left, right, width: innerWidth, height: innerHeight, scrollY, pageWidth: document.documentElement.scrollWidth };
  });
}

function assertIdeaWithinViewport(positions, width) {
  assert.ok(Object.values(positions).every(box => box.width === width && box.height === 900 && box.scrollY === 0
    && box.top >= 0 && box.bottom <= box.height && box.left >= 0 && box.right <= box.width && box.pageWidth <= box.width),
  `The new project's idea field must fit without scrolling at ${width}×900: ${JSON.stringify(positions)}`);
}

module.exports = { openWorkspaceNavigation, readIdeaBounds, assertIdeaWithinViewport };
