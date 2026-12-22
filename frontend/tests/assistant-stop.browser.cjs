// Run against ui_workspace_fixture.py with the language selector and assistant v2 enabled.
const assert=require('node:assert/strict');
const {readFileSync}=require('node:fs');
const {basename}=require('node:path');
const {chromium}=require('playwright');
const {openWorkspaceNavigation}=require('./workspace-browser-helpers.cjs');
const {seedScreenplay,openScriptScene}=require('./screenplay-browser-helpers.cjs');
const ui=process.env.TOUR_TEST_URL||'http://127.0.0.1:3034',api=process.env.NEXT_PUBLIC_API_BASE_URL||'http://127.0.0.1:8034';
for(const url of [ui,api])assert.ok(['127.0.0.1','localhost'].includes(new URL(url).hostname));
assert.ok(basename(process.env.FIRSTFRAME_QA_DIRECTORY).startsWith('firstframe-workspace-'));
const keyboard=process.argv.includes('--keyboard');
const activate=el=>keyboard?el.press('Enter'):el.click();
const seed=JSON.parse(readFileSync(process.env.FIRSTFRAME_QA_DIRECTORY+'/seed.json','utf8'));
const button=(root,name)=>root.getByRole('button',{name,exact:true});
async function scenario(browser,width,en,writing,mode){
  const page=await browser.newPage({viewport:{width,height:900},reducedMotion:'reduce'});
  page.setDefaultTimeout(9000);
  const control=async data=>assert.ok((await page.request.post(api+'/__test/control',{data})).ok());
  const stops=[],starts=[],errors=[];
  page.on('pageerror',e=>errors.push(e.message));
  page.on('request',r=>{
    if(r.url().endsWith('/cancel'))stops.push(r.url());
    if(/screenplay-(proposals|reviews)\/stream/.test(r.url())&&r.method()==='POST')starts.push(r.postDataJSON());
  });
  await page.route('**/*',r=>[ui,api].includes(new URL(r.request().url()).origin)?r.continue():r.abort());
  await page.addInitScript(()=>{
    window.__ffStreamMetrics=[];
    localStorage.setItem('firstframe:onboarding:v2',JSON.stringify({version:3,status:'dismissed',stepId:'new-project',projectId:null}));
  });
  const name=writing?'writing':'feedback';
  const details=page.locator('.screenplay-'+name+'-tools');
  const progress=page.locator('.scene-progress'),mini=page.locator('.scene-progress-mini');
  const stop=button(progress,writing?(en?'Stop generating':'Dừng tạo'):(en?'Stop feedback':'Dừng góp ý'));
  const start=async()=>{
    if(!await details.evaluate(d=>d.open))await activate(details.locator('summary').first());
    if(writing)await activate(button(details,en?'Check revision scope':'Xem phạm vi sửa'));
    const label=writing?(en?'Propose a revision within this scope':'Tạo phương án sửa trong phạm vi này')
      :(en?'Get feedback on this scene':'Nhận góp ý cảnh này');
    if(writing)await details.locator('.revision-create:enabled').waitFor();
    await button(details,label).press('Enter');
  };
  try{
    const source=await seedScreenplay(page.context(),seed,true),root=api+'/api/projects/'+source.id;
    const {revision,title,idea,constraints,answers,draft,response_language,screenplay:{id,version,scenes}}=source;
    scenes[1].blocks=[{id:crypto.randomUUID(),kind:'action',speaker:'',text:'Hương nhìn ra ngõ.'}];
    const update=await page.request.put(root,{data:{revision,title,idea,constraints,answers,draft,response_language,
      screenplay:{id,version,scenes}}});
    assert.ok(update.ok());
    const selection=crypto.randomUUID(),pdf=root+'/screenplay-selections/'+selection+'/pdf';
    const select=await page.request.post(root+'/screenplay-selections',{data:{
      revision:(await update.json()).revision,request_id:selection,source_version_id:'current'}});
    assert.ok(select.ok());
    const project=await select.json(),[kitchen,porch]=project.screenplay.scenes;
    assert.equal(project.screenplay_handoff.id,selection);
    await page.goto(ui+'/workspace?project='+project.id);
    await page.waitForFunction(id=>document.querySelector('#project-picker')?.value===id,project.id);
    if(keyboard){
      const expand=page.locator('.workspace-mobile-toggle[aria-expanded="false"]:visible');
      if(await expand.count())await expand.press('Enter');
      await page.getByRole('navigation',{name:'Hành trình câu chuyện',exact:true}).locator('[aria-controls="workspace-script"]').press('Enter');
      await page.locator('#workspace-script:focus').waitFor();
      await page.locator('.screenplay-scene-list button').first().press('Enter');
      await page.locator('.screenplay-scene-list button[aria-pressed=true]').waitFor();
      if(en)await page.locator('#ui-language').press('e');
    }else{
      await (await openWorkspaceNavigation(page)).locator('[aria-controls="workspace-script"]').click();
      await openScriptScene(page.locator('.screenplay'));
      if(en)await page.locator('#ui-language').selectOption('en');
    }
    if(!await page.locator('dialog[open] .screenplay-tools').count())await activate(button(page,en?'Outline & feedback':'Dàn cảnh & góp ý'));
    await control({hold_provider_stage:'assistant'});
    await start();
    const toggle=button(progress,en?'Show details':'Xem chi tiết');
    await toggle.waitFor();
    if(mode==='legacy'){
      await progress.locator('.scene-progress-track i[data-filled=true]').first().waitFor();
      assert.equal(await stop.count(),0);
      await control({release:true});
      await page.locator('[data-state=ready]').waitFor();
      assert.equal(starts.length,1);assert.equal(stops.length,0);
      console.log('PASS',width,en?'en':'vi',name,mode);
      return;
    }
    await stop.waitFor();
    await toggle.press('Escape');
    await mini.waitFor();
    assert.equal(stops.length,0);
    await activate(page.locator('[data-script-scene="'+porch.id+'"]'));
    await mini.press('Enter');
    await toggle.press('Tab');
    assert.ok(await stop.evaluate(el=>el===document.activeElement));
    await page.keyboard.press('Shift+Tab');
    assert.ok(await toggle.evaluate(el=>el===document.activeElement));
    await page.keyboard.press('Tab');
    assert.ok(await stop.evaluate(el=>el.offsetHeight>=44&&el.scrollWidth<=el.clientWidth&&el.matches(':focus-visible')));
    assert.ok(await progress.evaluate(el=>getComputedStyle(el.querySelector('strong'),'::before').animationName==='none'));
    assert.match(await progress.locator(':scope > span').first().innerText(),en?/Scene 1/:/Cảnh 1/);
    assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
    const op=root+'/operations/'+starts[0].request_id;
    if(mode==='lost')await page.route('**/cancel',async r=>{await r.fetch();await r.abort()});
    let resume;
    const delayed=new Promise(resolve=>{resume=resolve});
    if(mode==='race')await page.route('**/cancel',async r=>{
      await control({release:true});
      await delayed;
      await r.continue();
    });
    if(!keyboard&&mode==='stop'&&width===1280)await stop.evaluate(el=>{el.click();el.click()});
    else await page.keyboard.press('Enter');
    if(mode==='race'){
      await page.locator('[data-state=ready]').waitFor();
      const text=page.locator('.continuous-block textarea').first(),edit='Hương nép sát mái hiên.';
      await text.fill(edit);
      await text.evaluate(el=>el.setSelectionRange(3,3));
      const response=page.waitForResponse(op+'/cancel');
      resume();
      assert.equal((await (await response).json()).status,'completed');
      assert.ok(await text.evaluate((el,value)=>document.activeElement===el&&el.selectionStart===3&&el.value===value,edit));
      assert.equal(await page.locator('.screenplay-scene[data-scene]').getAttribute('data-scene'),porch.id);
      await button(progress,'Xem phương án').press('Enter');
      await details.locator('.screenplay-proposal-text').first().waitFor();
      assert.equal(starts.length,1);assert.equal(stops.length,1);
      console.log('PASS',name,mode);
      return;
    }
    if(mode==='lost'){
      await activate(button(progress,'Kiểm tra kết quả'));
      await progress.getByText('Đang dừng…',{exact:true}).first().waitFor();
      await button(progress,'Kiểm tra kết quả').waitFor();
    }else{
      await progress.getByText(en?'Stopping…':'Đang dừng…',{exact:true}).first().waitFor();
      await page.keyboard.press('Enter');
      await page.waitForFunction(async url=>(await (await fetch(url)).json()).status==='cancel_requested',op);
      assert.equal(await page.locator('[data-state=cancelled]').count(),0);
    }
    assert.equal(starts[0].target_scene_id,kitchen.id);
    assert.deepEqual(stops,[op+'/cancel']);
    await control({release:true});
    if(mode==='lost'){
      await page.waitForFunction(async url=>(await (await fetch(url)).json()).status==='cancelled',op);
      await activate(button(progress,'Kiểm tra kết quả'));
    }
    await progress.getByText(en?'Stopped':'Đã dừng',{exact:true}).first().waitFor();
    assert.equal(starts.length,1);
    assert.equal(await page.locator('.screenplay-scene[data-scene]').getAttribute('data-scene'),porch.id);
    const saved=await (await page.request.get(root)).json();
    assert.deepEqual(saved.screenplay,project.screenplay);
    assert.deepEqual(saved.screenplay_selections,project.screenplay_selections);
    assert.deepEqual(saved.screenplay_handoff,project.screenplay_handoff);
    assert.equal((await (await page.request.get(pdf)).body()).subarray(0,5).toString(),'%PDF-');
    assert.equal(saved[writing?'screenplay_proposals':'screenplay_reviews'].at(-1).status,'discarded');
    if(mode==='stop'){
      const m=await page.evaluate(()=>window.__ffStreamMetrics.at(-1));
      assert.equal(m.outcome,'cancelled');assert.ok(Number.isFinite(m.stopMs));
    }
    if(width===1280&&!en&&mode==='stop'){
      await activate(page.locator('[data-script-scene="'+kitchen.id+'"]'));
      await start();
      await page.locator('.scene-progress[data-state=ready]').waitFor();
      assert.equal(starts.length,2);assert.notEqual(starts[0].request_id,starts[1].request_id);
      assert.equal(stops.length,1);
    }
    assert.deepEqual(errors,[]);
    console.log('PASS',width,en?'en':'vi',name,mode);
  }finally{await control({release:true});await page.close()}
}
(async()=>{
  const browser=await chromium.launch({channel:'chrome',headless:true,args:['--disable-background-networking']});
  try{
    const legacy=process.argv.includes('--legacy');
    for(const width of [1280,320,390])for(const en of [false,true])for(const writing of [false,true])
      await scenario(browser,width,en,writing,legacy?'legacy':'stop');
    if(!legacy)for(const mode of ['lost','race'])await scenario(browser,1280,false,true,mode);
  }finally{await browser.close()}
})().catch(error=>{console.error(error);process.exitCode=1});
