async function openWorkspaceNavigation(page) {
  const nav = page.getByRole('navigation', { name: 'Hành trình câu chuyện', exact: true });
  const collapsed = page.locator('.workspace-mobile-toggle[aria-expanded="false"]:visible');
  if (await collapsed.count())
    await collapsed.click();
  await nav.waitFor();
  return nav;
}

module.exports = { openWorkspaceNavigation };
