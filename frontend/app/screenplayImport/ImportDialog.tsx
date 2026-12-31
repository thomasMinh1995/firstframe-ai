"use client";
import {useEffect, useRef, useState} from "react";
import type {PdfImport} from "./contract";
import {isComposingKey} from "../inputEvents";
import {useUiLanguage} from "../UiLanguage";
import {PdfPicker,type PdfFile} from "./PdfPicker";
import {ReviewPanel} from "./ReviewPanel";
import {decodeFile, fileLimit} from "./text";
import {startReview, type Review} from "./review";

import {useImportSave, type SaveProps} from "./ImportSave";

export function ImportDialog({onClose,...props}:{onClose:()=>void} & SaveProps) {
  const language=useUiLanguage();
  const t=(vi:string,en:string)=>language==="en"?en:vi;
  const dialog=useRef<HTMLDialogElement>(null);
  const read=useRef(0);
  const [pdf,setPdf]=useState<PdfFile|null>(null);
  const [raw,setRaw]=useState("");
  const [format,setFormat]=useState<Review["format"]>("text");
  const [filename,setFilename]=useState("");
  const [loading,setLoading]=useState(false);
  const [error,setError]=useState("");
  const [review,setReview]=useState<Review|null>(null);

  const [approved,setApproved]=useState<PdfImport|null>(null);
  const save=useImportSave(review,props,approved);
  useEffect(()=>{
    const modal=dialog.current!;
    modal.showModal();
    return ()=>modal.close();
  },[]);
  useEffect(()=>{
    if(!raw && !pdf) return;
    const warn=(event:BeforeUnloadEvent)=>{event.preventDefault();event.returnValue=true;};
    window.addEventListener("beforeunload",warn);
    return ()=>window.removeEventListener("beforeunload",warn);
  },[raw,pdf]);
  function close(){
    if(save.busy) return;
    const dirty=review?.history.length || (pdf && raw.trim()) || dialog.current?.querySelector("[data-pdf-dirty]");
    if(!save.pending && dirty && !window.confirm(t("Bỏ những chỉnh sửa trong bản nhập?","Discard your import edits?"))) return;
    read.current++;
    dialog.current?.close();
    onClose();
  }
  async function choose(file:File){
    const id=++read.current;
    setError("");
    setLoading(false);
    if(!/\.(txt|fountain)$/i.test(file.name)) {
      setError(t("Chọn tệp .txt hoặc .fountain.","Choose a .txt or .fountain file."));
      return;
    }
    if(file.size>fileLimit){
      setError(t("Tệp vượt 1 MiB. Hãy chia nhỏ kịch bản.","File exceeds 1 MiB. Split the script first."));
      return;
    }
    if(raw && !window.confirm(t("Thay nội dung đang nhập bằng tệp này?","Replace the current text with this file?"))) return;
    setLoading(true);
    try{
      const value=decodeFile(new Uint8Array(await file.arrayBuffer()));
      if(read.current!==id) return;
      setRaw(value);
      setFilename(file.name.replace(/\.[^.]+$/,""));
      setFormat(/\.fountain$/i.test(file.name)?"fountain":"text");
    } catch {
      if(read.current===id) setError(t("Không đọc được tệp. Hãy lưu ở dạng UTF-8 hoặc dán văn bản.",
        "Could not read this file. Save as UTF-8 or paste the text."));
    } finally { if(read.current===id) setLoading(false); }
  }
  function analyze(){
    try{
      setError("");
      setReview(startReview(raw,format,filename,language));
      dialog.current?.scrollTo(0,0);
    } catch(e) {
      const limit=e instanceof Error && e.message.endsWith("_limit");
      setError(limit?t("Tối đa 200.000 ký tự và 20.000 dòng. Hãy chia nhỏ kịch bản.",
        "Limit of 200,000 characters and 20,000 lines. Split the script first."):
        t("Kiểm tra văn bản trống hoặc ký tự không hợp lệ.","Check for empty text or invalid characters."));
    }
  }
  return <dialog ref={dialog} className="ff-import" aria-labelledby="import-title"
    onKeyDown={event=>{
      // Repeated native Escape requests can close a dialog even after preventDefault on cancel.
      if(!pdf || event.key!=="Escape" || event.defaultPrevented) return;
      event.preventDefault();
      if(!event.repeat && !isComposingKey(event)) close();
    }}
    onCancel={event=>{event.preventDefault();close();}}>
    <div className="import-bar">
      <h2 id="import-title">{t("Nhập kịch bản","Import screenplay")}</h2>
      <button type="button" className="secondary" disabled={save.busy} onClick={close}>{save.pending?t("Đóng","Close"):t("Hủy","Cancel")}</button>
    </div>
    <div inert={save.busy || !!save.pending} hidden={!!save.pending}>
    {!review ? process.env.NEXT_PUBLIC_SCREENPLAY_IMPORT!=="true"?null:<>
      {process.env.NEXT_PUBLIC_SCREENPLAY_PDF_IMPORT==="true" && <PdfPicker approve={setApproved} file={pdf} change={file=>{
        read.current++;setLoading(false);setPdf(file);
      }}/>}
      {!pdf && <>
      <p>{t("Dán kịch bản hoặc chọn tệp. Bạn có thể chỉnh lại cách chia cảnh trước khi tạo dự án mới.",
        "Paste a screenplay or choose a file. Review the scene breaks before creating a new project.")}</p>
      <div className="import-fields">
        <label>{t("Chọn tệp UTF-8 · tối đa 1 MiB","Choose a UTF-8 file · up to 1 MiB")}
          <input type="file" accept=".txt,.fountain" onChange={event=>{
            const file=event.currentTarget.files?.[0];
            event.currentTarget.value="";
            if(file) void choose(file);
          }}/>
        </label>
        <label>{t("Định dạng","Format")}
          <select id="import-format" disabled={loading} value={format} onChange={event=>setFormat(event.target.value==="text"?"text":"fountain")}>
            <option value="text">{t("Văn bản","Plain text")}</option>
            <option value="fountain">{t("Kịch bản Fountain","Fountain screenplay")}</option>
          </select>
        </label>
      </div>
      <label htmlFor="import-raw">{t("Văn bản kịch bản","Screenplay text")}</label>
      <textarea id="import-raw" spellCheck={false} value={raw} rows={9}
        placeholder={t("NỘI. BẾP – CHIỀU\nHuy đặt túi vải lên bàn.","INT. KITCHEN – DAY\nHuy puts the bag down.")}
        onChange={event=>{read.current++;setLoading(false);setError("");setRaw(event.target.value);}}/>
      {loading && <p role="status">{t("Đang đọc tệp…","Reading file…")}</p>}
      {error && <p role="alert" className="error">{error}</p>}
      <p className="import-note">{t("Bản xem trước chỉ ở trong thẻ này. FirstFrame chỉ nhận nội dung khi bạn xác nhận. Phân tích không dùng AI.",
        "The preview stays in this tab. FirstFrame only receives the text when you confirm. No AI is used.")}</p>
      <button type="button" disabled={!raw.trim() || loading} onClick={analyze}>{t("Phân tích cấu trúc","Analyze structure")}</button>
      </>}
    </> : <ReviewPanel state={review} update={setReview} back={()=>{
      if(!review.history.length || window.confirm(t("Phân tích lại sẽ bỏ các chỉnh sửa cấu trúc. Tiếp tục?",
        "Reanalyzing discards structural edits. Continue?"))) setReview(null);
    }}/>}
    </div>
    {(approved || review?.ready || save.pending) && save.controls}
  </dialog>;
}
