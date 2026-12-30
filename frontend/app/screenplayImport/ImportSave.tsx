import type {PdfImport} from "./contract";
import {useEffect, useRef, useState} from "react";
import {useUiLanguage} from "../UiLanguage";
import {authenticatedFetch, currentAccount} from "../authRequest";
import {baseUrl, isProject, type Project} from "../projectsApi";
import {confirm, type Review} from "./review";

export type SaveProps = {persist:()=>Promise<unknown>; open:(project:Project)=>void};
const url=baseUrl+"/api/screenplay-imports";
const uuid=/^[a-f\d]{8}-(?:[a-f\d]{4}-){3}[a-f\d]{12}$/i;
const key="firstframe:import:v1:"+baseUrl;
export function pendingImport() {
  try {
    const ticket=JSON.parse(sessionStorage.getItem(key)??"null");
    if(ticket && ticket.owner===currentAccount()?.owner && typeof ticket.id==="string" && uuid.test(ticket.id))
      return ticket.id as string;
  } catch { /* Storage is checked again before sending. */ }
  return null;
}

export function useImportSave(review:Review|null,{persist,open}:SaveProps,pdf:PdfImport|null=null) {
  const ready=pdf || review?.ready;
  const lang=useUiLanguage();
  const t=(vi:string,en:string)=>lang==="en"?en:vi;
  const [pending,setPending]=useState(pendingImport);
  const [retry,setRetry]=useState(false);
  const [busy,setBusy]=useState<"checking"|"sending"|null>(null);
  const [message,report]=useState("");
  const lock=useRef(false);
  const active=useRef(true);
  useEffect(()=>{
    active.current=true;
    return ()=>{active.current=false;};
  },[]);

  function clear() {
    sessionStorage.removeItem(key);
    setPending(null);
    setRetry(false);
  }
  async function save(check:boolean) {
    if(lock.current || (!check && !ready)) return;
    const account=currentAccount();
    if(!account) return;
    lock.current=true;
    setBusy(check?"checking":"sending");
    report("");
    const valid=()=>active.current && !account.signal?.aborted;
    let error=t("Chưa lưu được dự án đang viết. Kiểm tra kết nối và thử lại.",
      "Could not save your current project. Check your connection and retry.");
    try {
      await persist();
      if(!valid()) return;
      error=t("Cần trình duyệt cho phép lưu mã tra cứu trong thẻ này. Chưa gửi bản thảo.",
        "Allow session storage to save a recovery ID. Your script has not been sent.");
      const id=pending??crypto.randomUUID();
      const request=pdf?{...pdf,request_id:id}:review && confirm(review,id);
      if(!check) {
        if(!request || (pending && !retry)) return;
        sessionStorage.setItem(key,JSON.stringify({id,owner:account.owner}));
        setPending(id);
        setRetry(false);
      }
      error=t("Chưa rõ kết quả. Hãy kiểm tra trước khi gửi lại.",
        "The result is unknown. Check the import before retrying.");
      const signal=AbortSignal.timeout(30000);
      let result:unknown;
      if(check) {
        const status=await authenticatedFetch(url+"/"+id,{cache:"no-store",signal});
        if(!valid()) return;
        if(status.status===404) {
          setRetry(true);
          report(t("Chưa tìm thấy dự án. Có thể kiểm tra lại sau.",
            "No project was found. You can check again later."));
          return;
        }
        if(!status.ok) throw Error();
        const {project_id}=await status.json();
        if(!valid() || typeof project_id!=="string" || !uuid.test(project_id)) throw Error();
        const response=await authenticatedFetch(baseUrl+"/api/projects/"+project_id,{cache:"no-store",signal});
        if(!response.ok) throw Error();
        result=await response.json();
        if(!isProject(result) || result.id!==project_id) throw Error();
      } else {
        const response=await authenticatedFetch(url,{method:"POST",signal,
          headers:{"Content-Type":"application/json"},body:JSON.stringify(request)});
        if(!valid()) return;
        if([404,409,413,415,422].includes(response.status) && !pending) {
          const problem=await response.json().catch(()=>null);
          if(!valid()) return;
          clear();
          const line=problem?.params?.line;
          report((Number.isSafeInteger(line)?t("Dòng ","Line ")+line+" · ":"")+
            (response.status===404?t("Tạo dự án từ bản nhập đang tắt.","Import creation is disabled."):
             response.status===413?t("Bản nhập quá lớn. Hãy chia nhỏ kịch bản.","Import too large. Split your script."):
             t("Bản nhập chưa hợp lệ. Quay lại kiểm tra cấu trúc.","Invalid import. Go back and review the structure.")));
          return;
        }
        if(!response.ok) throw Error();
        result=await response.json();
      }
      if(!valid() || !isProject(result) || !result.import_version_id || !result.screenplay) throw Error();
      open(result);
      clear();
    } catch {
      if(valid()) report(error);
    } finally {
      lock.current=false;
      if(valid()) setBusy(null);
    }
  }

  const controls=<div className="import-bar">
    {message && <p role="alert" className="error">{message}</p>}
    {busy ? <p role="status">{busy==="checking"?t("Đang kiểm tra…","Checking…"):t("Đang tạo dự án…","Creating project…")}</p> :
      pending ? <>
        <p>{t("Đã gửi yêu cầu. Đóng cửa sổ này không hủy việc tạo dự án.",
          "Request sent. Closing this window will not cancel project creation.")}</p>
        <button type="button" onClick={()=>void save(true)}>{t("Kiểm tra kết quả nhập","Check import status")}</button>
        {retry && (ready?
          <button type="button" className="secondary" onClick={()=>void save(false)}>{t("Gửi lại cùng mã","Retry with same ID")}</button>:
          <button type="button" className="secondary" onClick={()=>{
            if(window.confirm(t("Dự án có thể vẫn đang được tạo. Bỏ mã tra cứu?", "Creation may still be in progress. Forget this ID?"))) clear();
          }}>{t("Bỏ mã tra cứu","Forget recovery ID")}</button>)}
      </> : <>
        <p>{pdf?t("Lưu văn bản trích từ PDF và tạo dự án mới từ bản đã duyệt. Tệp PDF vẫn ở trên máy.",
          "Save the extracted text and create a project from this preview. The PDF stays on your device."):t("FirstFrame sẽ lưu riêng bản gốc và tạo dự án mới từ bản đã duyệt.",
          "FirstFrame will keep the original separately and create a new project from this preview.")}</p>
        <button type="button" onClick={()=>void save(false)}>{t("Xác nhận & tạo dự án","Confirm and create project")}</button>
      </>}
  </div>;
  return {busy:!!busy,pending,controls};
}
