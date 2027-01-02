const assert = require('node:assert/strict');
const {test} = require('node:test');
const {chromium} = require('playwright');
const {setup, analysis, fullProject} = require('./onboarding.browser.cjs');
const {openWorkspaceNavigation} = require('./workspace-browser-helpers.cjs');
const {assertUncovered} = require('./guide-draft-run-browser-helpers.cjs');
const story = {...require('../../docs/evaluations/m3-scene-review-qwen7b-2026-10-27/inputs.json')[0].project, analysis:analysis()};
const outline = {...story, screenplay:null, screenplay_versions:[], screenplay_reviews:[], screenplay_proposals:[]};
const settle = page => page.evaluate(() => new Promise(resolve =>
  requestAnimationFrame(() => requestAnimationFrame(() => requestAnimationFrame(resolve)))));

test('Tour khi đang viết', async t => {
  const browser = await chromium.launch({channel:'chrome'});
  try {
    for (const [width,height] of [[320,568],[390,844],[1440,900]]) {
      const check = (name,data,fn,failSave=false) => t.test(name+' '+width,async () => {
        const {page,close,mock} = await setup(browser,{viewport:{width,height},projects:data?[data]:[],mock:{failSave}});
        const button = name => page.getByRole('button',{name,exact:true});
        const tour = async n => {
          await button('Hướng dẫn sử dụng').click();
          await button('Xem tour 7 bước').click();
          for(let i=1;i<n;i++) await button('Tiếp').click();
          await page.getByText('Bước '+n+'/7',{exact:true}).waitFor();
          await settle(page);
        };
        const scene = async () => {
          await (await openWorkspaceNavigation(page)).locator('[aria-controls="workspace-script"]').click();
          await page.locator('[data-script-scene]').first().click();
          const input=page.locator('.script-heading-input');
          await input.focus();
          await input.evaluate(el => el.setSelectionRange(1,3));
          return input;
        };
        try {
          if(await page.locator('.project-switcher[open]').count()) await page.locator('.project-switcher>summary').click();
          await fn(page,tour,button,scene);
          assert.deepEqual(mock.calls.filter(r=>r.method!=='GET').map(r=>r.method),failSave?['PUT']:[]);
          assert.deepEqual(mock.projects,data?[data]:[]);
        } finally {await close();}
      });
      await check('T1 · Đối chiếu nguồn',outline,async(p,tour,b)=>{
        await tour(6);
        assert.match(await p.getByRole('dialog').innerText(),/Bắt đầu từ dàn cảnh nào/);
        await b('Thực hành').click(); await settle(p);
        assert.equal(await p.locator('.screenplay-start[open]>summary:focus').count(),1);
        assert.match(await p.locator('#tour-progress').innerText(),/Bắt đầu viết từ bản dàn cảnh này/);
        await b('Xem bước Lưu').click();
        await p.getByText('Bước 7/7').waitFor();
      });
      await check('T2 · Escape một lớp',story,async(p,tour,b,scene)=>{
        await scene(); await tour(6); await b('Thực hành').click();
        await p.locator('.focus-writing').click();
        await p.locator('.script-heading-input').dispatchEvent('keydown',{key:'Escape',isComposing:true});
        assert.equal(await p.locator('.focus-writing').getAttribute('aria-pressed'),'true');
        await p.keyboard.press('Escape'); await settle(p);
        assert.equal(await p.locator('.focus-writing').getAttribute('aria-pressed'),'false');
        assert.ok(await b('Tiếp tục hướng dẫn').isVisible());
        await p.keyboard.press('Escape'); await settle(p);
        assert.equal(await p.locator('.tour-notice').count(),0);
      });
      await check('T3 · Trở về cảnh',story,async(p,tour,b,scene)=>{
        const field=await scene(); await settle(p);
        const y=await p.evaluate(()=>scrollY);
        // Scrolling to Help can fire before pointerdown while the field is still visible.
        if(width===390) {
          await b('Hướng dẫn sử dụng').scrollIntoViewIfNeeded();
          await settle(p);
        }
        await tour(3);
        assert.equal(await p.evaluate(id=>sessionStorage.getItem('firstframe-stage:'+id),story.id),'workspace-script');
        if(width===320) await b('Đóng hướng dẫn').click();
        else if(width===390) await b('Bỏ qua hướng dẫn').click();
        else await p.keyboard.press('Escape');
        await settle(p);
        assert.deepEqual(await field.evaluate(el=>[el===document.activeElement,el.selectionStart,el.selectionEnd]),[true,1,3]);
        assert.ok(Math.abs(await p.evaluate(()=>scrollY)-y)<3);
        await p.reload(); await p.locator('#tour-help:enabled').waitFor(); await settle(p);
        assert.equal(await p.locator('main').getAttribute('data-desktop-stage'),'workspace-script');
        await tour(1); await p.keyboard.press('Escape'); await settle(p);
        assert.equal(await p.locator('.project-switcher[open]').count(),0);
      });
      const partial = {...outline,scene_handoff:null};
      const scenes = partial.scene_outline.scenes;
      for(const [data,target,label] of [
        [fullProject('new'),'.scene-start select',/Story plan nguồn/],
        [{...partial,scene_outline:{...partial.scene_outline,scenes:[]}},'.scene-heading > button',/Tự thêm cảnh/],
        [{...partial,scene_outline:{...partial.scene_outline,scenes:[scenes[0],{...scenes[1],action:''}]}},'[data-select-scene]',/diễn tiến/],
        [partial,'.scene-next > button',/Lưu bản dàn cảnh để viết tiếp/],
        [story,'[data-script-scene]',/Viết & sửa/],
      ]) await check('T4 · '+target,data,async(p,tour,b)=>{
        await tour(5);
        assert.match(await p.getByRole('dialog').innerText(),label);
        await b('Thực hành').click(); await settle(p);
        assert.equal(await p.locator(target+':focus').count(),1);
        if (target==='[data-select-scene]')assert.ok(await p.locator(target).nth(1).evaluate(el=>el===document.activeElement));
        await assertUncovered(p.locator(target+':focus'),target);
      });
      await check('T5 · Tự lưu',story,async(p,tour)=>{
        await tour(4);
        assert.match(await p.getByRole('dialog').innerText(),/tự lưu.*Đã lưu/);
      });
      await check('T3, T5 · Giữ cảnh khi lỗi lưu',story,async(p,tour,b,scene)=>{
        const field=await scene();
        await field.fill('Cảnh chưa lưu');
        await p.locator('#save-error').waitFor();
        await field.focus();
        await field.evaluate(el=>el.setSelectionRange(1,3));
        await tour(4);
        assert.match(await p.getByRole('dialog').innerText(),/Thử lưu lại/);
        await p.keyboard.press('Escape'); await settle(p);
        assert.deepEqual(await field.evaluate(el=>[el.value,el===document.activeElement,el.selectionStart,el.selectionEnd]),['Cảnh chưa lưu',true,1,3]);
        await tour(4);
        await b('Thực hành').click(); await settle(p);
        assert.equal(await p.locator('#save-error:focus').count(),1);
      },true);
      for (const data of [story,null]) await check('T6 · Vùng sáng '+(data?'đủ bước':'trống'),data,async(p,tour,b)=>{
        await tour(1);
        for(const step of data?['new-project','idea','choices','draft','outline','script']:['new-project']){
          if(step!=='new-project')await b('Tiếp').click();
          await settle(p);
          const hole=await p.locator('.tour-spotlight').boundingBox();
          assert.ok(hole,step);
          const card=await p.locator('.tour-card').boundingBox();
          assert.ok(hole.x+hole.width<=card.x || card.x+card.width<=hole.x ||
            hole.y+hole.height<=card.y || card.y+card.height<=hole.y,step);
          const rect=await (step==='script'?p.locator('[data-script-scene]').first():p.locator('[data-tour="'+step+'"]')).boundingBox();
          assert.ok(Math.abs(rect.x-hole.x-6)<2 && Math.abs(rect.y-hole.y-6)<2,step+' spotlight target');
          assert.ok(rect.y>=0&&rect.y+rect.height<=height,step);
          if(step!=='new-project'){
            const bar=await p.locator('.save-toolbar').boundingBox();
            assert.ok(rect.y>=bar.y+bar.height,step+' covered by toolbar');
          }
        }
        if(!data){await b('Thực hành').click();await settle(p);await assertUncovered(b('Dự án mới'),'new');}
      });
    }
  } finally {await browser.close();}
});
