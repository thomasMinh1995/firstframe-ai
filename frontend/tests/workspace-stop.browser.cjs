// ui_workspace_fixture.py, NEXT_PUBLIC_WORKSPACE_STREAM_V2=true and the UI language selector.
const assert = require('node:assert/strict');
const { readFileSync } = require('node:fs');
const { basename } = require('node:path');
const { chromium } = require('playwright');
const { openWorkspaceNavigation } = require('./workspace-browser-helpers.cjs');
const { seedScreenplay, openScriptScene } = require('./screenplay-browser-helpers.cjs');
const ui = process.env.TOUR_TEST_URL || 'http://127.0.0.1:3034', api = process.env.NEXT_PUBLIC_API_BASE_URL || 'http://127.0.0.1:8034';
const dir = process.env.FIRSTFRAME_QA_DIRECTORY;
assert.ok(basename(dir).startsWith('firstframe-workspace-'));
const seed = JSON.parse(readFileSync(dir + '/seed.json', 'utf8'));
const button = (page, name) => page.getByRole('button', {name, exact:true});

async function scenario(browser, width, kind, stage, label, mode = 'stop') {
  const legacy = process.argv.includes('--legacy');
  if (legacy && (kind === 'draft' || mode !== 'stop')) return;
  console.log(width, kind, mode);
  const context = await browser.newContext({viewport:{width,height:900}, reducedMotion:'reduce'});
  const page = await context.newPage();
  page.setDefaultTimeout(9000);
  const send = async (url, method = 'GET', data) => {
    const res = await context.request.fetch(api + url, {method, data});
    assert.ok(res.ok(), await res.text());
    return res.json();
  };
  const control = data => send('/__test/control','POST',data);
  const errors = [], stops = [];
  page.on('pageerror', e => errors.push(e.message));
  page.on('request', r => { if (r.method() === 'POST' && r.url().endsWith('/cancel')) stops.push(r.url()); });
  await context.addInitScript(() => localStorage.setItem('firstframe:onboarding:v2',
    JSON.stringify({version:3,status:'dismissed',stepId:'new-project',projectId:null})));
  try {
    let project = seed;
    const draft = kind === 'draft';
    if (kind === 'clarify' || draft) {
      const p = await send('/api/projects','POST');
      project = await send('/api/projects/' + p.id, 'PUT', {revision:p.revision,title:'Vải đầu mùa',idea:'Mẹ nhắc muốn ăn vải đầu mùa. Huy đạp xe đi mua. “Ngồi xuống ăn với mẹ đi.”',
        constraints:[],answers:[],draft:null,response_language:'vi'});
    } else if (stage === 'assistant') project = await seedScreenplay(page.context(),seed);
    const path = '/api/projects/' + project.id;
    await page.goto(ui + '/workspace?project=' + project.id);
    await page.waitForFunction(id => document.querySelector('#project-picker')?.value === id && document.querySelector('.project-fields:not([inert])'),project.id);
    const step = {plan:'choices',review:'draft','scene-suggestions':'outline','scene-sketches':'outline','screenplay-sketches':'script'}[kind];
    if (step) await (await openWorkspaceNavigation(page)).locator('[aria-controls="workspace-'+step+'"]').press('Enter');
    if (kind === 'scene-suggestions') {
      await button(page,'Bắt đầu dàn cảnh từ bản đã chọn').click();
      await page.locator('.scene-outline .scene-suggestions > summary').click();
    } else if (kind === 'scene-sketches') {
      await page.locator('[data-select-scene]').first().click();
      await page.getByRole('tab',{name:'Phác hình',exact:true}).click();
    } else if (kind === 'screenplay-sketches') {
      await openScriptScene(page.locator('.screenplay'));
      await page.getByRole('region',{name:'Phác hình từ kịch bản'}).locator('summary').first().click();
    }
    if (draft) await button(page,'Tiến độ bản nháp').click();
    if (mode==='unavailable') {
      let calls=0;
      await page.route('**/clarify/stream*',route=>{
        calls++;
        return route.fulfill({status:503,json:{code:'provider_not_configured'},
          headers:{'access-control-allow-origin':ui}});
      });
      await button(page,label).click();
      await button(page,'Tiếp tục tự viết').click();
      await page.waitForFunction(()=>document.activeElement?.id==='idea');
      assert.equal(await page.locator('#idea').inputValue(),project.idea);
      assert.equal(calls,1);
      return;
    }
    await control({hold_provider_stage:stage});
    const started = page.waitForRequest(r => r.method()==='POST' && r.url().includes(path+(draft ? '/draft-runs' : '/'+kind+'/stream')));
    await button(draft ? page.locator('#draft-run') : page,label).press('Enter');
    const request = await started;
    const stop = page.locator('[data-workspace-stop="'+kind+'"] button');
    if (kind === 'plan') await page.locator('#plan-checkpoint-logline').waitFor();
    await page.waitForFunction(async url => !(await (await fetch(url)).json()).awaiting_stage,api+'/__test/state');
    if (legacy) {
      assert.equal(await stop.count(),0);
      await control({release:true});
      await page.waitForFunction(async ([url,kind,revision,id]) => {
        const p = await (await fetch(url)).json();
        if (kind === 'plan') return p.plan_generations.at(-1)?.critic_status === 'reviewed';
        if (id) return p[kind === 'scene-suggestions' ? 'scene_proposals' : kind.replace('-','_')]?.some(s=>s.id===id && s.status==='ready');
        return p.revision > revision;
      },[api+path,kind,request.postDataJSON().revision,request.postDataJSON().request_id]);
      await page.locator('.project-fields:not([inert])').waitFor();
      assert.equal(stops.length,0);
      return;
    }
    await stop.waitFor();
    const id = draft ? request.postDataJSON().request_id : new URL(request.url()).searchParams.get('request_id');
    assert.ok(id);
    const op = path + (draft ? '/draft-runs/' : '/operations/') + id;
    assert.ok(await stop.evaluate(b => {
      const {left,right,top,bottom,height} = b.getBoundingClientRect();
      return !b.closest('[inert]') && height >= 44 && [top+6,bottom-6].every(y=>document.elementFromPoint((left+right)/2,y)===b);
    }));
    const english = kind === 'review';
    if (english) await page.locator('#ui-language').selectOption('en');
    assert.match(await stop.innerText(), english ? /Stop/ : /Dừng/);
    if (kind === 'plan') {
      await button(page,'Đóng bản đọc sớm · Xem bản đang viết và đề xuất đã lưu').press('Enter');
      await page.locator('#workspace-reopen-plan-reading').press('Enter');
      const other = await context.newPage();
      await other.goto(ui + '/workspace?project=' + project.id);
      await (await openWorkspaceNavigation(other)).locator('[aria-controls="workspace-idea"]').click();
      await other.locator('#idea').fill(project.idea+' Tab 2');
      await other.locator('#save-status').filter({hasText:/^Đã lưu$/}).waitFor();
    }
    const editor = page.getByLabel('Editor liền mạch',{exact:true}).locator('textarea');
    if (kind === 'screenplay-sketches') await editor.fill('Ngồi xuống ăn với mẹ đi.');
    await page.keyboard.press('Escape');
    assert.deepEqual(stops, []);
    if (mode === 'interrupted') {
      await page.route(api+op+'/cancel',async r=>r.fulfill({json:{...await send(op+'/cancel','POST'),status:mode}}));
      await stop.click();
      await stop.filter({hasText:/Kiểm tra kết quả/}).waitFor();
      await Promise.all([page.waitForRequest(r=>r.url()===api+op && r.method()==='GET'),stop.click()]);
      return assert.deepEqual(stops,[api+op+'/cancel']);
    }
    if (mode === 'leave') {
      await page.goto('about:blank');
      await control({release:true});
      assert.deepEqual(stops,[]);
      assert.ok(['running','completed'].includes((await send(op)).status));
      return;
    }
    if (mode === 'race') await page.route('**/cancel',async route=>{
      await control({release:true});
      await stop.filter({hasText:/Đã hoàn tất/}).waitFor();
      await route.continue();
    });
    const reply = page.waitForResponse(r => r.request().method()==='POST' && r.url()===api+op+'/cancel');
    if (width === 320) await stop.click();
    else {
      await stop.press('Shift+Tab');
      await page.keyboard.press('Tab');
      assert.ok(await stop.evaluate(b=>b.matches(':focus-visible')));
      await page.keyboard.press('Enter');
    }
    await page.keyboard.press('Enter');
    const response = await (await reply).json();
    assert.deepEqual(stops,[api+op+'/cancel']);
    if (mode === 'race') {
      assert.equal(response.status,'completed');
      assert.equal(await page.locator('[data-writing-return]:visible').count(),0);
      return assert.match(await stop.innerText(),/Đã hoàn tất/);
    }
    assert.equal(draft ? response.cancel_requested : response.status,draft ? true : 'cancel_requested');
    assert.match(await stop.innerText(),english ? /Stopping/ : /Đang dừng/);
    await control({release:true});
    await stop.filter({hasText:english ? /Stopped/ : /Đã dừng/}).waitFor();
    assert.ok(await stop.evaluate(b=>document.activeElement===b));
    await page.locator('.project-fields:not([inert])').waitFor();
    assert.equal((await send(op)).status,'cancelled');
    if (draft) assert.equal(await page.locator('#draft-run .draft-adoption').count(),0);
    if (kind === 'screenplay-sketches') await page.locator('#save-status').filter({hasText:/^Đã lưu$/}).waitFor();
    const after = await send(path);
    assert.deepEqual(after.draft,project.draft);
    assert.deepEqual(after.feedback,project.feedback);
    if (kind === 'plan') {
      await page.locator('#plan-checkpoint-logline').waitFor();
      assert.equal(after.plan_generations.at(-1).critic_status,'failed');
      assert.equal(after.idea,project.idea+' Tab 2');
    }
    if (kind === 'screenplay-sketches') {
      assert.equal(await editor.inputValue(),'Ngồi xuống ăn với mẹ đi.');
      assert.equal(after.screenplay.scenes[0].blocks[0].text,await editor.inputValue());
    }
    assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
    await stop.press('Enter');
    assert.equal(await page.locator('#save-status:focus').count(),1);
    const writes = [];
    page.on('request',r=>{if(r.method()==='POST')writes.push(r.url())});
    const resume = button(page,english?'Continue writing':'Tiếp tục tự viết');
    await resume.waitFor();
    const target = await resume.getAttribute('aria-controls');
    assert.equal(target, draft || kind==='clarify' ? 'idea' : kind==='plan' || kind==='review'
      ? 'workspace-draft' : kind==='screenplay-sketches' ? 'workspace-script' : 'workspace-outline');
    await resume.press('Enter');
    await page.waitForFunction(id=>document.activeElement?.id===id,target);
    assert.deepEqual(writes,[]);
    assert.deepEqual(await send(path),after,'Manual return never adopts a draft or replays the request');
    assert.deepEqual(errors,[]);
  } finally { await control({release:true}); await context.close(); }
}

(async()=>{
  const browser = await chromium.launch({channel:'chrome',headless:true});
  try {
    await scenario(browser,1280,'draft','reasoning','Tạo bản nháp mới');
    await scenario(browser,320,'clarify','reasoning','Cùng làm rõ ý tưởng');
    await scenario(browser,390,'plan','evaluation','Tạo đề xuất khung truyện');
    await scenario(browser,1280,'review','evaluation','Nhận phản hồi trên bản hiện tại');
    await scenario(browser,320,'scene-suggestions','scene_generation','Gợi ý danh sách cảnh ban đầu');
    for (const kind of ['scene-sketches','screenplay-sketches']) await scenario(browser,390,kind,'assistant','Tạo một hình phác');
    for (const mode of ['unavailable','race','leave','interrupted']) await scenario(browser,1280,'clarify','reasoning','Cùng làm rõ ý tưởng',mode);
  } finally { await browser.close(); }
})().catch(e => { console.error(e); process.exitCode=1; });
