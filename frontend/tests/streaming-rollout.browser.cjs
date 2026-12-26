// Local production build + assistant_preview_fixture.py. See docs/testing/streaming-rollout.md.
const assert = require("node:assert/strict");
const {basename} = require("node:path");
const {setTimeout:delay} = require("node:timers/promises");
const {chromium} = require("playwright");
const {seed, begin, unchanged, action, line} = require("./assistant-preview.browser.cjs");

const api = "http://127.0.0.1:8034", ui = "http://127.0.0.1:3034";
const fault = process.env.ROLLOUT_FAULT || "";
assert.ok(["", "buffer", "duplicate"].includes(fault));
const samples = Number(process.argv[2] || 0);
assert.ok(Number.isSafeInteger(samples) && samples >= 0 && samples <= 100);

async function attempt(browser, mode) {
  const page = await browser.newPage({viewport:{width:1280,height:900}, reducedMotion:"reduce"});
  page.setDefaultTimeout(12000);
  const errors = [], posts = [], cancels = [];
  const req = async (path, method="GET", data) => {
    const res = await page.request.fetch(api + path, {method,data});
    assert.ok(res.ok(), path + " HTTP " + res.status());
    return res.json();
  };
  const inspect = () => req("/__test/state");
  const release = () => req("/__test/control","POST",{release:true});
  page.on("pageerror",e=>errors.push(e.message));
  page.on("request",r=>{
    if (r.method() !== "POST") return;
    if (r.url().endsWith("/cancel")) cancels.push(r.url());
    else if (r.url().includes("/stream")) posts.push(r);
  });
  await page.route("**/*", route => [ui,api].includes(new URL(route.request().url()).origin)
    ? route.continue() : route.abort());
  await page.addInitScript(buffer=>{
    localStorage.setItem("firstframe:onboarding:v2",JSON.stringify({
      version:3,status:"dismissed",stepId:"new-project",projectId:null
    }));
    window.__ffStreamMetrics=[];
    if (!buffer) return;
    const native = window.fetch.bind(window);
    window.fetch = async (...args)=>{
      const res = await native(...args);
      if (!res.url.includes("/screenplay-proposals/stream")) return res;
      return new Response(await res.arrayBuffer(),{status:res.status,headers:res.headers});
    };
  },fault==="buffer");

  const dir = basename(process.env.FIRSTFRAME_QA_DIRECTORY);
  assert.match(dir,/^firstframe-workspace-.+/);
  assert.equal((await inspect()).preview_fixture,dir);
  try {
    await req("/__test/preview?mode="+(fault==="duplicate"?"duplicate":mode),"POST");
    const p = await seed(req,false), root = "/api/projects/"+p.id;
    const before = await inspect();
    const headers = page.waitForResponse(r=>r.url().includes("/screenplay-proposals/stream")
      && r.request().method()==="POST");
    await begin(page,p,false);
    const response = await headers;
    assert.equal(response.status(),200,"Writer HTTP "+response.status());
    const legacy = mode==="timed-v1", stop = mode==="stop";
    const preview = page.locator(".stream-preview-text .script-copy");
    if (!legacy) {
      await preview.nth(1).waitFor({timeout:5000}).catch(async error=>{
        if ((await inspect()).held_preview) assert.fail("Buffered: no second block while writer is held");
        throw error;
      });
      assert.deepEqual(await preview.allTextContents(),[action,line]);
      await page.waitForFunction(()=>Number.isFinite(window.__ffStreamMetrics[0]?.readable));
      assert.equal((await inspect()).held_preview,true);
      const pending = await req(root);
      unchanged(p,pending);
      assert.equal(pending.screenplay_proposals.at(-1).status,"pending");
      assert.deepEqual(pending.applicable_screenplay_proposal_ids,[]);
    }
    assert.equal(posts.length,1);
    const {request_id:id,target_scene_id:scene} = posts[0].postDataJSON();
    assert.equal(scene,p.screenplay.scenes[0].id);
    assert.equal(new URL(posts[0].url()).searchParams.get("request_id"),id);
    const op = root+"/operations/"+id;
    if (stop) {
      await page.evaluate(()=>{
        const target = document.querySelector(".scene-progress");
        const observer = new MutationObserver(()=>{
          if (target.dataset.state==="stopping") {
            observer.disconnect();
            requestAnimationFrame(()=>{window.stoppingAt=performance.now()});
          }
        });
        observer.observe(target,{attributes:true,attributeFilter:["data-state"]});
      });
      await page.getByRole("button",{name:"Dừng tạo",exact:true}).press("Enter");
      await page.waitForFunction(()=>Number.isFinite(window.stoppingAt));
      await page.waitForFunction(async url=>(await (await fetch(url)).json()).status==="cancel_requested",api+op);
    }
    if (!mode.startsWith("timed")) await release();
    await page.locator(stop?'[data-state="cancelled"]':'[data-state="ready"]').waitFor();
    if (legacy) {
      assert.equal(await preview.count(),0);
      await page.getByRole("button",{name:"Xem phương án",exact:true}).click();
      await page.waitForFunction(()=>Number.isFinite(window.__ffStreamMetrics[0]?.readable));
    }
    const row = await page.evaluate(()=>{
      const [m]=window.__ffStreamMetrics;
      return {...m,stopFrame:window.stoppingAt-m.start-m.stopAt};
    });
    assert.equal(row.outcome,stop?"cancelled":"success");
    assert.equal(row.hidden,false);
    assert.ok(Number.isFinite(row.first) && row.first <= row.readable && row.total >= row.first);
    assert.equal(posts.length,1);
    assert.deepEqual(cancels,stop?[api+op+"/cancel"]:[]);
    const saved = await req(root);
    unchanged(p,saved);
    assert.equal(saved.screenplay_proposals.length,1);
    const [item]=saved.screenplay_proposals;
    assert.equal(item.id,id);
    assert.equal(item.target_scene_id,scene);
    assert.equal(item.status,stop?"discarded":"ready");
    if (!stop) assert.deepEqual(item.scene.blocks.map(b=>b.text),[action,line]);
    if (legacy) {
      assert.equal((await page.request.get(api+op)).status(),404);
    } else {
      const snapshot = await req(op+"?snapshot=true");
      assert.equal(snapshot.status,stop?"cancelled":"completed");
      assert.equal(snapshot.saved_revision,saved.revision);
    }
    assert.equal((await inspect()).writing_requests-before.writing_requests,1,"Expected exactly one writer call");
    assert.deepEqual(errors,[]);
    return row;
  } finally {
    await release();
    await page.close();
  }
}

function summarize(rows, fields) {
  return Object.fromEntries(fields.map(field=>{
    const values=rows.map(r=>r[field]).sort((a,b)=>a-b);
    assert.ok(values.every(n=>Number.isFinite(n)&&n>=0),field);
    return [field,[0.5,0.95,1].map(q=>+values[Math.ceil(values.length*q)-1].toFixed(1))];
  }));
}

(async()=>{
  const browser=await chromium.launch({channel:"chrome",headless:true,args:["--disable-background-networking"]});
  try {
    await attempt(browser,"ok");
    console.log("PASS two early blocks, one writer, one POST, original screenplay and PDF selection");
    if (!samples) return;
    // The proxy fixture uses an authenticated account. Pace starts outside the measured interval.
    let next = Date.now()+5100;
    const groups={"timed-v1":[],timed:[],stop:[]};
    for (let i=0;i<=samples;i++) {
      const modes=Object.keys(groups);
      for (const mode of i%2?modes.reverse():modes) {
        await delay(Math.max(0,next-Date.now()));
        next=Date.now()+5100;
        const row=await attempt(browser,mode);
        if (i) groups[mode].push(row);
      }
      if (i%10===0) console.error("round",i);
    }
    for (const [mode,rows] of Object.entries(groups))
      console.log(mode,rows.length,JSON.stringify(summarize(rows,mode==="stop"
        ? ["stopFrame","stopMs"] : ["first","readable","total"])));
  } finally { await browser.close(); }
})().catch(e=>{console.error(e);process.exitCode=1});
