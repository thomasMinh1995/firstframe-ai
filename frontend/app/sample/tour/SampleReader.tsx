"use client";

import {useEffect,useRef,useState} from "react";
import {ScreenplaySceneText} from "../../ScreenplayText";
import {sampleScreenplay, sampleTitle, type SampleLine} from "../../sampleProject";
import {useLabels} from "../../UiLanguage";
import {sampleCopy} from "../../sampleCopy";
import files from "./files.json";

function Download({line}:{line:SampleLine}) {
  const t = useLabels(sampleCopy);
  const [status,setStatus] = useState<"idle"|"pending"|"error"|"sent">("idle");
  const pending = useRef<AbortController | null>(null);
  useEffect(() => () => pending.current?.abort(), []);
  async function requestFile() {
    if (pending.current) return;
    const controller = new AbortController();
    pending.current = controller;
    setStatus("pending");
    const timer = setTimeout(() => controller.abort(), 30000);
    try {
      const {name,integrity} = files[line];
      const response = await fetch("/"+name, {signal:controller.signal, integrity, cache:"no-cache"});
      if (!response.ok || !response.headers.get("content-type")?.startsWith("application/pdf")) throw Error();
      const blob = await response.blob();
      if (await blob.slice(0,5).text() !== "%PDF-") throw Error();
      controller.signal.throwIfAborted();
      const url = URL.createObjectURL(blob);
      const link = document.createElement("a");
      try {
        link.href=url; link.download=name; document.body.appendChild(link); link.click();
        setStatus("sent");
      } finally {
        link.remove();
        setTimeout(() => URL.revokeObjectURL(url), 1000);
      }
    } catch { setStatus("error"); }
    finally { clearTimeout(timer); pending.current=null; }
  }
  return <>
    <button type="button" onClick={requestFile} disabled={status==="pending"}>
      {status==="pending" ? t("Đang chuẩn bị PDF…") : t("Chọn bản đã đọc & tải PDF")}
    </button>
    {status==="error" && <p role="alert">{t("Chưa tải được đúng tệp PDF. Hãy thử lại.")}</p>}
    {status==="sent" && <p role="status">{t("Đã gửi yêu cầu tải PDF. Bạn có thể tải lại hoặc quay lại thử câu còn lại.")}</p>}
  </>;
}

export function SampleReader({line,saved,choose}:{line:SampleLine;saved:SampleLine[];choose:(line:SampleLine)=>void}) {
  const t = useLabels(sampleCopy);
  return <>
    <p role="status">{t("Đã lưu trong thẻ này")}</p>
    <label htmlFor="sample-version">{t("Bản để đọc và đối chiếu")}</label>
    <select id="sample-version" value={line} onChange={event=>{
      const match = saved.find(key=>key===event.target.value);
      if (match) choose(match);
    }}>
      {saved.map((key,i)=><option key={key} value={key}>{i+1} · {t(key==="before"?"Câu cảm ơn":"Câu mời")}</option>)}
    </select>
    <article lang="vi" data-sample-reader="">
      <h3>{sampleTitle}</h3>
      {sampleScreenplay(line).map((scene,i)=><ScreenplaySceneText scene={scene} key={scene.id} number={i+1}/>)}
    </article>
    <Download key={line} line={line}/>
    <a href="/workspace">{t("Bắt đầu viết câu chuyện của tôi")}</a>
  </>;
}
