const assert=require('node:assert/strict');
process.env.NEXT_PUBLIC_STREAM_RECOVERY='true';
const dir=process.argv[2],api=require(dir+'/projectsApi.js');
const rows=new Map();
global.sessionStorage={getItem:k=>rows.get(k)??null,setItem:(k,v)=>rows.set(k,v),removeItem:k=>rows.delete(k)};
const p={id:'p',revision:7,screenplay:{id:'script'}};
const input={request_id:'r',target_scene_id:'scene',instructions:'PRIVATE'};
async function test(){
 let posts=0;
 global.fetch=async()=>{posts++;throw Error('cut')};
 await assert.rejects(api.streamProjectOperation(p,'screenplay-proposals',()=>{},'vi',input,undefined,false,{version:2}));
 assert.equal(rows.size,1,'remember submitted v2 request even before meta');
 assert.equal(posts,1);assert.ok(!JSON.stringify([...rows]).includes('PRIVATE'));
 const {tickets,recoveryAccount,remember}=require(dir+'/recoveryTickets.js');
 const {recover,snapshot}=require(dir+'/streamRecovery.js');
 const [target]=tickets('p');
 assert.deepEqual(tickets('other'),[]);
 const state={...target,status:'completed',reason:'completed',project_revision:10,saved_revision:9,result_id:'r'};
 for(const invalid of [{script_id:'other'},{source_revision:8},{project_id:'else'},{scope:'blocks'},
    {status:'failed'},{scene_id:'other'},{request_id:'foreign'},{saved_revision:12},{result_id:'x'}])
   assert.throws(()=>snapshot(target,{...state,...invalid}));
 const times=[],updates=[],queue=new Map();
 global.window=new EventTarget();
 Object.defineProperty(global,'navigator',{value:{onLine:false}});
 global.setTimeout=(fn,ms)=>{times.push(ms);queue.set(fn,fn);return fn};
 global.clearTimeout=fn=>queue.delete(fn);
 const step=async()=>{const [fn]=queue.keys();queue.delete(fn);await fn()};
 let reads=0;
 global.fetch=async(url,opt)=>{
   assert.equal(opt.method,'GET');reads++;
   assert.match(url,/operations\/r\?snapshot=true$/);
   if(reads<3)throw Error('offline');
   return Response.json(state);
 };
 const stop=recover(target,x=>updates.push(x));
 assert.equal(queue.size,0);navigator.onLine=true;
 const online=()=>window.dispatchEvent(new Event('online'));
 online();online();await step();await step();await step();online();
 assert.deepEqual(times,[1000,2000,4000]);
 assert.equal(updates.at(-1).snapshot.status,'completed');assert.equal(queue.size,0);stop();
 for(const code of [401,403,404,503]){
   let calls=0;global.fetch=async()=>{calls++;return Response.json({},{status:code})};
   const cancel=recover(target,x=>updates.push(x));
   while(queue.size)await step();
   online();assert.equal(queue.size,0);assert.equal(calls,code===503?3:1);cancel();
 }
 for(const status of ['cancel_requested','cancelled','failed','interrupted']){
   const reason=status==='interrupted'?'lease_expired':status==='cancel_requested'?null:status;
   assert.equal(snapshot(target,{...state,result_id:null,status,reason}).status,status);
 }
 const dispose=recover(target,()=>assert.fail());dispose();online();assert.equal(queue.size,0);
 process.env.NEXT_PUBLIC_STREAM_RECOVERY='manual';
 const passive=recover(target,()=>assert.fail());online();assert.equal(queue.size,0);passive();
 const once=recover(target,()=>{},true);await step();assert.equal(queue.size,0);once();
 process.env.NEXT_PUBLIC_STREAM_RECOVERY='true';
 // The QA console must identify the source only after validating the receipt.
 const messages=[],info=console.info;
 process.env.NEXT_PUBLIC_STAGING_STREAM_METRICS='true';
 process.env.NEXT_PUBLIC_API_BASE_URL=api.baseUrl;
 window.location={origin:api.baseUrl,search:'?streamQA=1'};
 try{
  console.info=(...args)=>messages.push(args.join(' '));
  for(const mode of ['saved','live','invalid','expired']){
   messages.length=0;
   const paths=[];
   global.fetch=async(url,init)=>{
    paths.push([init.method??'GET',new URL(url).pathname.split('/').at(-1)]);
    if(url.endsWith('/events')){
     const meta={...target,type:'meta',sequence:0,version:2,capabilities:['operation_state']};
     const done={...state,type:'operation_state',sequence:1};
     if(mode==='invalid')done.saved_revision=999;
     return new Response([meta,done].map(e=>JSON.stringify(e)).join('\n')+'\n');
    }
    if(mode==='saved')return Response.json(state);
    if(mode==='expired')return Response.json({...state,reason:'expired'});
    return Response.json({...state,status:'running',reason:null,result_id:null});
   };
   const follow=mode==='live'||mode==='invalid';
   const results=[];
   const close=recover(target,u=>results.push(u),true);
   await step();close();
   assert.deepEqual(paths,follow?[['GET','r'],['GET','events']]:[['GET','r']]);
   const markers=messages.filter(m=>m.startsWith('[streamQA] recovery-'));
   assert.deepEqual(markers,mode==='saved'?['[streamQA] recovery-snapshot']:
    mode==='live'?['[streamQA] recovery-state']:[]);
   assert.equal(results.at(-1).label,mode==='invalid'?'Mất kết nối':mode==='expired'?'Đã hết hạn':'Đã hoàn tất');
  }
 }finally{
  console.info=info;
  delete process.env.NEXT_PUBLIC_STAGING_STREAM_METRICS;
 }
 const {DraftRunPoller}=require(dir+'/draftRunPolling.js');
 const delays=[];let task,paused=false;
 const poller=new DraftRunPoller({readRun:async()=>{throw Error('offline')},current:()=>null,
   onError:()=>{},exhausted:()=>{paused=true}},(fn,ms)=>{delays.push(ms);task=fn;return ()=>{}});
 await poller.start();
 for(let i=0;i<3;i++){task();await new Promise(resolve=>setImmediate(resolve))}
 assert.deepEqual(delays,[1000,2000,4000]);assert.equal(paused,true);poller.stop();
 const late=remember(target);recoveryAccount(null);late(new Error('late'));
 assert.equal(rows.size,0);assert.deepEqual(tickets('p'),[]);
 console.log('PASS recovery metadata, retry schedule, offline, cancel, access, cleanup');
}
test().catch(e=>{console.error(e);process.exitCode=1});
