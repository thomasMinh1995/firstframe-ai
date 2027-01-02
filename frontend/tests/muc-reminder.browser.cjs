const assert = require('node:assert/strict');
const { test } = require('node:test');
const { chromium } = require('playwright');
const { setup, project, fullProject } = require('./onboarding.browser.cjs');

test('Mực · nhắc khi thực hành', async t => {
  const browser = await chromium.launch({ channel:'chrome' });
  async function check(name,width,data,run) {
    await t.test(name, async () => {
      const { page:p, close, mock } = await setup(browser,{
        projects:[data], viewport:{ width,height:844 }, mobile:width<400,
      });
      const button = name => p.getByRole('button',{ name,exact:true });
      const cue = button('Chỉ lại');
      const quiet = async () => assert.equal(await cue.count(),0);
      const practice = async (n=2) => {
        await button('Hướng dẫn sử dụng').click();
        await button('Xem tour 7 bước').click();
        for(let i=1;i<n;i++) await button('Tiếp').click();
        await button('Thực hành').click();
        await p.locator('#tour-progress').waitFor();
      };
      try {
        await p.clock.install();
        await run({ p,button,practice,cue,quiet,mock });
      } finally { await close(); }
    });
  }
  try {
    for(const width of [320,390]) await check('30 giây · '+width,width,project(),async ({p,practice,cue,button,quiet,mock}) => {
      await practice();
      const idea=p.locator('#idea');
      await p.locator('#idea:focus').waitFor();
      await p.clock.fastForward(21000);
      await p.keyboard.press('ArrowLeft');
      await p.clock.fastForward(12000);
      await quiet();
      await idea.dispatchEvent('compositionstart');
      await p.clock.fastForward(35000);
      await quiet();
      await idea.dispatchEvent('compositionend');
      await p.clock.fastForward(31000);
      await cue.waitFor({timeout:3000});
      assert.ok(await idea.evaluate(el=>document.activeElement===el));
      assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
      await cue.click();
      await p.locator('[data-tour-action=analyze]:focus').waitFor();
      await p.locator('.muc-ring').waitFor();
      await p.clock.fastForward(61000);
      await quiet();
      assert.equal(mock.calls.filter(c=>c.method!=='GET').length,0);
      assert.equal(await idea.inputValue(),project().idea);
      await button('Cùng làm rõ ý tưởng').click();
      await p.getByText('Bước 3/7',{exact:true}).waitFor();
    });
    await check('Lệch bước · bàn phím',1440,fullProject('p1'),async ({p,button,practice,quiet,cue,mock})=>{
      await practice(3);
      const nav=id=>p.locator('.workspace-stage-nav button[aria-controls="workspace-'+id+'"]');
      await nav('draft').press('Enter');
      await quiet();
      await nav('idea').press('Space');
      await quiet();
      await nav('idea').press('Enter');
      await cue.waitFor({timeout:3000});
      await cue.focus();
      await p.keyboard.press('Tab');
      assert.ok(await button('Để sau').evaluate(el=>el===document.activeElement && el.matches(':focus-visible')));
      await p.keyboard.press('Enter');
      await quiet();
      await p.clock.fastForward(65000);
      await quiet();
      await p.keyboard.press('Escape');
      await p.locator('#tour-progress').waitFor({state:'detached'});
      assert.deepEqual(mock.projects,[fullProject('p1')]);
    });
    await check('Chưa nhập ý tưởng',390,{...project(),idea:''},async ({p,practice,quiet,cue})=>{
      await practice();
      const target=p.locator('[data-tour-action=analyze]:disabled');
      await target.tap({force:true});
      await quiet();
      await target.tap({force:true});
      await cue.waitFor({timeout:3000});
      await cue.click();
      await p.locator('#idea:focus').waitFor();
    });
    await check('EN · keyboard · dialog',1440,project(),async ({p,button,mock})=>{
      await p.locator('#ui-language').selectOption('en');
      const reach = async name => {
        const target=button(name);
        await target.waitFor();
        for(let i=0;i<60;i++) {
          if(await target.evaluate(el=>el===document.activeElement)) {
            assert.ok(await target.evaluate(el=>el.matches(':focus-visible')));
            return;
          }
          await p.keyboard.press('Tab');
        }
        assert.fail(name);
      };
      for(const name of ['Help','Take the 7-step tour','Next','Practice']) {
        await reach(name);
        await p.keyboard.press('Enter');
      }
      await p.locator('#idea:focus').waitFor();
      await p.evaluate(()=>document.body.appendChild(document.createElement('dialog')).showModal());
      await p.clock.fastForward(40000);
      assert.equal(await button('Show me again').count(),0);
      await p.evaluate(()=>document.querySelector('dialog:modal').remove());
      await p.clock.fastForward(31000);
      await reach('Show me again');
      await p.keyboard.press('Enter');
      await p.locator('[data-tour-action=analyze]:focus').waitFor();
      await p.keyboard.press('Escape');
      await p.locator('#tour-progress').waitFor({state:'detached'});
      assert.deepEqual(mock.projects,[project()]);
    });
    await check('Dự án mới · chỉ nhắc trong bước hiện tại',1440,project(),async ({p,button,practice,cue,quiet,mock})=>{
      await practice(1);
      await p.locator('[data-tour=new-project]:focus').waitFor();
      await p.clock.fastForward(31000);
      await cue.waitFor({timeout:3000});
      await button('Để sau').click();
      await p.locator('[data-tour=new-project]').click();
      await p.getByText('Bước 2/7',{exact:true}).waitFor();
      await p.clock.fastForward(31000);
      await quiet();
      await button('Thực hành').click();
      await p.locator('#idea:focus').waitFor();
      await p.clock.fastForward(31000);
      await cue.waitFor({timeout:3000});
      assert.equal(mock.calls.filter(c=>c.method==='POST').length,1);
    });
    await check('Ẩn Mực',390,project(),async ({p,button,quiet})=>{
      await button('Hướng dẫn sử dụng').click();
      await button('Ẩn Mực').click();
      await button('Xem tour 7 bước').click();
      await button('Thực hành').click();
      await p.locator('#tour-progress').waitFor();
      await p.clock.fastForward(60000);
      await quiet();
    });
    await check('Chờ phản hồi và thoát',1440,project(),async ({p,button,practice,quiet,mock})=>{
      let release;
      mock.hold=new Promise(resolve=>{release=resolve;});
      try {
        await practice();
        await button('Cùng làm rõ ý tưởng').click();
        await p.clock.fastForward(40000);
        await quiet();
        await button('Bỏ qua').click();
      } finally { release(); }
      await p.clock.fastForward(40000);
      await quiet();
    });
  } finally { await browser.close(); }
});
