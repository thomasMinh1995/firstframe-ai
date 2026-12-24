"use client";
import {WritingNotice} from "./WritingNotice";
import { revisionCopy } from "./revisionCopy";
import { problemText, proposalProblem, UiError, type Problem } from "./uiProblems";
import { proposalFailure } from "./sceneSourceLabels";
import { useLabels, useUiLanguage } from "./UiLanguage";
import {useEffect,useId,useRef,useState} from 'react';
import {createPortal} from 'react-dom';
import {request,type Project} from './projectsApi';
import type {ScriptScene,SceneWritingInput,ScreenplayProposal} from './screenplayTypes';
import {ScriptSceneFields} from './ScriptSceneFields';
import {ScreenplayBlockText,ScreenplaySceneText} from './ScreenplayText';
import {ScreenplayRevisionScope} from './ScreenplayRevisionScope';

const scopeMessages = {
  no_script: {vi:"Hãy mở một bản kịch bản trước.",en:"Open a screenplay first."},
  structure: {vi:"Yêu cầu có thể đổi cấu trúc hoặc kết thúc. Tạo candidate riêng để đọc phạm vi ảnh hưởng trước khi nhận.",en:"This request may change the structure or ending. Review a separate draft before accepting it."},
  multiple: {vi:"Hãy chọn một cảnh hoặc một nhóm khối trong cảnh; nhiều cảnh cần candidate riêng.",en:"Choose a scene or a group of blocks within it. Changes across scenes need a separate draft."},
  out_of_range: {vi:"Số cảnh không có trong bản này. Hãy chọn lại.",en:"This scene number is missing from the current version. Choose another."},
  select: {vi:"Bạn muốn sửa cảnh nào?",en:"Which scene would you like to revise?"},
};
type RevisionTarget={code?: keyof typeof scopeMessages; kind:'scene'|'candidate'|'clarify';scene_id:string|null;message:string;affected_scene_ids:string[]};

export function ScreenplayProposals({activeFailure,blocked:waiting,uncertain,project,scene,previewHost,canUse,onWrite,onInspect,onPreview,onUse,onDiscard,onUndo,onStructural,onChooseScene}: {
  blocked?:boolean;uncertain?:boolean;
  activeFailure?:string;
  previewHost?: HTMLDivElement|null;
  project:Project;scene:ScriptScene;canUse:boolean;onWrite:(input:SceneWritingInput)=>Promise<void>;onInspect:()=>Promise<boolean>;
  onChooseScene?:(id:string)=>void;onUndo?:(id:string)=>void;onStructural?:(instructions:string)=>void;
  onPreview:(id:string,scene:ScriptScene)=>void;onUse:(id:string,scene:ScriptScene)=>void;onDiscard:(id:string)=>void;
}) {
  const revisionText = useLabels(revisionCopy);
  const language = useUiLanguage();
  const id=useId();const [instructions,setInstructions]=useState('');
  const [blocks,setBlocks]=useState<string[]>([]),[scope,setScope]=useState<'scene'|'blocks'|'dialogue'>('scene');
  const [checked,setChecked]=useState<{revision:number;target:RevisionTarget}|null>(null),[error,setError]=useState<Problem | null>(null);
  const checkId=useRef(0);
  const [review,setReview]=useState<{id:string;scene:ScriptScene}|null>(null);
  const all=project.screenplay_proposals??[];
  const blocked=waiting||all.length>=100||[...all,...(project.screenplay_reviews??[])].some(p=>p.status==='pending');
  const resolved=checked?.revision===project.revision?checked.target:null;
  const scenes=project.screenplay?.scenes??[];
  const targetIndex=resolved?.kind==='scene'?scenes.findIndex(s=>s.id===resolved.scene_id):-1;
  const targetScene=scenes[targetIndex];
  const otherScene=!!targetScene&&targetScene.id!==scene.id;
  const dialogueOnly=scope==='dialogue';
  const selectable=scene.blocks.filter(b=>!dialogueOnly||b.kind==='dialogue');
  const blockIds=selectable.filter(b=>blocks.includes(b.id)).map(b=>b.id);
  const canWrite=!!targetScene&&!blocked&&(!otherScene||!!onChooseScene)&&(scope==='scene'||(!otherScene&&blockIds.length>0));
  const scopeId=`${id}-scope`;

  function resetCheck() {
    checkId.current++;
    setChecked(null);
    setError(null);
  }

  async function checkScope() {
    resetCheck();
    const check=checkId.current;
    try {
      const target=await request(`/${project.id}/screenplay-revision-target`,'POST',{
        revision:project.revision,request_id:crypto.randomUUID(),target_scene_id:scene.id,instructions,
      }) as RevisionTarget;
      if(check===checkId.current)setChecked({revision:project.revision,target});
    } catch (error) {
      if(check===checkId.current)setError(error instanceof UiError ? error.problem : {code:"request_failed"});
    }
  }

  function writeProposal() {
    if(!targetScene||!canWrite)return;
    const request_id=crypto.randomUUID();
    if(otherScene)onChooseScene?.(targetScene.id);
    void onWrite({request_id,target_scene_id:targetScene.id,instructions,scope:scope==='scene'?'scene':'blocks',block_ids:scope==='scene'?[]:blockIds,...(dialogueOnly?{dialogue_only:true}:{})});
  }

  return <section className="screenplay-proposals" aria-label={revisionText("FirstFrame viết thử một cảnh")}>
    <h3>{revisionText("Phương án sửa cảnh")}</h3>
    <p>{revisionText("Chọn cả cảnh hoặc các đoạn cần sửa. Bạn có thể đọc, chỉnh và quyết định dùng hay bỏ phương án.")}</p>
    <label htmlFor={`${id}-request`}>{revisionText("Bạn muốn sửa điều gì? · tùy chọn")}</label><textarea id={`${id}-request`} maxLength={2000} value={instructions} onChange={e=>{setInstructions(e.target.value);resetCheck();}}/>
    <label>{revisionText("Phạm vi sửa")}<select value={scope} onChange={e=>{setScope(e.target.value as typeof scope);setBlocks([]);resetCheck();}}><option value="scene">{revisionText("Cảnh đang chọn")}</option><option value="blocks">{revisionText("Chỉ các đoạn đã chọn")}</option><option value="dialogue">{revisionText("Chỉ lời thoại đã chọn")}</option></select></label>
    {scope!=='scene'&&<fieldset className="revision-block-picker"><legend>{dialogueOnly?revisionText("Chọn lời thoại cần sửa"):revisionText("Chọn đoạn cần sửa")}</legend>
      {dialogueOnly&&!selectable.length&&<p>{revisionText("Cảnh này chưa có khối thoại.")}</p>}
      {selectable.map((b,i)=><label key={b.id}>
      <input type="checkbox" checked={blockIds.includes(b.id)} disabled={blockIds.length>=20&&!blockIds.includes(b.id)} onChange={e=>{setBlocks(e.target.checked?[...blocks,b.id]:blocks.filter(id=>id!==b.id));resetCheck();}}/>
      <span>{dialogueOnly?b.speaker:revisionText("Đoạn {0}", i+1)} · {b.text.slice(0,70)}</span>
    </label>)}</fieldset>}
    <button type="button" className="secondary" disabled={scope!=='scene'&&!blockIds.length} onClick={()=>void checkScope()}>{revisionText("Xem phạm vi sửa")}</button>
    <div id={scopeId} className="revision-scope" role="status">
      {targetScene && (otherScene&&(scope!=='scene'||!onChooseScene)
        ? <span>{revisionText("Chọn Cảnh")} {targetIndex+1} · {targetScene.heading.trim() || revisionText("Cảnh chưa có tiêu đề")} {revisionText("rồi kiểm tra lại phạm vi.")}</span>
        : <ScreenplayRevisionScope scene={targetScene} number={targetIndex+1} blockIds={scope==='scene'?undefined:blockIds}/>)}
      {!targetScene&&<span>{resolved ? scopeMessages[resolved.code && Object.hasOwn(scopeMessages,resolved.code) ? resolved.code
        : resolved.kind === "candidate" ? "structure" : "select"][language] : revisionText("Bấm “Xem phạm vi sửa” để xác nhận cảnh hoặc đoạn.")}</span>}
      {resolved?.kind==='candidate'&&<strong>{revisionText("Có thể ảnh hưởng")} {resolved.affected_scene_ids.length} {revisionText("cảnh.")}</strong>}
    </div>
    {resolved?.kind==='candidate'&&!dialogueOnly&&onStructural
      ? <button type="button" className="revision-create" aria-describedby={scopeId} onClick={()=>onStructural(instructions)}>{revisionText("Tạo candidate thay đổi cấu trúc")}</button>
      : <button type="button" className="revision-create" aria-describedby={scopeId} disabled={!canWrite}
          onClick={writeProposal}>{otherScene&&scope==='scene'&&onChooseScene?revisionText("Tạo phương án cho cảnh đã nêu"):revisionText("Tạo phương án sửa trong phạm vi này")}</button>}
    {error&&<p role="alert">{problemText(error,language)}</p>}
    <button type="button" className="secondary" onClick={()=>void onInspect()}>{revisionText("Kiểm tra phương án đã lưu")}</button>
    {uncertain&&<p role="status">{revisionText("Chưa rõ kết quả viết thử. Kiểm tra phương án đã lưu trước khi yêu cầu lượt mới; không tự chạy lại.")}</p>}
    {all.length>=100&&<p role="status">{revisionText("Đã đủ 100 lượt viết thử; bạn vẫn tự viết và lưu được.")}</p>}
    {[...all].reverse().filter(p=>p.source_screenplay.id===project.screenplay?.id&&p.target_scene_id===scene.id).map(p=><Proposal key={p.id} proposal={p} explained={activeFailure===p.id}
      previewHost={previewHost} reviewed={review?.id===p.id?review.scene:null}
      setReviewed={next=>setReview(current=>next?{id:p.id,scene:next}:current?.id===p.id?null:current)}
      value={project.pending_screenplay_previews?.[p.id]??p.preview_scene??p.scene}
      eligible={canUse&&(project.applicable_screenplay_proposal_ids??[]).includes(p.id)}
      selected={project.pending_screenplay_proposal_id===p.id} onPreview={s=>onPreview(p.id,s)} onUse={s=>onUse(p.id,s)} onDiscard={()=>onDiscard(p.id)} onUndo={onUndo?()=>onUndo(p.id):undefined}/>)}
    <p className="storage-note">{revisionText("Phương án mới không thay bản đang viết. Mở/đóng phần xem, chuyển cảnh và lưu không gọi lại Firstframe. Không có điểm chứng nhận chất lượng.")}</p>
  </section>;
}
function Proposal({proposal:p,explained,value,eligible,selected,onPreview,onUse,onDiscard,onUndo,reviewed,setReviewed,previewHost}: {
  reviewed:ScriptScene|null; setReviewed:(value:ScriptScene|null)=>void; previewHost?:HTMLDivElement|null;
  explained:boolean;proposal:ScreenplayProposal;value:ScriptScene|null;eligible:boolean;selected:boolean;
  onUndo?:()=>void;onPreview:(scene:ScriptScene)=>void;onUse:(scene:ScriptScene)=>void;onDiscard:()=>void;
}) {
  const revisionText = useLabels(revisionCopy);
  const language = useUiLanguage();
  const [editing,setEditing]=useState(false);
  const reviewId=useId();
  const reviewHeading=useRef<HTMLHeadingElement>(null);
  const previewButton=useRef<HTMLButtonElement>(null);
  const sourceIndex=p.source_screenplay.scenes.findIndex(scene=>scene.id===p.target_scene_id);
  const original=p.source_screenplay.scenes[sourceIndex];
  const scopedBlocks=p.scope==='blocks'?p.block_ids??[]:undefined;
  const scope=p.dialogue_only?revisionText("{0} khối thoại; giữ người nói và hành động", scopedBlocks?.length??0)
    :scopedBlocks?revisionText("{0} khối; giữ tiêu đề và các khối khác", scopedBlocks.length):revisionText("toàn bộ cảnh đã chọn");
  const inScope=(scene:ScriptScene)=>scopedBlocks?{...scene,blocks:scene.blocks.filter(block=>scopedBlocks.includes(block.id))}:scene;
  const display=reviewed??value;
  // Once the source or proposal changes, matching the old text again is not a new review.
  const [outdated,setOutdated]=useState(false);
  const matches=eligible&&reviewed!==null&&JSON.stringify(reviewed)===JSON.stringify(value);
  useEffect(()=>{
    if (!reviewed || !matches) setOutdated(!!reviewed);
  },[reviewed,matches]);
  const canConfirm=matches&&!outdated;
  const context=canConfirm && p.status==='ready' && !selected && <div className="scene-in-context">
    <p role="status">{revisionText("Xem trước · Bản đang viết chưa thay đổi")}</p>
    <h4 className="script-heading">{reviewed.heading}</h4>
    {reviewed.blocks.map(block=><div key={block.id} data-changed={!scopedBlocks || scopedBlocks.includes(block.id)}>
      <ScreenplayBlockText block={block}/>
    </div>)}
  </div>;
  const labels={pending:revisionText("đang chờ"),ready:revisionText("chờ tác giả chọn"),failed:revisionText("lỗi"),applied:revisionText("đã dùng và lưu"),discarded:revisionText("đã bỏ")};

  useEffect(()=>{
    if(reviewed && reviewHeading.current){
      reviewHeading.current.focus({preventScroll:true});
      reviewHeading.current.scrollIntoView({block:'start'});
    }
  },[reviewed]);

  const problem=proposalProblem(p);
  function back() {
    setReviewed(null);
    requestAnimationFrame(()=>previewButton.current?.focus());
  }
  return <details className="screenplay-proposal" data-proposal-id={p.id} open={p.status==='ready'} onToggle={event=>{
    if(event.target===event.currentTarget&&!event.currentTarget.open)setReviewed(null);
  }}><summary>{revisionText("Phương án ·")} {labels[p.status]} {revisionText("· bản kịch bản")} {p.source_screenplay.version}</summary>
    {selected&&<p role="status">{revisionText("Đã đưa vào bản đang sửa, chưa lưu. Bạn có thể hoàn tác hoặc lưu để giữ.")}</p>}
    {p.status==='ready'&&<WritingNotice source={p} stage="screenplay_generation" scene={sourceIndex+1}/>}
    {p.error&&!explained&&(problem?<p role="status" className="form-message">{problemText(problem,language)}</p>:
      <p role="status">{revisionText("Lượt viết lỗi (")}{proposalFailure(p.error,language)}{revisionText("); bản tác giả vẫn giữ. Kiểm tra kết quả/nguyên nhân trước khi chủ động tạo lượt mới.")}</p>)}
    {p.status==='pending'&&<p>{revisionText("Bỏ lượt chỉ ngừng chờ/nhận kết quả; model có thể vẫn chạy. Không tự retry.")}</p>}
    <details><summary>{revisionText("Nguồn và yêu cầu của lượt viết")}</summary>
      <p>Model: {p.model??revisionText("chưa xác định")} · prompt {p.prompt_version}{revisionText(". Đây là nguồn tại lúc yêu cầu.")}</p>
      <p className="preserve-lines">{p.source_screenplay.source_outline.source.context.idea}</p>
      {p.source_screenplay.source_outline.source.context.constraints.map((c,i)=><p key={i} className="preserve-lines">{c}</p>)}
      {p.source_screenplay.source_outline.scenes.map(s=><p key={s.id} className="preserve-lines">{revisionText("Dàn cảnh ·")} {s.title}: {s.action}</p>)}
      {p.source_screenplay.scenes.map(s=><ScreenplaySceneText key={s.id} scene={s}/>)}
      <p className="preserve-lines">{revisionText("Yêu cầu thêm:")} {p.instructions||revisionText("Không có")}</p>
    </details>
    {!reviewed&&<p>{revisionText("Phạm vi ·")} {scope}.</p>}
    {p.status==='applied'&&p.applied_scene&&p.undone_revision==null&&onUndo&&<button type="button" className="secondary" onClick={onUndo}>{revisionText("Hoàn tác lần nhận này")}</button>}
    {p.undone_revision!=null&&<p>{revisionText("Đã hoàn tác và giữ lịch sử.")}</p>}
    {display&&<section onKeyDown={event=>{
      if(reviewed&&event.key==="Escape"&&!event.nativeEvent.isComposing) {
        event.preventDefault();
        event.stopPropagation();
        back();
      }
    }} className={reviewed?'revision-confirmation':undefined} aria-labelledby={reviewed?reviewId:undefined}>
      {reviewed&&<><h4 id={reviewId} tabIndex={-1} ref={reviewHeading}>{revisionText("Xem trước phần thay đổi")}</h4>
        <p><strong>{revisionText("Cảnh")} {sourceIndex+1} · {original?.heading||revisionText("Cảnh chưa có tiêu đề")}</strong><br/>{revisionText("Phạm vi ·")} {scope}.</p>
        <p className="storage-note">{revisionText("Nguồn · Kịch bản phiên bản")} {p.source_screenplay.version}</p>
        {!canConfirm&&<p role="status">{revisionText("Nguồn hoặc phương án đã đổi. Quay lại và xem phần thay đổi trước khi xác nhận.")}</p>}
      </>}
      {context && <>
        {previewHost && createPortal(context,previewHost)}
        <details className="mobile-context"><summary>{revisionText("Xem trong mạch cảnh")}</summary>{context}</details>
      </>}
      {original&&<details key={reviewed?'review':'read'} open className="revision-before">
        <summary>{revisionText("Trước khi sửa · nguồn đã giữ")}</summary><ScreenplaySceneText scene={inScope(original)}/>
      </details>}
      <h4>{revisionText("Sau khi sửa · phương án riêng")}</h4>
      {editing&&!reviewed&&value&&p.status==='ready'&&!selected
        ? <fieldset className="screenplay-proposal-edit"><legend>{revisionText("Chỉnh phương án riêng, chưa đổi bản tác giả")}</legend>
          {scopedBlocks?inScope(value).blocks.map(b=><label key={b.id}>{revisionText("Khối được chọn")}
            <textarea className="script-copy-input" maxLength={10000} value={b.text} onChange={e=>onPreview({...value,blocks:value.blocks.map(x=>x.id===b.id?{...x,text:e.target.value}:x)})}/>
          </label>):<ScriptSceneFields scene={value} onChange={onPreview}/>}
        </fieldset>
        : <div className="screenplay-proposal-text"><ScreenplaySceneText scene={inScope(display)}/></div>}
      {p.status==='ready'&&!selected&&(reviewed?<div className="revision-confirmation-actions">
        <p>{revisionText("Bản trước được giữ trong lịch sử khi bạn áp dụng và lưu phương án.")}</p>
        <button type="button" className="secondary" onClick={back}>{revisionText("Quay lại")}</button>
        <button type="button" disabled={!canConfirm} onClick={()=>{
          if(!canConfirm)return;
          setReviewed(null);
          onUse(reviewed);
        }}>{revisionText("Dùng phương án và lưu")}</button>
      </div>:<>
        <button type="button" className="secondary" onClick={()=>setEditing(!editing)}>{editing?revisionText("Xong phần chỉnh phương án"):revisionText("Chỉnh phương án")}</button>
        <button type="button" ref={previewButton} disabled={!eligible||!original||!value} onClick={()=>setReviewed(value)}>{revisionText("Xem trước khi áp dụng")}</button>
        {!eligible&&<p role="status">{revisionText("Nguồn/ngữ cảnh hoặc bản đang sửa đã đổi. Lưu và đối chiếu lại; không tự nhận phương án cũ.")}</p>}
      </>)}
    </section>}
    {value&&!reviewed&&<details><summary>{revisionText("Bản viết thử ban đầu")}</summary>{p.scene&&<ScreenplaySceneText scene={p.scene}/>}</details>}
    {p.status!=='applied'&&p.status!=='discarded'&&!selected&&<button type="button" className="secondary" onClick={onDiscard}>{revisionText("Bỏ qua phương án")}</button>}
  </details>;
}
