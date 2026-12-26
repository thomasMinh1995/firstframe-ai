import {authenticatedFetch} from "./authRequest";
import {baseUrl,isProject,request,sameJson,type Project} from "./projectsApi";
import {progressCopy} from "./progressState";
import {streamDiagnostic} from "./streamMetrics";
import {readStream} from "./streamReader";
import {automaticRecovery,type Ticket} from "./recoveryTickets";
import {problemOf} from "./uiProblems";

const labels = {running:"Đang xử lý",cancel_requested:"Đang dừng",cancelled:"Đã dừng",
  failed:"Lượt xử lý thất bại",completed:"Đã hoàn tất",interrupted:"Chưa rõ kết quả"} as const;
type Status=keyof typeof labels;
export type Snapshot={status:Status; reason:string|null; result_id:string|null; saved_revision:number|null};
export type Update={label:typeof labels[Status]|"Mất kết nối"|"Đã hết hạn"|"Không còn quyền truy cập"|"Đang kiểm tra…";
  snapshot?:Snapshot;following?:boolean};
export function snapshot(t:Ticket,value:unknown):Snapshot {
  const s=value as Snapshot & Ticket & {project_revision:number};
  if (!s||s.project_id!==t.project_id||s.operation!==t.operation||s.request_id!==t.request_id||
    s.source_revision!==t.source_revision||!Object.hasOwn(labels,s.status)) throw Error("Wrong operation");
  if(s.reason==="expired")return s;
  const reason=s.status==="interrupted"?"lease_expired":["running","cancel_requested"].includes(s.status)?null:s.status;
  if(s.reason!==reason)throw Error("Invalid outcome");
  if((s.scene_id??undefined)!==t.scene_id||(s.script_id??undefined)!==t.script_id||(s.scope??undefined)!==t.scope||
    !Number.isSafeInteger(s.project_revision)||s.project_revision<t.source_revision||
    s.saved_revision!==null&&(!Number.isSafeInteger(s.saved_revision)||s.saved_revision<=t.source_revision||
      s.saved_revision>s.project_revision))throw Error("Wrong source");
  if(s.result_id!==null&&(typeof s.result_id!=="string"||!s.result_id||
     !["plan","review","clarify"].includes(t.operation)&&s.result_id!==t.request_id)||
     s.status==="completed"&&(!s.result_id||!s.saved_revision))throw Error("Missing result");
  return s;
}
export function recover(t:Ticket,update:(u:Update)=>void,manual=false){
  const controller=new AbortController(),{signal}=controller;
  const path="/"+encodeURIComponent(t.project_id)+"/operations/"+encodeURIComponent(t.request_id);
  let attempts=0,timer:ReturnType<typeof setTimeout>|undefined,busy=false,done=false;
  function accept(value:unknown,source:'snapshot'|'first-event'|'event'){
    signal.throwIfAborted();
    const s=snapshot(t,value);
    const expired=s.reason==="expired";
    done=expired||!["running","cancel_requested"].includes(s.status);
    // Report only a verified recovery path. An initial running snapshot is not a resumed stream.
    if(!expired){
      if(source==="first-event")streamDiagnostic("recovery-state");
      if(source==="snapshot" && done)streamDiagnostic("recovery-snapshot");
    }
    update({label:expired?"Đã hết hạn":labels[s.status],snapshot:expired?undefined:s,following:!done});
    return done?true:undefined;
  }
  async function inspect(){
    timer=undefined;
    if(signal.aborted||done||busy||!navigator.onLine)return;
    busy=true;attempts++;
    try{
      update({label:"Đang kiểm tra…"});
      if(accept(await request(path+"?snapshot=true","GET",undefined,signal),"snapshot"))return;
      const {operation,project_id,source_revision,scene_id,script_id,scope}=t;
      await readStream(open=>authenticatedFetch(baseUrl+"/api/projects"+path+"/events",{signal:open,cache:"no-store"}),
        {operation,project_id,source_revision,scene_id,script_id,scope},
        {version:2,recovery:true,requestId:t.request_id,signal},progressCopy.vi,sameJson,event=>accept(event,event.sequence===1?"first-event":"event"));
    }catch(error){
      if(signal.aborted)return;
      const {code}=problemOf(error);
      done=code==="access_denied"||code==="sign_in_required"||code==="not_found";
      update({label:code==="not_found"?"Chưa rõ kết quả":done?"Không còn quyền truy cập":"Mất kết nối"});
    }finally{busy=false}
    schedule();
  }
  function schedule(){
    if(!signal.aborted&&!done&&!busy&&!timer&&attempts<(manual?1:3)&&navigator.onLine)
      timer=setTimeout(inspect,manual?0:1000*2**attempts);
  }
  if(!manual&&!automaticRecovery())return ()=>controller.abort();
  window.addEventListener("online",schedule);
  schedule();
  return ()=>{controller.abort();clearTimeout(timer);window.removeEventListener("online",schedule)};
}

// Return only a verified, read-only view. Never pass this GET into the autosave queue.
export async function savedProject(t:Ticket,s:Snapshot,signal:AbortSignal):Promise<Project>{
  const p=await request("/"+encodeURIComponent(t.project_id),"GET",undefined,signal);
  signal.throwIfAborted();
  if(!isProject(p)||p.id!==t.project_id||!s.saved_revision||p.revision<s.saved_revision)
    throw Error("Saved version unavailable");
  return p;
}
