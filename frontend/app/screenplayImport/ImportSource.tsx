import {useEffect, useRef, useState} from "react";
import {authenticatedFetch} from "../authRequest";
import {baseUrl} from "../projectsApi";
import {useLabels,useUiLanguage} from "../UiLanguage";
import {libraryCopy} from "../libraryCopy";

export function ImportSource({projectId,versionId,close}:{
  projectId:string; versionId:string; close:()=>void;
}) {
  const modal=useRef<HTMLDialogElement>(null);
  const en=useUiLanguage()==="en";
  const [pages,setPages]=useState<string[]>([]);
  const [index,select]=useState(0);
  const t=useLabels(libraryCopy);
  const [text,setText]=useState<string>();
  const [failed,setFailed]=useState(false);
  const [attempt,retry]=useState(0);
  useEffect(()=>{
    const dialog=modal.current!;
    dialog.showModal();
    return ()=>dialog.close();
  },[]);
  useEffect(()=>{
    const controller=new AbortController();
    const signal=AbortSignal.any([controller.signal,AbortSignal.timeout(30000)]);
    async function read() {
      const response=await authenticatedFetch(baseUrl+"/api/projects/"+encodeURIComponent(projectId)+"/import-source",
        {cache:"no-store",signal});
      if(!response.ok) throw Error();
      const result=await response.json();
      if(result.version_id!==versionId || typeof result.raw_text!=="string") throw Error();
      if(signal.aborted) return;
      if(result.format==="pdf"){
        const lines=result.raw_text.split("\n");
        const ends:unknown=result.page_ends;
        if(!Array.isArray(ends) || !ends.length || ends.length>250 || ends.at(-1)!==lines.length) throw Error();
        let previous=0;
        setPages(ends.map(end=>{
          if(!Number.isSafeInteger(end) || end<=previous || end>lines.length) throw Error();
          const page=lines.slice(previous,end).join("\n");
          previous=end;
          return page;
        }));
      }
      setText(result.raw_text);
    }
    void read().catch(()=>{if(!controller.signal.aborted) setFailed(true);});
    return ()=>controller.abort();
  },[projectId,versionId,attempt]);

  return <dialog ref={modal} aria-labelledby="original-title" className="ff-import"
    onCancel={event=>{event.preventDefault();close();}}>
    <div className="import-bar">
      <h2 id="original-title">{t("Bản gốc")}</h2>
      <button className="secondary" type="button" onClick={close}>{t("Đóng bản gốc")}</button>
    </div>
    {pages.length>0?<div className="import-fields">
      <label>{en?"Extracted text · PDF page":"Chữ trích xuất · Trang PDF"}
        <select aria-label={en?"PDF page":"Trang PDF"} value={index+1} onChange={e=>select(Number(e.target.value)-1)}>
          {pages.map((_,i)=><option key={i} value={i+1}>{i+1}</option>)}
        </select>
      </label>
    </div>:<p>{t("Nguyên văn trước khi duyệt cấu trúc. Mọi chỉnh sửa sau khi nhập nằm trong các phiên bản kịch bản.")}</p>}
    {text!==undefined ? <pre tabIndex={0}>{pages[index]??text}</pre> : failed ?
      <div role="alert">{t("Chưa đọc được bản gốc.")}
        <button type="button" onClick={()=>{setFailed(false);retry(n=>n+1);}}>{t("Đọc lại")}</button>
      </div> : <p role="status">{t("Đang tải bản gốc…")}</p>}
  </dialog>;
}
