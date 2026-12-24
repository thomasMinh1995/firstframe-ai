import {useEffect, useId, useLayoutEffect, useRef, useState} from 'react';
import {useUiLanguage} from './UiLanguage';
import {ProjectRequestError} from './projectsApi';
import {candidateRequest, decideScene, readPending, runPath, type Candidate, type PendingSceneData, type DraftRun, type SceneDecision} from './draftRunsApi';

const hints = {
 intention: ['Đoạn này mới nêu ý định. Hãy viết rõ hành động đã diễn ra.', 'This describes an intention. Show the action taking place.'],
 indirect_action: ['Âm thanh chưa cho biết ai đã làm gì. Hãy mô tả hành động nhìn thấy được.', 'Sound alone leaves the action unclear. Show who does what.'],
 indirect_light: ['Ánh máy chiếu chưa cho thấy màn ảnh đã sáng. Hãy làm rõ hình ảnh cuối cảnh.', 'Projector light alone leaves the screen unclear. Show the screen lighting up.'],
 actor: ['Người thực hiện chưa khớp với yêu cầu.', 'The wrong person performs the action.'],
 quantity: ['Kiểm tra số lượng trong hành động.', 'Check the quantity in the action.'],
 closing_cue: ['Còn thiếu hình ảnh kết cảnh đã yêu cầu.', 'The requested closing image is missing.'],
 location: ['Hành động đang diễn ra sai địa điểm.', 'The action happens in the wrong place.'],
 wrong_scene: ['Hành động thuộc cảnh khác.', 'This action belongs in a different scene.'],
 repeated_action: ['Hành động bị lặp lại.', 'This action happens more than once.'],
 missing_entry: ['Chưa thấy nhân vật bước vào.', 'Show the character entering.'],
 missing_action: ['Chưa thấy hành động được yêu cầu.', 'The requested action is missing.'],
 missing_after: ['Còn thiếu hành động cuối.', 'The final action is missing.'],
 order: ['Kiểm tra thứ tự các hành động.', 'Check the order of actions.'],
};

type Props={
 run:DraftRun; disabled:boolean; lock:(locked:boolean)=>void;
 refresh:()=>Promise<DraftRun>; update:(next:DraftRun,saved:Candidate)=>void;
 finish:(next:DraftRun)=>void;
};
export function PendingScene({run,disabled,lock,refresh,update,finish}:Props){
 const language=useUiLanguage(), id=useId();
 const t=(vi:string,en:string)=>language==='en'?en:vi;
 const opener=useRef<HTMLButtonElement>(null), summary=useRef<HTMLParagraphElement>(null);
 const flight=useRef(false), alive=useRef(false), closing=useRef(false);
 const [page,setPage]=useState<PendingSceneData|null>(null);
 const [texts,setTexts]=useState<string[]>([]);
 const [busy,setBusy]=useState(false);
 const [error,setError]=useState<'invalid'|'changed'|'unconfirmed'|null>(null);
 const dirty=!!page&&texts.some((s,i)=>s!==page.actions[i]);
 const blocked=busy||disabled;
 const changed=page&&(page.candidate_revision!==run.candidate_revision||error==='changed');
 const readOnly=!!(page&&(!page.enabled||page.stale||changed));
 const pass=page?.verdict==='PASS';
 useEffect(()=>{alive.current=true;return()=>{alive.current=false;lock(false)}},[lock]);
 useLayoutEffect(()=>{lock(dirty||busy)},[dirty,busy,lock]);
 function edit(index:number,value:string){
  if(!page||blocked||readOnly)return;
  const next=texts.map((s,i)=>i===index?value:s);
  // The browser may begin navigation before React commits the first edit.
  lock(next.some((s,i)=>s!==page.actions[i]));
  setTexts(next);
 }
 useEffect(()=>{
  if(busy)return;
  if(closing.current){closing.current=false;opener.current?.focus()}
  else summary.current?.focus();
 },[busy,page,error]);
 function close(){
  if(blocked||dirty)return;
  closing.current=true;setPage(null);setError(null);
 }
 async function review(decision?:SceneDecision){
  if(flight.current||disabled)return;
  if(!decision&&dirty&&!window.confirm(t('Mở lại sẽ bỏ phần sửa chưa lưu. Tiếp tục?','Reopen and lose unsaved edits?')))return;
  if(decision?.action==='discard'&&!window.confirm(t('Bỏ cảnh chờ? Các phần trước vẫn được giữ. Lượt này sẽ không thể tiếp tục.',
    'Discard this scene? Earlier work stays saved. This run cannot resume.')))return;
  flight.current=true;lock(true);setBusy(true);setError(null);
  try{
   const next=decision?await decideScene(run,decision):await refresh();
   if(!alive.current)return;
   if(next.id!==run.id||next.project_id!==run.project_id)throw Error('Unexpected run');
   if(next.continue_block_reason!=='pending_scene'){
    if(decision)finish(next);
    return;
   }
   // A check advances the revision even when the already readable scenes stay unchanged.
   const loaded=await readPending(next);
   const saved=decision?await candidateRequest(runPath(next.project_id,next.id)+'/candidate'):null;
   if(!alive.current)return;
   if(saved&&saved.revision!==next.candidate_revision)throw new ProjectRequestError('Draft changed',409);
   if(saved)update(next,saved);
   setPage(loaded);setTexts(loaded.actions);
  }catch(e){
   if(alive.current)setError(e instanceof ProjectRequestError&&e.status===422?'invalid':
    e instanceof ProjectRequestError&&[409,404].includes(e.status)?'changed':'unconfirmed');
  }finally{
   flight.current=false;
   if(alive.current)setBusy(false);
  }
 }
 const hint=page&&Object.hasOwn(hints,page.reason)?hints[page.reason as keyof typeof hints]:hints.order;
 const verdict=pass?t('Đã khớp yêu cầu','Matches the requirement'):
  page?.verdict==='FAIL'?t('Cần sửa','Needs correction'):t('Chưa rõ','Unclear');
 const issue=error==='invalid'?t('Chưa lưu. Kiểm tra nội dung, độ dài và ngôn ngữ của cảnh.',
  'Not saved. Check the content, length and language of the scene.'):
  changed||error==='changed'?t('Lượt này đã thay đổi. Sao chép phần sửa cần giữ trước khi mở lại.',
   'This run changed. Copy any edits you want to keep before reopening.'):
  error?t('Chưa xác nhận được kết quả. Hãy mở lại để kiểm tra bản đã lưu.',
   'Result unconfirmed. Reopen to check the saved version.'):null;
 return <section className="pending-scene" aria-busy={busy} onKeyDown={e=>{
  if(page&&e.key==='Escape'&&!e.nativeEvent.isComposing){e.stopPropagation();close()}
 }}>
  {!page&&<button type="button" ref={opener} disabled={blocked} onClick={()=>void review()}>
   {busy?t('Đang mở…','Opening…'):t('Xem cảnh chờ','Review pending scene')}
  </button>}
  {issue&&<p role="alert" className="error" tabIndex={-1} ref={summary}>{issue}</p>}
  {page&&<>
   <h3>{page.step==='outline'?t('Dàn cảnh','Outline'):t('Kịch bản','Screenplay')} · {t('Cảnh','Scene')} {page.number}</h3>
   <p ref={!issue?summary:undefined} tabIndex={-1} role="status" className="pending-verdict">
    {dirty&&t('Bản đã lưu · ','Saved version · ')}<strong>{verdict}{page.block!==null?' · '+t('đoạn ','block ')+page.block:''}</strong>
    {!pass&&<> · {hint[language==='en'?1:0]}</>}
   </p>
   <div className="pending-source"><strong>{t('Yêu cầu gốc','Original requirement')}</strong>
    <blockquote lang="">{page.requirement}</blockquote>
   </div>
   {page.stale?<p role="alert">{t('Nguồn đã thay đổi. Cảnh cũ chỉ có thể đọc.','The source changed. This scene is read-only.')}</p>:
    !page.enabled&&<p>{t('Tạm ngừng sửa cảnh. Bạn vẫn có thể đọc.','Scene editing is paused. You can still read this scene.')}</p>}
   {texts.map((text,i)=><label key={page.action_numbers[i]} className={page.action_numbers[i]===page.block?'pending-highlight':undefined}>
    {t('Hành động','Action')} · {t('đoạn','block')} {page.action_numbers[i]}
    <textarea rows={page.step==='outline'?5:3} maxLength={10000} aria-describedby={id} value={text}
     disabled={blocked} readOnly={readOnly} onChange={e=>edit(i,e.target.value)}/>
   </label>)}
   <p id={id} className="storage-note" role="status">{busy?t('Đang xử lý…','Working…'):
    dirty?t('Chưa lưu. Kiểm tra và lưu trước khi rời cảnh.','Unsaved edits. Check and save before leaving.'):
    t('Đã lưu riêng. Kiểm tra không gọi AI. Bản đang viết vẫn giữ nguyên.',
      'Saved separately. Checking uses no AI. Your working draft stays unchanged.')}</p>
   <div className="draft-run-actions">
    {!readOnly&&(pass&&!dirty?
     <button type="button" disabled={blocked||!!issue} onClick={()=>void review({action:'use'})}>
      {t('Dùng trong bản nháp','Use in draft')}</button>:
     <button type="button" disabled={blocked||texts.some(s=>!s.trim())} onClick={()=>void review({action:'check',actions:texts})}>
      {t('Kiểm tra và lưu','Check and save')}</button>)}
    {(dirty||issue)&&<button type="button" className="secondary" disabled={blocked} onClick={()=>void review()}>
     {t('Mở lại bản đã lưu','Reopen saved scene')}</button>}
    <button type="button" className="secondary" disabled={blocked||dirty} onClick={close}>
     {t('Giữ để sau','Keep for later')}</button>
    {!page.stale&&!changed&&<button type="button" className="secondary" disabled={blocked||dirty||!!issue} onClick={()=>void review({action:'discard'})}>
     {t('Bỏ cảnh chờ','Discard pending scene')}</button>}
   </div>
  </>}
 </section>;
}
