if (!process.argv.includes('--disabled')) require('./muc-reminder.browser.cjs');
if (!process.argv.includes('--disabled')) require('./muc-auto.browser.cjs');
const {test} = require('node:test');
const assert = require('node:assert/strict');
const {chromium} = require('playwright');
const {setup, project} = require('./onboarding.browser.cjs');

test('Mực · Workspace', async t => {
  const browser = await chromium.launch({channel:'chrome'});
  try {
    for (const width of [1440,320,390]) await t.test(String(width),async () => {
      const {page:p,close,mock} = await setup(browser,{
        viewport:{width,height:width===320?568:844},mobile:width<400,projects:[project()]
      });
      try {
        const button = name => p.getByRole('button',{name,exact:true});
        const pet = button('Mực · Hướng dẫn sử dụng');
        const help = button('Hướng dẫn sử dụng');
        await help.waitFor();
        await p.waitForFunction(() => !document.querySelector('#tour-help').disabled);
        const cue = p.locator('.muc-guide');
        async function checkCue(selector) {
          await cue.waitFor({timeout:3000});
          const box = await cue.boundingBox();
          const target = await p.locator(selector).boundingBox();
          const gap = other => Math.max(box.x-other.x-other.width,other.x-box.x-box.width,
            box.y-other.y-other.height,other.y-box.y-box.height);
          assert.ok(gap(target)>=0 && gap(target)<=16,'Mực beside highlight');
          assert.ok(box.x>=0 && box.x+box.width<=width && box.y>=0 && box.y+box.height<=p.viewportSize().height);
          if (selector==='.tour-spotlight') assert.ok(gap(await p.locator('.tour-card').boundingBox())>=0);
          assert.equal(await cue.evaluate(el=>getComputedStyle(el).transitionDuration),'0s');
          assert.equal(await cue.evaluate(el=>getComputedStyle(el).pointerEvents),'none');
          return box;
        }
        if (process.argv.includes('--disabled')) {
          await help.click();
          await button('Xem tour 7 bước').waitFor();
          assert.equal(await p.locator('.muc-pet').count(),0);
          assert.equal(await button('Ẩn Mực').count(),0);
          await button('Xem tour 7 bước').click();
          await p.locator('.tour-spotlight').waitFor();
          assert.equal(await cue.count(),0);
          return;
        }
        assert.equal(await pet.count(),1,'Mực visible on staging build');
        const {x,y} = await pet.boundingBox();
        const path = [[x+24,y+24],[x-10,y-12],[80,180]];
        if (width<400) {
          const session = await p.context().newCDPSession(p);
          for (const [i,[x,y]] of path.entries()) await session.send('Input.dispatchTouchEvent',{
            type:i?'touchMove':'touchStart',touchPoints:[{x,y}]
          });
          await session.send('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]});
        } else {
          await p.mouse.move(...path[0]); await p.mouse.down();
          for (const point of path.slice(1)) await p.mouse.move(...point);
          await p.mouse.up();
        }
        assert.equal(await help.getAttribute('aria-expanded'),'false');
        assert.ok(Math.abs((await pet.boundingBox()).x-56)<2);
        await p.reload(); await pet.waitFor();
        assert.ok(Math.abs((await pet.boundingBox()).x-56)<2);
        await p.locator('.workspace-page-link').focus(); await p.keyboard.press('Tab');
        assert.ok(await pet.evaluate(el=>el.matches(':focus-visible')));
        await p.keyboard.press('ArrowLeft');
        assert.ok((await pet.boundingBox()).x<55);
        await p.keyboard.press('Enter');
        await button('Đặt lại vị trí Mực').click();
        await button('Ẩn Mực').click();
        await p.keyboard.press('Escape');
        assert.equal(await pet.count(),0);
        await p.reload(); await help.click();
        await button('Xem tour 7 bước').click();
        await p.locator('.tour-spotlight').waitFor();
        assert.equal(await cue.count(),0);
        await p.keyboard.press('Escape');
        await help.click();
        await button('Hiện Mực').click();
        await button('Đóng trợ lý').click();
        assert.ok(Math.abs((await pet.boundingBox()).x-x)<2);
        const idea = p.locator('#idea');
        await idea.focus();
        await idea.evaluate(el => el.setSelectionRange(1,5));
        await pet.click(); await button('Xem tour 7 bước').click();
        await p.getByText('Bước 1/7',{exact:true}).waitFor();
        assert.equal(await pet.isVisible(),false);
        const first = await checkCue('.tour-spotlight');
        await button('Tiếp').click();
        await p.getByText('Bước 2/7',{exact:true}).waitFor();
        const second = await checkCue('.tour-spotlight');
        assert.notDeepEqual(first,second);
        const spot = await p.locator('.tour-spotlight').boundingBox();
        const action = await p.locator('[data-tour-action=analyze]').boundingBox();
        assert.ok(Math.abs(spot.y+6-action.y)<1 && Math.abs(spot.x+6-action.x)<1);
        await p.keyboard.press('Escape'); await pet.waitFor();
        await p.waitForFunction(() => document.activeElement.id==='idea');
        assert.deepEqual(await idea.evaluate(el => [el.selectionStart,el.selectionEnd]),[1,5]);
        assert.equal(await cue.count(),0);
        await pet.click();
        await button('Chỉ chỗ làm rõ').click();
        await checkCue('.muc-ring');
        await p.locator('[data-tour-action=analyze]:focus').waitFor();
        await p.keyboard.press('Tab');
        await cue.waitFor({state:'hidden'});
        await button('Đóng trợ lý').click();
        await pet.click(); await button('Xem tour 7 bước').click();
        await button('Tiếp').click(); await button('Thực hành').click();
        await p.locator('#idea:focus').waitFor();
        await checkCue('.muc-ring');
        await button('Bỏ qua').click();
        await pet.waitFor();
        assert.equal(await cue.count(),0);
        assert.deepEqual(mock.calls.filter(c=>c.method!=='GET'),[]);
        assert.deepEqual(mock.projects,[project()]);
      } finally { await close(); }
    });
    if (!process.argv.includes('--disabled')) await t.test('Practice · narrow margins',async () => {
      for (const height of [524,470]) {
        const {page:p,close} = await setup(browser,{viewport:{width:320,height},mobile:true,projects:[project()]});
        try {
          const button = name => p.getByRole('button',{name,exact:true});
          await button('Mực · Hướng dẫn sử dụng').click();
          await button('Xem tour 7 bước').click();
          await button('Tiếp').click();
          await button('Thực hành').click();
          await p.locator('#idea:focus').waitFor();
          const mark = await p.locator('.muc-ring').boundingBox({timeout:3000});
          const pet = await p.locator('.muc-guide').boundingBox({timeout:3000});
          assert.ok(pet.x>=0 && pet.y>=0 && pet.x+pet.width<=320 && pet.y+pet.height<=height);
          assert.ok(pet.x+pet.width<=mark.x || pet.x>=mark.x+mark.width ||
            pet.y+pet.height<=mark.y || pet.y>=mark.y+mark.height);
        } finally {await close();}
      }
    });
    if (!process.argv.includes('--disabled')) await t.test('Empty idea · resize',async () => {
      const {page:p,close} = await setup(browser,{viewport:{width:1440,height:844},projects:[{...project(),idea:''}]});
      try {
        const button = name => p.getByRole('button',{name,exact:true});
        await button('Mực · Hướng dẫn sử dụng').click();
        await button('Xem tour 7 bước').click();
        await button('Tiếp').click();
        for (const viewport of [{width:1440,height:844},{width:320,height:568}]) {
          await p.setViewportSize(viewport);
          await p.waitForFunction(() => {
            const r = document.querySelector('#idea').getBoundingClientRect();
            const mark = document.querySelector('.tour-spotlight')?.getBoundingClientRect();
            return mark && Math.abs(mark.y+6-r.y)<1 && Math.abs(mark.width-r.width-12)<1
              && document.querySelector('.muc-guide');
          },null,{timeout:4000});
        }
        await button('Thực hành').click();
        await p.locator('#idea:focus').waitFor();
        await p.locator('.muc-ring').waitFor();
      } finally { await close(); }
    });
    if (!process.argv.includes('--disabled')) await t.test('Keyboard · storage denied',async () => {
      const {page:p,close} = await setup(browser,{blockStorage:true,projects:[project()]});
      try {
        await p.locator('#ui-language').selectOption('en');
        const pet = p.getByRole('button',{name:'Mực · Help'});
        await pet.waitFor();
        await p.locator('.workspace-page-link').focus();
        await p.keyboard.press('Tab');
        await p.keyboard.press('Space');
        await p.getByRole('button',{name:'Hide Mực'}).waitFor();
        await p.keyboard.press('Escape');
        await p.waitForFunction(() => document.activeElement.matches('.muc-pet'));
        await p.keyboard.press('ArrowRight');
        await p.setViewportSize({width:320,height:480});
        const box = await pet.boundingBox();
        assert.ok(box.x>=0 && box.y>=0 && box.x+box.width<=320 && box.y+box.height<=480);
      } finally {await close();}
    });
    if (!process.argv.includes('--disabled')) await t.test('Practice · 320×260',async () => {
      const {checkExplore} = require('./guide-save-browser-helpers.cjs');
      await checkExplore(browser,320,260,'history');
      const {page:p,close} = await setup(browser,{viewport:{width:320,height:260},projects:[project()]});
      try {
        const button = name => p.getByRole('button',{name,exact:true});
        const pet = button('Mực · Hướng dẫn sử dụng');
        await pet.click();
        await button('Xem tour 7 bước').click();
        await button('Tiếp').click();
        await button('Thực hành').click();
        await p.locator('#idea:focus').waitFor();
        assert.equal(await pet.isVisible(),false);
        await button('Bỏ qua').click();
        await pet.waitFor();
      } finally {await close();}
    });
  } finally { await browser.close(); }
});
