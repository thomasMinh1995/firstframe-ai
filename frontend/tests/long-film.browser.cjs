const {chromium}=require("playwright");
const assert=require("node:assert/strict");
const {setup}=require("./onboarding.browser.cjs");
const {execFileSync}=require("node:child_process");
const project=JSON.parse(execFileSync(process.env.PYTHON||"python",["-c",`
import sys
sys.path.insert(0,"tests")
from test_long_screenplay_read import long_snapshot
from app.api.schemas.projects import ProjectResponse
print(ProjectResponse.model_validate(long_snapshot(101, 12)).model_dump_json())
`], {cwd:"../backend",env:{...process.env,PYTHON_DOTENV_DISABLED:"1"},maxBuffer:8*1024*1024}));
(async()=>{
 const browser=await chromium.launch({channel:"chrome"});
 try{
  for(const width of [320,390,1440]){
    const t=await setup(browser,{projects:[project],viewport:{width,height:844}});
    const {page}=t;
    await page.goto(process.env.TOUR_TEST_URL+"/workspace?project="+project.id);
    if(width<760)await page.locator(".workspace-mobile-toggle").press("Enter");
    await page.locator('button[aria-controls="workspace-script"]:enabled').first().press("Enter");
    await page.locator("#workspace-script:focus").waitFor();
    const nav=page.locator(".screenplay-scene-list button");
    await nav.last().waitFor({state:"attached"});
    assert.equal(await nav.count(),101);
    for(const index of [60,99,100]){
      await nav.nth(index).click();
      await page.locator('[data-scene="'+project.screenplay.scenes[index].id+'"]').waitFor();
      assert.equal(await page.locator(".screenplay-writing-tools").count(),0);
    }
    await page.getByRole("button",{name:"Dùng editor dạng khối",exact:true}).click();
    assert.ok(await page.getByRole("button",{name:"Thêm hành động",exact:true}).isEnabled());
    assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
    await t.close();
    console.log("PASS",width,"scene 61, 100 and 101");
  }
 }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
