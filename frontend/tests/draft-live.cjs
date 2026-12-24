const assert=require('node:assert/strict');
const dir=process.argv[2];
const {DraftRunPoller}=require(dir+'/draftRunPolling.js');
const {newerRun}=require(dir+'/draftWorkflowState.js');
const turn=()=>new Promise(resolve=>setImmediate(resolve));
const run=(n,status='running')=>({id:'r',project_id:'p',source_revision:7,status,
 progress_revision:n,candidate_revision:n});

async function beforeNextPoll(){
 let current=null,saved=0,remote=run(0),notify,feed;
 const timers=new Set();
 const reader=new DraftRunPoller({
  current:()=>current,receive:value=>{current=newerRun(current,value)},
  candidateRevision:()=>saved,accept:c=>{saved=c.revision},onError:e=>assert.equal(e,null),
  readRun:async()=>remote,readCandidate:async()=>({revision:remote.candidate_revision}),
  listen:(_,signal,emit)=>new Promise(resolve=>{notify=emit;feed=signal;signal.onabort=resolve}),
 },fn=>{timers.add(fn);return()=>timers.delete(fn)});
 await reader.start();
 remote=run(1);
 notify?.(remote);
 await turn();
 assert.equal(saved,1,'scene one must be readable while the polling clock is paused');
 assert.equal(timers.size,0);
 reader.stop();
 assert.ok(feed.aborted);
 notify(remote=run(2));await turn();
 assert.equal(saved,1);assert.equal(timers.size,0);
}

const {listenDraft}=require(dir+'/draftRunsApi.js');
const {CandidateAutosave}=require(dir+'/candidateAutosave.js');
const {UiError}=require(dir+'/uiProblems.js');

async function bursts(){
 let current=null,saved=0,remote=run(0),notify,feed,release,reads=0,active=0;
 const attempts=[],timers=new Set(),accepted=[];
 const reader=new DraftRunPoller({
  current:()=>current,receive:value=>{current=newerRun(current,value)},
  candidateRevision:()=>saved,accept:c=>{saved=c.revision;accepted.push(saved)},onError:e=>assert.equal(e,null),
  readRun:async()=>{reads++;return remote},
  readCandidate:async()=>{
   const n=remote.candidate_revision;
   attempts.push(n);
   assert.equal(++active,1);
   if(n===1)await new Promise(resolve=>{release=resolve});
   active--;
   return {revision:n===12&&attempts.length===2?10:n};
  },
  listen:(_,signal,emit)=>new Promise(resolve=>{feed=signal;notify=emit;signal.onabort=resolve}),
 },(fn,ms)=>{assert.ok(ms>=1500&&ms<=8000);timers.add(fn);return()=>timers.delete(fn)});
 await reader.start();
 notify(remote=run(1));await turn();
 for(let i=2;i<12;i++)notify(remote=run(i));
 notify(remote=run(12,'ready'));notify(run(8));notify(remote);
 assert.equal(reads,2);
 release();await turn();
 assert.equal(feed.aborted,true);
 assert.deepEqual(attempts,[1,12]);
 assert.deepEqual(accepted,[1]);
 assert.equal(timers.size,1,'stale final GET must retry');
 [...timers][0]();await turn();
 assert.equal(timers.size,0);
 assert.deepEqual(accepted,[1,12]);
 notify(run(13));await turn();
 assert.equal(reads,4,'ignore detached listener');
 reader.stop();
}

async function recovery(mode){
 const timers=new Set();
 let current=null,denied=false,opens=0,deadline,cancelled=false,reads=0;
 const original=global.fetch,later=global.setTimeout;
 global.setTimeout=(f,ms,...args)=>{if(ms===45000)deadline=f;return later(f,ms,...args)};
 global.fetch=async(url,init)=>{
  assert.equal(new URL(url).pathname,'/api/projects/p/draft-runs/r/events');
  assert.equal(init.method??'GET','GET');opens++;
  if(mode==='idle')return new Response(new ReadableStream({cancel(){cancelled=true}}));
  if(mode==='cut')return new Response('');
  return new Response('{}',{status:mode});
 };
 const reader=new DraftRunPoller({
  listen:listenDraft,readRun:async()=>{
   if(++reads>1&&mode===404)throw new UiError('gone',{code:'not_found'});
   return run(0);
  },
  current:()=>current,receive:r=>{current=r},candidateRevision:()=>0,
  accept:()=>assert.fail(),readCandidate:()=>assert.fail(),onError:e=>assert.equal(e,null),
  denied:()=>{denied=true},
 },(f,ms)=>{assert.ok(ms>=1500&&ms<=8000);timers.add(f);return()=>timers.delete(f)});
 try{
  await reader.start();await turn();
  if(mode==='idle'){
   assert.equal(timers.size,0);deadline();await turn();assert.equal(cancelled,true);
  }
  if(mode===401||mode===403){assert.ok(denied);assert.equal(timers.size,0)}
  else{
   assert.equal(timers.size,1);
   [...timers][0]();await turn();
   assert.equal(reads,2);
   assert.equal(denied,mode===404);
   assert.equal(timers.size,denied?0:1);
  }
  assert.equal(opens,1);
 }finally{reader.stop();global.fetch=original;global.setTimeout=later}
 assert.equal(timers.size,0);
}

async function frames(){
 const meta={type:'meta',operation:'draft-runs',project_id:'p',request_id:'r',source_revision:7,
  sequence:0,version:2,capabilities:['draft_state']};
 const row={type:'draft_state',sequence:1,request_id:'r',run_id:'r',progress_revision:1,candidate_revision:2,status:'running'};
 const last={...row,sequence:2,status:'partial',progress_revision:2};
 const original=global.fetch,seen=[];
 const send=(...rows)=>{
  const bytes=Buffer.from(rows.map(r=>JSON.stringify(r)).join('\n\n'));
  global.fetch=async()=>new Response(new ReadableStream({start(c){
   for(let i=0;i<bytes.length;i+=11)c.enqueue(bytes.slice(i,i+11));
   c.close();
  }}));
  return listenDraft(run(0),new AbortController().signal,x=>seen.push(x.status));
 };
 try{
  await send(meta,row,row,last);
  assert.deepEqual(seen,['running','partial']);
  for(const bad of [{...meta,project_id:'other'},{...meta,source_revision:6},{...meta,capabilities:[]}])
   await assert.rejects(send(bad,row,last),{name:'StreamProtocolError'});
  for(const bad of [{run_id:'else'},{sequence:2},{candidate_revision:-1},{progress_revision:1.2},{status:'ok'}])
   await assert.rejects(send(meta,{...row,...bad},last),{name:'StreamProtocolError'});
  assert.equal(seen.length,2);
 }finally{global.fetch=original}
}

function dirty(){
 const autosave=new CandidateAutosave(()=>assert.fail(),()=>assert.fail());
 autosave.accept({revision:1,project:{answers:['kept']}});
 autosave.edit({answers:['unsaved']});
 autosave.accept({revision:2,project:{answers:['other']}});
 autosave.stop();
 assert.equal(autosave.getSnapshot().local.project.answers[0],'unsaved');
}

(async()=>{
 await beforeNextPoll();await bursts();await frames();dirty();
 for(const mode of [404,405,401,403,'idle','cut'])await recovery(mode);
 console.log('PASS draft live reader: early scene, burst, stale final GET, protocol, idle, old server, loss of access and dirty edits');
})().catch(e=>{console.error(e);process.exitCode=1});
