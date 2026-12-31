import {validTarget, type UiLanguage, type WritingLanguage} from "./language";
import { runCopy } from "./runCopy";
import { labelsFor } from "./labels";
import {validProgress,type WorkflowItem} from './draftWorkflowState';
import {baseUrl, request, isProject, ProjectRequestError, sameJson, type Project} from './projectsApi';
import {authenticatedFetch} from './authRequest';
import {progressCopy} from './progressState';
import {readStream,StreamProtocolError} from './streamReader';
import {UiError} from './uiProblems';
import type {Notice} from './draftRunPolling';
export type DraftRun = {
  auto_continue_at?: string;
  pending_turn_reason?: "missing"|"repeated"|"closing_quote"|"reserved_cut"|"outside_source"|"unverified"|"too_long";
  outline_speaker_issue?: {scene:number;code:"speaker_cast"|"speaker_cue"|"speaker_length";
    reason?:"empty_cast"|"empty_speaker"|"cast_format"|"not_listed"};
  error_params?: unknown;
  target_language?: WritingLanguage;
  review_error_code?: "invalid_anchor" | "incomplete" | "generated_language_mismatch" | null; error_code?:string|null;provider_rejection?:'rate_limited'|'unavailable'|null;progress_version?:0|1;progress_revision?:number;workflow_items?:WorkflowItem[];can_continue?:boolean;continue_block_reason?:string|null;continue_block_message?:string|null;created_at?:string|null;revision_instructions?:string;affected_scene_ids?:string[];id:string;project_id:string;source_revision:number;status:'running'|'needs_input'|'ready'|'partial'|'failed'|'interrupted'|'cancelled';step:string;sending:boolean;cancel_requested:boolean;candidate_revision:number;completed_scenes:number;total_scenes:number;error:string|null;review_error:string|null;adopted_revision:number|null};
export type Candidate={revision:number;save_id?:string|null;project:Project;plan_review?:unknown};
export const runPath=(projectId:string,id?:string)=>`/${projectId}/draft-runs${id?`/${id}`:''}`;
export function isDraftRun(value:unknown):value is DraftRun {
  if(!value||typeof value!=='object')return false;
  const r=value as Record<string,unknown>;
  return validTarget(r.target_language)&&typeof r.id==='string'&&typeof r.project_id==='string'&&['running','needs_input','ready','partial','failed','interrupted','cancelled'].includes(String(r.status))
    &&validProgress(r)&&typeof r.step==='string'&&['candidate_revision','completed_scenes','total_scenes','source_revision'].every(k=>Number.isInteger(r[k])&&Number(r[k])>=0)
    &&typeof r.cancel_requested==='boolean'&&typeof r.sending==='boolean'
    &&['error','review_error'].every(k=>r[k]===null||typeof r[k]==='string')
    &&(r.adopted_revision===null||(Number.isInteger(r.adopted_revision)&&Number(r.adopted_revision)>=0));
}
export async function runRequest(path:string,method='GET',body?:unknown,signal?:AbortSignal):Promise<DraftRun>{
  const r=await request(path,method,body,signal);
  const [,project,,id]=path.split('/');
  if(!isDraftRun(r))throw Error('Trạng thái tạo nháp không hợp lệ.');
  if(r.project_id!==project||(id&&r.id!==id))throw new UiError('Unexpected run',{code:'candidate_changed'});
  return r;
}
export async function listRuns(projectId:string):Promise<DraftRun[]>{
 const r=await request(runPath(projectId));if(!Array.isArray(r)||!r.every(isDraftRun)||r.some(run=>run.project_id!==projectId))throw Error('Danh sách lượt tạo không hợp lệ.');return r;
}
export function blockingDraftRun(runs:DraftRun[]):DraftRun|null {
 return runs.find(r=>r.adopted_revision===null&&['running','needs_input','partial','failed','interrupted'].includes(r.status))??null;
}
export function draftRunActionLabel(run:DraftRun|null,language:UiLanguage="vi"):string|null {
  const runText = labelsFor(runCopy, language);
 if(!run)return null;
 if(run.status==='running')return run.cancel_requested?runText("Xem tiến độ dừng"):runText("Xem tiến độ");
 if(run.status==='needs_input')return runText("Tiếp tục làm rõ");
 return runText("Xem lượt tạo chưa hoàn tất");
}
export async function startOrOpenDraftRun(projectId:string,body:{revision:number;request_id:string;revision_instructions?:string}):Promise<DraftRun>{
 const existing=blockingDraftRun(await listRuns(projectId));
 if(existing)return existing;
 try{return await runRequest(runPath(projectId),'POST',{...body,review_scenes:true})}catch(error){
  if(!(error instanceof ProjectRequestError)||error.status!==409)throw error;
  const detail=error.detail;
  if(detail&&typeof detail==='object'&&'code' in detail&&detail.code==='active_draft_run'&&'run' in detail
    &&isDraftRun(detail.run)&&detail.run.project_id===projectId)return detail.run;
  // Older servers and a concurrent start are reconciled by GET, never another POST.
  const blocking=blockingDraftRun(await listRuns(projectId).catch(()=>[]));
  if(blocking)return blocking;
  throw error;
 }
}
export async function candidateRequest(path:string,method='GET',body?:unknown,signal?:AbortSignal):Promise<Candidate>{
 const r=await request(path,method,body,signal) as Candidate;
 if(!r||!Number.isInteger(r.revision)||!isProject(r.project)||r.project.id!==path.split('/')[1])throw Error('Bản nháp trả về không hợp lệ.');return r;
}
export const statusLabels={
 running:'Đang tạo',needs_input:'Cần làm rõ',ready:'Sẵn sàng',partial:'Đã giữ một phần',
 failed:'Chưa hoàn tất',interrupted:'Gián đoạn',cancelled:'Đã hủy',
} as const satisfies Record<DraftRun['status'],string>;
export const stepLabels={prepare:'Giữ nguồn ý tưởng',clarify:'Đọc ý tưởng',plan:'Tạo story plan',plan_review:'Đối chiếu story plan',outline:'Tạo dàn cảnh',write:'Viết nội dung cảnh',review:'Chuẩn bị góp ý',done:'Hoàn tất'} as const;

export type PendingSceneData={
 project_id:string;run_id:string;candidate_revision:number;step:'outline'|'write';number:number;
 block:number|null;action_numbers:number[];actions:string[];requirement:string;reason:string;
 verdict:'UNCERTAIN'|'FAIL'|'PASS';stale:boolean;enabled:boolean;
};
const pendingPath=(run:DraftRun)=>runPath(run.project_id,run.id)+'/pending-scene';
export async function readPending(run:DraftRun):Promise<PendingSceneData>{
 const p=await request(pendingPath(run)) as PendingSceneData;
 if(!p||p.project_id!==run.project_id||p.run_id!==run.id||p.candidate_revision!==run.candidate_revision||
   (p.step!=='outline'&&p.step!=='write')||p.step!==run.step||!Number.isInteger(p.number)||p.number<1||
   typeof p.enabled!=='boolean'||typeof p.stale!=='boolean'||typeof p.reason!=='string'||typeof p.requirement!=='string'||
   !['PASS','FAIL','UNCERTAIN'].includes(p.verdict)||!Array.isArray(p.actions)||!p.actions.length||
   p.actions.some(t=>typeof t!=='string')||!Array.isArray(p.action_numbers)||p.action_numbers.length!==p.actions.length||
   p.action_numbers.some((n,i,a)=>!Number.isInteger(n)||n<=(a[i-1]??0))||
   (p.block!==null&&!p.action_numbers.includes(p.block)))throw Error('Invalid pending scene');
 return p;
}
export type SceneDecision={action:'check';actions:string[]}|{action:'use'|'discard'};
export async function decideScene(run:DraftRun,decision:SceneDecision){
 const next=await runRequest(pendingPath(run),'POST',{...decision,candidate_revision:run.candidate_revision});
 if(next.project_id!==run.project_id||next.id!==run.id||next.candidate_revision!==run.candidate_revision+1||
   (next.continue_block_reason==='pending_scene')!==(decision.action==='check'))throw Error('Unexpected decision');
 return next;
}

// Serialize candidate reads from live updates, manual checks and autosave recovery.
export function candidateReader(path:string){
 let previous=Promise.resolve();
 return (signal?:AbortSignal)=>{
  const read=previous.then(()=>{
   signal?.throwIfAborted();
   return candidateRequest(path+'/candidate','GET',undefined,signal);
  });
  previous=read.then(()=>{},()=>{});
  return read;
 };
}

export function listenDraft(run:DraftRun,signal:AbortSignal,notify:(event:Notice)=>void){
 const {project_id,id,source_revision}=run;
 const url=`${baseUrl}/api/projects${runPath(project_id,id)}/events`;
 return readStream<boolean>(signal=>authenticatedFetch(url,{signal,cache:'no-store'}),
  {operation:'draft-runs',project_id,source_revision},{version:2,requestId:id,signal},progressCopy.vi,sameJson,event=>{
   const {status,progress_revision,candidate_revision}=event;
   if(typeof status!=='string'||!Object.hasOwn(statusLabels,status)||
      ![progress_revision,candidate_revision].every(n=>Number.isSafeInteger(n)&&Number(n)>=0))
    throw new StreamProtocolError(progressCopy.vi.invalid);
   notify({status,progress_revision,candidate_revision} as Notice);
   return status==='running'?undefined:true;
  });
}
