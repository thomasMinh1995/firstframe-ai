import type {ScriptScene} from './screenplayTypes';

export function ScreenplayRevisionScope({scene,number,blockIds}:{scene:ScriptScene;number:number;blockIds?:string[]}) {
  return <>
    <span className="revision-scope-label">{blockIds?.length===0?'Phạm vi sửa':'Sẽ sửa'}</span>
    <strong>Cảnh {number} · {scene.heading.trim() || 'Cảnh chưa có tiêu đề'}</strong>
    {blockIds===undefined ? <span>Toàn cảnh</span> : blockIds.length===0 ? <span>Chọn ít nhất một đoạn để sửa.</span> :
      <ul>{scene.blocks.map((block,index)=>{
        if(!blockIds.includes(block.id))return null;
        const excerpt=block.text.trim().replace(/\s+/g,' ');
        return <li key={block.id}>
          <strong>Đoạn {index+1} · {block.kind==='dialogue'?'Lời thoại':'Hành động'}
            {block.kind==='dialogue'&&block.speaker.trim()&&` · ${block.speaker}`}
          </strong>
          {excerpt&&<span>{excerpt.length>84?excerpt.slice(0,84).trimEnd()+'…':excerpt}</span>}
        </li>;
      })}</ul>}
  </>;
}
