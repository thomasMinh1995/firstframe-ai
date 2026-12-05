"use client";
import {useEffect,useId,useState} from 'react';
import {sameJson,screenplayIllustrations,type Project} from './projectsApi';
import {SketchImage} from './SceneSketchPanel';
import {unfinishedScriptScenes,type Screenplay,type ScreenplaySelectionInput} from './screenplayTypes';
import {stagingLabels,type StagingKey} from './sceneTypes';
import {ScreenplayBlockText} from './ScreenplayText';

const formatVersionTime=(value:string)=>new Date(value).toLocaleString('vi-VN');

export function ScreenplayReading({saved,dirty,onSelect,onInspect,onEdit,onDownload}: {
  saved:Project;dirty:boolean;onSelect:(input:ScreenplaySelectionInput,read:Screenplay,previewRevision?:number)=>Promise<void>;onDownload?:(selectionId:string,includeImages?:boolean)=>Promise<void>;onInspect:()=>Promise<boolean>;onEdit:(sceneId:string)=>void;
}) {
  const id=useId(),[version,setVersion]=useState('current'),[exportId,setExportId]=useState(''),[sent,setSent]=useState<string|null>(null);
  const [showImages,setShowImages]=useState(false),[inspection,setInspection]=useState(0);
  const [preview,setPreview]=useState<{key:string;ids:Record<string,string>|null}|null>(null);
  const versions=[...(saved.screenplay?[{id:'current',kind:'Bản đang lưu',time:'',screenplay:saved.screenplay}]:[]),
    ...[...(saved.screenplay_versions??[])].reverse().map(v=>({id:v.id,kind:'Bản lịch sử',time:formatVersionTime(v.created_at),screenplay:v.screenplay}))];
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
  const uncertain=sent!==null&&!(saved.screenplay_selections??[]).some(s=>s.id===sent);
  const selections=saved.screenplay_selections??[];
  const matching=selections.find(s=>JSON.stringify(s.screenplay)===JSON.stringify(script)
    &&(!showImages||(imageIds&&sameJson(s.screenplay_sketch_ids??{},imageIds))));
  const chosen=selections.find(s=>s.id===exportId)??handoff;
  const title=script.source_outline.source.draft.title.trim();
  const chosenTitle=chosen?.screenplay.source_outline.source.draft.title.trim();
  return <section className="screenplay-reading" tabIndex={-1} aria-label="Đọc bản đã lưu và chọn bản để xuất">
    <h3>Đọc toàn kịch bản đã lưu</h3>
    <p>Đọc đúng bản đã lưu, gồm cả cảnh/khối chưa viết. PDF lấy đúng bản đã đọc và chọn, chưa xuất bản và không xác nhận chất lượng tác phẩm.</p>
    {dirty&&<p role="status">Có sửa chưa lưu. Phần đọc và chọn nguồn bên dưới vẫn dùng bản đã lưu; lưu kịch bản nếu muốn dùng các sửa mới.</p>}
    <div className="screenplay-version-picker">
      <label htmlFor={`${id}-version`}>Bản để đọc và đối chiếu</label>
      <select id={`${id}-version`} value={selected.id} onChange={e=>setVersion(e.target.value)}>
        {versions.map(v=><option key={v.id} value={v.id}>{v.id==='current'?'Đang lưu':'Lịch sử'} · Bản {v.screenplay.version}</option>)}
      </select>
      <div className="screenplay-version-info" role="status">
        <p className="screenplay-version-summary"><strong>Đang đọc · {selected.kind}</strong>{' '}<span>Phiên bản {script.version}</span></p>
        {selected.time&&<p>{selected.time}</p>}
        <p><strong>{title||'Chưa có tên phim'}</strong> · {script.scenes.length} cảnh · Dàn cảnh phiên bản {script.source_outline.version}</p>
        {!title&&<p>PDF dùng tên tệp trung tính.</p>}
      </div>
    </div>
    <label><input type="checkbox" checked={showImages} onChange={e=>{setShowImages(e.target.checked);setPreview(null);}}/> Đọc kèm ảnh đã giữ</label>
    {showImages&&(previewResult===null
      ?<p role="status">Đang đối chiếu ảnh với bản đọc…</p>
      :imageIds===null
        ?<p role="status">Chưa đối chiếu được ảnh với bản đang xem. Hãy kiểm tra nguồn xuất kịch bản đã lưu.</p>
        :Object.keys(imageIds??{}).length===0&&<p>Chưa có ảnh đã giữ khớp bản đọc này.</p>)}
    <SavedScript script={script} illustrations={imageIds?{project:saved,ids:imageIds}:undefined}/>
    {incomplete.length>0&&<div role="status"><p>Chưa chọn được nguồn: cần tên cảnh, nội dung mỗi khối và người nói cho lời thoại. Bạn vẫn lưu nháp được.</p>
      <ul>{incomplete.map(s=><li key={s.id}>Cảnh {script.scenes.indexOf(s)+1}: {s.heading||'Chưa có tiêu đề'}
        {selected.id==='current'&&<button type="button" className="secondary" onClick={()=>onEdit(s.id)}>Quay lại sửa cảnh {script.scenes.indexOf(s)+1}</button>}</li>)}</ul>
      {selected.id!=='current'&&<p>Muốn sửa bản lịch sử, dùng thao tác khôi phục ở trang Bản đã lưu; nguồn đã chọn trước vẫn giữ.</p>}
    </div>}
    <div className="screenplay-export-actions">
      <button id="workspace-export-choice" type="button" disabled={dirty||!!incomplete.length||uncertain||(showImages&&!imageIds)||(!matching&&(saved.screenplay_selections?.length??0)>=100)}
      onClick={()=>{if(matching&&onDownload){void onDownload(matching.id);return;}const request_id=crypto.randomUUID();setSent(request_id);void onSelect({request_id,source_version_id:selected.id},script,showImages?revision:undefined);}}>Chọn bản đã đọc &amp; tải PDF</button>
    <button type="button" className="secondary" onClick={async()=>{if(await onInspect()){setSent(null);setInspection(n=>n+1);}}}>Kiểm tra nguồn xuất kịch bản đã lưu</button>
    </div>
    {uncertain&&<p role="status">Chưa rõ kết quả chọn nguồn. Kiểm tra nguồn xuất kịch bản đã lưu trước lượt chọn mới; không tự gửi lại.</p>}
    {(saved.screenplay_selections?.length??0)>=100&&<p>Đã đủ 100 lần chọn nguồn; bạn vẫn tự viết/lưu và đọc nguồn đã chọn được.</p>}
    {handoff&&chosen&&<details id="workspace-export-pdf" className="screenplay-handoff" tabIndex={-1}><summary>Kịch bản đã chọn để xuất · các bản PDF đã giữ</summary>
      <label htmlFor={`${id}-export`}>Bản đã chọn để tải lại</label><select id={`${id}-export`} value={chosen.id} onChange={e=>setExportId(e.target.value)}>
        {[...selections].reverse().map((selection,index)=>{
          const number=selection.screenplay.version;
          const repeated=selections.some(other=>other.id!==selection.id&&other.screenplay.version===number);
          return <option key={selection.id} value={selection.id}>Phiên bản {number}{repeated&&` · PDF ${selections.length-index}`}</option>;
        })}
      </select>
      <div className="screenplay-version-info" role="status">
        <p className="screenplay-version-summary"><strong>Đã chọn để xuất</strong>{' '}<span>Phiên bản {chosen.screenplay.version}</span></p>
        <p>{formatVersionTime(chosen.created_at)}</p>
        <p><strong>{chosenTitle||'Chưa có tên phim'}</strong> · {chosen.screenplay.scenes.length} cảnh</p>
        {!chosenTitle&&<p>PDF dùng tên tệp trung tính.</p>}
      </div>
      <p>Tải lại dùng đúng bản đã chọn, kể cả sau khi bạn sửa hoặc khôi phục kịch bản.</p>
      <button type="button" disabled={!onDownload} onClick={()=>void onDownload?.(chosen.id)}>Tải lại PDF bản đã chọn</button>
      {Object.keys(chosen.screenplay_sketch_ids??{}).length>0&&<>
        <button type="button" disabled={!onDownload} onClick={()=>void onDownload?.(chosen.id,true)}>Tải PDF kèm ảnh</button>
        <p className="storage-note">Ảnh đã bỏ hoặc thiếu sẽ có ghi chú tại cảnh trong PDF.</p>
      </>}
      <SavedScript script={chosen.screenplay} illustrations={showImages&&chosen.screenplay_sketch_ids
        ?{project:saved,ids:chosen.screenplay_sketch_ids}:undefined}/>
    </details>}
    <p className="storage-note">Không cần ảnh, góp ý AI hoặc điểm số để chọn nguồn. Chờ trạng thái Đã lưu rồi đọc và chọn đúng bản; các thao tác này không gọi AI.</p>
  </section>;
}
export function SavedScript({script,activeSceneId,illustrations}:{
  script:Screenplay;activeSceneId?:string;illustrations?:{project:Project;ids:Record<string,string>};
}) {
  const source=script.source_outline;
  return <div className="screenplay-full-text"><details><summary>Nguồn dàn cảnh và ý đồ đi cùng bản này</summary>
    <h4>{source.source.draft.title}</h4><p className="preserve-lines">{source.source.draft.logline}</p>
    <p className="preserve-lines">{source.source.context.idea}</p>
    {source.source.context.constraints.map((text,i)=><p key={i} className="preserve-lines">Giới hạn: {text}</p>)}
    {source.source.context.clarifications.map((a,i)=><p key={i} className="preserve-lines">{a.question} — {a.answer}</p>)}
    {source.source.context.pending_questions.map((q,i)=><p key={i} className="preserve-lines">Chưa quyết định: {q.question}</p>)}
    {source.scenes.map((s,i)=><div key={s.id}><h4>{i+1}. {s.title}</h4><p className="preserve-lines">{s.action}</p>
      {(['location','time','characters','goal','purpose','viewer_intent','keep_or_avoid'] as const).map((key,i)=>s[key]&&<p key={key} className="preserve-lines">{['Địa điểm','Thời điểm','Nhân vật','Mục tiêu','Đóng góp','Cảm nhận','Giữ/tránh'][i]}: {s[key]}</p>)}
      {Object.entries(s.staging_choices).map(([key,text])=><p key={key} className="preserve-lines">{stagingLabels[key as StagingKey]}: {text}</p>)}
    </div>)}
  </details>{script.scenes.map((s,i)=><article key={s.id} data-reading-scene={s.id} data-selected={s.id===activeSceneId?'true':undefined}>
    <h4 className="script-heading">{i+1}. {s.heading.trim()?s.heading:'Cảnh chưa có tiêu đề'}</h4>
    {illustrations?.ids[s.id]&&<ReadingImage project={illustrations.project} sceneId={s.id}
      sketchId={illustrations.ids[s.id]} index={i+1}/>}
    {!s.blocks.length&&<p>Cảnh chưa viết.</p>}
    {s.blocks.map(block=><ScreenplayBlockText key={block.id} block={block}/>)}
  </article>)}</div>;
}

function ReadingImage({project,sceneId,sketchId,index}:{project:Project;sceneId:string;sketchId:string;index:number}) {
  const sketch=project.screenplay_sketches?.find(s=>s.id===sketchId);
  if(sketch?.status!=='ready'||!sketch.asset_id||sketch.source.target_scene_id!==sceneId) {
    return <p role="status">Ảnh không còn khả dụng cho cảnh này.</p>;
  }
  return <SketchImage key={`${project.id}:${sketchId}`} projectId={project.id} sketchId={sketchId}
    kind="screenplay-sketches" alt={`Hình phác đã giữ của cảnh ${index}`}/>;
}
