// Like process-timeline.browser.cjs, exercise the compiled React component without an app route.
const assert = require("node:assert/strict");
const fs = require("node:fs/promises");
const path = require("node:path");
const os = require("node:os");
const {chromium} = require("playwright");
const root = path.resolve(__dirname, "..");
const compiled = path.resolve(process.argv[2]);
const webpack = require(path.join(root, "node_modules/next/dist/compiled/webpack/webpack"));

async function bundle(dir) {
  const entry = path.join(dir,"reader.cjs");
  await fs.writeFile(entry, `
    const React = require("react"), h = React.createElement;
    const {createRoot} = require("react-dom/client"), {flushSync} = require("react-dom");
    const {SceneProgress} = require(${JSON.stringify(path.join(compiled,"SceneProgress.js"))});
    const {createStreamPreview} = require(${JSON.stringify(path.join(compiled,"StreamPreview.js"))});
    const {UiLanguageProvider} = require(${JSON.stringify(path.join(compiled,"UiLanguage.js"))});
    const root = createRoot(document.querySelector("#root"));
    let active, serial = 0, issued = 0;
    const frames = new Map(), cancel = window.cancelAnimationFrame.bind(window);
    window.cancelAnimationFrame = id => frames.delete(id) || cancel(id);
    window.counts = {parent:0, commits:0};
    function Host({status, visible}) {
      ++counts.parent;
      const task = {input:{request_id:String(serial)},tool:"writing",stage:"screenplay_generation",status,sourceRevision:1};
      return h(React.Profiler,{id:"progress",onRender:()=>counts.commits++},
        h(SceneProgress,{key:serial,task,number:1,preview:visible?active:undefined,onStop:()=>{}}));
    }
    window.draw = (visible=true,status="running",language="vi") =>
      flushSync(()=>root.render(h(UiLanguageProvider,{key:language,initial:language,enabled:false},h(Host,{status,visible}))));
    window.begin = () => {
      active?.close();
      active = createStreamPreview();
      serial++;
      issued = 0;
      draw();
    };
    window.burst = n => {
      const before = window.requestAnimationFrame;
      window.requestAnimationFrame = fn => { const key = -1 - frames.size; frames.set(key,fn); return key; };
      try {
        for (let i=0;i<n;i++) {
          const index = issued++;
          active.onPreview({index,block:index===0?{kind:"dialogue",speaker:"MẸ",text:"Ngồi xuống\\năn với mẹ đi."}
            :{kind:"action",speaker:"",text:index + ". Mẹ kéo ghế bên cạnh mình."}});
        }
      } finally { window.requestAnimationFrame = before; }
      return frames.size;
    };
    window.paint = () => {
      const callbacks = Array.from(frames.values());
      frames.clear();
      flushSync(()=>callbacks.forEach(f=>f()));
    };
    window.finish = () => {active.close();draw(false,"ready")};
    window.retract = () => flushSync(()=>active.onPreview(null));
    begin();
  `);
  const compiler = webpack.webpack({entry,mode:"development",devtool:false,output:{path:dir,filename:"reader.js"},
    resolve:{modules:[path.join(root,"node_modules"),"node_modules"]},infrastructureLogging:{level:"error"}});
  await new Promise((resolve,reject)=>compiler.run((error,stats)=>{
    compiler.close(()=>{});
    if (error || stats.hasErrors()) reject(error || new Error(stats.toString({all:false,errors:true})));
    else resolve();
  }));
  return fs.readFile(path.join(dir,"reader.js"),"utf8");
}

async function check(browser, script, css, width) {
  const page = await browser.newPage({viewport:{width,height:800}, reducedMotion:"reduce"});
  const errors = [];
  page.on("pageerror", e=>errors.push(e.message));
  try {
    await page.setContent('<main class="story-workspace"><div class="screenplay"><div id="root" style="max-width:320px"></div></div></main>');
    await page.addStyleTag({content:css});
    await page.addScriptTag({content:script});
    const area = page.getByRole("region",{name:"Bản đang tạo · Chưa lưu"});
    const details = page.getByRole("button",{name:"Xem chi tiết"});
    await details.focus();
    const before = await page.evaluate(()=>({...counts}));
    const queued = await page.evaluate(()=>burst(200));
    assert.equal(await area.count(),0);
    await page.evaluate(()=>paint());
    assert.equal(await area.locator(".script-text-block").count(),200,"200 blocks visible after one frame");
    assert.equal(queued,1);
    assert.deepEqual(await page.evaluate(()=>counts),{parent:before.parent,commits:before.commits+1});
    assert(await details.evaluate(n=>n===document.activeElement));
    assert.equal(await area.locator(".script-copy").first().textContent(),"Ngồi xuống\năn với mẹ đi.");
    assert.match(await area.locator(".script-copy").last().textContent(),/^199\./);
    const speaker = await area.locator(".script-speaker").evaluate(n=>{
      const css = getComputedStyle(n);
      return [n.textContent,css.fontWeight,css.textAlign,css.whiteSpace,css.fontSize,css.fontFamily,
        getComputedStyle(n,"::before").content,getComputedStyle(n,"::before").animationName];
    });
    assert.deepEqual(speaker,["MẸ","700","center","pre-wrap",width<=760?"16px":"14px",'"Courier New", monospace',"none","none"]);
    assert.equal(await area.locator('[role="status"],[aria-live],button,input,textarea').count(),0);
    assert(await area.evaluate(n=>n.scrollHeight-n.clientHeight-n.scrollTop<2 && n.scrollWidth<=n.clientWidth));
    await page.evaluate(()=>{begin();burst(30);paint()});
    await details.focus();
    await page.keyboard.press("Tab");
    await page.keyboard.press("Tab");
    assert(await area.evaluate(n=>n===document.activeElement && parseFloat(getComputedStyle(n).outlineWidth)>=2));
    const contrast = await area.evaluate(node=>{
      function luminance(rgb) {
        const c = rgb.match(/\d+/g).slice(0,3).map(n=>Number(n)/255)
          .map(n=>n<=0.04045?n/12.92:((n+0.055)/1.055)**2.4);
        return 0.2126*c[0]+0.7152*c[1]+0.0722*c[2];
      }
      const css = getComputedStyle(node);
      const paper = luminance(css.backgroundColor);
      return [css.color,css.borderTopColor,css.outlineColor].map(v=>(paper+0.05)/(luminance(v)+0.05));
    });
    assert(contrast[0]>=4.5 && contrast[1]>=3 && contrast[2]>=3);
    console.log("Contrast text, edge, focus",contrast.map(v=>v.toFixed(2)).join(", "));
    await page.keyboard.press("Home");
    const follow = page.getByRole("button",{name:"Theo dõi tiếp"});
    await follow.waitFor({state:"visible"});
    await page.waitForFunction(()=>document.querySelector(".stream-preview-text").scrollTop===0);
    const top = await area.evaluate(n=>n.scrollTop);
    await page.evaluate(()=>{burst(40);paint()});
    assert.equal(await area.evaluate(n=>n.scrollTop),top);
    await page.keyboard.press("Tab");
    assert(await follow.evaluate(n=>n===document.activeElement));
    await page.keyboard.press("Enter");
    assert(await area.evaluate(n=>n===document.activeElement && n.scrollHeight-n.clientHeight-n.scrollTop<2));
    // Input can change scrollTop before the scroll event is dispatched.
    await area.evaluate(node=>{node.scrollTop=127; burst(1);paint()});
    assert.equal(await area.evaluate(n=>n.scrollTop),127);
    await follow.waitFor({state:"visible"});
    // ReviewPanel mounts its children before opening the dialog. A hidden viewport measures zero.
    await page.evaluate(()=>{
      draw(false);
      const view = document.querySelector("#root");
      const dialog = document.createElement("dialog");
      view.before(dialog);
      dialog.append(view);
      draw();
      dialog.show();
    });
    await area.waitFor();
    await page.evaluate(()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve))));
    assert.equal(await area.evaluate(n=>n.scrollTop),127,"reopening the assistant restores the paused position");
    await page.evaluate(()=>{
      const dialog=document.querySelector("dialog");
      dialog.replaceWith(document.querySelector("#root"));
    });
    await page.evaluate(()=>draw(true,"running","en"));
    assert.equal(await page.getByRole("region",{name:"In progress · Not saved"}).locator(".script-copy").count(),71);
    const translated = page.getByRole("region",{name:"In progress · Not saved"});
    assert.equal(await translated.evaluate(n=>n.scrollTop),127);
    assert.equal(await translated.locator(".script-copy").first().textContent(),"Ngồi xuống\năn với mẹ đi.");
    await page.evaluate(()=>{begin();burst(200);draw(false);paint()});
    assert.equal(await area.count(),0);
    await page.evaluate(()=>{begin();paint()});
    assert.equal(await area.count(),0);
    await page.evaluate(()=>{burst(200);finish();paint()});
    assert.equal(await area.count(),0);
    assert.equal(await page.getByText("Đã có phương án cho Cảnh 1").count(),1);
    for (const action of ["finish","retract"]) {
      await page.evaluate(()=>{begin();burst(8);paint()});
      await area.focus();
      await page.evaluate(name=>window[name](),action);
      assert.equal(await area.count(),0);
      assert(await page.evaluate(()=>document.activeElement.matches(".scene-progress > [role=status]")),
        "return focus when the provisional text disappears");
    }
    assert.deepEqual(errors,[]);
    console.log("PASS",width,"px: one frame, 200 blocks, focus, keyboard, follow, language, stale and final");
  } finally { await page.close(); }
}
(async()=>{
  const dir = await fs.mkdtemp(path.join(os.tmpdir(),"ff-reader-"));
  try {
    const script = await bundle(dir);
    const css = (await Promise.all(["globals","storyWorkspace","workspaceForms","screenplay","screenplayWriter"]
      .map(file=>fs.readFile(path.join(root,"app",file+".css"),"utf8")))).join("\n");
    const browser = await chromium.launch({channel:"chrome",headless:true,args:["--disable-background-networking"]});
    try { for(const width of [320,390,1280]) await check(browser,script,css,width); }
    finally { await browser.close(); }
  } finally { await fs.rm(dir,{recursive:true,force:true}); }
})().catch(error=>{console.error(error);process.exitCode=1});
