// Run only against tests/assistant_preview_fixture.py and the local production build.
const assert = require("node:assert/strict");
const {randomUUID:uuid} = require("node:crypto");
const {chromium} = require("playwright");
const {basename} = require("node:path");
const ui = process.env.TOUR_TEST_URL || "http://127.0.0.1:3034";
const api = process.env.NEXT_PUBLIC_API_BASE_URL || "http://127.0.0.1:8034";
for (const url of [ui,api]) assert.equal(new URL(url).hostname,"127.0.0.1");
const original = "Mẹ cảm ơn con đã đi mua vải.", line = "Ngồi xuống ăn với mẹ đi.";
const action = "Mẹ kéo ghế bên cạnh mình.";
const button = (root,name)=>root.getByRole("button",{name,exact:true});
const enter = control=>control.press("Enter");
const edit = p=>Object.fromEntries(["revision","title","idea","constraints","answers","draft","response_language"].map(k=>[k,p[k]]));

async function seed(req,scoped) {
  let p=await req("/api/projects","POST");
  const root="/api/projects/"+p.id, title="Vải đầu mùa", idea="Mẹ nhắc muốn ăn vải đầu mùa. Huy đạp xe đi mua.";
  const heading="NỘI. BẾP NHÀ HUY – TRƯA", porch="NGOẠI. HIÊN NHÀ HUY – TRƯA";
  const arrival="Huy đặt túi lên bàn, vết hằn của quai túi vẫn còn trên tay.";
  const next="Hai túi vải kéo lệch ghi đông nên cậu dắt xe về.";
  p=await req(root,"PUT",{...edit(p),title,idea,response_language:"vi",
    draft:{title,logline:idea,sections:[{title:heading,purpose:"",content:arrival+" "+action}]}});
  p=await req(root+"/scene-outline","POST",{revision:p.revision,source_version_id:"current"});
  p=await req(root,"PUT",{...edit(p),scene_outline:{id:p.scene_outline.id,version:p.scene_outline.version,
    scenes:[{id:uuid(),title:heading,action:arrival+" "+action},{id:uuid(),title:porch,action:next}]}});
  p=await req(root+"/screenplay","POST",{revision:p.revision,request_id:uuid()});
  const {id,version,scenes:[a,b]}=p.screenplay;
  const block=(text,speaker="")=>({id:uuid(),text,speaker,kind:speaker?"dialogue":"action"});
  p=await req(root,"PUT",{...edit(p),screenplay:{id,version,scenes:[
    {...a,heading,blocks:[block(original,"MẸ"),block(arrival)]},{...b,heading:porch,blocks:[block(next)]},
  ]}});
  p=await req(root+"/screenplay-selections","POST",{revision:p.revision,request_id:uuid(),source_version_id:"current"});
  if (scoped) p=await req(root+"/screenplay-reviews","POST",{revision:p.revision,request_id:uuid(),
    target_scene_id:a.id,instructions:"Góp ý có căn cứ, không tự viết lại."});
  return p;
}

async function begin(page,p,scoped) {
  await page.goto(ui+"/workspace?project="+p.id);
  await page.waitForFunction(id=>document.querySelector("#project-picker")?.value===id,p.id);
  const toggle=page.locator('.workspace-mobile-toggle[aria-expanded="false"]:visible');
  if (await toggle.count()) await enter(toggle);
  await enter(page.getByRole("navigation",{name:"Hành trình câu chuyện",exact:true}).locator('[aria-controls="workspace-script"]'));
  await page.locator("#workspace-script:focus").waitFor();
  await enter(page.locator(".screenplay-scene-list button").first());
  await page.locator(".screenplay-scene-list button[aria-pressed=true]").waitFor();
  if (!await page.locator("dialog[open] .screenplay-tools").count()) await enter(button(page,"Dàn cảnh & góp ý"));
  const tools=page.locator(scoped?".screenplay-feedback-tools":".screenplay-writing-tools");
  if (!await tools.evaluate(n=>n.open)) await enter(tools.locator("summary").first());
  if (!scoped) await enter(button(tools,"Xem phạm vi sửa"));
  await enter(tools.locator(".revision-create:enabled").first());
}

function unchanged(before,now) {
  for (const key of ["screenplay","screenplay_versions","versions","screenplay_selections","screenplay_handoff"])
    assert.deepEqual(now[key],before[key],key);
}

async function scenario(browser,width,mode,scoped=false) {
  const page=await browser.newPage({viewport:{width,height:width===320?568:900},reducedMotion:"reduce"});
  page.setDefaultTimeout(15000);
  const req=async (path,method="GET",data)=>{
    const r=await page.request.fetch(api+path,{method,data});
    assert.ok(r.ok(),await r.text());
    return r.json();
  };
  const release=()=>req("/__test/control","POST",{release:true});
  const arm=kind=>req("/__test/preview?mode="+kind,"POST");
  const writes=[],starts=[],errors=[];
  page.on("pageerror",e=>errors.push(e.message));
  page.on("request",r=>{
    if (r.method()==="POST" && r.url().includes("/screenplay-proposals/stream")) starts.push(r);
    if (r.method()==="PUT" || /\/(pdf|apply|undo)$/.test(r.url())) writes.push(r.url());
  });
  await page.route("**/*",r=>[ui,api].includes(new URL(r.request().url()).origin)?r.continue():r.abort());
  await page.addInitScript(disconnect=>{
    window.__ffStreamMetrics=[];
    localStorage.setItem("firstframe:onboarding:v2",JSON.stringify({version:3,status:"dismissed",stepId:"new-project",projectId:null}));
    if (!disconnect) return;
    const send=window.fetch.bind(window);
    window.fetch=async(...args)=>{
      const r=await send(...args);
      if (!r.url.includes("/screenplay-proposals/stream")) return r;
      const body=r.body.pipeThrough(new TransformStream({start(c){window.drop=()=>c.error(new Error("Offline"))}}));
      return new Response(body,{headers:r.headers,status:r.status});
    };
  },mode==="disconnect");
  const state=await req("/__test/state");
  const directory=basename(process.env.FIRSTFRAME_QA_DIRECTORY);
  assert.match(directory,/^firstframe-workspace-.+/);
  assert.equal(state.preview_fixture,directory);
  try {
    await arm(mode);
    const p=await seed(req,scoped),root="/api/projects/"+p.id,[kitchen,porch]=p.screenplay.scenes;
    const progress=page.locator(".scene-progress"),preview=page.locator(".stream-preview-text");
    const stopped=button(progress,"Dừng tạo"),apply=button(page,"Dùng phương án và lưu");
    await begin(page,p,scoped);
    await progress.locator(".scene-progress-track [data-filled=true]").first().waitFor();
    await page.waitForFunction(async url=>(await (await fetch(url)).json()).held_preview,api+"/__test/state");
    assert.equal(starts.length,1);
    const input=starts[0].postDataJSON();
    assert.equal(input.target_scene_id,kitchen.id);
    if (scoped) {
      assert.equal(input.review_id,p.screenplay_reviews.at(-1).id);
      assert.deepEqual(input.block_ids,[kitchen.blocks[0].id]);
    }
    const pending=await req(root),item=pending.screenplay_proposals.at(-1);
    assert.equal(item.id,input.request_id);
    assert.equal(item.status,"pending");
    assert.equal(item.scene,null);
    assert.equal(item.preview_scene,null);
    assert.deepEqual(pending.applicable_screenplay_proposal_ids,[]);
    unchanged(p,pending);
    const fallback=["legacy","off","v1"].includes(mode);
    if (!fallback) {
      await preview.waitFor({timeout:5000}).catch(()=>assert.fail("Missing readable blocks while provider is held"));
      assert.equal(await page.getByRole("region",{name:"Bản đang tạo · Chưa lưu"}).count(),1);
      if (mode==="split") {
        assert.deepEqual(await preview.locator(".script-copy").allTextContents(),[action]);
        await page.waitForFunction(()=>Number.isFinite(window.__ffStreamMetrics.at(-1)?.readable));
        await release();
      }
      await preview.locator(".script-copy").nth(scoped?0:1).waitFor({timeout:5000});
      assert.deepEqual(await preview.locator(".script-copy").allTextContents(),scoped?[line]:[action,line]);
      assert.equal(await preview.locator(".script-speaker").textContent(),"MẸ");
      assert(await preview.evaluate(n=>n.scrollWidth<=n.clientWidth && document.documentElement.scrollWidth<=innerWidth));
      assert.equal(await page.locator(".continuous-block textarea").first().inputValue(),original);
      await page.waitForFunction(()=>Number.isFinite(window.__ffStreamMetrics.at(-1)?.readable));
      if (mode==="preview-only") {
        assert.equal(await stopped.count(),0);
        const details=button(progress,"Xem chi tiết");
        assert(await details.evaluate(n=>n.clientWidth>=n.parentElement.clientWidth-12),"single action should use the available width");
        await details.press("Tab");
      } else await stopped.press("Tab");
      assert(await preview.evaluate(n=>n===document.activeElement && n.matches(":focus-visible")));
      assert.equal(await page.evaluate(()=>window.__ffStreamMetrics.at(-1).outcome),null);
    } else {
      assert.equal(await preview.count(),0);
      assert.equal(await page.evaluate(()=>window.__ffStreamMetrics.at(-1)?.available),null);
    }
    assert.equal(new URL(starts[0].url()).searchParams.get("preview"),mode==="off"?null:"true");
    assert.equal(await apply.count(),0);
    assert.equal(await button(page,"Xem trước khi áp dụng").count(),0);
    assert.deepEqual(writes,[]);

    if (mode==="ok" || mode==="away") {
      const mini=page.locator(".scene-progress-mini"),scenes=page.locator(".screenplay-scene-list button");
      await preview.press("Escape");
      await mini.waitFor();
      assert.equal(await preview.count(),0);
      if (width===1280) {
        const language=page.locator("#ui-language");
        await language.press("e");
        await enter(mini);
        await page.getByRole("region",{name:"In progress · Not saved"}).waitFor();
        assert.equal(await preview.locator(".script-dialogue .script-copy").textContent(),line);
        await preview.press("Escape");
        await mini.waitFor();
        await language.press("t");
        await page.waitForFunction(()=>document.documentElement.lang==="vi");
      }
      await enter(scenes.nth(1));
      await enter(mini);
      await progress.waitFor();
      assert.equal(await preview.count(),0);
      assert.match(await progress.innerText(),/Cảnh 1/);
      if (mode==="ok") {
        await progress.locator("button").first().press("Escape");
        await mini.waitFor();
        await enter(scenes.first());
        await enter(mini);
        await preview.waitFor();
      }
    }
    if (mode==="stop") {
      await enter(stopped);
      await page.locator('[data-state="stopping"]').waitFor();
      const op=api+root+"/operations/"+input.request_id;
      await page.waitForFunction(async url=>(await (await fetch(url)).json()).status==="cancel_requested",op);
    }
    if (mode==="disconnect") {
      await page.evaluate(()=>window.drop());
      await page.locator('[data-state="lost"]').waitFor();
    }
    if (mode==="project") {
      const other=await req("/api/projects","POST");
      await page.goto(ui+"/workspace?project="+other.id);
      await page.waitForFunction(id=>document.querySelector("#project-picker")?.value===id,other.id);
    }
    if (["project","stop","disconnect"].includes(mode)) assert.equal(await preview.count(),0);
    if (mode==="split") await arm("finish"); else await release();
    if (mode==="revoke") {
      await preview.waitFor({state:"detached"});
      assert.equal((await req(root)).screenplay_proposals.at(-1).status,"pending");
      await arm("finish");
    }
    const status=mode==="error"?"failed":mode==="stop"?"discarded":"ready";
    await page.waitForFunction(async ({url,status})=>
      (await (await fetch(url)).json()).screenplay_proposals.at(-1).status===status,{url:api+root,status});
    if (mode==="disconnect") await enter(button(progress,"Kiểm tra kết quả"));
    if (mode!=="project") await page.locator('[data-state="'+(status==="discarded"?"cancelled":status)+'"]').waitFor();
    assert.equal(await preview.count(),0);
    assert.equal(await apply.count(),0);
    if (mode==="away") assert.equal(await page.locator(".screenplay-scene[data-scene]").getAttribute("data-scene"),porch.id);
    const saved=await req(root);
    unchanged(p,saved);
    assert.equal(saved.screenplay_proposals.at(-1).preview_scene,null);
    assert.equal(starts.length,1);
    assert.equal((await req("/__test/state")).writing_requests,state.writing_requests+1);
    assert.deepEqual(writes,[]);

    if (status==="ready" && !["away","project"].includes(mode)) {
      await enter(button(progress,"Xem phương án"));
      const proposal=page.locator('[data-proposal-id="'+input.request_id+'"]');
      await proposal.locator(":scope > summary:focus").waitFor();
      const compare=button(proposal,"Xem trước khi áp dụng");
      await enter(compare);
      const review=proposal.locator(".revision-confirmation");
      await review.waitFor();
      if (scoped) {
        assert.deepEqual(await review.locator(".revision-before .script-copy").allTextContents(),[original]);
        assert.deepEqual(await review.locator(".screenplay-proposal-text .script-copy").allTextContents(),[line]);
      }
      await enter(button(review,"Quay lại"));
      await compare.waitFor();
      assert.equal(await apply.count(),0);
      unchanged(p,await req(root));
      await enter(compare);
      await review.waitFor();
      async function checkChanged(other) {
        const read=page.waitForResponse(api+root);
        await enter(button(page,"Kiểm tra phương án đã lưu"));
        assert.equal((await (await read).json()).revision,other.revision);
        await page.locator(".screenplay-author-fields:not([inert])").waitFor({state:"attached"});
        assert(await apply.isDisabled(),"a change must require a fresh comparison");
      }
      if (mode==="source") {
        const changed=structuredClone(kitchen);
        changed.blocks[0].text="Mẹ để cơm phần Huy rồi.";
        const {id,version}=saved.screenplay;
        await checkChanged(await req(root,"PUT",{...edit(saved),screenplay:{id,version,scenes:[changed,porch]}}));
        await enter(button(review,"Quay lại"));
        assert(await compare.isDisabled());
        assert.deepEqual(writes,[]);
        assert.deepEqual((await req(root)).screenplay.scenes,[changed,porch]);
        assert.deepEqual(errors,[]);
        console.log("PASS changed source, old confirmation disabled");
        return;
      }
      if (mode==="stale") {
        // A second tab changes a proposal and later restores the same words.
        const proposed=saved.screenplay_proposals.at(-1).scene;
        const changed=structuredClone(proposed);
        changed.blocks[0].text="Mẹ kéo ghế sát bàn.";
        let other=saved;
        for (const value of [changed,proposed]) {
          other=await req(root,"PUT",{...edit(other),screenplay_proposal_previews:{[input.request_id]:value}});
          await checkChanged(other);
        }
        await enter(button(review,"Quay lại"));
        await enter(compare);
      }
      assert.deepEqual(writes,[]);
      const applied=page.waitForResponse(api+root+"/screenplay-proposals/"+input.request_id+"/apply");
      await enter(apply);
      const after=await (await applied).json();
      assert.deepEqual(writes,[api+root+"/screenplay-proposals/"+input.request_id+"/apply"]);
      assert.deepEqual(after.screenplay.scenes,[saved.screenplay_proposals.at(-1).scene,porch]);
      if (scoped) assert.deepEqual(after.screenplay.scenes[0].blocks,[{...kitchen.blocks[0],text:line},kitchen.blocks[1]]);
      await proposal.getByText(/đã dùng và lưu/).waitFor();
      if (!await proposal.evaluate(n=>n.open)) await enter(proposal.locator(":scope > summary"));
      const undone=page.waitForResponse(api+root+"/screenplay-proposals/"+input.request_id+"/undo");
      await enter(button(proposal,"Hoàn tác lần nhận này"));
      assert.deepEqual((await (await undone).json()).screenplay.scenes,p.screenplay.scenes);
      assert.deepEqual((await req(root)).screenplay.scenes,p.screenplay.scenes);
      assert.equal(writes.length,2);
      assert.equal(starts.length,1);
    }
    assert.deepEqual(errors,[]);
    console.log("PASS",width,scoped?"review":"scene",mode);
  } finally {
    await release();
    await arm("finish");
    await page.close();
  }
}

module.exports={seed,begin,unchanged,action,line};
if(require.main===module)(async()=>{
  const browser=await chromium.launch({channel:"chrome",headless:true,args:["--disable-background-networking"]});
  try {
    if (process.argv.includes("--off")) return await scenario(browser,1280,"off",true);
    for (const w of [1280,320,390]) {
      await scenario(browser,w,"ok",true);
      await scenario(browser,w,"ok");
    }
    await scenario(browser,320,"split");
    await scenario(browser,320,"preview-only");
    await scenario(browser,1280,"source",true);
    for (const mode of ["v1","away","error","revoke","disconnect","stop","project","legacy","stale"])
      await scenario(browser,1280,mode);
  } finally { await browser.close(); }
})().catch(e=>{console.error(e);process.exitCode=1});
