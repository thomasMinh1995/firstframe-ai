// Isolated sessions, no project access. Run against a build with the selector enabled.
const {chromium} = require("playwright");
const assert = require("node:assert/strict");
const url = process.env.TOUR_TEST_URL || "http://127.0.0.1:3034";

async function check(browser, width) {
  const context = await browser.newContext({viewport:{width,height:900}, reducedMotion:"reduce"});
  const page = await context.newPage();
  const errors = [];
  page.on("pageerror", e=>errors.push(e.message));
  page.on("console", m=>{if (/hydration|did not match/i.test(m.text())) errors.push(m.text())});
  const first = await page.goto(url);
  assert.match(await first.text(), /<html[^>]*lang="vi"/);
  const select = page.locator("#ui-language");
  assert.equal(await select.count(), 1, "One interface language selector on the landing page");
  await page.getByRole("combobox",{name:"Ngôn ngữ giao diện"}).waitFor();
  await page.keyboard.press("Tab");
  for(let i=0; i<12 && !await select.evaluate(el=>el===document.activeElement); i++)
    await page.keyboard.press("Tab");
  assert.ok(await select.evaluate(el=>el.matches(":focus-visible") && getComputedStyle(el).outlineStyle!=="none"));
  await page.evaluate(()=>{window.samePage=true});
  await page.keyboard.press("e");
  await page.keyboard.press("Enter");
  await page.waitForFunction(()=>document.documentElement.lang==="en");
  assert.equal(await page.evaluate(()=>window.samePage),true);
  assert.equal(await select.inputValue(),"en");
  assert.equal(await page.getByRole("combobox",{name:"Interface language"}).count(),1);
  assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
  assert.equal((await context.cookies()).find(c=>c.name==="ff_ui_language")?.value,"en");
  const [en,vi] = await Promise.all([page.reload(),browser.newPage().then(async other=>{
    const html=await (await other.goto(url)).text();
    await other.close();
    return html;
  })]);
  assert.match(await en.text(), /<html[^>]*lang="en"/);
  assert.match(vi, /<html[^>]*lang="vi"/);
  await select.selectOption("vi");
  await page.waitForFunction(()=>document.documentElement.lang==="vi");
  assert.deepEqual(errors,[]);
  await context.close();
}

(async()=>{
  const browser=await chromium.launch({channel:"chrome"});
  try {
    for (const width of [320,390,1440]) await check(browser,width);
    console.log("PASS independent SSR, keyboard, in-place switching, persistence at 320/390/1440");
  } finally {await browser.close()}
})().catch(error=>{console.error(error);process.exitCode=1});
