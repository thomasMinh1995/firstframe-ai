import type {PdfImport} from "./contract";
import {flushSync} from "react-dom";
import {PdfNavigation} from "./PdfNavigation";
import {useRef,useMemo,useState} from "react";
import {useUiLanguage} from "../UiLanguage";
import {inlineParts} from "./pdfDialogue";
import type {LayoutPage} from "./pdfLayout";
import {changePdfRole,pdfRows,previewPdf,type Row} from "./pdfReview";

export function PdfReview({pages,title:initial,back,encodingChanged,approve}:{approve:(pdf:PdfImport|null)=>void;encodingChanged:boolean;pages:LayoutPage[];title:string;back:()=>void}){
  const lang=useUiLanguage();
  const t=(vi:string,en:string)=>lang==="en"?en:vi;
  const [title,setTitle]=useState(initial);
  const [language,setLanguage]=useState(lang);
  const [original]=useState(()=>({rows:pdfRows(pages),language:lang}));
  const [rows,set]=useState(original.rows);
  const dirty=rows!==original.rows || title!==initial || language!==original.language;
  const [history,remember]=useState<Row[][]>([]);
  const [active,select]=useState(0);
  const focus=useRef<HTMLHeadingElement>(null);
  const [ready,setReady]=useState(false);
  const data=useMemo(()=>previewPdf(rows,title,language,"00000000-0000-4000-8000-000000000000"),[rows,title,language]);
  const {issues,links,scenes,starts,request}=data;
  function show(value:boolean){
    setReady(value);
    approve(value?request:null);
  }
  const row=rows[active], link=links.get(active);
  const labels={
    heading:t("Tiêu đề cảnh","Scene heading"),action:t("Hành động / chỉ dẫn","Action / direction"),
    inline_dialogue:t("Tên và thoại cùng dòng","Name and dialogue on one line"),
    dialogue:t("Lời thoại","Dialogue"),speaker:t("Tên người nói","Speaker cue"),source:t("Chỉ lưu nguồn","Source only"),
  };
  function change(next:Row[]){
    remember([...history.slice(-19),rows]);set(next);show(false);
  }
  function patch(fields:Partial<Row>){
    const next=rows.slice();
    next[active]={...row,...fields};change(next);
  }
  const repeated=useMemo(()=>rows.flatMap((r,i)=>row.role==="source" && r.role==="source" &&
    r.review && r.raw===row.raw && r.text===row.text && r.hint===row.hint &&
    (r.hint==="running" || r.hint==="sceneCode")?[i]:[]),[rows,row]);
  const block=link?scenes[link.scene].blocks[link.block]:null;
  const dialogue=row.role==="dialogue" || row.role==="inline_dialogue";
  const invalidInline=row.role==="inline_dialogue" && !inlineParts(row.text);
  const heading=starts.indexOf(active);
  const mismatch=rows.findIndex(r=>r.numbered && r.role!=="heading" && r.review);
  function jump(i:number,edit=false){
    if(!rows[i]) return;
    flushSync(()=>{if(edit) show(false);select(i);});
    {
      const target=ready && !edit && focus.current?.closest("section")?.querySelector<HTMLElement>(".pdf-blocks h3");
      (target || focus.current)?.focus();
    }
  }
  return <section data-pdf-review="" data-pdf-dirty={dirty || encodingChanged || undefined}>
    <div className="import-fields">
      <label>{t("Tên phim","Film title")}<input value={title} onChange={e=>{setTitle(e.target.value);show(false);}}/></label>
      <label>{t("Ngôn ngữ sáng tác","Writing language")}<select value={language} onChange={e=>{
        setLanguage(e.target.value==="vi"?"vi":"en");show(false);
      }}><option value="vi">{t("Tiếng Việt","Vietnamese")}</option><option value="en">{t("Tiếng Anh","English")}</option></select></label>
    </div>
    <p>{scenes.length} {t("cảnh","scenes")} · {rows.filter(r=>r.role==="source").length} {t("dòng chỉ lưu nguồn","source-only lines")}</p>
    <PdfNavigation rows={rows} data={data} active={active} jump={jump} ready={ready}/>
    <div className="import-bar">
      <button type="button" className="secondary" disabled={!active} onClick={()=>select(active-1)}>{t("Dòng trước","Previous line")}</button>
      <button type="button" className="secondary" disabled={active===rows.length-1} onClick={()=>select(active+1)}>{t("Dòng sau","Next line")}</button>
      {mismatch>=0 && <button type="button" className="secondary" onClick={()=>jump(mismatch,true)}>
        {t("Xem mã cảnh chưa khớp · Trang","Check unmatched scene code · Page")} {rows[mismatch].page}</button>}
      {!!issues.length && <button type="button" onClick={()=>jump(issues.find(i=>i>active)??issues[0])}>
        {t("Cần kiểm tra","Check lines")} ({issues.length})</button>}
    </div>
    <h3 tabIndex={-1} ref={focus}>{t("Trang","Page")} {row.page} · {t("Dòng","Line")} {active+1} / {rows.length}</h3>
    <pre>{row.raw || t("Không trích được chữ","No text extracted")}</pre>
    {!ready && <>
      <label>{t("Sửa dòng","Edit line")}<input value={row.text} onChange={e=>patch({text:e.target.value,review:true})}/></label>
      <div className="import-fields">
        <label>{t("Vai trò","Role")}<select value={row.role}
          onChange={e=>change(changePdfRole(pages,rows,active,e.target.value as Row["role"]))}>
          {Object.entries(labels).map(([k,v])=><option key={k} value={k}>{v}</option>)}</select></label>
        {dialogue && <label>{t("Người nói","Speaker")}
          <input value={row.speaker??block?.speaker??""} onChange={e=>patch({speaker:e.target.value,review:true})}/>
        </label>}
      </div>
      {["action","dialogue"].includes(row.role) && rows[active-1]?.role===row.role &&
        <label><input type="checkbox" checked={!!row.join} onChange={e=>patch({join:e.target.checked,review:true})}/>
          {t("Gộp với dòng trước cùng loại và người nói","Join previous line with matching role and speaker")}</label>}
      {invalidInline?<p role="alert">{t("Tách tên và lời bằng dấu hai chấm.","Separate the name and dialogue with a colon.")}</p>:
        dialogue && !block?.speaker.trim()?<p role="alert">{t("Nhập tên người nói cho lời thoại này.","Enter a speaker for this line.")}</p>:
        row.review?<p><button type="button" onClick={()=>patch({review:false})}>
        {row.role==="source"?t("Chỉ giữ dòng này ở nguồn","Keep only in source"):t("Duyệt dòng","Approve line")}</button></p>:
        issues.includes(active) && <p role="alert">{t("Kiểm tra tiêu đề, nội dung cảnh, độ dài và người nói.",
          "Check the heading, scene content, length and speaker.")}</p>}
      {repeated.length>1 && <details><summary>{t("Dòng lặp trên các trang","Repeated on pages")} {repeated.map(i=>rows[i].page).join(", ")}</summary>
        <button type="button" onClick={()=>{
          const next=rows.slice();
          for(const i of repeated) next[i]={...rows[i],review:false};
          change(next);
        }}>{t("Chỉ giữ nhóm này ở nguồn","Keep this group only in source")}</button></details>}
    </>}
    <h3>{t("Bản sẽ nhập","Preview")}</h3>
    {block && link?<><p>{scenes[link.scene].heading}</p>
      <pre>{block.speaker && block.speaker+"\n"}{block.text}</pre>
      <button type="button" className="secondary" onClick={()=>{
        const first=rows.findIndex((r,i)=>links.get(i)?.scene===link.scene && links.get(i)?.block===link.block && r.role!=="speaker");
        if(first>=0) select(first);
      }}>{t("Đến dòng đầu của khối","Go to first line of block")}</button></>:
      <pre>{heading>=0?scenes[heading].heading:labels[row.role]}</pre>}
    {!request && !issues.length && <p role="alert">{t("Kiểm tra tên phim, số cảnh và dung lượng bản nhập.","Check title, scene count and size.")}</p>}
    <div className="import-fields">
      <button type="button" className="secondary" onClick={()=>{
        if(!dirty || window.confirm(t("Bỏ chỉnh sửa cấu trúc?","Discard structural edits?"))) {show(false);back();}
      }}>{t("Quay lại PDF","Back to PDF")}</button>
      {!ready && !!history.length && <button type="button" className="secondary" onClick={()=>{
        set(history[history.length-1]);remember(history.slice(0,-1));
      }}>{t("Hoàn tác","Undo")}</button>}
      <button type="button" disabled={!request} onClick={event=>{
        flushSync(()=>show(!ready));
        const dialog=event.currentTarget.closest("dialog");
        dialog?.querySelector<HTMLElement>("nav select")?.focus();
      }}>
        {ready?t("Sửa cấu trúc","Edit structure"):t("Xem bản sẽ nhập","Preview import")}</button>
    </div>
  </section>;
}
