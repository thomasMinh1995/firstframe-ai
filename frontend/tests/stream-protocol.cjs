const assert = require("node:assert/strict");
const {getEventListeners} = require("node:events");
const test = require("node:test");
const {streamProjectOperation: stream} = require(process.argv[2] + "/projectsApi.js");
const project = {id:"p", title:"Vải đầu mùa 🍃", updated_at:"now", revision:4, response_language:"vi", idea:"Lá thư",
  constraints:[], answers:[], analysis:null, draft:null, feedback:null, feedback_is_current:false, versions:[], clarification_history:[]};
const request_id = "00000000-0000-4000-8000-000000000001";
const meta = {type:"meta", version:2, request_id, sequence:0, project_id:"p", source_revision:4, operation:"plan", capabilities:["cancel"]};
const step = {type:"progress", stage:"planning", status:"active"};
const progress = {...step, sequence:1, request_id};
const result = {type:"result", project:{...project, revision:5}};
const final = {...result, sequence:2, request_id};
const v2 = {version:2, requestId:request_id};
const run = (options=v2, callback=()=>{}) => stream(project,"plan",callback,"en",undefined,()=>{},true,options);
const lines = events => events.map(e => JSON.stringify(e)).join("\r\n");
function send(text, split=false) {
  const bytes = new TextEncoder().encode(text);
  const body = new ReadableStream({start(c) {
    if (split) for (const byte of bytes) c.enqueue(Uint8Array.of(byte));
    else c.enqueue(bytes);
    c.close();
  }});
  const calls = [];
  global.fetch = async (url, init) => { calls.push([new URL(url), init]); return new Response(body); };
  return {body, calls};
}

test("v2 across UTF-8 bytes, CRLF, heartbeat, replay, EOF without newline", async () => {
  const {body,calls} = send("\r\n"+lines([meta,progress,{...progress},final]),true);
  const seen = [];
  assert.deepEqual(await run({...v2,onMeta:m=>seen.push(m.version)},e=>seen.push(e.stage)),result.project);
  assert.deepEqual(seen,[2,"planning"]);
  assert.equal(body.locked,false);
  assert.deepEqual(Object.fromEntries(calls[0][0].searchParams),{checkpoints:"true",proposal_only:"true",stream_version:"2",request_id});
});

test("v1 is the default and fallback uses one POST", async () => {
  for (const options of [{},v2]) {
    const {calls} = send(lines([step,result]));
    assert.deepEqual(await run(options),result.project);
    assert.equal(calls.length,1);
    assert.equal(calls[0][1].method,"POST");
    assert.equal(calls[0][0].searchParams.has("stream_version"),options===v2);
  }
  send(lines([meta,progress,final]));
  await assert.rejects(()=>run({}), /Invalid response/);
});

test("verify scope, capability and sequence before dispatch", async () => {
  const invalid = [{version:3},{sequence:1},{operation:"review"},{source_revision:3},{project_id:"q"},
    {request_id:"q"},{capabilities:[true]},{scene_id:"other"},{script_id:"other"}];
  for (const frames of [
    ...invalid.map(change=>[{...meta,...change},progress,final]),
    [meta,step,final], [progress,final], [meta,{...progress,scope:"blocks"},final],
    [meta,{...progress,sequence:2},final], [meta,{...progress,request_id:"other"},final],
    [meta,{...progress,source_revision:3},final], [meta,{...progress,type:"block_completed"},final],
  ]) {
    const {body}=send(lines(frames));
    const seen=[];
    await assert.rejects(()=>run(v2,e=>seen.push(e)),/Invalid response/);
    assert.deepEqual(seen,[]);
    assert.equal(body.locked,false);
  }
  // The first frame is valid v1. Reject the subsequent attempt to switch versions.
  send(lines([step,meta,progress,final]));
  let count=0;
  await assert.rejects(()=>run(v2,()=>count++),{name:"StreamProtocolError"});
  assert.equal(count,1);
  send(lines([meta,progress,{...progress,stage:"saving"},final]));
  await assert.rejects(()=>run(),{name:"StreamProtocolError"});
  const {calls}=send("");
  await assert.rejects(()=>stream(project,"screenplay-proposals",()=>{},"en",
    {request_id:"other",target_scene_id:"s",instructions:""},undefined,false,v2),/Invalid response/);
  assert.equal(calls.length,0);
});

test("capability-gated cancellation and truncated streams are different outcomes", async () => {
  const stop = {type:"cancelled",sequence:1,request_id};
  send(lines([meta,stop]));
  await assert.rejects(()=>run(),{name:"StreamCancelled"});
  send(lines([{...meta,capabilities:[]},stop]));
  await assert.rejects(()=>run(),/Invalid response/);
  send(lines([meta,progress]));
  await assert.rejects(()=>run(),/Connection interrupted/);
});

test("abort before headers or during read cleans up without claiming server cancellation", async () => {
  for (const phase of ["before","headers","body"]) {
    const ctl = new AbortController();
    let signal;
    const body = new ReadableStream();
    global.fetch = async (_url,init) => {
      signal=init.signal;
      if (phase==="headers") return new Promise((_,reject)=>signal.addEventListener("abort",()=>reject(signal.reason)));
      return new Response(body);
    };
    if (phase==="before") ctl.abort();
    const task=assert.rejects(run({signal:ctl.signal}),{name:"AbortError"});
    await new Promise(resolve=>setImmediate(resolve));
    if (phase==="body") assert.ok(body.locked);
    ctl.abort();
    await task;
    assert.equal(signal?.aborted,phase==="before"?undefined:true);
    assert.equal(body.locked,false);
    assert.equal(getEventListeners(ctl.signal,"abort").length,0);
  }
});

test("large project frames, bounded control events and malformed UTF-8", async () => {
  const draft = {title:"T",logline:"L",sections:Array(20).fill({title:"a",purpose:"b",content:"ẹ".repeat(10000)})};
  send(lines([{...result,project:{...project,draft}}]));
  assert.deepEqual((await run()).draft,draft);
  for (const data of [lines([{...step,stage:"x".repeat(65536)},result]),"x".repeat(32*1024*1024+1),"{"]) {
    const {body}=send(data);
    await assert.rejects(()=>run(),/Invalid response/);
    assert.equal(body.locked,false);
  }
  const bytes=new TextEncoder().encode(lines([result]));
  bytes[bytes.indexOf(86)]=255;
  global.fetch=async()=>new Response(bytes);
  await assert.rejects(()=>run(),/Invalid response/);
});

test("assistant binds the body ID, source script, scene and block scope before progress", async () => {
  const input={request_id,target_scene_id:"s",instructions:"",scope:"blocks",block_ids:["b"]};
  const target={...meta,operation:"screenplay-proposals",script_id:"a",scene_id:"s"};
  const source={...project,screenplay:{id:"a"}};
  let events=0;
  const start=()=>stream(source,target.operation,()=>events++,"en",input,undefined,false,{version:2});
  for (const change of [{script_id:"b"},{scene_id:"q"},{scope:"scene"}]) {
    send(lines([target,{...progress,...change},final]));
    await assert.rejects(start,{name:"StreamProtocolError"});
  }
  assert.equal(events,0);
  const {calls}=send(lines([target,{...progress,scope:"blocks"},{type:"cancelled",sequence:2,request_id}]));
  await assert.rejects(start,{name:"StreamCancelled"});
  assert.equal(calls[0][0].searchParams.get("request_id"),request_id);
  assert.equal(JSON.parse(calls[0][1].body).request_id,request_id);
  assert.equal(events,1);
});

test("the analyze action uses the clarify operation on the wire", async () => {
  const call=()=>stream(project,"analyze",()=>{},"en",undefined,undefined,false,v2);
  const {calls}=send(lines([{...meta,operation:"clarify"},progress,final]));
  assert.deepEqual(await call(),result.project);
  assert.match(calls[0][0].pathname,/\/clarify\/stream$/);
  send(lines([{...meta,operation:"analyze"},progress,final]));
  await assert.rejects(call,{name:"StreamProtocolError"});
});

test("only opted-in assistant requests negotiate v2 and accept a v1 server without retry", async () => {
  const input={request_id,target_scene_id:"s",instructions:""};
  const source={...project,screenplay:{id:"a"}};
  const previous=process.env.NEXT_PUBLIC_ASSISTANT_STREAM_V2;
  try {
    process.env.NEXT_PUBLIC_ASSISTANT_STREAM_V2="true";
    for (const kind of ["screenplay-reviews","screenplay-proposals","plan"]) {
      const {calls}=send(lines([step,result]));
      assert.deepEqual(await stream(source,kind,()=>{},"en",kind==="plan"?undefined:input),result.project);
      assert.equal(calls.length,1);
      assert.equal(calls[0][0].searchParams.get("stream_version"),kind==="plan"?null:"2");
    }
  } finally {
    if (previous===undefined) delete process.env.NEXT_PUBLIC_ASSISTANT_STREAM_V2;
    else process.env.NEXT_PUBLIC_ASSISTANT_STREAM_V2=previous;
  }
});

test("Writer preview negotiates once, checks source blocks and retracts without ending the stream", async () => {
  const source={...project,screenplay:{id:"a"}};
  const input={request_id,target_scene_id:"s",instructions:"",scope:"blocks",block_ids:["b"]};
  const target={...meta,operation:"screenplay-proposals",script_id:"a",scene_id:"s",scope:"blocks",capabilities:["preview","cancel"]};
  const part={request_id,scene_id:"s",scope:"blocks",source_revision:4};
  const block={kind:"dialogue",speaker:"MẸ",text:"Ngồi xuống ăn với mẹ đi. 🍃"};
  const item={index:0,block_id:"b",block};
  const event={...part,...item,type:"block_completed",sequence:1};
  const drop={...part,type:"preview_invalidated",sequence:2};
  const stop={request_id,type:"cancelled",sequence:3};
  const seen=[];
  const start=()=>stream(source,target.operation,()=>{},"en",input,undefined,false,{...v2,onPreview:e=>seen.push(e)});
  const {calls}=send(lines([target,event,event,drop,stop]),true);
  await assert.rejects(start,{name:"StreamCancelled"});
  assert.deepEqual(seen,[item,null]);
  assert.equal(calls[0][0].searchParams.get("preview"),"true");
  for(const change of [{index:2},{block_id:"q"},{scene_id:undefined},{scope:"scene"},{source_revision:3},
    {block:{...block,speaker:" "}},{block:{...block,text:"x".repeat(10001)}},{block:{...block,raw:"private"}}]){
    seen.length=0;
    send(lines([target,{...event,...change},drop,stop]));
    await assert.rejects(start,{name:"StreamProtocolError"});
    assert.deepEqual(seen,[]);
  }
  for(const frames of [[{...target,capabilities:[]},event],[target,event,{...event,index:1,sequence:2}],
    [target,event,drop,{...event,sequence:3}],[target,event]]){
    seen.length=0;
    send(lines(frames));
    await assert.rejects(start);
    assert.deepEqual(seen,frames[0]===target?[item,null]:[]);
  }
  seen.length=0;
  send(lines([step,result]));
  assert.deepEqual(await start(),result.project);
  assert.deepEqual(seen,[]);
});
