const assert = require('node:assert/strict');
const {test} = require('node:test');
const {chromium} = require('playwright');
const {setup, project, fullProject, draft, analysis} = require('./onboarding.browser.cjs');
const story = {...require('../../docs/evaluations/m3-scene-review-qwen7b-2026-10-27/inputs.json')[0].project, analysis:analysis()};

test('Mực · Thực hành',async t=>{
  const browser = await chromium.launch({channel:'chrome'});
  async function check(name,projects,run,width=1280) {
    await t.test(name,async()=>{
      const {page:p,close,mock} = await setup(browser,{projects,viewport:{width,height:844},mobile:width<400});
      const button = name=>p.getByRole('button',{name,exact:true});
      const step = n=>p.getByText('Bước '+n+'/7',{exact:true}).waitFor({timeout:4500});
      const practice = async n=>{
        await button('Hướng dẫn sử dụng').click();
        await button('Xem tour 7 bước').click();
        for(let i=1;i<n;i++) await button('Tiếp').click();
        await button('Thực hành').click();
        await p.locator('#tour-progress').waitFor();
      };
      const status = (status,step)=>p.waitForFunction(([status,step])=>{
        const r=JSON.parse(localStorage.getItem('firstframe:onboarding:v2'));
        return r?.status===status && r.stepId===step;
      },[status,step],{timeout:4000});
      try {await run({p,button,step,practice,mock,status});} finally {await close();}
    });
  }
  function keepSources(mock) {
    // The save payload omits server-owned source snapshots.
    mock.savePatch={
      get screenplay(){return {...story.screenplay,...mock.projects[0].screenplay};},
      get scene_outline(){return {...story.scene_outline,...mock.projects[0].scene_outline};},
    };
  }
  try {
    await check('Tạo → làm rõ → đề xuất → nhận',[],async({p,button,step,practice,mock,status})=>{
      mock.clarifyQuestions=['Ai xuất hiện?'];
      await practice(1);
      await p.locator('[data-tour=new-project]').click();
      await step(2);
      await button('Thực hành').click();
      await p.locator('#idea').fill('Hai người bạn gặp nhau ở bến xe.');
      await status('waiting','idea');
      await button('Cùng làm rõ ý tưởng').click();
      await step(3);
      await button('Thực hành').click();
      await p.locator('#answer-0').fill('Hai người bạn cũ.');
      await status('waiting','choices');
      mock.planPatch={draft:null,applicable_plan_ids:['trial'],plan_generations:[{
        id:'trial',created_at:'2026-12-08T00:00:00Z',source_revision:mock.projects[0].revision,
        source_content:'verified by backend',applied_revision:null,critic_status:'reviewed',feedback:null,
        feedback_source:null,draft:draft(),context:{idea:mock.projects[0].idea,constraints:[],clarifications:[],pending_questions:[]}
      }]};
      await button('Tạo khung truyện').click();
      await step(4);
      await button('Thực hành').click();
      await p.locator('summary').filter({hasText:'Bản đề xuất'}).first().click();
      await status('waiting','draft');
      assert.equal(mock.projects[0].draft,null);
      // Simulate a slow frame during the first handoff to the working draft.
      await p.evaluate(()=>{
        window.stages=[];
        const root=document.querySelector('[data-desktop-stage]');
        for(const type of ['workspace-stage-preview','workspace-stage-change'])
          root.addEventListener(type,e=>window.stages.push(e.detail));
        const frame=window.requestAnimationFrame.bind(window);
        window.requestAnimationFrame=cb=>frame(()=>frame(()=>frame(cb)));
      });
      await button('Dùng khung này').click();
      await step(5);
      const stages=await p.evaluate(()=>window.stages);
      assert.ok(stages.includes('workspace-draft'));
      assert.ok(stages.indexOf('workspace-draft') < stages.indexOf('workspace-outline'));
      assert.equal(mock.calls.filter(c=>c.method==='POST').length,4);
    },390);
    await check('Xong chờ bản lưu', [fullProject('p1')],async({p,button,status,practice,step,mock})=>{
      let release;
      mock.holdSave=new Promise(resolve=>{release=resolve;});
      try {
        await practice(4);
        await p.locator('#draft-logline').fill('Mưa đêm.');
        await button('Xong').click();
        await p.waitForRequest(r=>r.method()==='PUT');
        await status('waiting','draft');
      } finally {release();}
      await step(5);
    });
    await check('Nguồn → sửa → chờ đúng bản lưu',[story],async({p,button,step,practice,status,mock})=>{
      keepSources(mock);
      await practice(5);
      await p.locator('[data-script-scene]').first().click();
      await step(6);
      await button('Thực hành').click();
      const field=p.locator('.script-copy-input').first();
      await field.focus();
      await status('waiting','script');
      let release;
      mock.holdSave=new Promise(resolve=>{release=resolve;});
      try {
        await field.dispatchEvent('compositionstart');
        await field.fill('Gió thổi');
        await status('waiting','script');
        await field.dispatchEvent('compositionend');
        await status('waiting','save');
        await p.waitForRequest(r=>r.method()==='PUT');
        await field.fill('Gió thổi qua mái nhà.');
        await status('waiting','save');
      } finally {release();}
      await status('completed','save');
      assert.equal(await field.evaluate(el=>document.activeElement===el),true);
      assert.equal(mock.calls.filter(c=>c.method==='PUT').length,2);
    });
    await check('Lưu lỗi và thử lại',[story],async({p,button,practice,mock,status})=>{
      keepSources(mock);
      mock.failSave=true;
      await practice(6);
      await p.locator('[data-script-scene]').first().click();
      await p.locator('.script-copy-input').first().fill('Mưa rơi.');
      await p.locator('#save-error').waitFor();
      await status('waiting','save');
      mock.failSave=false;
      await button('Thử lưu lại').click();
      await status('completed','save');
    });
    await check('Hủy sửa và chuyển dự án',[fullProject('p1'),project('p2')],async({p,button,practice,status})=>{
      await practice(4);
      await p.locator('#draft-logline').fill('Chưa quyết định.');
      await button('Hủy').click();
      await status('waiting','draft');
      const menu=p.locator('.project-switcher');
      if (!await menu.evaluate(el=>el.open)) await menu.locator('summary').click();
      await p.locator('#project-picker').selectOption('p2');
      await p.waitForURL(/project=p2/);
      await status('paused','draft');
    });
    await check('Thoát khi chờ phân tích',[project()],async({p,button,practice,mock,status})=>{
      let release;
      mock.hold=new Promise(resolve=>{release=resolve;});
      try {
        await practice(2);
        await button('Cùng làm rõ ý tưởng').click();
        await button('Bỏ qua').click();
      } finally {release();}
      await button('Hướng dẫn sử dụng').click();
      await status('dismissed','idea');
      assert.equal(await p.getByRole('dialog').count(),0);
    });
    await check('Ẩn Mực giữ cách cũ',[],async({p,button,step})=>{
      await button('Hướng dẫn sử dụng').click();
      await button('Ẩn Mực').click();
      await button('Xem tour 7 bước').click();
      await button('Thực hành').click();
      await p.locator('[data-tour=new-project]').click();
      await button('Tiếp tục hướng dẫn').click();
      await step(2);
    });
  } finally {await browser.close();}
});
