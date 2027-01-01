"use client";
import { outlineCopy } from "./outlineCopy";
import {libraryCopy} from "./libraryCopy";
import { readingCopy } from "./readingCopy";
import { useLabels } from "./UiLanguage";
import {useEffect,useId,useState,type ReactNode} from 'react';
import Link from 'next/link';
import {sameJson,screenplayIllustrations,type Project} from './projectsApi';
import {SketchImage} from './SceneSketchPanel';
import {unfinishedScriptScenes,type Screenplay,type ScreenplaySelection,type ScreenplaySelectionInput} from './screenplayTypes';
import {stagingLabels,type StagingKey} from './sceneTypes';
import {ScreenplayBlockText} from './ScreenplayText';
import {screenplayVersions,ScreenplayVersionInfo,ScreenplayVersionSelect} from './ScreenplayVersions';

export function matchesSelection(selection:ScreenplaySelection, sourceVersionId:string,
  script:Screenplay, images:Record<string,string>|null) {
  return selection.source_version_id === sourceVersionId
    && selection.screenplay.id === script.id && selection.screenplay.version === script.version
    && selection.document_language === script.writing_language
    && sameJson(selection.screenplay, script)
    && (images === null || sameJson(selection.screenplay_sketch_ids ?? {}, images));
}

export function ScreenplayReading({saved,dirty,onSelect,onInspect,onEdit,onDownload,onOpenSavedVersion,onFeedback}: {
  onFeedback?:(sceneId:string,trigger:HTMLButtonElement,returnTo:(version:string)=>void)=>void;
  onOpenSavedVersion:(href:string)=>void;
  saved:Project;dirty:boolean;onSelect:(input:ScreenplaySelectionInput,read:Screenplay,previewRevision?:number)=>Promise<void>;onDownload?:(selectionId:string,includeImages?:boolean)=>Promise<void>;onInspect:()=>Promise<boolean>;onEdit:(sceneId:string)=>void;
}) {
  const libraryText=useLabels(libraryCopy);
  const readingText = useLabels(readingCopy);
  const id=useId(),[version,setVersion]=useState('current'),[exportId,setExportId]=useState(''),[sent,setSent]=useState<string|null>(null);
  const [showImages,setShowImages]=useState(false),[inspection,setInspection]=useState(0);
  const [preview,setPreview]=useState<{key:string;ids:Record<string,string>|null}|null>(null);
  const versions=screenplayVersions(saved);
  const selected=versions.find(v=>v.id===version)??versions[0];
  const {id:projectId,revision}=saved,sourceVersionId=selected?.id;
  const previewKey=showImages&&sourceVersionId?JSON.stringify([projectId,sourceVersionId,revision,inspection]):null;
  useEffect(()=>{
    if(!previewKey||!sourceVersionId)return;
    let active=true;
    void screenplayIllustrations(projectId,sourceVersionId).then(result=>{
      if(active)setPreview({key:previewKey,ids:result.revision===revision?result.ids:null});
    }).catch(()=>{if(active)setPreview({key:previewKey,ids:null});});
    return ()=>{active=false;};
  },[projectId,sourceVersionId,revision,previewKey]);
  if(!selected)return null;
  const previewResult=preview?.key===previewKey?preview:null;
  const imageIds=previewResult?.ids;
  const script=selected.screenplay,incomplete=unfinishedScriptScenes(script),handoff=saved.screenplay_handoff;
  const libraryHref=`/library?${new URLSearchParams({project:projectId,screenplayVersion:selected.id})}`;
  const uncertain=sent!==null&&!(saved.screenplay_selections??[]).some(s=>s.id===sent);
  const selections=saved.screenplay_selections??[];
  const matching=showImages&&!imageIds ? undefined
    : selections.find(s=>matchesSelection(s,selected.id,script,showImages ? imageIds ?? null : null));
  const chosen=selections.find(s=>s.id===exportId)??handoff;
  return <section className="screenplay-reading" tabIndex={-1} aria-label={readingText("Đọc bản đã lưu và chọn bản để xuất")}>
    <h3>{readingText("Đọc toàn kịch bản đã lưu")}</h3>
    {dirty&&<p role="status">{readingText("Có sửa chưa lưu. Phần đọc và chọn nguồn bên dưới vẫn dùng bản đã lưu; lưu kịch bản nếu muốn dùng các sửa mới.")}</p>}
    <div className="screenplay-version-picker">
      <ScreenplayVersionSelect versions={versions} selectedId={selected.id} onChange={setVersion} infoId={`${id}-read-info`} />
      <ScreenplayVersionInfo id={`${id}-read-info`} version={selected} pdf />
      {selected.id===saved.import_version_id && <button type="button" className="secondary"
        onClick={()=>onOpenSavedVersion(libraryHref)}>{libraryText("Mở bản đã nhập")}</button>}
    </div>
    <label><input type="checkbox" checked={showImages} onChange={e=>{setShowImages(e.target.checked);setPreview(null);}}/> {readingText("Đọc kèm ảnh đã giữ")}</label>
    {showImages&&(previewResult===null
      ?<p role="status">{readingText("Đang đối chiếu ảnh với bản đọc…")}</p>
      :imageIds===null
        ?<p role="status">{readingText("Chưa đối chiếu được ảnh với bản đang xem. Hãy kiểm tra nguồn xuất kịch bản đã lưu.")}</p>
        :Object.keys(imageIds??{}).length===0&&<p>{readingText("Chưa có ảnh đã giữ khớp bản đọc này.")}</p>)}
    <SavedScript script={script} illustrations={imageIds?{project:saved,ids:imageIds}:undefined}
      sceneAction={selected.id==='current'&&!dirty&&onFeedback&&script.source_outline.source.import_schema_version!==2
        ? (scene,index)=>scene.blocks.some(block=>block.text.trim())&&
          <button type="button" className="secondary" aria-label={readingText("Góp ý cảnh này")+" · "+readingText("Cảnh")+" "+(index+1)}
            onClick={event=>onFeedback(scene.id,event.currentTarget,setVersion)}>{readingText("Góp ý cảnh này")}</button>
        : undefined}/>
    {incomplete.length>0&&<div role="status"><p id="workspace-export-incomplete" tabIndex={-1}>{readingText("Chưa chọn được nguồn: cần tên cảnh, nội dung mỗi khối và người nói cho lời thoại. Bạn vẫn lưu nháp được.")}</p>
      <ul>{incomplete.map(s=><li key={s.id}>{readingText("Cảnh")} {script.scenes.indexOf(s)+1}: {s.heading||readingText("Chưa có tiêu đề")}
        {selected.id==='current'&&<button type="button" className="secondary" onClick={()=>onEdit(s.id)}>{readingText("Quay lại sửa cảnh")} {script.scenes.indexOf(s)+1}</button>}</li>)}</ul>
    </div>}
    {selected.id!=='current'&&(incomplete.length>0||selected.id!==saved.import_version_id)&&<>
      <p>{readingText("Để sửa cảnh, hãy xem lại bản lịch sử rồi chọn Khôi phục kịch bản này.")}</p>
      <Link className="screenplay-library-link" href={libraryHref} onNavigate={event=>{
        event.preventDefault();
        onOpenSavedVersion(libraryHref);
      }}>{readingText("Mở bản lịch sử trong Bản đã lưu")}</Link>
    </>}
    <p className="screenplay-export-note">{readingText("PDF dùng đúng bản bạn đã chọn. Khi tải tệp, bạn chưa xuất bản tác phẩm và FirstFrame không đánh giá chất lượng kịch bản.")}</p>
    <div className="screenplay-export-actions">
      <button id="workspace-export-choice" type="button" disabled={dirty||!!incomplete.length||uncertain||(showImages&&!imageIds)||(!matching&&(saved.screenplay_selections?.length??0)>=100)}
      onClick={()=>{if(matching&&onDownload){void onDownload(matching.id);return;}const request_id=crypto.randomUUID();setSent(request_id);void onSelect({request_id,source_version_id:selected.id},script,showImages?revision:undefined);}}>{readingText("Chọn bản đã đọc & tải PDF")}</button>
    <button type="button" className="secondary" onClick={async()=>{if(await onInspect()){setSent(null);setInspection(n=>n+1);}}}>{readingText("Kiểm tra nguồn xuất kịch bản đã lưu")}</button>
    </div>
    {uncertain&&<p role="status">{readingText("Chưa rõ kết quả chọn nguồn. Kiểm tra nguồn xuất kịch bản đã lưu trước lượt chọn mới; không tự gửi lại.")}</p>}
    {(saved.screenplay_selections?.length??0)>=100&&<p>{readingText("Đã đủ 100 lần chọn nguồn; bạn vẫn tự viết/lưu và đọc nguồn đã chọn được.")}</p>}
    {handoff&&chosen&&<details className="screenplay-handoff"><summary id="workspace-export-pdf">{readingText("Kịch bản đã chọn để xuất · các bản PDF đã giữ")}</summary>
      <label htmlFor={`${id}-export`}>{readingText("Bản đã chọn để tải lại")}</label><select id={`${id}-export`} value={chosen.id}
        aria-describedby={`${id}-export-info`} onChange={e=>setExportId(e.target.value)}>
        {[...selections].reverse().map((selection,index)=>{
          const number=selection.screenplay.version;
          const repeated=selections.some(other=>other.id!==selection.id&&other.screenplay.version===number);
          return <option key={selection.id} value={selection.id}>{readingText("Phiên bản")} {number}{repeated&&` · PDF ${selections.length-index}`}</option>;
        })}
      </select>
      <ScreenplayVersionInfo id={`${id}-export-info`} version={chosen} label={readingText("Đã chọn để xuất")} pdf />
      <p>{readingText("Tải lại dùng đúng bản đã chọn, kể cả sau khi bạn sửa hoặc khôi phục kịch bản.")}</p>
      <button type="button" disabled={!onDownload} onClick={()=>void onDownload?.(chosen.id)}>{readingText("Tải lại PDF bản đã chọn")}</button>
      {Object.keys(chosen.screenplay_sketch_ids??{}).length>0&&<>
        <button type="button" disabled={!onDownload} onClick={()=>void onDownload?.(chosen.id,true)}>{readingText("Tải PDF kèm ảnh")}</button>
        <p className="storage-note">{readingText("Ảnh đã bỏ hoặc thiếu sẽ có ghi chú tại cảnh trong PDF.")}</p>
      </>}
      <SavedScript script={chosen.screenplay} illustrations={showImages&&chosen.screenplay_sketch_ids
        ?{project:saved,ids:chosen.screenplay_sketch_ids}:undefined}/>
    </details>}
    <p className="storage-note">{readingText("Chờ trạng thái Đã lưu rồi chọn bản cần tải. Bạn không cần ảnh, góp ý hay điểm số. Thao tác này không gọi Firstframe.")}</p>
  </section>;
}
export function SavedScript({script,activeSceneId,illustrations,sceneAction}:{
  sceneAction?:(scene:Screenplay["scenes"][number],index:number)=>ReactNode;
  script:Screenplay;activeSceneId?:string;illustrations?:{project:Project;ids:Record<string,string>};
}) {
  const readingText = useLabels(readingCopy);
  const outlineText = useLabels(outlineCopy);
  const source=script.source_outline;
  return <div className="screenplay-full-text"><details><summary>{readingText("Nguồn dàn cảnh và ý đồ đi cùng bản này")}</summary>
    <h4>{source.source.draft.title}</h4><p className="preserve-lines">{source.source.draft.logline}</p>
    <p className="preserve-lines">{source.source.context.idea}</p>
    {source.source.context.constraints.map((text,i)=><p key={i} className="preserve-lines">{readingText("Giới hạn:")} {text}</p>)}
    {source.source.context.clarifications.map((a,i)=><p key={i} className="preserve-lines">{a.question} — {a.answer}</p>)}
    {source.source.context.pending_questions.map((q,i)=><p key={i} className="preserve-lines">{readingText("Chưa quyết định:")} {q.question}</p>)}
    {source.scenes.map((s,i)=><div key={s.id}><h4>{i+1}. {s.title}</h4><p className="preserve-lines">{s.action}</p>
      {(['location','time','characters','goal','purpose','viewer_intent','keep_or_avoid'] as const).map((key,i)=>s[key]&&<p key={key} className="preserve-lines">{[readingText("Địa điểm"),readingText("Thời điểm"),readingText("Nhân vật"),readingText("Mục tiêu"),readingText("Đóng góp"),readingText("Cảm nhận"),readingText("Giữ/tránh")][i]}: {s[key]}</p>)}
      {Object.entries(s.staging_choices).map(([key,text])=><p key={key} className="preserve-lines">{outlineText(stagingLabels[key as StagingKey])}: {text}</p>)}
    </div>)}
  </details>{script.scenes.map((s,i)=><article key={s.id} tabIndex={-1} data-reading-scene={s.id} data-selected={s.id===activeSceneId?'true':undefined}>
    <h4 className="script-heading">{i+1}. {s.heading.trim()?s.heading:readingText("Cảnh chưa có tiêu đề")}</h4>
    {illustrations?.ids[s.id]&&<ReadingImage project={illustrations.project} sceneId={s.id}
      sketchId={illustrations.ids[s.id]} index={i+1}/>}
    {!s.blocks.length&&<p>{readingText("Cảnh chưa viết.")}</p>}
    {s.blocks.map(block=><ScreenplayBlockText key={block.id} block={block}/>)}
    {sceneAction?.(s,i)}
  </article>)}</div>;
}

function ReadingImage({project,sceneId,sketchId,index}:{project:Project;sceneId:string;sketchId:string;index:number}) {
  const readingText = useLabels(readingCopy);
  const sketch=project.screenplay_sketches?.find(s=>s.id===sketchId);
  if(sketch?.status!=='ready'||!sketch.asset_id||sketch.source.target_scene_id!==sceneId) {
    return <p role="status">{readingText("Ảnh không còn khả dụng cho cảnh này.")}</p>;
  }
  return <SketchImage key={`${project.id}:${sketchId}`} projectId={project.id} sketchId={sketchId}
    kind="screenplay-sketches" alt={readingText("Hình phác đã giữ của cảnh {0}", index)}/>;
}
