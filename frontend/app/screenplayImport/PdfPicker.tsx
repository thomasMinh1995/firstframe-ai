import type {PdfImport} from "./contract";
import {PdfReview} from "./PdfReviewPanel";
import {useEffect,useMemo,useRef,useState} from "react";
import {currentAccount} from "../authRequest";
import {useUiLanguage} from "../UiLanguage";
import {readPdf,PdfReadError,type PdfPage} from "./pdfReader";
import {readRegions} from "./pdfVni";
import {hasRotatedText,layoutPdf} from "./pdfLayout";

export type PdfFile={pages:PdfPage[];title:string};
type Choices=Record<string,"vni"|"unicode">;
type Props={approve:(pdf:PdfImport|null)=>void;file:PdfFile|null;change:(file:PdfFile|null)=>void};

export function PdfPicker({file,change,approve}:Props) {
  const lang=useUiLanguage();
  const t=(vi:string,en:string)=>lang==="en"?en:vi;
  const job=useRef<AbortController|null>(null);
  const [progress,report]=useState("");
  const [error,fail]=useState("");
  const [page,go]=useState(1);
  const [choices,choose]=useState<Choices>({});
  const [history,remember]=useState<Choices[]>([]);
  const [review,analyze]=useState(false);
  const [consent,agree]=useState(false);
  const picker=useRef<HTMLInputElement>(null);
  const preview=useRef<HTMLHeadingElement>(null);
  useEffect(()=>()=>job.current?.abort(),[]);
  useEffect(()=>{(file?preview.current:picker.current)?.focus();},[file]);
  const regions=useMemo(()=>file?readRegions(file.pages,choices):[],[file,choices]);
  const pages=useMemo(()=>file?layoutPdf(file.pages,regions):[],[file,regions]);
  const rotated=useMemo(()=>pages.filter(hasRotatedText).map(p=>p.number),[pages]);
  const firstRotated=rotated[0];
  const issues=regions.filter(r=>r.review);
  const current=pages[page-1];
  function stop(){
    job.current?.abort();
    report("");
  }
  async function load(input:File) {
    stop();
    fail("");
    const controller=new AbortController();
    job.current=controller;
    const account=currentAccount()?.signal;
    const signal=account?AbortSignal.any([controller.signal,account]):controller.signal;
    report(t("Đang mở PDF…","Opening PDF…"));
    try {
      const pages=await readPdf(input,signal,(n,total)=>{
        if(!signal.aborted) report(t("Đang đọc trang ","Reading page ")+n+" / "+total);
      });
      if(signal.aborted) return;
      layoutPdf(pages,readRegions(pages));
      choose({});remember([]);go(1);agree(false);
      change({pages,title:input.name.replace(/\.pdf$/i,"")});
    } catch(e) {
      if(signal.aborted) return;
      const messages:Record<string,string>={
        pdf_size:t("Tệp vượt 25 MiB.","File exceeds 25 MiB."),
        pdf_pages:t("Tệp vượt 250 trang.","File exceeds 250 pages."),
        pdf_locked:t("Hãy chọn bản không khóa.","Choose an unlocked PDF."),
        pdf_image:t("Trang chỉ có ảnh. Hãy dùng bản PDF cho phép chọn và sao chép chữ.","Image only. Choose a PDF with selectable text."),
        pdf_layers:t("Không kiểm tra được lớp chữ. Hãy xuất lại PDF với ảnh nhỏ hơn.","Cannot verify the text layer. Export the PDF with smaller images."),
        pdf_hidden:t("Có lớp chữ ẩn. Hãy xuất lại PDF chỉ có chữ hiển thị.","Found invisible text. Export a PDF with only visible text."),
        pdf_timeout:t("Hết thời gian đọc. Thử lại.","Reading timed out. Retry."),
        pdf_text_limit:t("Quá nhiều chữ hoặc cụm chữ.","Too much text or too many fragments."),
      };
      fail((e instanceof PdfReadError && e.page?t("Trang ","Page ")+e.page+" · ":"")+
        ((e instanceof PdfReadError && messages[e.message]) || t("Không đọc được PDF. Chọn tệp khác.","Cannot read PDF. Choose another file.")));
    } finally {if(job.current===controller) report("");}
  }
  if(!file) return <div className="import-fields">
    <label>{t("Chọn PDF · tối đa 25 MiB, 250 trang","Choose PDF · up to 25 MiB, 250 pages")}
      <input ref={picker} type="file" accept=".pdf" onChange={e=>{
        const input=e.currentTarget.files?.[0];
        e.currentTarget.value="";
        if(input) void load(input);
      }}/>
    </label>
    {progress && <><span role="status">{progress}</span>
      <button type="button" className="secondary" onClick={stop}>{t("Dừng đọc","Stop reading")}</button></>}
    {error && <span role="alert" className="error">{error}</span>}
  </div>;

  const dirty=Object.keys(choices).length>0;
  if(review && !firstRotated) return <PdfReview approve={approve} encodingChanged={dirty} pages={pages} title={t("Phim chưa đặt tên","Untitled film")} back={()=>analyze(false)}/>;
  const imagePages=file.pages.filter(p=>p.hasImage).map(p=>p.number).join(", ");
  const candidates=regions.filter(r=>r.page===page && (r.review || r.raw!==r.candidate || r.choice));
  function apply(id:string,value:"unicode"|"vni"){
    remember([...history.slice(-19),choices]);
    choose({...choices,[id]:value});
    agree(false);
  }
  const back=<button type="button" className="secondary" onClick={()=>{
    if(!dirty || window.confirm(t("Bỏ các lựa chọn bảng mã?","Discard encoding choices?"))) change(null);
  }}>{t("Quay lại chọn tệp","Back to files")}</button>;
  return <section data-pdf-preview="" data-pdf-dirty={dirty || undefined}>
    <h3 ref={preview} tabIndex={-1}>{file.title} · {pages.length} {t("trang","pages")}</h3>
    <p>{t("PDF ở trên máy. Khi xác nhận, FirstFrame lưu chữ trích xuất, số trang, các chỉnh sửa và kịch bản. Không dùng AI.",
      "The PDF stays on this device. Confirmation saves extracted text, page numbers, edits and the screenplay. No AI is used.")}</p>
    {firstRotated && <p role="alert" className="error">{rotated.length===1 ? t(
      `Trang ${firstRotated} có chữ xoay. Hãy xuất lại trang này với chữ đúng chiều rồi chọn lại PDF.`,
      `Text on page ${firstRotated} is rotated. Export the page upright and select the PDF again.`) : t(
      `Trang ${firstRotated} có chữ xoay. Hãy xuất lại ${rotated.length} trang đã đánh dấu cho đúng chiều rồi chọn lại PDF.`,
      `Text on page ${firstRotated} is rotated. Export the ${rotated.length} marked pages upright and select the PDF again.`)}</p>}
    <div className="import-fields">
      <label>{t("Đối chiếu trang","Compare page")}
        <select value={page} onChange={e=>go(Number(e.target.value))}>
          {file.pages.map(p=><option key={p.number} value={p.number}>{p.number}{p.needsInspection || p.hasImage?" ⚠":""}
            {rotated.includes(p.number) && t(" · Chữ xoay"," · Rotated text")}</option>)}
        </select>
      </label>
      {firstRotated && back}
      {!!issues.length && <button type="button" className="secondary" onClick={()=>go(issues[0].page)}>
        {t("Kiểm tra bảng mã","Check encoding")} ({issues.length})</button>}
    </div>
    {current.needsInspection && <p role="alert">{t("Trang thiếu lớp chữ. Cần đối chiếu bản gốc.","Missing text layer. Check the original.")}</p>}
    <pre>{current.lines.map(l=>l.text).join("\n")}</pre>
    {candidates.map(r=><details key={r.id} open={r.review}>
      <summary>{r.review?t("Cần kiểm tra","Check text"):t("So sánh","Compare")} · {r.text}</summary>
      <div className="import-fields">
        <button className="secondary" type="button" aria-pressed={r.choice==="unicode"} onClick={()=>apply(r.id,"unicode")}>
          {t("Giữ Unicode","Keep Unicode")} · {r.raw}</button>
        <button className="secondary" type="button" aria-pressed={r.choice==="vni"} onClick={()=>apply(r.id,"vni")}>
          {t("Đọc theo VNI","Decode VNI")} · {r.candidate}</button>
      </div>
    </details>)}
    {!!history.length && <button className="secondary" type="button" onClick={()=>{
      choose(history[history.length-1]);remember(history.slice(0,-1));agree(false);
    }}>{t("Hoàn tác","Undo")}</button>}
    <p><label><input type="checkbox" checked={consent} disabled={!!firstRotated} onChange={e=>agree(e.target.checked)}/>
      {imagePages ? t(`FirstFrame bỏ qua chữ trong ảnh. Tôi đã kiểm tra đủ chữ ở trang ${imagePages} và hiểu dữ liệu sẽ lưu.`,
        `FirstFrame skips text in images. I checked that no text is missing (pages ${imagePages}) and understand what will be saved.`) :
        t("Tôi đã đối chiếu chữ và hiểu dữ liệu sẽ lưu.","I checked the text and understand what will be saved.")}</label></p>
    {!firstRotated && back}
    <button type="button" disabled={!consent || !!firstRotated} onClick={()=>analyze(true)}>{t("Phân tích cấu trúc","Analyze structure")}</button>
  </section>;
}
