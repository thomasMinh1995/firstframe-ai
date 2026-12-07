import type {ScriptBlock,ScriptScene} from './screenplayTypes';

export function ScreenplayBlockText({block}:{block:ScriptBlock}) {
  return <span className={`script-text-block${block.kind==='dialogue'?' script-dialogue':''}`}>
    {block.kind==='dialogue'&&<strong className="script-speaker">{block.speaker.trim() || 'Chưa có người nói'}</strong>}
    <span className="script-copy">{block.text.trim() ? block.text : 'Khối chưa có nội dung.'}</span>
  </span>;
}

export function ScreenplaySceneText({scene,number}:{scene:ScriptScene;number?:number}) {
  return <div>
    <h4 className="script-heading">{number !== undefined && `${number}. `}{scene.heading.trim() || 'Cảnh chưa có tiêu đề'}</h4>
    {scene.blocks.map(block=><ScreenplayBlockText key={block.id} block={block}/>)}
  </div>;
}
