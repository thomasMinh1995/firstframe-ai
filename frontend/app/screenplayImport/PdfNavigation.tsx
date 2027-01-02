import {useUiLanguage} from "../UiLanguage";
import {columnContext,type LayoutPage} from "./pdfLayout";
import type {Row,previewPdf} from "./pdfReview";

type Props={
  pages:LayoutPage[];
  labels:Record<Row["role"],string>;
  rows:Row[];active:number;data:ReturnType<typeof previewPdf>;mode:"edit"|"draft"|"ready";
  jump:(i:number,edit?:boolean)=>void;
};

export function PdfNavigation({pages,labels,rows,active,data,mode,jump}:Props){
  const english=useUiLanguage()==="en";
  const t=(vi:string,en:string)=>english?en:vi;
  const {starts,scenes,links,issues}=data;
  const pageStarts:number[]=[];
  const targets:number[][]=scenes.map(()=>[]);
  rows.forEach((r,i)=>{
    pageStarts[r.page-1]??=i;
    const link=links.get(i);
    if(link && r.role!=="speaker") targets[link.scene][link.block]??=i;
  });
  const index=starts.findLastIndex(start=>start<=active);
  const scene=scenes[index];
  const flagged=new Map<number,number>();
  for(const i of issues){
    const link=links.get(i);
    if(link?.scene===index && !flagged.has(link.block)) flagged.set(link.block,i);
  }
  const block=links.get(active)?.block??0;
  const start=Math.max(0,Math.min(rows.length-7,active-3));
  const page=rows[active].page-1,first=pageStarts[page];
  const columns=mode==="edit"?columnContext(pages[page],active-first):undefined;
  // Column buttons are grouped by side. Number only distinct, linked draft blocks.
  const order=columns?.flat().map(i=>first+i).filter(i=>rows[i].role!=="source")
    .sort((a,b)=>a-b)??[];
  const numbered=order.every((i,n)=>{
    const link=links.get(i);
    return link?.scene===index && (!n || links.get(order[n-1])!.block<link.block);
  });
  function lineButton(i:number){
    const position=numbered?order.indexOf(i)+1:0;
    return <button type="button" className="secondary" key={i} data-pdf-line={i+1}
      aria-current={i===active?"true":undefined} onClick={()=>jump(i,true)}>
      {columns && <><small>{position>0 && position+" · "}{labels[rows[i].role]}</small><br/></>}
      {issues.includes(i)?"⚠ ":""}{columns && t("Dòng ","Line ")}{i+1} · {rows[i].text || t("Trang trống","Empty page")}
    </button>;
  }
  const offset=Math.floor(block/12)*12;
  return <nav aria-label={t("Duyệt PDF","Browse PDF")}>
    <div className="import-fields">
      <label>{t("Đến trang","Go to page")}
        <select aria-label={t("Đến trang","Go to page")} value={rows[active].page} onChange={e=>jump(pageStarts[Number(e.target.value)-1])}>
          {pageStarts.map((line,i)=><option value={i+1} key={line}>{i+1}</option>)}
        </select>
      </label>
      <label>{t("Đến cảnh","Go to scene")}
        <select aria-label={t("Đến cảnh","Go to scene")} value={index} disabled={!starts.length} onChange={e=>jump(starts[Number(e.target.value)])}>
          {index<0 && <option value={-1} disabled>{t("Trước cảnh đầu","Before first scene")}</option>}
          {starts.map((line,i)=><option key={line} value={i}>{i+1} · {scenes[i].heading.slice(0,90)}</option>)}
        </select>
      </label>
    </div>
    {mode!=="edit" && scene?<section className="pdf-blocks">
      <h3 tabIndex={-1}>{mode==="draft" && t("Bản tạm · ","Draft · ")}{index+1} · {scene.heading}</h3>
      {mode==="draft" && <p>{t("Bản tạm chưa thể gửi. Chọn đoạn để sửa, ⚠ đánh dấu chỗ cần xem.",
        "This draft cannot be submitted. Select a block to edit it. ⚠ marks lines to check.")}</p>}
      {mode==="ready" && <p>{t("Chọn một khối để sửa dòng nguồn.","Choose a block to edit its source.")}</p>}
      {!scene.blocks.length && <p>{t("Cảnh này chưa có nội dung.","This scene has no content yet.")}</p>}
      {scene.blocks.slice(offset,offset+12).map((b,i)=>
        <button type="button" className="secondary" data-pdf-block={offset+i} key={offset+i}
          onClick={()=>jump(flagged.get(offset+i)??targets[index][offset+i],true)}>
          {flagged.has(offset+i) && "⚠ "}
          {b.speaker && <strong>{b.speaker}</strong>}{b.text}
        </button>)}
      <div className="import-bar">
        <button type="button" className="secondary" disabled={!offset && !index}
          onClick={()=>jump(offset?targets[index][offset-1]:starts[index-1])}>
          {offset?t("Khối trước","Previous blocks"):t("Cảnh trước","Previous scene")}</button>
        <button type="button" className="secondary" disabled={offset+12>=scene.blocks.length && index===scenes.length-1}
          onClick={()=>jump(targets[index][offset+12]??starts[index+1])}>
          {offset+12<scene.blocks.length?t("Khối tiếp","More blocks"):t("Cảnh sau","Next scene")}</button>
      </div>
    </section>:columns?<>
    {!!order.length && <p>{numbered?t("Thứ tự trong cụm theo bản tạm","Order within this group in the draft"):
      t("Chưa rõ thứ tự. Kiểm tra vai trò và đối chiếu bản tạm.","Order unclear. Check the roles and compare with the draft.")}</p>}
    <div className="import-columns">
      {columns.map((indices,side)=>{
        const label=side===0?t("Cột trái","Left column"):t("Cột phải","Right column");
        return <div className="pdf-context" role="group" aria-label={label} key={side}>
          <strong>{label}</strong>
          {indices.map(i=>lineButton(first+i))}
        </div>;
      })}
    </div></>:<div className="pdf-context">
      {rows.slice(start,start+7).map((_,i)=>lineButton(start+i))}
    </div>}
  </nav>;
}
