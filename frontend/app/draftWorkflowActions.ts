import {retryTime} from "./runMessages";
import {UiError} from "./uiProblems";
import type {Candidate,DraftRun} from './draftRunsApi';
import type {Project} from './projectsApi';

export function sceneAfterAdoption(script:Project['screenplay'],preferred?:string|null){
 if(!script)return null;
 const scene=script.scenes.find(s=>s.id===preferred)??script.scenes[0];
 return scene?{scriptId:script.id,sceneId:scene.id}:null;
}

export function runCapabilities(run:DraftRun,candidate:Candidate|null){
 const current=!!candidate&&candidate.revision>=run.candidate_revision;
 const owned=run.adopted_revision===null;
 const available=owned&&run.continue_block_reason!=='pending_scene';
 const resumable=['needs_input','partial','failed','interrupted'].includes(run.status);
 const canRead=current&&!!candidate.project.screenplay?.scenes.some(s=>s.blocks.length);
 return {
  canRead,
  canContinue:available&&!run.cancel_requested&&resumable&&current&&run.can_continue===true,
  continueReason:resumable&&run.can_continue!==true?(run.continue_block_message??'Máy chủ chưa xác nhận có thể tiếp tục. Hãy kiểm tra tiến độ; phần đã có vẫn được giữ.'):null,
  canCancel:owned&&!run.cancel_requested&&['running','needs_input','partial','failed','interrupted'].includes(run.status),
  canAdopt:available&&!run.cancel_requested&&canRead&&['ready','partial'].includes(run.status),
  canEdit:available&&current&&run.status!=='running'&&run.status!=='needs_input'&&!!candidate?.project.draft,
 };
}

export function continuationBody(run:DraftRun,candidate:Candidate|null,displayed?:DraftRun|null){
 // Another tab's newer refusal needs its own explicit decision, even if inspect refreshed the candidate.
 if(displayed&&(displayed.provider_rejection||run.provider_rejection)&&
    (displayed.candidate_revision!==run.candidate_revision||displayed.provider_rejection!==run.provider_rejection)){
  throw new UiError('Bản nháp đã đổi. Hãy kiểm tra tiến độ trước khi thử lại.', {code:"candidate_changed"});
 }
 if(!runCapabilities(run,candidate).canContinue)throw Error(run.continue_block_message??'Lượt này chưa được xác nhận có thể tiếp tục. Hãy kiểm tra tiến độ.');
 if(!candidate||candidate.revision!==run.candidate_revision)throw new UiError('Bản nháp đã đổi. Hãy kiểm tra tiến độ trước khi tiếp tục.', {code:"candidate_changed"});
 return {candidate_revision:candidate.revision,...(run.status==='needs_input'?{answers:candidate.project.answers}:{})};
}

export async function confirmedAdoption(write:()=>Promise<Project>,readRun:()=>Promise<DraftRun>,readProject:()=>Promise<Project>,revision:number):Promise<Project>{
 try{return await write()}catch(error){
  const checked=await readRun().catch(()=>null);
  if(!checked||checked.adopted_revision===null||checked.candidate_revision!==revision)throw error;
  return readProject();
 }
}

export function retryDeadline(previous:DraftRun|null, next:DraftRun, now:number, jitter:number) {
 const due=retryTime(next);
 if(previous?.status!=='running'||previous.id!==next.id||previous.candidate_revision>next.candidate_revision
    ||due===null||due<=now||due-now>90000)return null;
 return due+Math.floor(5000*jitter);
}

export function automaticBody(offer:DraftRun,fresh:DraftRun,saved:Candidate|null) {
 if(fresh.id!==offer.id||fresh.project_id!==offer.project_id||fresh.step!==offer.step
    ||fresh.candidate_revision!==offer.candidate_revision||saved?.revision!==offer.candidate_revision
    ||fresh.auto_continue_at!==offer.auto_continue_at||retryTime(fresh)===null
    ||!runCapabilities(fresh,saved).canContinue)return null;
 return {...continuationBody(fresh,saved,offer),auto_503:true};
}
