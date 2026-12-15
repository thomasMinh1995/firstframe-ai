// Real local UI; every project/image request is intercepted. No model or saved user data is used.
const {chromium}=require('playwright');
const assert=require('node:assert/strict');
const os=require('node:os'),path=require('node:path');
const {randomUUID:uuid}=require('node:crypto');
const {setup,fullProject}=require('./onboarding.browser.cjs');
const fixture=require('../../docs/evaluations/m3-scene-review-qwen7b-2026-10-27/inputs.json')[0].project;
const base=process.env.TOUR_TEST_URL || 'http://localhost:3033';
const pixel=Buffer.from('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+a3XcAAAAASUVORK5CYII=','base64');
async function readerHierarchy(browser, width) {
  const p = structuredClone(fixture);
  const selected = { id: uuid(), created_at: p.updated_at, source_revision: p.revision,
    source_version_id: 'current', screenplay: structuredClone(p.screenplay) };
  p.screenplay_selections = [selected];
  p.screenplay_handoff = selected;
  const t = await setup(browser, { projects: [p], viewport: { width, height: 900 } });
  const { page, mock } = t;
  try {
    await page.goto(base + '/workspace?project=' + p.id);
    if (width <= 760) await page.locator('.workspace-mobile-toggle').press('Enter');
    await page.locator('button[aria-controls="workspace-export"]:enabled').press('Enter');
    await page.waitForFunction(() => document.activeElement?.id === 'workspace-export');
    await page.keyboard.press('Tab');
    const picker = page.locator('.screenplay-version-picker select');
    assert.ok(await picker.evaluate(el => document.activeElement === el && el.matches(':focus-visible')));
    const handoff = page.locator('.screenplay-handoff');
    const summary = handoff.locator(':scope > summary');
    await page.locator('.screenplay-export-actions button').last().press('Tab');
    assert.ok(await summary.evaluate(el => el === document.activeElement && el.matches(':focus-visible')),
      'Tab after source inspection must reach the saved PDFs disclosure');
    await page.keyboard.press('Enter');
    await page.keyboard.press('Tab');
    assert.ok(await handoff.locator('select').evaluate(el => el === document.activeElement));
    await summary.press('Space');
    await page.locator('.workspace-tool-picker select').selectOption('pdf');
    assert.ok(await handoff.evaluate(el => el.open && document.activeElement === el.querySelector('summary')),
      'The PDF shortcut opens the same panel and focuses its summary');
    await page.keyboard.press('Space');
    const layout = await page.evaluate(async () => {
      await document.fonts.ready;
      scrollTo(0, 0);
      const rect = selector => document.querySelector(selector).getBoundingClientRect();
      const first = document.querySelector('.screenplay-reading [data-reading-scene] .script-copy');
      return {
        version: rect('.screenplay-version-picker').bottom,
        text: first.getBoundingClientRect().top + parseFloat(getComputedStyle(first).lineHeight),
        lastScene: rect('.screenplay-reading > .screenplay-full-text article:last-child').bottom,
        confirm: rect('#workspace-export-choice').top,
        overflow: document.documentElement.scrollWidth - innerWidth,
      };
    });
    assert.ok(layout.version < layout.text && layout.text <= 900 && layout.lastScene <= layout.confirm && !layout.overflow,
      'Show a full first line on entry and put PDF confirmation after all scenes at ' + width + ': ' + JSON.stringify(layout));

    await page.goto(base + '/library?project=' + p.id);
    await page.locator('.library-scene').first().waitFor();
    const current = page.locator(width <= 760 ? '.library-tabs button[aria-pressed=true]' : '.library-versions button[aria-pressed=true]');
    const colors = await current.evaluate(node => {
      const style = getComputedStyle(node);
      return [style.backgroundColor, style.color];
    });
    assert.deepEqual(colors, ['rgb(32, 35, 66)', 'rgb(255, 249, 239)'], 'Use the same indigo selection as the workspace steps');
    assert.ok(await page.locator('.library-script-text .script-copy').first().evaluate(el =>
      el.getBoundingClientRect().top + parseFloat(getComputedStyle(el).lineHeight) <= innerHeight));
    assert.ok(mock.calls.every(c => c.method === 'GET'));
    console.log('PASS readerHierarchy', width, layout);
  } finally { await t.close(); }
}


(async()=>{
 const browser=await chromium.launch({channel:'chrome',headless:true});
 const restoreFocusFailures=[];
 try{
  for (const width of [320, 390, 768, 1440]) await readerHierarchy(browser, width);
  for(const width of [1280,897,320,390,1440]){
   const p=structuredClone(fixture);p.id='library-test';p.title='Thư viện kiểm thử';
   const script=p.screenplay;script.version=3;
   const originalSource=structuredClone(script.source_outline);
   script.scenes.forEach((s,i)=>{s.heading='NỘI. CÙNG TÊN — CHIỀU';s.blocks[0].text=('Nội dung dài của cảnh '+(i+1)+'.\n').repeat(12);});
   const old=structuredClone(script);old.version=2;old.source_outline.version=2;
   old.source_outline.scenes[0].action='NGUỒN LỊCH SỬ PHẢI GIỮ RIÊNG';
   old.scenes[0].blocks[0].text='Nội dung lịch sử.';
   p.screenplay_versions=[{id:uuid(),created_at:p.updated_at,screenplay:old}];
   p.scene_sketches=script.source_outline.scenes.map(s=>({id:uuid(),scene_id:s.id,created_at:p.updated_at,source_revision:p.revision,
    source_content:'source',source_outline:structuredClone(script.source_outline),instructions:'',prompt:'',prompt_version:'v1',provider:'fake',model:'fake',parameters:{},status:'ready',asset_id:uuid(),error:null,duration_seconds:1}));
   p.selected_scene_sketches=Object.fromEntries(p.scene_sketches.map(s=>[s.scene_id,s.id]));
   const empty=fullProject('empty');
   const t=await setup(browser,{projects:[p,empty],viewport:{width,height:1000}});const {page,mock,context}=t;
   let missing=false,failRestore=true;
   await context.route('**/scene-sketches/*/image',route=>missing?route.fulfill({status:404}):route.fulfill({contentType:'image/png',body:pixel}));
   await context.route('**/screenplay-versions/*/restore',route=>{
    const body=route.request().postDataJSON(),project=mock.projects.find(x=>x.id===p.id);
    mock.calls.push({method:'POST',pathname:new URL(route.request().url()).pathname,body});
    if(failRestore)return route.fulfill({status:409,contentType:'application/json',headers:{'access-control-allow-origin':'*'},body:JSON.stringify({detail:'Bản đã thay đổi; chưa khôi phục.'})});
    assert.equal(body.revision,project.revision);
    project.screenplay_versions.push({id:uuid(),created_at:project.updated_at,screenplay:structuredClone(project.screenplay)});
    project.screenplay=structuredClone(old);project.screenplay.version=4;project.revision++;
    return route.fulfill({contentType:'application/json',headers:{'access-control-allow-origin':'*'},body:JSON.stringify(project)});
   });
   await page.goto(`${base}/library?project=${p.id}`);
   const tabs=page.getByRole('navigation',{name:'Loại nội dung đã lưu'});
   const versions=page.getByRole('complementary',{name:'Các phiên bản kịch bản'});
   const versionPicker=versions.getByLabel('Bản để đọc và đối chiếu',{exact:true});
   const selectVersion=version=>width<=760?versionPicker.selectOption(version.id)
    :versions.getByRole('button',{name:new RegExp(`^Phiên bản ${version.screenplay.version}\\b`)}).click();
   await page.getByRole('heading',{name:'Bản đã lưu',exact:true}).waitFor();
   assert.equal(await tabs.getByRole('button',{name:'Kịch bản',exact:true}).getAttribute('aria-pressed'),'true');
   const scenes=page.locator('.library-scene');assert.equal(await scenes.count(),script.scenes.length);
   assert.equal(await page.locator('.library-attachment').count(),script.scenes.length);
   assert.equal(await page.locator('.library-attachment img').count(),script.scenes.length);
   // Identical scene headings still open the correct source by immutable scene ID.
   const opener=scenes.nth(1).getByRole('button',{name:/Xem dàn cảnh nguồn của cảnh 2/});
   await opener.click();
   const source=page.locator('.library-source:visible,.library-mobile-source:visible');
   assert.match(await source.innerText(),new RegExp('Cảnh 2'));
   assert.ok((await source.innerText()).includes(originalSource.scenes.find(s=>s.id===script.scenes[1].source_scene_id).action));
   await source.getByRole('button',{name:'Đóng Dàn cảnh',exact:true}).press('Escape');
   assert.ok(await opener.evaluate(node=>node===document.activeElement));
   assert.equal(await source.count(),0);
   const image=scenes.first().getByRole('button',{name:'Xem hình phác cảnh 1',exact:true});await image.click();
   const preview=page.getByRole('dialog',{name:'Hình phác · Cảnh 1',exact:true});assert.equal(await preview.evaluate(n=>n.matches(':modal')),true);
   await preview.press('Escape');await preview.waitFor({state:'detached'});await image.waitFor();
   await page.waitForFunction(()=>document.activeElement?.getAttribute('aria-label')==='Xem hình phác cảnh 1');
   // Historical script reads its own source and never borrows mismatched current images.
   await selectVersion(p.screenplay_versions[0]);
   await page.getByText('Nội dung lịch sử.',{exact:true}).waitFor();
   assert.match(await source.innerText(),/NGUỒN LỊCH SỬ PHẢI GIỮ RIÊNG/);
   assert.equal(await page.locator('.library-attachment img').count(),0);
   assert.equal(await page.locator('.library-image-empty').count(),script.scenes.length);
   const emptyImage = await page.locator('.library-image-empty').first().evaluate(element => {
     const style = getComputedStyle(element);
     return [style.color, style.backgroundColor];
   });
   assert.deepEqual(emptyImage, ['rgb(87, 89, 105)', 'rgb(245, 243, 239)'],
     'The small empty-image label uses the AA-tested muted text and workspace background');
   assert.equal(await page.locator('.intro').evaluate(n => getComputedStyle(n).backgroundColor),
     'rgb(32, 35, 66)', 'Keep the indigo project header when switching versions');
   await tabs.getByRole('button',{name:'Dàn cảnh',exact:true}).click();await page.getByRole('heading',{name:'Dàn cảnh đang lưu',exact:true}).waitFor();
   await tabs.getByRole('button',{name:'Story plan',exact:true}).click();await page.getByRole('heading',{name:'Story plan đang lưu',exact:true}).waitFor();
   await tabs.getByRole('button',{name:'Kịch bản',exact:true}).click();
   assert.equal(mock.calls.filter(c=>c.method!=='GET').length,0,'browsing, versions, sources and images must never write/call AI');
   assert.deepEqual(mock.projects[0].screenplay.source_outline,originalSource);
   // Restore failure keeps the selected history and source. Successful restore preserves all other stages.
   const outline=structuredClone(mock.projects[0].scene_outline),draft=structuredClone(mock.projects[0].draft);
   await page.setViewportSize({width,height:900});
   const restore=page.getByRole('button',{name:'Khôi phục kịch bản này',exact:true});
   const confirmation='Đã khôi phục kịch bản. Bản hiện tại · Phiên bản 4.';
   await restore.press('Enter');await page.getByText('Bản đã thay đổi; chưa khôi phục.',{exact:true}).waitFor();
   assert.equal(await page.getByRole('status').filter({hasText:confirmation}).count(),0);
   assert.equal(mock.projects[0].screenplay.version,3);await page.getByText('Nội dung lịch sử.',{exact:true}).waitFor();
   failRestore=false;await restore.press('Enter');
   await page.waitForFunction(()=>document.querySelector('.library-versions button[aria-pressed="true"]')?.textContent.includes('Phiên bản 4'));
   if(width<=760)assert.equal(await versionPicker.inputValue(),'current');
   const recovery=await page.evaluate(async confirmation=>{
    await new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)));
    const status=Array.from(document.querySelectorAll('.library-document [role="status"]'))
      .find(node=>node.textContent?.trim()===confirmation);
    const box=status?.getBoundingClientRect();
    const hit=box && document.elementFromPoint(box.left+box.width/2,box.top+box.height/2);
    return {present:!!status, focus:status===document.activeElement,
      visible:!!box && box.top>=0 && box.bottom<=innerHeight && !!hit && status.contains(hit),
      active:document.activeElement?.tagName};
   },confirmation);
   if(!recovery.present||!recovery.focus||!recovery.visible)restoreFocusFailures.push({width,...recovery});
   else {
    await page.keyboard.press('Tab');
    assert.ok(await page.evaluate(()=>document.activeElement?.closest('.library-document')),
      'Tab after the restore confirmation must continue in the saved script');
    console.log(`PASS ${width}×900: restoration announces and focuses the new current version`);
   }
   assert.deepEqual(mock.projects[0].scene_outline,outline);assert.deepEqual(mock.projects[0].draft,draft);
   assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),true);
   await page.setViewportSize({width,height:1000});
   if(width===1280||width===390)await page.screenshot({path:path.join(os.tmpdir(),`firstframe-saved-library-${width}.png`),fullPage:true});
   await page.locator('#project-picker').selectOption('empty');await page.getByRole('heading',{name:'Chưa có kịch bản đã lưu',exact:true}).waitFor();
   assert.equal(await page.locator('.library-scene,.library-attachment').count(),0,'project switch clears old script/images');
   // An unavailable image is reported without losing the scene text.
   missing=true;
   for(const sketch of mock.projects[0].scene_sketches){sketch.id=uuid();mock.projects[0].selected_scene_sketches[sketch.scene_id]=sketch.id;}
   const previous=mock.projects[0].screenplay_versions.find(version=>version.screenplay.version===3);
   await page.locator('#project-picker').selectOption(p.id);await selectVersion(previous);
   await page.getByText(/Tệp ảnh thiếu hoặc lỗi/).first().waitFor();assert.equal(await scenes.count(),script.scenes.length);
   assert.deepEqual(t.errors,[]);await t.close();
   console.log(`PASS ${width}: script-first layout, every attachment, image dialog/focus, source IDs/history, missing/mismatched images, no browsing writes, restore failure/success, project reset and long content`);
  }
 }finally{await browser.close();}
 assert.deepEqual(restoreFocusFailures,[],'Restore must focus the visible confirmation for the new current version');
})().catch(e=>{console.error(e);process.exitCode=1;});
