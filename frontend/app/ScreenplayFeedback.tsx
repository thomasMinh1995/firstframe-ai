"use client";
import { sourceCopy } from "./sourceCopy";
import { proposalFailure, stagingSourceLabel } from "./sceneSourceLabels";
import { sceneLabels } from "./sourceChanges";
import { useLabels, useUiLanguage } from "./UiLanguage";
import {useEffect,useId,useRef,useState,type ReactNode} from 'react';
import {provenanceLabel} from './provenance';
import type {Project} from './projectsApi';
import type {SceneWritingInput,ScriptScene} from './screenplayTypes';
import {reviewNoteSupported,reviewSourceMatches,sameReviewScript,type ReviewAssessment,type ReviewSource,type ScreenplayReview} from './screenplayReviewTypes';
import {ScreenplayRevisionScope} from './ScreenplayRevisionScope';
import {ScreenplayBlockText} from './ScreenplayText';

export function ScreenplayFeedback({blocked,confirmSource,readerVisit,uncertain,project,scene,canNavigate,onReview,onInspect,onDiscard,onAssess,onNavigate,onRevise,sourceLink}: {
  blocked?:boolean;confirmSource?:boolean;readerVisit?:string;uncertain?:boolean;
  sourceLink:(id:string)=>ReactNode;
  onRevise?:(input:SceneWritingInput)=>Promise<void>;project:Project;scene:ScriptScene;canNavigate:boolean;onReview:(input:SceneWritingInput)=>Promise<void>;onInspect:()=>Promise<boolean>;
  onDiscard:(id:string)=>void;onAssess:(reviewId:string,noteId:string,value:ReviewAssessment)=>void;onNavigate:(source:ReviewSource)=>void;
}) {
  const sourceText = useLabels(sourceCopy);
  const id=useId(),[instructions,setInstructions]=useState('');
  const all=project.screenplay_reviews??[];
  const [confirmed,setConfirmed]=useState<{revision:number;readerVisit?:string}|null>(null);
  const outline=project.screenplay?.source_outline;
  const source=outline?.scenes.find(s=>s.id===scene.source_scene_id);
  const needsConfirmation=confirmSource&&(confirmed?.revision!==project.revision||confirmed.readerVisit!==readerVisit);
  return <section className="screenplay-feedback" aria-label={sourceText("Góp ý kịch bản có nguồn")}>
    <h3>{sourceText("Góp ý cho cảnh đang chọn")}</h3>
    <p>{sourceText("Firstframe có thể hiểu sai; trích dẫn khớp không chứng minh nhận xét đúng. Bạn tự chọn giữ, sửa hoặc bỏ qua.")}</p>
    <details><summary>{sourceText("Nhắc Firstframe điều cần chú ý · tùy chọn")}</summary><label htmlFor={`${id}-request`}>{sourceText("Bạn muốn góp ý chú ý điều gì? · tùy chọn")}</label><textarea id={`${id}-request`} maxLength={2000} value={instructions} onChange={e=>setInstructions(e.target.value)}/></details>
    {confirmSource&&outline&&<div className="review-source-check">
      <strong>{sourceText("Nguồn đã đổi. Góp ý sẽ dùng dàn cảnh đi cùng kịch bản.")}</strong>
      <p>{outline.source.draft.title} · {sourceText("Phiên bản dàn cảnh")} {outline.version}</p>
      <p>{outline.source.context.idea}</p>
      <p>{source?.title} · {source?.action}</p>
      <details><summary>{sourceText("Xem ý đồ và Story plan nguồn")}</summary>
        {outline.source.context.constraints.map((text,i)=><p key={i}>{text}</p>)}
        {outline.source.context.clarifications.map((item,i)=><p key={i}>{item.question} — {item.answer}</p>)}
        <p>{outline.source.draft.logline}</p>
        {outline.source.draft.sections.map((section,i)=><p key={i}><strong>{section.title}</strong> {section.content}</p>)}
      </details>
      <label><input type="checkbox" checked={!needsConfirmation}
        onChange={e=>setConfirmed(e.target.checked?{revision:project.revision,readerVisit}:null)}/> {sourceText("Tôi đã đối chiếu và muốn dùng nguồn này")}</label>
    </div>}
    <button type="button" disabled={blocked||needsConfirmation||all.length>=100||[...all,...(project.screenplay_proposals??[])].some(r=>r.status==='pending')||!scene.blocks.some(b=>b.text.trim())}
      onClick={()=>{const request_id=crypto.randomUUID();void onReview({request_id,target_scene_id:scene.id,instructions});}}>{sourceText("Nhận góp ý cảnh này")}</button>
    <button type="button" className="secondary" onClick={()=>void onInspect()}>{sourceText("Kiểm tra góp ý đã lưu")}</button>
    {uncertain&&<p role="status">{sourceText("Chưa rõ kết quả. Kiểm tra góp ý đã lưu trước lượt mới; không tự retry.")}</p>}
    {all.length>=100&&<p>{sourceText("Đã đủ 100 lượt góp ý; bạn vẫn tự sửa và lưu được.")}</p>}
    {[...all].reverse().filter(r=>r.source_screenplay.id===project.screenplay?.id&&r.target_scene_id===scene.id).map(r=><SavedFeedback key={r.id} review={r}
      current={canNavigate&&!!project.screenplay&&sameReviewScript(r.source_screenplay,project.screenplay)&&(project.current_screenplay_review_ids??[]).includes(r.id)} onNavigate={onNavigate}
      onRevise={onRevise} sourceLink={sourceLink}
      onAssess={(noteId,value)=>onAssess(r.id,noteId,value)} onDiscard={()=>onDiscard(r.id)}/>)}
    <p className="storage-note">{sourceText("Tự sửa ở phần kịch bản rồi lưu; nếu cần, chủ động nhận góp ý mới. Chuyển cảnh hoặc lưu không gọi Firstframe. Bạn có thể giữ nguyên bản của mình.")}</p>
  </section>;
}

function SavedFeedback({review:r,current,onNavigate,onAssess,onDiscard,onRevise,sourceLink}: {
  sourceLink:(id:string)=>ReactNode;
  onRevise?:(input:SceneWritingInput)=>Promise<void>;review:ScreenplayReview;current:boolean;onNavigate:(source:ReviewSource)=>void;onAssess:(noteId:string,value:ReviewAssessment)=>void;onDiscard:()=>void;
}) {
  const sourceText = useLabels(sourceCopy);
  const language = useUiLanguage();
  function sourceLabel(source: ReviewSource) {
    const [kind, , field, key] = source.id.split(":");
    if (kind === "m2" && field === "action") return sourceText("Diễn tiến dàn cảnh đã chọn");
    if (language === "vi") return source.label;
    const script = r.source_screenplay;
    if (kind === "m2") {
      if (field === "staging") return `Staging choice: ${key}`;
      if (Object.hasOwn(sceneLabels, field)) return sourceText(sceneLabels[field as keyof typeof sceneLabels]);
    }
    if (kind === "block") {
      const scene = script.scenes.find(item => item.id === source.scene_id);
      const index = scene?.blocks.findIndex(block => block.id === source.block_id) ?? -1;
      if (index >= 0) return `${scene?.heading || "Scene"} · block ${index + 1}${field === "speaker" ? " · speaker" : ""}`;
    }
    return stagingSourceLabel(source, r.target_scene_id, language, script.source_outline);
  }
  const id=useId(),[sourceId,setSourceId]=useState<string|null>(null);
  const source=r.sources.find(s=>s.id===sourceId);
  const proof = useRef<HTMLDivElement>(null);
  const proofTrigger = useRef<HTMLButtonElement>(null);
  useEffect(() => {
    if (sourceId && document.activeElement === proofTrigger.current) proof.current?.focus();
  }, [sourceId]);
  const targetIndex=r.source_screenplay.scenes.findIndex(s=>s.id===r.target_scene_id);
  const target=r.source_screenplay.scenes[targetIndex];
  const sourceBlock=r.source_screenplay.scenes.find(s=>s.id===source?.scene_id)?.blocks.find(b=>b.id===source?.block_id);
  const labels={pending:sourceText("đang chờ"),ready:sourceText("đã lưu góp ý"),failed:sourceText("lỗi"),discarded:sourceText("đã bỏ")};
  const choices:[ReviewAssessment,string][]=[['helpful',sourceText("Hữu ích")],['misleading',sourceText("Dẫn sai")],['uncertain',sourceText("Chưa đủ căn cứ")],['dismissed',sourceText("Bỏ qua")]];
  return <details className="script-review" data-review-id={r.id} open={r.status==='ready'}><summary>{sourceText("Góp ý ·")} {labels[r.status]} {sourceText("· nguồn kịch bản bản")} {r.source_screenplay.version}</summary>
    {r.status==='ready'&&!current&&<p role="status">{sourceText("Góp ý thuộc nguồn trước hoặc có sửa chưa lưu; không dùng liên kết vào bản hiện tại. Nguồn cũ vẫn giữ để đối chiếu.")}</p>}
    {r.status==='pending'&&<p>{sourceText("Lượt này chưa rõ kết quả. Bỏ lượt không nhất thiết dừng model; không tự gọi lại.")}</p>}
    {r.error&&<p role="status">{sourceText("Lượt góp ý lỗi (")}{proposalFailure(r.error,language)}{sourceText("); bản tác giả vẫn giữ. Có thể tự sửa và lưu mà không cần nhận góp ý.")}</p>}
    {r.status==='ready'&&!r.notes.length&&<p>{sourceText("Firstframe không đưa thêm nhận xét trong lượt này. Điều đó không chứng minh cảnh đúng ý hoặc hay.")}</p>}
    {r.question&&<p className="preserve-lines">{sourceText("Điều cần làm rõ:")} {r.question}</p>}
    {r.notes.map(note=>{
      const supported=reviewNoteSupported(r,note);
      const blockIds=[...new Set(note.evidence.flatMap(e=>{
        const source=r.sources.find(s=>s.id===e.source_id);
        return source?.scene_id===r.target_scene_id&&source.block_id?[source.block_id]:[];
      }))];
      const noteId=`${id}-note-${note.id}`;
      const scopeId=`${id}-scope-${note.id}`;
      const hasSuggestion=!!note.suggestion.trim();
      return <article className="script-review-note" tabIndex={-1} key={note.id} data-review-note={note.id}>
        <h4>{note.kind==='intent_mismatch'?sourceText("Firstframe nhận thấy có thể lệch ý đồ"):note.kind==='craft'?sourceText("Một lựa chọn để cân nhắc"):sourceText("Chưa chắc về cách hiểu")}</h4>
        <section className="script-review-part" aria-labelledby={`${noteId}-observation`}>
          <h5 id={`${noteId}-observation`}>{sourceText("Nhận xét")}</h5>
          <p className="preserve-lines">{note.observation}</p>
        </section>
        <section className="script-review-part" aria-labelledby={`${noteId}-evidence`}>
          <h5 id={`${noteId}-evidence`}>{sourceText("Trích dẫn")}</h5>
          {!supported&&<p role="alert">{sourceText("Nguồn hoặc vai trò lựa chọn tác giả chưa đủ căn cứ để mở liên kết sửa.")}</p>}
          {note.evidence.map((e,i)=>{
            const s=r.sources.find(s=>s.id===e.source_id);
            const block=supported&&s?.field==='text'?r.source_screenplay.scenes.find(scene=>scene.id===s.scene_id)?.blocks.find(b=>b.id===s.block_id):undefined;
            return <div key={i}>
              <blockquote lang="" className="preserve-lines">{block?<ScreenplayBlockText block={{...block,text:e.quote}}/>:e.quote}</blockquote>
              <p>{s?sourceLabel(s):sourceText("Nguồn không xác định")}{s&&<> · {sourceText(provenanceLabel(s.provenance))}</>}</p>
              {supported&&s&&<>
                <button type="button" className="secondary" onClick={event => {
                  proofTrigger.current = event.currentTarget;
                  if (sourceId === s.id) proof.current?.focus();
                  else setSourceId(s.id);
                }}>{sourceText("Đọc nguồn đã giữ")}</button>
                {current&&(s.category==='screenplay'
                  ? <button type="button" className="secondary" onClick={()=>onNavigate(s)}>{sourceText("Đến phần đang viết")}</button>
                  : sourceLink(s.id))}
              </>}
            </div>;
          })}
        </section>
        <section className="script-review-part" aria-labelledby={`${noteId}-impact`}>
          <h5 id={`${noteId}-impact`}>{sourceText("Tác động có thể có")}</h5>
          <p className="preserve-lines">{note.impact}</p>
        </section>
        <section className="script-review-part" aria-labelledby={`${noteId}-next`}>
          <h5 id={`${noteId}-next`}>{sourceText("Hướng xử lý")}</h5>
          {hasSuggestion&&<p className="preserve-lines"><strong>{sourceText("Gợi ý đã lưu")}</strong> · {note.suggestion}</p>}
          {!supported&&<p>{sourceText("Kiểm tra lại căn cứ của nhận xét trước khi sửa.")}</p>}
          {supported&&!current&&<p>{sourceText("Đọc nguồn đã giữ trong mục Trích dẫn để đối chiếu với bản đang viết.")}</p>}
          {supported&&current&&!hasSuggestion&&<p>{sourceText("Tự sửa đoạn đã trích")}{target&&onRevise?(" " + sourceText("hoặc yêu cầu phương án bên dưới.")):'.'}</p>}
          {current&&supported&&target&&onRevise&&<>
            <div className="revision-scope" id={scopeId}>
              <ScreenplayRevisionScope scene={target} number={targetIndex+1} blockIds={blockIds.length?blockIds:undefined}/>
            </div>
            <button type="button" className="revision-create" aria-describedby={scopeId} onClick={()=>{
              void onRevise({request_id:crypto.randomUUID(),target_scene_id:target.id,instructions:'',review_id:r.id,note_id:note.id,scope:blockIds.length?'blocks':'scene',block_ids:blockIds});
            }}>{sourceText("Đề xuất cách sửa phần được trích dẫn")}</button>
          </>}
        </section>
        {r.status==='ready'&&<div role="group" aria-label={sourceText("Ghi nhận của tác giả")}>{choices.map(([value,label])=><button key={value} type="button" className="secondary" aria-pressed={note.assessment===value} onClick={()=>onAssess(note.id,value)}>{label}</button>)}</div>}
        <p className="storage-note">{sourceText("Ghi nhận chỉ lưu đánh giá của bạn về góp ý, không nhận phương án hoặc sửa nội dung.")}</p>
      </article>;
    })}
    {source&&reviewSourceMatches(r.source_screenplay,source)&&<div className="script-review-source" ref={proof} tabIndex={-1} role="region" aria-label={sourceText("Nguồn góp ý đã giữ")}>
      <h4>{sourceLabel(source)}</h4><p>{sourceText("Nguồn tại lúc nhận góp ý, không phải buffer hiện tại.")}</p>
      {source.field==='text'&&sourceBlock?.kind==='dialogue'&&<strong className="script-speaker">{sourceBlock.speaker.trim() || sourceText("Chưa có người nói")}</strong>}
      <p className="preserve-lines"><span className={source.field==='heading'?'script-heading':source.category==='screenplay'?'script-copy':undefined}>{source.text}</span></p>
      <button type="button" className="secondary" onClick={() => {
        setSourceId(null);
        proofTrigger.current?.focus();
      }}>{sourceText("Đóng nguồn góp ý")}</button>
    </div>}
    <details><summary>{sourceText("Thông tin lượt và ngữ cảnh nguồn")}</summary><p>{r.created_at} · {r.model??sourceText("Chưa xác định model")} · {r.prompt_version}</p>
      <p className="preserve-lines">{sourceText("Yêu cầu:")} {r.instructions||sourceText("Không có yêu cầu thêm")}</p>
      {r.sources.map(s=><p key={s.id} className="preserve-lines"><strong>{sourceLabel(s)}: </strong>{s.text}</p>)}
    </details>
    {r.status==='pending'&&<button type="button" className="secondary" onClick={onDiscard}>{sourceText("Lưu sửa và bỏ lượt góp ý đang chờ")}</button>}
  </details>;
}
