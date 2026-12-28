import type {UiLanguage} from "./language";
import { runCopy } from "./runCopy";
import { labelsFor } from "./labels";
import type {DraftRun, Candidate} from './draftRunsApi';
export type WorkflowStatus='pending'|'running'|'needs_input'|'completed'|'warning'|'failed'|'interrupted'|'cancelled'|'skipped'|'unknown';
export type WorkflowKind='analysis'|'intent'|'plan'|'plan_review'|'outline'|'write'|'review'|'review_scene'|'draft';
export type WorkflowItem={evidence_warning?:"writing_evidence_uncertain";id:string;kind:WorkflowKind;scene_id:string|null;status:WorkflowStatus;started_at:string|null;finished_at:string|null;result:{kind:WorkflowKind;id:string|null;candidate_revision:number}|null;error_code:string|null;children:WorkflowItem[]};
const statuses=['pending','running','needs_input','completed','warning','failed','interrupted','cancelled','skipped','unknown'];
const kinds=['analysis','intent','plan','plan_review','outline','write','review','review_scene','draft'];
const integer=(v:unknown)=>Number.isSafeInteger(v)&&Number(v)>=0;
const nullableText=(v:unknown)=>v===null||typeof v==='string';
export function validProgress(r:Record<string,unknown>):boolean{
 if(r.provider_rejection!=null&&r.provider_rejection!=='unavailable'&&r.provider_rejection!=='rate_limited')return false;
 if(!('progress_version' in r))return !('workflow_items' in r||'progress_revision' in r);
 if(![0,1].includes(Number(r.progress_version))||typeof r.progress_version!=='number'||!integer(r.progress_revision)||!Array.isArray(r.workflow_items)||r.workflow_items.length>13)return false;
 if(typeof r.can_continue!=='boolean'||!nullableText(r.continue_block_reason)||!nullableText(r.continue_block_message))return false;
 const ids=new Set<string>();
 function valid(v:unknown,child=false):boolean{
  if(!v||typeof v!=='object')return false;const i=v as Record<string,unknown>;
  if(typeof i.id!=='string'||!i.id||ids.has(i.id)||typeof i.kind!=='string'||!kinds.includes(i.kind)||typeof i.status!=='string'||!statuses.includes(i.status)||!['scene_id','started_at','finished_at','error_code'].every(k=>nullableText(i[k]))||!Array.isArray(i.children)||i.children.length>6||child&&i.children.length>0)return false;
  ids.add(i.id);
  if(i.result!==null){if(!i.result||typeof i.result!=='object')return false;const a=i.result as Record<string,unknown>;if(typeof a.kind!=='string'||!kinds.includes(a.kind)||!nullableText(a.id)||!integer(a.candidate_revision))return false;}
  else if(i.status==='completed')return false;
  return i.children.every(c=>valid(c,true));
 }
 return r.workflow_items.every(i=>valid(i));
}
export function newerRun(current:DraftRun|null,next:DraftRun):DraftRun{
 if(current&&current.id===next.id&&(next.candidate_revision<current.candidate_revision||(next.progress_revision??0)<(current.progress_revision??0)))return current;
 return next;
}
export const workflowLabels={analysis:'Đọc ý tưởng',intent:'Ý đồ và điểm còn mở',plan:'Story plan',plan_review:'Đối chiếu story plan',outline:'Dàn cảnh',write:'Viết nội dung cảnh',review:'Review kịch bản',review_scene:'Góp ý cảnh',draft:'Bản nháp để review'} as const satisfies Record<WorkflowKind,string>;
export const workflowStatusLabels={pending:'Chờ bước trước',running:'Đang xử lý',needs_input:'Cần bạn xem',completed:'Đã có kết quả',warning:'Cần kiểm tra góp ý',failed:'Chưa hoàn tất',interrupted:'Bị gián đoạn',cancelled:'Đã hủy',skipped:'Chưa thực hiện',unknown:'Không có trạng thái chi tiết'} as const satisfies Record<WorkflowStatus,string>;
export function nextDraftFollow(current:{enabled:boolean;manual:boolean},enabled:boolean,manual=true){
 return {enabled,manual:!enabled&&(manual||current.manual)};
}
export function draftReaderHeading(run:DraftRun,candidate:Candidate|null,target?:string|null,editing=false,language:UiLanguage="vi"):string{
  const runText = labelsFor(runCopy, language);
 const current=!!candidate&&candidate.revision>=run.candidate_revision;
 const heading=run.adopted_revision!=null?runText("Nháp đã nhận"):run.status==='running'?runText("Nháp đang hình thành"):run.status==='ready'?(current?runText("Toàn bộ nháp sẵn sàng"):runText("Đang tải nháp đã lưu")):run.status==='partial'?runText("Nháp đã lưu một phần"):runText("Phần nháp đã lưu");
 const scenes=candidate?.project.screenplay?.scenes??[];
 const index=target?.startsWith('scene:')?scenes.findIndex(scene=>scene.id===target.slice(6)):-1;
 return heading+(index>=0?(" " + runText("· Đang {0} cảnh {1}/{2} · {3}", editing?runText("sửa"):runText("đọc"), index+1, scenes.length, scenes[index].heading||runText("Cảnh chưa đặt tên"))):'');
}
export function draftRunSummary(run:DraftRun,candidate:Candidate|null|undefined = undefined,language:UiLanguage="vi"):string{
  const runText = labelsFor(runCopy, language);
 if(run.continue_block_reason==='pending_scene')return language==="en"?"Paused for scene review":"Tạm dừng để bạn xem lại cảnh";
 if(run.continue_block_reason==='pending_discarded')return language==="en"?"Pending scene discarded. Earlier work is saved.":"Đã bỏ cảnh chờ. Các phần trước vẫn được giữ.";
 const scenes=run.total_scenes>0?runText("Đã viết {0}/{1} cảnh", run.completed_scenes, run.total_scenes)
  :run.completed_scenes>0?runText("Đã viết {0} cảnh", run.completed_scenes):runText("Chưa viết cảnh");
 if(run.status==='running'&&run.cancel_requested&&!run.completed_scenes)return runText("Đang kết thúc lượt");
 if(run.step==='outline'&&!run.total_scenes&&!run.completed_scenes){
  if(['partial','failed','interrupted'].includes(run.status))return runText("Dừng ở dàn cảnh · Chưa chuyển sang viết cảnh");
  if(run.status==='running'&&!run.cancel_requested)return runText("Đang tạo dàn cảnh");
 }
 if(run.adopted_revision!=null)return runText("Đã nhận vào workspace · {0}", scenes);
 if(run.cancel_requested&&run.status==='running')return runText("Đang kết thúc lượt · {0} đã được giữ", scenes);
 if(run.status==='running'){
  if(run.step==='review')return runText("{0} · Đang góp ý kịch bản", scenes);
  if(run.step==='plan_review')return runText("Story plan đã lưu · Đang góp ý");
  if(run.step==='write'&&run.completed_scenes>0)return runText("{0} cảnh đã lưu · {1}", run.completed_scenes, run.completed_scenes<run.total_scenes?runText("Đang viết cảnh {0}",run.completed_scenes+1):runText("Đang chuẩn bị góp ý"));
  return runText("Đang tạo nháp · {0}", scenes);
 }
 if(run.status==='ready')return candidate!==undefined&&(!candidate||candidate.revision<run.candidate_revision)
  ?runText("Đang tải toàn bộ nháp đã lưu"):runText("Toàn bộ nháp sẵn sàng · {0}{1}", scenes, run.review_error?' '+runText("· Góp ý chưa hoàn tất"):'');
 if(run.status==='partial')return runText("Nháp đã lưu một phần · {0}{1}", scenes, run.review_error?' '+runText("· Góp ý chưa hoàn tất"):'');
 return `${run.status==='needs_input'?runText("Cần bạn làm rõ"):run.status==='cancelled'?runText("Lượt đã kết thúc"):runText("Lượt chưa hoàn tất")} · ${scenes}`;
}
// These labels describe the view; stored workflow states remain untouched.
export function workflowItemDisplay(item:WorkflowItem,run:DraftRun,candidate:Candidate|null|undefined = undefined,language:UiLanguage="vi"):{label:string;complete:boolean;needsApproval?:true}{
  const runText = labelsFor(runCopy, language);
 if(item.kind==='plan'&&item.status==='completed'&&run.continue_block_reason==='pending_turn'){
  return {label:runText("Cần duyệt phần thân"),complete:true,needsApproval:true};
 }
 if(item.kind==='outline'){
  if(run.step==='outline'&&run.continue_block_reason==='outline_rejected')return {label:runText("Chưa qua kiểm tra dàn cảnh"),complete:false};
  if(item.status==='completed'&&candidate&&item.result&&candidate.revision>=item.result.candidate_revision
     &&!candidate.project.scene_outline?.scenes.length)return {label:runText("Chưa có cảnh được lưu"),complete:false};
 }
 if(item.kind==='draft'&&item.result){
  if(run.adopted_revision!=null)return {label:runText("Đã nhận vào workspace"),complete:true};
  if(run.status==='running')return {label:run.step==='review'?runText("Đã viết xong · Đang chờ góp ý"):runText("Nháp đang hình thành"),complete:false};
  if(run.status==='ready')return {label:runText("Sẵn sàng nhận nháp"),complete:true};
  return {label:run.status==='partial'?runText("Nháp đã lưu một phần"):runText("Phần nháp đã được giữ"),complete:false};
 }
 return {label:runText(workflowStatusLabels[item.status]),complete:item.status==='completed'};
}
export function parentWorkflowItems(source:WorkflowItem[]):WorkflowItem[]{
 if(!source.length)return [];
 const children=source.filter(i=>i.kind==='write');
 const status=children.find(i=>i.status==='running')?.status
   ??children.find(i=>i.status==='needs_input')?.status
   ??children.find(i=>['failed','interrupted','warning','unknown','cancelled','skipped'].includes(i.status))?.status
   ??(children.length&&children.every(i=>i.status==='completed')?'completed':'pending');
 const results=children.flatMap(i=>i.result?[i.result]:[]);
 const result=results.sort((a,b)=>b.candidate_revision-a.candidate_revision)[0]??null;
 const write:WorkflowItem={id:'write',kind:'write',scene_id:null,status,children,
   started_at:children.find(i=>i.started_at)?.started_at??null,
   finished_at:status==='completed'?children[children.length-1].finished_at:null,
   result,error_code:null};
 return ['analysis','intent','plan','plan_review','outline','write','review','draft'].flatMap(id=>{
   const item=id==='write'?write:source.find(i=>i.id===id);
   return item?[item]:[];
 });
}
export function currentWorkflowItem(items:WorkflowItem[]):WorkflowItem|undefined{
 const all=items.flatMap(i=>i.children.length?i.children:[i]);
 return all.find(i=>i.status==='needs_input')??all.find(i=>i.status==='running');
}
export function workflowItemLabel(item:WorkflowItem,candidate:Candidate|null,language:UiLanguage="vi"):string{
  const runText = labelsFor(runCopy, language);
 if(item.kind==='write'&&!item.scene_id)return runText("Viết kịch bản");
 if(item.scene_id){
   const scenes=candidate?.project.screenplay?.scenes??[];
   const index=scenes.findIndex(s=>s.id===item.scene_id);
   return `${runText(workflowLabels[item.kind])}${index>=0?` ${index+1}/${scenes.length} · ${scenes[index].heading}`:''}`;
 }
 return runText(workflowLabels[item.kind]);
}
export function cardResult(item:WorkflowItem,candidate:Candidate|null,language:UiLanguage="vi"):{text:string;target:string}|null{
  const runText = labelsFor(runCopy, language);
 if(!item.result){if(item.kind==='review'&&candidate?.project.screenplay_reviews?.length)return {text:runText("Một phần góp ý đã lưu; xem đúng nguồn trước khi sửa."),target:'reviews'};return null;}
 if(!candidate||candidate.revision<item.result.candidate_revision)return {text:runText("Đang tải kết quả đã lưu…"),target:''};
 const p=candidate.project;
 switch(item.kind){
 case 'analysis':return p.analysis?{text:p.analysis.summary,target:'understanding'}:null;
 case 'intent':return {text:runText("Ý đồ đã được giữ cùng bản nháp. Các phần để mở vẫn do bạn quyết định."),target:'understanding'};
 case 'plan':return p.draft?{text:p.draft.title+' · '+p.draft.logline,target:'plan'}:null;
 case 'plan_review':return candidate.plan_review?{text:runText("Góp ý story plan đã lưu riêng; bạn tự cân nhắc."),target:'plan-review'}:null;
 case 'outline':return p.scene_outline?.scenes.length?{text:runText("{0} cảnh đã lưu.", p.scene_outline.scenes.length),target:'outline'}:null;
 case 'write':{if(!item.scene_id)return {text:runText("{0}/{1} cảnh đã lưu.", item.children.filter(i=>i.status==='completed').length, item.children.length),target:'script'};const scene=p.screenplay?.scenes.find(s=>s.id===item.scene_id);return scene?{text:scene.heading+(scene.blocks[0]?' · '+scene.blocks[0].text:''),target:'scene:'+scene.id}:null;}
 case 'review':return {text:runText("Góp ý theo nguồn đã lưu, không tự áp dụng sửa đổi."),target:'reviews'};
 case 'draft':return p.screenplay?{text:runText("{0} cảnh trong bản nháp. Bạn đọc và chọn dùng.", p.screenplay.scenes.length),target:'script'}:null;
 default:return null;
 }
}
