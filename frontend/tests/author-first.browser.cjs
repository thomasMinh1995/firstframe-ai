// Start ui_author_first_fixture.py first. No project writes outside the browser.
const assert = require('node:assert/strict');
const {execFileSync} = require('node:child_process');
const {chromium} = require('playwright');
const {openWorkspaceNavigation} = require('./workspace-browser-helpers.cjs');
const ui = 'http://127.0.0.1:3034', api = 'http://127.0.0.1:8034';
const title = 'Chiếc ô cũ', alley = 'NGOẠI. NGÕ – CHIỀU', shop = 'NỘI. TIỆM XE – CHIỀU';
const arrival = 'Lan khép chiếc ô cũ.', returned = 'Bác treo ô cạnh chiếc áo mưa của con gái.';
const lineA = 'Mai lại ghé nhé.', lineB = 'Mai ghé uống trà.';
const button = (scope,name) => scope.getByRole('button',{name,exact:true});
const read = async path => {
  const response = await fetch(api+path,{headers:{connection:'close'}});
  assert.equal(response.status,200);
  return response.json();
};
async function verifyPdf(page, trigger, film, content) {
  const [file] = await Promise.all([page.waitForEvent('download'),trigger.click()]);
  const result = execFileSync(process.env.PYTHON || 'python',['-c',`
import json, sys
from pypdf import PdfReader
pdf = PdfReader(sys.argv[1])
lines = []
for i, page in enumerate(pdf.pages, 1):
    number, *text = page.extract_text().splitlines()
    assert number.strip() == str(i)
    lines.extend(line.strip() for line in text if line.strip())
print(json.dumps([pdf.metadata.title or "", lines]))
`,await file.path()]);
  assert.deepEqual(JSON.parse(result),[film,film ? [film,...content] : content]);
}

async function journey(browser,width,route,mode) {
  const context = await browser.newContext({viewport:{width,height:900},reducedMotion:'reduce',locale:'vi-VN'});
  const writes = [], errors = [];
  await context.route('**/*', r => [ui,api].includes(new URL(r.request().url()).origin) ? r.continue() : r.abort());
  await context.addInitScript(() => localStorage.setItem('firstframe:onboarding:v2',
    JSON.stringify({version:3,status:'dismissed',stepId:'new-project',projectId:null})));
  const page = await context.newPage();
  page.setDefaultTimeout(60000);
  page.on('pageerror',error=>errors.push(error.message));
  context.on('request',r=>{
    const u = new URL(r.url());
    if (u.origin===api && !['GET','OPTIONS'].includes(r.method()))
      writes.push(r.method()+' '+u.pathname.replace(/[0-9a-f-]{36}/gi,':id'));
  });
  const saved = () => page.locator('#save-status').filter({hasText:/^Đã lưu$/}).waitFor();
  const nav = async step => (await openWorkspaceNavigation(page)).locator('[aria-controls="workspace-'+step+'"]').click();
  const area = page.locator('.screenplay'), editor = area.locator('.screenplay-author-fields');
  const action = editor.locator('.script-copy-input').first();
  const saveScript = async () => {
    const save = button(area,'Lưu kịch bản');
    if (await save.isEnabled()) await save.press('Enter');
    await saved();
  };
  const choose = page.locator('#workspace-export-choice');
  const film = route==='blank' ? '' : title;
  try {
    console.log('START',mode,width,route);
    await page.goto(ui+'/workspace');
    await page.locator('#project-picker:enabled').waitFor({state:'attached'});
    const previous = await page.locator('#project-picker').inputValue();
    if (previous) await page.locator('.project-switcher > summary').click();
    await button(page,'Dự án mới').press('Enter');
    await page.waitForFunction(id=>{
      const value = document.querySelector('#project-picker')?.value;
      return value && value!==id;
    },previous);
    const id = await page.locator('#project-picker').inputValue();
    const project = () => read('/api/projects/'+id);
    const ready = async () => {
      await page.waitForFunction(id=>document.querySelector('#project-picker:enabled')?.value===id,id);
      if (width<400) await page.locator('.workspace-mobile-toggle').waitFor();
    };
    const partial = route==='partial';
    await page.locator('#idea').fill((partial ? 'Phim gồm đúng 2 cảnh. ' : '')+'Trời tạnh. Lan đem chiếc ô cũ trả bác sửa xe. '+returned);
    await page.locator('.idea-settings > summary').click();
    await page.locator('#project-title').fill(route==='A' ? title : 'Dự án mưa');
    await saved();
    if (route==='A') {
      await button(page,'Tự viết khung truyện').press('Enter');
      await page.locator('#section-0').fill(arrival);
      await saved();
      assert.equal((await project()).draft.sections[0].content,arrival);
      await page.reload();
      await ready();
      await nav('draft');
      await button(page,'Lưu và dàn cảnh').press('Enter');
      for (const [name,text] of [[alley,arrival],[shop,returned]]) {
        await button(page,'Tự thêm cảnh').press('Enter');
        const dialog = page.locator('.scene-popover:popover-open');
        await dialog.locator('input[id$="-title"]').fill(name);
        await dialog.getByLabel('Chuyện gì xảy ra trong cảnh này?',{exact:true}).fill(text);
        await button(dialog,'Lưu thay đổi dàn cảnh').press('Enter');
        await saved();
        await page.keyboard.press('Escape');
        await dialog.waitFor({state:'hidden'});
      }
      await button(page,'Lưu bản dàn cảnh để viết tiếp').press('Enter');
      await page.locator('.screenplay-start:not([inert]) > summary').press('Enter');
      await button(page,'Bắt đầu viết từ bản dàn cảnh này').press('Enter');
      await area.locator('.screenplay-scene-list button').first().click();
    } else {
      await button(page,'Viết cảnh đầu').press('Enter');
      await page.locator('#first-scene-action').fill(arrival);
      await page.locator('#first-scene-film').fill(film);
      await button(page,'Đặt tên cảnh').press('Enter');
      await button(page,'Lưu cảnh đầu').press('Enter');
      await page.locator('#first-scene-title').fill(alley);
      await saved();
      await button(page,'Mở dàn cảnh').press('Enter');
      const copy = page.locator('.first-scene-start input');
      assert.equal(await copy.isChecked(),false);
      await copy.check();
      if (route!=='copy') await copy.uncheck();
      await button(page,'Mở trang viết').press('Enter');
      if (partial) {
        const warning = page.locator('.first-scene-start .manual-warning');
        await warning.locator('button.secondary:focus').waitFor();
        assert.match(await warning.innerText(),/Số cảnh đã lưu là 1.*ít nhất 2/);
        assert.equal((await project()).screenplay,null);
        await button(warning,'Vẫn mở bản để tự viết').press('Enter');
      }
    }
    await action.waitFor();
    const opened = await project();
    assert.equal(opened.analysis,null);
    assert.equal(opened.screenplay.scenes[0].blocks.length,Number(route==='copy'));
    assert.equal(await action.inputValue(),route==='copy'?arrival:'');
    const written = route==='copy' ? arrival+' Lan nhìn lên.' : arrival;
    await action.fill(written);
    const expected = [alley,written];
    if (route==='A') {
      await area.locator('.screenplay-scene-list button').nth(1).click();
      await action.fill(returned);
      await button(editor,'Thêm lời thoại').press('Enter');
      await editor.locator('.script-speaker-input').fill('BÁC');
      await editor.locator('.script-dialogue .script-copy-input').fill(lineA);
      expected.push(shop,returned,'BÁC',lineA);
    }
    await saveScript();
    await button(area,'Đọc & xuất PDF').press('Enter');
    if (partial) await page.getByText(/PDF chỉ gồm 1 cảnh/).waitFor();
    await verifyPdf(page,choose,film,expected);
    if (route==='A') {
      const first = (await project()).screenplay_handoff;
      await nav('script');
      await area.locator('.screenplay-scene-list button').nth(1).click();
      await editor.locator('.script-dialogue .script-copy-input').fill(lineB);
      await saveScript();
      await button(area,'Đọc & xuất PDF').press('Enter');
      await verifyPdf(page,choose,film,[...expected.slice(0,-1),lineB]);
      const revised = await project();
      assert.deepEqual(revised.screenplay_selections[0],first);
      if (mode==='disabled') {
        const history = revised.screenplay_versions.find(v=>v.screenplay.id===first.screenplay.id &&
          v.screenplay.version===first.screenplay.version);
        assert.deepEqual(history.screenplay,first.screenplay);
        await page.locator('.screenplay-version-picker select').selectOption(history.id);
        await verifyPdf(page,choose,film,expected);
        await page.getByRole('link',{name:'Mở bản lịch sử trong Bản đã lưu'}).click();
        const library = page.locator('.saved-library');
        await page.waitForFunction(version=>document.querySelector('.library-versions select')?.value===version,history.id);
        await button(library,'Khôi phục kịch bản này').press('Enter');
        await library.locator('.library-restore-notice').waitFor();
        const restored = await project();
        assert.deepEqual(restored.screenplay.scenes,first.screenplay.scenes);
        assert.deepEqual(restored.scene_outline,revised.scene_outline);
        const other = restored.screenplay_versions.at(-1);
        assert.deepEqual(other.screenplay,revised.screenplay);
        await page.goto(ui+'/workspace?project='+id);
        await ready();
        await nav('export');
        await page.locator('.screenplay-version-picker select').selectOption(other.id);
        await verifyPdf(page,choose,film,[...expected.slice(0,-1),lineB]);
        assert.deepEqual((await project()).screenplay,restored.screenplay);
      }
    }
    if (mode==='disabled' && route==='blank' && width===1440) {
      await nav('idea');
      const other = await context.newPage();
      await other.goto(ui+'/workspace?project='+id);
      await other.waitForFunction(id=>document.querySelector('#project-picker:enabled')?.value===id,id);
      await (await openWorkspaceNavigation(other)).locator('[aria-controls="workspace-idea"]').click();
      const edited = 'Trời tạnh. Bác treo áo mưa.', local = 'Lan đứng chờ dưới mái hiên.';
      const put = p => p.waitForResponse(r=>r.request().method()==='PUT' && r.url()===api+'/api/projects/'+id);
      const [ok] = await Promise.all([put(other),other.locator('#idea').fill(edited)]);
      assert.equal(ok.status(),200);
      const [conflict] = await Promise.all([put(page),page.locator('#idea').fill(local)]);
      assert.equal(conflict.status(),409);
      await page.locator('#save-error').waitFor();
      assert.equal(await page.locator('#idea').inputValue(),local);
      const remote = await project();
      assert.equal(remote.idea,edited);
      assert.deepEqual(remote.screenplay,(await ok.json()).screenplay);
      await other.close();
      console.log('Checked concurrent edit');
    }
    assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth+1),false);
    assert.deepEqual(errors,[]);
    const restores = writes.filter(w=>w==='POST /api/projects/:id/screenplay-versions/:id/restore');
    assert.equal(restores.length,Number(route==='A' && mode==='disabled'));
    assert.deepEqual(writes.filter(w=>!restores.includes(w) && !/^POST \/api\/projects(\/:id\/(scene-outline|screenplay|screenplay-selections))?$|^PUT \/api\/projects\/:id$/.test(w)),[]);
    assert.deepEqual(await read('/__test/author-first'),{mode,calls:[]});
    console.log('PASS',mode,width,route,JSON.stringify(writes));
  } catch(error) {
    console.error(mode,width,route,writes,errors);
    throw error;
  } finally { await context.close(); }
}

(async()=>{
  const mode = process.argv[2];
  assert.ok(['disabled','ollama'].includes(mode));
  assert.deepEqual(await read('/__test/author-first'),{mode,calls:[]});
  assert.deepEqual(await read('/api/projects'),[],'Restart the isolated fixture with an empty library');
  const browser = await chromium.launch({headless:true,channel:'chrome'});
  try {
    const cases = mode==='disabled' ? ['A','copy','blank','partial'] : ['A','copy','blank'];
    for (const width of [1440,320,390])
      for (const route of cases) await journey(browser,width,route,mode);
  } finally { await browser.close(); }
})().catch(error=>{console.error(error);process.exitCode=1});
