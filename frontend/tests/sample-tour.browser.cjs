const assert=require('node:assert/strict');
const {execFileSync}=require('node:child_process');
const {chromium}=require('playwright');
const {setup,analysis}=require('./onboarding.browser.cjs');
const {openWorkspaceNavigation}=require('./workspace-browser-helpers.cjs');
const story = {...require('../../docs/evaluations/m3-scene-review-qwen7b-2026-10-27/inputs.json')[0].project, analysis:analysis()};
const {landingExample}=require('../app/sampleProject.ts');
const root=process.env.TOUR_TEST_URL || 'http://127.0.0.1:3034';
const key='firstframe:onboarding:v2';
const link='a[href="/sample/tour"]';
const normalize=text=>text.replace(/\s+/g,' ').trim();

async function exercise(browser,width,en=false){
  const data=width===390?[story]:[];
  const storage=data.length?JSON.stringify({version:4,status:'paused',stepId:'script',projectId:story.id}):undefined;
  const {page:origin,context,mock,close}=await setup(browser,{projects:data,storage,mock:{failSave:true},viewport:{width,height:width===320?568:width===390?844:900}});
  try{
    const field=origin.locator('.script-heading-input');
    const snapshot=()=>field.evaluate(el=>[el.value,el.selectionStart,el.selectionEnd,document.querySelector('#save-error')?.textContent]);
    let draft;
    if(data.length){
      await origin.locator('.project-switcher[open]>summary').click();
      await (await openWorkspaceNavigation(origin)).locator('[aria-controls="workspace-script"]').click();
      await origin.locator('[data-script-scene]').first().click();
      await field.fill('Cảnh sửa dở');
      await origin.locator('#save-error').waitFor();
      await field.evaluate(el=>el.setSelectionRange(1,3));
      await origin.locator('#tour-help').click();
      draft=await snapshot();
    }
    const calls=structuredClone(mock.calls);
    const entry=origin.locator(link);
    assert.equal(await entry.count(),1,'A separate sample tour entry is required');
    const requests=[];
    context.on('request',r=>{if(r.url().includes('/api/'))requests.push(r.url())});
    const next=context.waitForEvent('page');
    await entry.press('Enter');
    const p=await next;
    await p.waitForLoadState();
    assert.equal(p.url(),new URL('/sample/tour',root).href);
    assert.equal(await p.evaluate(()=>window.opener===null),true);
    const click=async name=>{
      const btn=p.getByRole('button',{name,exact:true});
      await btn.press('Enter');
      assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),name);
    };
    const exitAndResume=async()=>{
      if(width!==1440)return;
      const heading=p.locator('main h2');
      const title=await heading.innerText();
      await click('Thoát tour');
      await click('Tiếp tục trải nghiệm');
      assert.equal(await heading.innerText(),title);
    };
    await p.locator('main h2').waitFor();
    await exitAndResume();
    await click('Dùng ý tưởng mẫu');
    await click('Cùng làm rõ ý tưởng');
    await exitAndResume();
    if(width!==320)await click('Giữ chi tiết Huy dắt xe');
    await click('Tạo khung truyện');
    await p.reload();
    await p.getByText(width===320?'Mẫu đề xuất':'Bạn đã chọn',{exact:true}).waitFor();
    await exitAndResume();
    await click('Dùng khung này');
    await exitAndResume();
    await click('Bắt đầu dàn cảnh từ bản đã chọn');
    await click('Cảnh 4 · Bếp nhà Huy');
    await click('Lưu bản dàn cảnh để viết tiếp');
    await exitAndResume();
    await p.locator('summary').filter({hasText:'Bắt đầu từ dàn cảnh nào?'}).press('Enter');
    await click('Bắt đầu viết từ bản dàn cảnh này');
    await click('Cảnh 4 · Bếp nhà Huy');
    await click('Lưu kịch bản');
    await exitAndResume();
    const reader=p.locator('[data-sample-reader]');
    assert.match(await reader.innerText(),/Mẹ cảm ơn con đã đi mua vải/);
    await click('Trước');
    await click('Dùng câu mời');
    await click('Lưu kịch bản');
    if(en){
      await p.locator('#ui-language').selectOption('en');
      await p.getByText('Read & export',{exact:true}).first().waitFor();
    }
    const downloadName=en?'Select this version & download PDF':'Chọn bản đã đọc & tải PDF';
    if(width===320){
      const alert=p.locator('main').getByRole('alert').filter({hasText:'Chưa tải được đúng tệp PDF'});
      await p.route('**/*.pdf',r=>r.fulfill({contentType:'application/pdf',body:'incorrect'}),{times:1});
      await click(downloadName);
      await alert.waitFor();
      await p.route('**/*.pdf',r=>r.abort('internetdisconnected'),{times:1});
      const failed=p.waitForEvent('requestfailed',req=>req.url().endsWith('.pdf'));
      await click(downloadName);
      await failed;
      await alert.waitFor();
    }
    const downloads=[];
    p.on('download',file=>downloads.push(file.suggestedFilename()));
    if(width===1440){
      let resume;
      const hold=new Promise(resolve=>{resume=resolve});
      await p.route('**/*.pdf',async route=>{await hold; await route.continue()},{times:1});
      const pending=p.waitForRequest('**/*.pdf');
      await click(downloadName);
      await pending;
      assert.ok(await p.getByRole('button',{name:'Đang chuẩn bị PDF…'}).isDisabled());
      await p.locator('#sample-version').selectOption('before');
      resume();
    }
    for(const version of ['after','before']){
      await p.locator('#sample-version').selectOption(version);
      const text=normalize(await reader.innerText());
      assert.ok(text.endsWith(landingExample[version]));
      const download=p.waitForEvent('download');
      await click(downloadName);
      const file=await download;
      assert.equal(file.suggestedFilename(),'vai-dau-mua-v1-'+version+'.pdf');
      const pdf=execFileSync('python3',['-c',
        'import sys,pypdf; print(" ".join(p.extract_text() for p in pypdf.PdfReader(sys.argv[1]).pages))',await file.path()],{encoding:'utf8'});
      assert.equal(normalize(pdf.replace(/^\d+\s*$/gm,'')),text);
    }
    assert.deepEqual(downloads,['vai-dau-mua-v1-after.pdf','vai-dau-mua-v1-before.pdf']);
    if(width===320){
      for(let i=0;i<4;i++)await click('Trước');
      await click('Giữ chi tiết Huy dắt xe');
      await click('Tạo khung truyện');
      await p.reload();
      await p.getByText('Bạn đã chọn',{exact:true}).waitFor();
      await click('Dùng khung này');
      await p.getByRole('button',{name:'Bắt đầu dàn cảnh từ bản đã chọn'}).waitFor();
      assert.deepEqual(await p.evaluate(()=>JSON.parse(sessionStorage.getItem('firstframe:sample-tour:v1')).saved),['before','after']);
      await click('Thoát tour');
      await click('Tiếp tục trải nghiệm');
      p.once('dialog',dialog=>dialog.dismiss());
      await click('Bắt đầu lại');
      await p.locator('#sample-source').waitFor();
      p.once('dialog',dialog=>dialog.accept());
      await click('Bắt đầu lại');
      await p.getByRole('button',{name:'Dùng ý tưởng mẫu'}).waitFor();
    }
    assert.deepEqual(requests,[]);
    assert.equal(await origin.evaluate(k=>localStorage.getItem(k),key),storage??null);
    assert.deepEqual(mock.projects,data);
    assert.deepEqual(mock.calls,calls);
    if(data.length)assert.deepEqual(await snapshot(),draft);
    console.log('PASS sample tour',width,en?'EN':'VI');
  }finally{await close()}
}
(async()=>{
  const b=await chromium.launch({channel:'chrome'});
  try{
    for(const width of [320,390,1440])await exercise(b,width,width===390&&process.argv.includes('--languages'));
    const p=await b.newPage({viewport:{width:320,height:260},hasTouch:true,reducedMotion:'reduce'});
    await p.addInitScript(()=>{Object.defineProperty(window,'sessionStorage',{get(){throw new Error('denied')}})});
    await p.goto(new URL('/sample',root).href);
    await p.locator(link).click();
    await p.getByText(/không thể nhớ tiến độ/i).waitFor();
    await p.addStyleTag({content:'html {font-size:200% !important}'});
    await p.getByRole('button',{name:'Dùng ý tưởng mẫu'}).tap();
    await p.getByRole('button',{name:'Cùng làm rõ ý tưởng'}).press('Space');
    await p.getByRole('button',{name:'Tạo khung truyện'}).waitFor();
    assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
    await p.setViewportSize({width:568,height:320});
    await p.locator('main h2').focus();
    await p.keyboard.press('Tab');
    assert.equal(await p.evaluate(()=>document.activeElement.tagName),'BUTTON');
    await p.keyboard.press('Shift+Tab');
    assert.ok(await p.getByRole('button',{name:'Bắt đầu lại'}).evaluate(el=>el===document.activeElement));
    console.log('PASS storage denied, touch, 200%, rotation and keyboard');
  }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
