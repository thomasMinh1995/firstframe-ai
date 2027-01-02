import type {PdfImport} from "./contract";
import {flushSync} from "react-dom";
import {PdfNavigation} from "./PdfNavigation";
import {useRef,useMemo,useState} from "react";
import {useUiLanguage} from "../UiLanguage";
import {inlineParts} from "./pdfDialogue";
import {columnContext,type LayoutPage} from "./pdfLayout";
import {approvePair,canKeepOpeningSource,changePdfRole,editPdfRow,keepOmitted,omittedGroup,openingTarget,pdfRows,previewPdf,reviewablePair,selectSourceGroup,type Row} from "./pdfReview";

export function PdfReview({pages,title:initial,back,encodingChanged,approve}:{approve:(pdf:PdfImport|null)=>void;encodingChanged:boolean;pages:LayoutPage[];title:string;back:()=>void}){
  const lang=useUiLanguage();
  const t=(vi:string,en:string)=>lang==="en"?en:vi;
  const [title,setTitle]=useState(initial);
  const [language,setLanguage]=useState(lang);
  const [original]=useState(()=>({rows:pdfRows(pages),language:lang}));
  const [rows,set]=useState(original.rows);
  const dirty=rows!==original.rows || title!==initial || language!==original.language;
  const [history,remember]=useState<{rows:Row[];origin?:number}[]>([]);
  const [active,select]=useState(0);
  const resume=useRef<number|null>(null);
  const panel=useRef<HTMLElement>(null);
  const [mode,setMode]=useState<"edit"|"draft"|"ready">("edit");
  const editing=mode==="edit";
  const data=useMemo(()=>previewPdf(rows,title,language,"00000000-0000-4000-8000-000000000000"),[rows,title,language]);
  const {issues,links,scenes,starts,request,groups,automatic,exceptions,unassigned,blockers}=data;
  function show(value:typeof mode){
    setMode(value);
    approve(value==="ready"?request:null);
  }
  const row=rows[active], link=links.get(active);
  const labels={
    heading:t("Tiêu đề cảnh","Scene heading"),action:t("Hành động / chỉ dẫn","Action / direction"),
    inline_dialogue:t("Tên và thoại cùng dòng","Name and dialogue on one line"),
    dialogue:t("Lời thoại","Dialogue"),speaker:t("Tên người nói","Speaker cue"),source:t("Chỉ lưu nguồn","Source only"),
  };
  function change(next:Row[],origin?:number){
    remember([...history.slice(-19),{rows,origin}]);set(next);show("edit");
  }
  function patch(fields:Partial<Row>){
    change(editPdfRow(rows,active,fields));
  }
  const repeated=useMemo(()=>rows.flatMap((r,i)=>row.role==="source" && r.role==="source" &&
    r.review && !r.manualRole && !r.warning && r.raw===row.raw && r.text===r.raw &&
    r.hint==="running" && row.hint==="running" && row.raw===row.text?[i]:[]),[rows,row]);
  const block=link?scenes[link.scene].blocks[link.block]:null;
  const dialogue=row.role==="dialogue" || row.role==="inline_dialogue";
  const invalidInline=row.role==="inline_dialogue" && !inlineParts(row.text);
  const heading=row.role==="heading"?Math.max(0,starts.indexOf(active)):-1;
  const opening=unassigned.includes(active)?openingTarget(rows,active):undefined;
  const keepSource=opening!==undefined && canKeepOpeningSource(rows,active,original.rows);
  const omitted=omittedGroup(rows,active,data);
  const pair=editing && reviewablePair(rows,original.rows,active,data);
  // Approving one linked body line only clears its own flag. Keep column wraps with their group.
  const columnWrap=rows[active-1]?.orderChecked!==undefined &&
    columnContext(pages[row.page-1],active-rows.findIndex(r=>r.page===row.page));
  const advance=!!block && !pair && issues.length>1 && row.orderChecked===undefined && !columnWrap;
  const mismatch=rows.findIndex(r=>r.numbered && r.role!=="heading" && r.review);
  const sourceCount=rows.filter(r=>r.role==="source" && r.text.trim()).length;
  const groupCount=Number(!!groups.pageNumber.length)+Number(!!groups.sceneCode.length);
  const automaticCount=Object.values(automatic).reduce((n,indices)=>n+indices.length,0);
  const lineCount=(n:number)=>n+" "+t("dòng",n===1?"line":"lines");
  const warnings={
    missing:t("Trang này thiếu lớp chữ. Đối chiếu với PDF gốc.","Missing text layer. Check the original page."),
    encoding:t("Đối chiếu chữ và dấu với bản gốc.","Check the encoding and accents against the original."),
    margin:t("Kiểm tra mã lề và tiêu đề cảnh.","Check the margin code and scene heading."),
    overlap:t("Kiểm tra các dòng chồng lên nhau.","Check overlapping lines."),
    orientation:t("Đối chiếu chiều đọc với trang gốc.","Check the text orientation against the page."),
  };
  const reason=row.warning && row.warning!=="columns"?warnings[row.warning]:
    keepSource?t("Dòng chỉ giữ ở nguồn sẽ không xuất hiện trong cảnh.","Lines kept only in the source won’t appear in the scene."):
    opening!==undefined?t("Gắn chỉ dẫn vào cảnh đầu. Với thông tin đầu phim, chọn vai trò Chỉ lưu nguồn.",
      "Attach a direction to the first scene. For title page information, choose the Source only role."):
    unassigned.includes(active)?t("Chọn tiêu đề cảnh trước dòng này hoặc chỉ giữ dòng ở nguồn.",
      "Set a preceding scene heading or keep this line only in the source."):
    heading>=0 && !scenes[heading].blocks.length?t("Cảnh này chưa có nội dung.","This scene has no content yet."):
    exceptions.includes(active)?t("Số hoặc mã chưa khớp. Duyệt riêng dòng này.","Unmatched number or code. Review this line separately."):
    row.role==="speaker" || dialogue?t("Đối chiếu tên và lời thoại.","Check the speaker and dialogue."):
    row.role==="source"?t("Dòng này sẽ chỉ có ở bản gốc.","This line will appear only in the original."):
    row.orderChecked?t("Đã xác nhận thứ tự. Kiểm tra nội dung và vai trò trước khi duyệt dòng.",
      "Position confirmed. Check the text and role before approving this line."):
    t("Kiểm tra nội dung và vai trò của dòng.","Check the text and role of this line.");
  function focusHeading(){
    panel.current?.querySelector<HTMLElement>("h3[tabindex]")?.focus();
  }
  function jump(i:number,edit=false){
    if(!rows[i]) return;
    resume.current=null;
    flushSync(()=>{if(edit || i<starts[0]) show("edit");select(i);});
    focusHeading();
  }
  function check(indices:number[]){
    const from=mode==="draft"?active:resume.current;
    jump(indices.find(i=>i>active)??indices[0],true);
    resume.current=from;
  }
  function read(view:"draft"|"ready"){
    flushSync(()=>show(view));
    const line=view==="draft"?resume.current??active:active;
    jump(Math.max(line,starts[0]));
  }
  function reviewAgain(indices:number[]){
    change(selectSourceGroup(rows,indices,false));
    jump(indices[0],true);
  }
  function sourceGroup(key:keyof typeof automatic,auto:boolean){
    const indices=auto?automatic[key]:key==="pageNumber" || key==="sceneCode"?groups[key]:undefined;
    if(!indices?.length) return null;
    const pages=[...new Set(indices.map(i=>rows[i].page))];
    const range=pages.length>2 && pages.at(-1)===pages[0]+pages.length-1?
      pages[0]+"–"+pages.at(-1):pages.join(", ");
    const [label,inspect,again]={
      pageNumber:[t("Số trang đã khớp","Matched page numbers"),t("Xem số trang","Inspect page numbers"),t("Duyệt lại nhóm số trang","Review page numbers")],
      sceneCode:[t("Mã cảnh đã khớp","Matched scene codes"),t("Xem mã cảnh","Inspect scene codes"),t("Duyệt lại nhóm mã cảnh","Review scene codes")],
      running:[t("Đầu trang lặp lại","Repeated headers"),t("Xem đầu trang","Inspect headers"),t("Duyệt lại đầu trang","Review headers")],
      continuation:[t("Dấu nối trang","Continuation markers"),t("Xem dấu nối trang","Inspect continuation markers"),t("Duyệt lại dấu nối trang","Review continuation markers")],
    }[key];
    return <div>
      {auto?<strong>{label} · {lineCount(indices.length)}</strong>:
        <label><input type="checkbox" disabled={!editing} checked={indices.every(i=>rows[i].grouped)}
          onChange={e=>change(selectSourceGroup(rows,indices,e.target.checked))}/>
          {label} · {lineCount(indices.length)}</label>}
      <p>{t("Mẫu","Sample")} · {[...new Set(indices.slice(0,6).map(i=>rows[i].raw))].slice(0,3).join(", ")}<br/>
        {t("Trang","Pages")} · {range}</p>
      {auto && <div className="import-fields">
        <button className="secondary" type="button" onClick={()=>check(indices)}>
          {inspect}</button>
        <button className="secondary" type="button" onClick={()=>reviewAgain(indices)}>
          {again}</button>
      </div>}
    </div>;
  }
  return <section ref={panel} data-pdf-review="" data-pdf-dirty={dirty || encodingChanged || undefined}>
    <div className="import-fields">
      <label>{t("Tên phim","Film title")}<input value={title} onChange={e=>{setTitle(e.target.value);show("edit");}}/></label>
      <label>{t("Ngôn ngữ sáng tác","Writing language")}<select value={language} onChange={e=>{
        setLanguage(e.target.value==="vi"?"vi":"en");show("edit");
      }}><option value="vi">{t("Tiếng Việt","Vietnamese")}</option><option value="en">{t("Tiếng Anh","English")}</option></select></label>
    </div>
    <div className="import-bar">
      <span>{scenes.length} {t("cảnh",scenes.length===1?"scene":"scenes")}</span>
      {editing && !!scenes.length && <button type="button" onClick={()=>read("draft")}>{t("Đọc bản tạm","Read draft")}</button>}
      {!editing && <button type="button" className="secondary" onClick={()=>jump(active,true)}>{t("Sửa cấu trúc","Edit structure")}</button>}
      {!!blockers.length && <button type="button" className="secondary" onClick={()=>check(blockers)}>
        {t("Đến lỗi chặn","Go to blocking line")} ({blockers.length})</button>}
      {!!unassigned.length && <button type="button" className="secondary" onClick={()=>check(unassigned)}>
        {t("Chưa gắn vào cảnh","Outside a scene")} ({unassigned.length})</button>}
      {!!issues.length && <button type="button" className={editing?"secondary":""} onClick={()=>check(issues)}>
        {t("Cần kiểm tra","Check lines")} ({issues.length})</button>}
    </div>
    {!scenes.length && <p>{t("Chọn một dòng làm tiêu đề cảnh để bắt đầu đọc.","Mark a line as a scene heading to start reading.")}</p>}
    {!!sourceCount && <details className="pdf-source">
      <summary>{t("Chỉ lưu nguồn","Source only")}
        {sourceCount!==automaticCount && " · "+lineCount(sourceCount)}
        {!!automaticCount && " · "+t("Tự nhận diện ","Auto-detected ")+lineCount(automaticCount)}
        {!!groupCount && " · "+groupCount+t(" nhóm",groupCount===1?" group":" groups")}</summary>
      <p>{t("Các dòng này chỉ có trong bản gốc, không xuất hiện trong cảnh.","These lines stay in the original and are omitted from scenes.")}</p>
      {!!automaticCount && <p>{t("Bạn xác nhận các dòng tự nhận diện khi tạo dự án.",
        "You confirm the auto-detected lines when you create the project.")}</p>}
      {sourceGroup("pageNumber",true)}
      {sourceGroup("sceneCode",true)}
      {sourceGroup("running",true)}
      {sourceGroup("continuation",true)}
      {sourceGroup("pageNumber",false)}
      {sourceGroup("sceneCode",false)}
      {!!exceptions.length && <button className="secondary" type="button" onClick={()=>check(exceptions)}>
        {t("Duyệt riêng số hoặc mã chưa khớp","Check unmatched numbers or codes individually")} ({exceptions.length})</button>}
    </details>}
    <PdfNavigation pages={pages} labels={labels} rows={rows} data={data} active={active} jump={jump} mode={mode}/>
    {editing && <>
    <div className="import-bar">
      <button type="button" className="secondary" disabled={!active} onClick={()=>jump(active-1)}>{t("Dòng trước","Previous line")}</button>
      <button type="button" className="secondary" disabled={active===rows.length-1} onClick={()=>jump(active+1)}>{t("Dòng sau","Next line")}</button>
      {mismatch>=0 && <button type="button" className="secondary" onClick={()=>jump(mismatch,true)}>
        {t("Xem mã cảnh chưa khớp · Trang","Check unmatched scene code · Page")} {rows[mismatch].page}</button>}
    </div>
    <h3 tabIndex={-1}>{t("Trang","Page")} {row.page} · {t("Dòng","Line")} {active+1} / {rows.length}</h3>
    {row.orderChecked!==false && issues.includes(active) && <p>{reason}</p>}
    <pre>{row.raw || t("Không trích được chữ","No text extracted")}</pre>
      {Object.values(automatic).some(indices=>indices.includes(active)) &&
        <button type="button" className="secondary" onClick={()=>reviewAgain([active])}>
          {row.partner!==undefined?t("Duyệt lại cặp này","Review this pair"):t("Duyệt lại dòng này","Review this line")}</button>}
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
      {row.warning==="missing" && row.role==="source" && !row.text.trim() && row.review?
        <button type="button" onClick={()=>patch({review:false,blankPage:true})}>
          {t("Xác nhận trang gốc trống","Confirm the original page is blank")}</button>:
        invalidInline?<p role="alert">{t("Tách tên và lời bằng dấu hai chấm.","Separate the name and dialogue with a colon.")}</p>:
        dialogue && block && !block.speaker.trim()?<p role="alert">{t("Nhập tên người nói cho lời thoại này.","Enter a speaker for this line.")}</p>:
        row.orderChecked===false?<div>
          <p role="alert">{t("Trang "+row.page+" có nhiều cột. Xác nhận vị trí xong, bạn vẫn cần kiểm tra vai trò và người nói. Nếu thứ tự sai, hãy nhập bản một cột.",
            "Page "+row.page+" has multiple columns. After confirming the position, check the role and speaker. If the order is wrong, import a single-column copy.")}</p>
          <button type="button" onClick={()=>{
            patch({orderChecked:true,review:true});
            focusHeading();
          }}>
            {t("Xác nhận thứ tự dòng này","Confirm this line’s position")}</button>
        </div>:
        opening!==undefined?<div>
          <p>{t("Cảnh 1","Scene 1")} · {rows[opening].text}</p>
          <div className="import-fields">
            <button type="button" onClick={()=>{patch({opening,review:false});focusHeading();}}>
              {t("Gắn vào đầu cảnh 1","Attach to start of scene 1")}</button>
            {keepSource && <button type="button" onClick={()=>{
              change(editPdfRow(changePdfRole(pages,rows,active,"source"),active,{review:false}));
              focusHeading();
            }}>{t("Chỉ giữ ở nguồn","Keep only in source")}</button>}
          </div>
        </div>:
        omitted.length?<div>
          <pre>{omitted.map(i=>rows[i].raw).join(" · ")}</pre>
          <button type="button" onClick={()=>change(keepOmitted(rows,omitted))}>
            {t("Chỉ giữ tiêu đề trống và hai mã ở nguồn","Keep empty heading and both codes only in source")}</button>
        </div>:
        blockers.includes(active)?<p role="alert">{t("Cần sửa dòng này trước khi lưu.","Fix this line before saving.")}</p>:
        issues.includes(active) && <>
          {pair && <p>{pair.map(j=>t("Trang","Page")+" "+rows[j].page+" · "+t("Dòng","Line")+" "+(j+1)).join(" / ")}</p>}
          <p className={pair || advance?"import-fields":undefined}>
            {pair && <button type="button" onClick={()=>{
              const next=approvePair(rows,original.rows,active,data);
              if(next){change(next);focusHeading();}
            }}>{t("Duyệt tên và lời","Approve cue and dialogue")}</button>}
            <button type="button" onClick={()=>patch({review:false})}>
              {row.role==="source"?t("Chỉ giữ dòng này ở nguồn","Keep only in source"):t("Duyệt dòng","Approve line")}</button>
            {advance && <button type="button" className="secondary" onClick={e=>{
              if(e.detail>1) return;
              change(editPdfRow(rows,active,{review:false}),active);
              check(issues.filter(i=>i!==active));
            }}>{t("Duyệt và đến dòng tiếp","Approve and go to next line")}</button>}
          </p>
        </>}
      {repeated.length>1 && <details><summary>{t("Dòng lặp trên các trang","Repeated on pages")} {repeated.map(i=>rows[i].page).join(", ")}</summary>
        <button type="button" onClick={()=>{
          const next=rows.slice();
          for(const i of repeated) next[i]={...rows[i],review:false};
          change(next);
        }}>{t("Chỉ giữ nhóm này ở nguồn","Keep this group only in source")}</button></details>}
    <h3>{t("Bản sẽ nhập","Preview")}</h3>
    {block && link?<><p>{scenes[link.scene].heading}</p>
      <pre>{block.speaker && block.speaker+"\n"}{block.text}</pre>
      <button type="button" className="secondary" onClick={()=>{
        const first=rows.findIndex((r,i)=>links.get(i)?.scene===link.scene && links.get(i)?.block===link.block && r.role!=="speaker");
        if(first>=0) select(first);
      }}>{t("Đến dòng đầu của khối","Go to first line of block")}</button></>:
      <pre>{heading>=0?scenes[heading].heading:labels[row.role]}</pre>}
    </>}
    {!request && !issues.length && <p role="alert">{t("Kiểm tra tên phim, số cảnh và dung lượng bản nhập.","Check title, scene count and size.")}</p>}
    <div className="import-fields">
      <button type="button" className="secondary" onClick={()=>{
        if(!dirty || window.confirm(t("Bỏ chỉnh sửa cấu trúc?","Discard structural edits?"))) {show("edit");back();}
      }}>{t("Quay lại PDF","Back to PDF")}</button>
      {editing && !!history.length && <button type="button" className="secondary" onClick={()=>{
        const {rows,origin}=history[history.length-1];
        set(rows);remember(history.slice(0,-1));
        if(origin!==undefined){select(origin);focusHeading();}
      }}>{t("Hoàn tác","Undo")}</button>}
      {editing && <button type="button" disabled={!request} onClick={()=>read("ready")}>{t("Xem bản sẽ nhập","Preview import")}</button>}
    </div>
  </section>;
}
