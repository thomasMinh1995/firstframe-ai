const assert = require("node:assert/strict");
const { chromium } = require("playwright");

(async () => {
  const browser = await chromium.launch({channel:"chrome"});
  try {
    const page = await browser.newPage({viewport:{width:320, height:568}});
    const api = [];
    await page.route("**/api/**", route => {
      api.push(new URL(route.request().url()).pathname);
      return route.abort();
    });
    const root = process.env.TOUR_TEST_URL || "http://127.0.0.1:3034";
    const response = await page.goto(new URL("/sample/tour", root).href);
    assert.equal(response.status(), 200, "Sample tour must be reachable directly");
    const click = name => page.getByRole("button", {name,exact:true}).click();
    await click("Dùng ý tưởng mẫu");
    await click("Cùng làm rõ ý tưởng");
    await click("Tạo khung truyện");
    await page.reload();
    await click("Dùng khung này");
    await click("Bắt đầu dàn cảnh từ bản đã chọn");
    await click("Cảnh 4 · Bếp nhà Huy");
    await click("Lưu bản dàn cảnh để viết tiếp");
    await page.locator("summary").filter({hasText:"Bắt đầu từ dàn cảnh nào?"}).click();
    await click("Bắt đầu viết từ bản dàn cảnh này");
    await click("Cảnh 4 · Bếp nhà Huy");
    await click("Lưu kịch bản");
    const reader = page.locator("[data-sample-reader]");
    assert.match(await reader.innerText(), /Mẹ cảm ơn con đã đi mua vải/);
    await click("Trước");
    await click("Dùng câu mời");
    await click("Lưu kịch bản");
    assert.match(await reader.innerText(), /Ngồi xuống ăn với mẹ đi/);
    await page.locator("#sample-version").selectOption("before");
    assert.match(await reader.innerText(), /Mẹ cảm ơn con đã đi mua vải/);
    assert.deepEqual(api, []);
    console.log("PASS direct sample, reload, both endings, no API");
  } finally {
    await browser.close();
  }
})().catch(error => { console.error(error); process.exitCode = 1; });
