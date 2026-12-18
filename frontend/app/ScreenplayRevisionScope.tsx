"use client";

import { revisionCopy } from "./revisionCopy";
import { useLabels } from "./UiLanguage";
import type {ScriptScene} from './screenplayTypes';

export function ScreenplayRevisionScope({scene,number,blockIds}:{scene:ScriptScene;number:number;blockIds?:string[]}) {
  const revisionText = useLabels(revisionCopy);
  return <>
    <span className="revision-scope-label">{blockIds?.length===0?revisionText("Phạm vi sửa"):revisionText("Sẽ sửa")}</span>
    <strong>{revisionText("Cảnh")} {number} · {scene.heading.trim() || revisionText("Cảnh chưa có tiêu đề")}</strong>
    {blockIds===undefined ? <span>{revisionText("Toàn cảnh")}</span> : blockIds.length===0 ? <span>{revisionText("Chọn ít nhất một đoạn để sửa.")}</span> :
      <ul>{scene.blocks.map((block,index)=>{
        if(!blockIds.includes(block.id))return null;
        const excerpt=block.text.trim().replace(/\s+/g,' ');
        return <li key={block.id}>
          <strong>{revisionText("Đoạn")} {index+1} · {block.kind==='dialogue'?revisionText("Lời thoại"):revisionText("Hành động")}
            {block.kind==='dialogue'&&block.speaker.trim()&&` · ${block.speaker}`}
          </strong>
          {excerpt&&<span>{excerpt.length>84?excerpt.slice(0,84).trimEnd()+'…':excerpt}</span>}
        </li>;
      })}</ul>}
  </>;
}
