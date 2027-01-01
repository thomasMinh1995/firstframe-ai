"use client";

import Image from "next/image";
import { useEffect, useRef, useState } from "react";
import { useLabels, useUiLanguage } from "../../UiLanguage";
import { examples } from "../../landingCopy";
import { landingExample, sampleIdea, sampleOutline, sampleScreenplay, sampleSummary, sampleTitle } from "../../sampleProject";
import { ScreenplaySceneText } from "../../ScreenplayText";
import { stepsFor } from "../../workspaceToolState";
import { sampleCopy } from "../../sampleCopy";
import { SampleReader } from "./SampleReader";
import { initialSample, readSample, sessionKey, type SampleSession } from "./session";
import "../../screenplay.css";
import styles from "./tour.module.css";

type Change = (patch: Partial<SampleSession>) => void;
const beats = [
  "Mẹ nhắc đến mùa vải. Huy lấy xe đi chợ.",
  "Hai túi vải kéo lệch ghi đông. Huy buộc lại quai túi rồi dắt xe về.",
  "Thấy vết hằn trên tay Huy, mẹ kéo chiếc ghế bên cạnh mình.",
];

function Outline({state,change}:{state:SampleSession;change:Change}) {
  const t = useLabels(sampleCopy);
  if (!state.outlined) return <>
    <label htmlFor="sample-source">{t("Story plan nguồn")}</label>
    <select id="sample-source"><option>{sampleTitle} · {t("Đã lưu trong thẻ này")}</option></select>
    <small>{t(state.keep?"Bạn đã chọn":"Mẫu đề xuất")}</small>
    <p lang="vi">{beats[1]}</p>
    <button onClick={()=>change({outlined:true})}>{t("Bắt đầu dàn cảnh từ bản đã chọn")}</button>
  </>;
  return <>
    <p>{t("Mở cảnh 4 để xem hành động kết phim.")}</p>
    <ol className={styles.scenes} lang="vi">
      {sampleOutline.map((scene,index)=><li key={scene.id}>
        {index===3 ? <>
          <button className={styles.choice} aria-expanded={state.reviewed} aria-controls="scene-four"
            onClick={()=>change({reviewed:!state.reviewed})}>{t("Cảnh 4 · Bếp nhà Huy")}</button>
          <p hidden={!state.reviewed} id="scene-four">{landingExample.sceneBlocks[0].text}</p>
        </> : <><strong>{scene.heading}</strong><p>{scene.text}</p></>}
      </li>)}
    </ol>
    <button disabled={!state.reviewed} onClick={()=>change({step:4})}>{t("Lưu bản dàn cảnh để viết tiếp")}</button>
  </>;
}

function Writer({state,change}:{state:SampleSession;change:Change}) {
  const t = useLabels(sampleCopy);
  const {line,saved} = state;
  if (!state.started) return <>
    <p>{t("Đã giữ dàn cảnh trong thẻ này.")}</p>
    <details>
      <summary>{t("Bắt đầu từ dàn cảnh nào?")}</summary>
      <h3 lang="vi">{sampleTitle}</h3>
      <ol lang="vi">{sampleOutline.map((scene,i)=><li key={scene.id}>{i===3?landingExample.sceneBlocks[0].text:scene.text}</li>)}</ol>
      <button onClick={()=>change({started:true})}>{t("Bắt đầu viết từ bản dàn cảnh này")}</button>
    </details>
  </>;
  if (!state.editing) return <>
    <p>{t("Mở cảnh 4 để xem hành động kết phim.")}</p>
    <button onClick={()=>change({editing:true})}>{t("Cảnh 4 · Bếp nhà Huy")}</button>
  </>;
  return <>
    <p>{t("Chọn một trong hai câu thoại mẫu cho cảnh cuối.")}</p>
    <article lang="vi"><ScreenplaySceneText scene={sampleScreenplay(line)[3]} number={4}/></article>
    <div className={styles.options}>
      {(["before","after"] as const).map(key=><button className={styles.choice} key={key}
        aria-pressed={line===key} onClick={()=>change({line:key})}>
        {t(key==="before"?"Giữ câu cảm ơn":"Dùng câu mời")}
        <span aria-hidden="true" lang="vi">“{landingExample[key]}”</span>
      </button>)}
    </div>
    <p>{t("Khi mẹ kéo ghế, lời mời cho thấy mẹ muốn Huy ở lại.")}</p>
    <small role="status">{t(saved.includes(line)?"Đã lưu trong thẻ này":"Chưa lưu câu đang chọn")}</small>
    <button onClick={()=>change({step:5,saved:saved.includes(line)?saved:[...saved,line]})}>{t("Lưu kịch bản")}</button>
  </>;
}

function Exercise({state,change}:{state:SampleSession;change:Change}) {
  const t = useLabels(sampleCopy);
  const language = useUiLanguage();
  switch(state.step) {
    case 0: return <>
      <Image src="/vai-dau-mua.webp" width={1440} height={1040} unoptimized alt="" className={styles.still}/>
      <p role="status">{t(state.idea?"Đã chọn ý tưởng Vải đầu mùa. Hãy xem câu hỏi gợi mở.":"Chọn một khoảnh khắc làm điểm bắt đầu cho phim.")}</p>
      <blockquote lang="vi">{sampleIdea}</blockquote>
      <button onClick={()=>change(state.idea?{step:1}:{idea:true})}>
        {t(state.idea?"Cùng làm rõ ý tưởng":"Dùng ý tưởng mẫu")}
      </button>
    </>;
    case 1: return <>
      <h3>{examples[language].landingExample.question}</h3>
      <blockquote lang="vi">{beats[1]}</blockquote>
      <div className={styles.options}>
        {[true,false].map(keep=><button className={styles.choice} key={String(keep)} aria-pressed={state.keep===keep}
          onClick={()=>{
            // The same scene text can be author-selected or suggested. Keep saved versions.
            if (state.keep!==keep) change({keep,outlined:false,reviewed:false,started:false,editing:false});
          }}>{t(keep?"Giữ chi tiết Huy dắt xe":"Để mở cho mẫu đề xuất")}</button>)}
      </div>
      <button onClick={()=>change({step:2})}>{t("Tạo khung truyện")}</button>
    </>;
    case 2: return <>
      <p>{t("Đọc ba mốc truyện. Bạn có thể quay lại trước khi chọn khung.")}</p>
      <blockquote lang="vi">{sampleSummary}</blockquote>
      <ol className={styles.scenes}>{(["Mở đầu","Phần giữa","Kết thúc"] as const).map((label,i)=>
        <li key={label}><strong>{t(label)}</strong>
          {i===1 && <small>{t(state.keep?"Bạn đã chọn":"Mẫu đề xuất")}</small>}
          <p lang="vi">{beats[i]}</p>
        </li>)}</ol>
      <button onClick={()=>change({step:3})}>{t("Dùng khung này")}</button>
    </>;
    case 3: return <Outline state={state} change={change}/>;
    case 4: return <Writer state={state} change={change}/>;
    default: return <SampleReader line={state.line} saved={state.saved} choose={line=>change({line})}/>;
  }
}

export default function SampleTour() {
  const t = useLabels(sampleCopy);
  const labels = Object.values(stepsFor(useUiLanguage()));
  const [state,setState] = useState<SampleSession | null>(null);
  const [temporary,setTemporary] = useState(false);
  const [exit,setExit] = useState(false);
  const heading = useRef<HTMLHeadingElement>(null);
  useEffect(()=>{
    try { setState(readSample(sessionStorage.getItem(sessionKey))); }
    catch { setState(initialSample); setTemporary(true); }
  },[]);
  const screen = state && [state.step,state.outlined,state.started,state.editing,exit].join(".");
  useEffect(()=>{
    if (!screen || !heading.current) return;
    heading.current.focus({preventScroll:true});
    const box = heading.current.getBoundingClientRect();
    if (box.top < 0 || box.bottom > innerHeight) heading.current.scrollIntoView({block:"start",behavior:"instant"});
  },[screen]);
  if (!state) return <main className={styles.tour} aria-busy="true"/>;
  const change:Change = patch=>{
    const next={...state,...patch};
    setState(next);
    try { sessionStorage.setItem(sessionKey,JSON.stringify(next)); }
    catch { setTemporary(true); }
  };
  return <main className={styles.tour+" story-workspace"}>
    <header><div>
      <strong>{t("FirstFrame")}</strong>
      <span>{t("Dự án mẫu · Chỉ dùng trong thẻ này")}</span>
      {!exit && <button onClick={()=>setExit(true)}>{t("Thoát tour")}</button>}
    </div></header>
    <div className={styles.layout}>
      <aside>
        <h1 lang="vi">{sampleTitle}</h1>
        <p>{t("Nội dung được chuẩn bị sẵn. Bạn có thể thử mà không gọi AI.")}</p>
        <ol>{labels.map((label,i)=><li key={label} aria-current={state.step===i?"step":undefined}>
          <span aria-hidden="true">{i<state.step?"✓":i+1}</span>{label}
        </li>)}</ol>
      </aside>
      <section>
        {!exit && <div className={styles.controls}>
          <strong>{t("Bước {0}/6",state.step+1)}</strong>
          {state.step>0 && <button onClick={()=>change({step:state.step-1})}><span aria-hidden="true">← </span>{t("Trước")}</button>}
          {state.idea && <button onClick={()=>{
            if(window.confirm(t("Xóa các lựa chọn trong phiên mẫu và bắt đầu lại?")))change(initialSample);
          }}>{t("Bắt đầu lại")}</button>}
        </div>}
        <h2 ref={heading} tabIndex={-1}>{exit?t("Thoát tour"):labels[state.step]}</h2>
        {temporary && <p role="status">{t("Không thể nhớ tiến độ khi tải lại. Bạn vẫn có thể thử trong trang này.")}</p>}
        {exit ? <>
          <p>{t("Đóng thẻ này để trở về chỗ đang viết.")}</p>
          <button onClick={()=>setExit(false)}>{t("Tiếp tục trải nghiệm")}</button>
          <a href="/workspace">{t("Về Không gian viết")} →</a>
        </> : <Exercise state={state} change={change}/>}
      </section>
    </div>
  </main>;
}
