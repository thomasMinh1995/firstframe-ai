import {useEffect, useState} from "react";
import {useUiLanguage} from "../UiLanguage";
import {assemble, change, preview, undo, type Edit, type Problem, type Review} from "./review";

type Props = {state:Review; update:(next:Review)=>void; back:()=>void};
const pageSize=16;

export function ReviewPanel({state:s,update,back}:Props) {
  const language=useUiLanguage();
  const t=(vi:string,en:string)=>language==="en"?en:vi;
  const roles={
    heading:t("Tiêu đề cảnh","Scene heading"), action:t("Hành động","Action"),
    speaker:t("Tên nhân vật","Character cue"), dialogue:t("Lời thoại","Dialogue"),
    inline_dialogue:t("Tên và thoại cùng dòng","Name and dialogue on one line"),
    source:t("Chỉ giữ trong bản gốc","Keep in original only"), blank:t("Dòng trống","Blank line"),
  };
  const help:Record<Problem["code"],string>={
    title:t("Nhập tên phim, tối đa 200 ký tự.","Enter a title up to 200 characters."),
    confirm:t("Kiểm tra cách đọc đoạn này.","Check this interpretation."),
    heading:t("Cần tiêu đề cảnh, tối đa 500 ký tự.","Add a scene heading up to 500 characters."),
    scene:t("Tối đa 60 cảnh. Hãy gộp hoặc chia nhỏ bản nhập.","Up to 60 scenes. Merge scenes or shorten the import."),
    speaker:t("Cần tên nhân vật đi cùng lời thoại, tối đa 200 ký tự.","Pair dialogue with a name up to 200 characters."),
    inline:t("Tách thành một dòng với dấu hai chấm sau tên.","Use one line with a colon after the name."),
    empty:t("Mỗi cảnh cần ít nhất một đoạn hành động hoặc thoại.","Each scene needs action or dialogue."),
    length:t("Cần 1–10.000 ký tự mỗi đoạn và tối đa 200.000 ký tự cả phim.","Use 1–10,000 characters per block and up to 200,000 overall."),
    blocks:t("Tối đa 200 đoạn mỗi cảnh và 1.000 đoạn cả phim.","Up to 200 blocks per scene and 1,000 overall."),
    characters:t("Rút gọn danh sách nhân vật còn 2.000 ký tự.","Shorten characters to 2,000 characters."),
    action:t("Rút gọn mô tả cảnh còn 10.000 ký tự.","Shorten the description to 10,000 characters."),
    outline_title:t("Đặt tên ngắn cho dàn cảnh, tối đa 200 ký tự.","Use an outline title up to 200 characters."),
  };
  const [selected,select]=useState(1);
  const [original,showOriginal]=useState(true);
  const {payload,starts,errors}=assemble(s);
  const {scenes}=payload.reviewed;
  const issues=new Set(errors.map(e=>e.line));
  const index=Math.max(0,s.rows.findIndex(r=>r.from<=selected && r.to>=selected));
  const start=index-index%pageSize;
  const line=s.rows[index].from;
  const edit=(changeSet:Edit)=>update(change(s,line,changeSet));
  const speech=scenes.reduce((sum,scene)=>sum+scene.blocks.filter(b=>b.kind==="dialogue").length,0);
  const raw=(from:number,to:number)=>s.lines.slice(from-1,to).map(l=>l.text).join("\n");
  const focus=(id:string)=>requestAnimationFrame(()=>document.getElementById(id)?.focus());
  useEffect(()=>{ focus("import-film"); },[s.ready]);
  function jump(to:number) {
    if(!to) return focus("import-film");
    select(to);
    focus("import-row-"+to);
  }
  function toggle(source:boolean) {
    showOriginal(source);
    requestAnimationFrame(()=>document.getElementById("import-row-"+line)?.scrollIntoView({block:"nearest"}));
  }
  if(s.ready) return <div data-import-review="" className="import-reading">
    <h3 tabIndex={-1} id="import-film">{t("Bản sẽ nhập","Final preview")} · {s.title} ({s.language})</h3>
    {s.ready.reviewed.scenes.map((scene,i)=><section key={i}>
      <h4>{i+1}. {scene.heading}</h4>
      {scene.blocks.map((b,j)=><p key={j} className={b.kind}>{b.speaker && <strong>{b.speaker}<br/></strong>}{b.text}</p>)}
      <details open><summary>{t("Dàn cảnh","Outline")}</summary>
        <p><strong>{scene.outline_title}</strong><br/>{scene.characters}<br/>{scene.action}</p>
      </details>
    </section>)}
    {s.rows.filter(r=>r.role==="source").map(r=><p key={r.from} className="import-note">
      {roles.source} · {r.from}–{r.to}<br/>{raw(r.from,r.to)}</p>)}
    <button type="button" className="secondary" onClick={()=>update({...s,ready:undefined})}>{t("Quay lại sửa","Back to review")}</button>
  </div>;

  return <div data-import-review="">
    <div className="import-fields">
      <label>{t("Tên phim","Film title")}
        <input id="import-film" value={s.title} aria-invalid={issues.has(0)} onChange={e=>edit({title:e.target.value})}/>
        {issues.has(0) && <small className="error">{help.title}</small>}
      </label>
      <label>{t("Ngôn ngữ phim","Script language")}
        <select value={s.language} onChange={e=>edit({language:e.target.value==="vi"?"vi":"en"})}>
          <option value="vi">{t("Tiếng Việt","Vietnamese")}</option><option value="en">{t("Tiếng Anh","English")}</option>
        </select>
      </label>
    </div>
    <div className="import-bar">
      <strong role="status">{scenes.length} {t("cảnh","scenes")} · {speech} {t("lượt thoại","speeches")} · {issues.size} {t("cần xem","to check")}</strong>
      {!!errors.length && <button type="button" onClick={()=>jump(errors[0].line)}>{t("Xem chỗ cần xác nhận","Review first issue")}</button>}
      <button type="button" className="secondary" disabled={!s.history.length} onClick={()=>update(undo(s))}>{t("Hoàn tác","Undo")}</button>
    </div>
    <div className="import-fields">
      <select aria-label={t("Đi tới cảnh","Jump to scene")} value="" onChange={e=>jump(Number(e.target.value))}>
        <option value="" disabled>{t("Đi tới cảnh…","Jump to scene…")}</option>
        {scenes.slice(0,60).map((scene,i)=><option value={starts[i]} key={starts[i]}>{i+1}. {scene.heading.slice(0,70)} · {scene.blocks.length} {t("đoạn","blocks")}</option>)}
      </select>
    </div>
    <div className="import-columns">
      {[true,false].map(source=><button type="button" key={String(source)} className="secondary"
        aria-pressed={source===original} onClick={()=>toggle(source)}>
        {source?t("Bản gốc","Original"):t("Bản sẽ nhập","Interpretation")}</button>)}
    </div>
    <div className="import-list" data-original={original}>
      {s.rows.slice(start,start+pageSize).map((row,offset)=>{
        const i=start+offset;
        const {from,to,role}=row;
        const active=from===line;
        const segment=payload.segments[i];
        const scene=segment.scene===undefined?undefined:scenes[segment.scene];
        const block=segment.block===undefined?undefined:scene?.blocks[segment.block];
        const heading=scene && starts[segment.scene!]===from;
        const dialogue=role==="dialogue" || role==="inline_dialogue";
        const next=s.rows[i+1];
        return <div key={from} id={"import-row-"+from} tabIndex={-1} className="import-row" data-active={active}>
          <div className="import-columns">
            <button type="button" data-source={from} aria-pressed={active} onClick={()=>select(from)}>
              <small>{t("Dòng","Line")} {from}{to!==from && "–"+to}{issues.has(from) && t(" · Cần xem"," · Check")}</small>
              {s.lines.slice(from-1,to).map((l,n)=><span className="import-source-line" key={n}><span aria-hidden>{n+from}</span><span>{l.text}</span></span>)}
            </button>
            <button type="button" data-block={from} aria-pressed={active} onClick={()=>select(from)}>
              <small>{roles[role]}{issues.has(from) && t(" · Cần xem"," · Check")}</small>
              {heading && <strong>{segment.scene!+1}. {scene.heading} · {scene.blocks.length} {t("đoạn","blocks")}<br/>{scene.characters}</strong>}
              {block?.speaker && <strong>{block.speaker}</strong>}
              {role!=="speaker" && block?.text}
            </button>
          </div>
          {active && role!=="blank" && <div className="import-edit">
            {errors.filter(e=>e.line===from).map(e=><strong key={e.code} className="error">{help[e.code]}</strong>)}
            <label>{t("Loại đoạn","Block type")}
              <select id="import-role" value={role} onChange={e=>edit({role:e.target.value as Edit["role"]})}>
                {Object.entries(roles).filter(([key])=>key!=="blank").map(([key,name])=><option key={key} value={key}>{name}</option>)}
              </select>
            </label>
            {role!=="heading" && role!=="source" && <label>{t("Mở cảnh tại đây","Start a scene here")}
              <input value={row.heading??""} placeholder={t("Nhập tiêu đề cảnh","Enter a scene heading")} onChange={e=>edit({heading:e.target.value})}/>
            </label>}
            {dialogue && <label>{t("Người nói","Speaker")}
              <input value={row.speaker??block?.speaker??""} onChange={e=>edit({speaker:e.target.value})}/>
            </label>}
            {heading && <details>
              <summary>{t("Sửa dàn cảnh","Edit outline")}</summary>
              <label>{t("Tên cảnh","Short title")}<input value={row.outline_title??scene.outline_title} onChange={e=>edit({outline_title:e.target.value})}/></label>
              <label>{t("Nhân vật","Characters")}<input value={scene.characters} onChange={e=>edit({characters:e.target.value})}/></label>
              <label>{t("Mô tả cảnh","Description")}<textarea value={row.action??scene.action} onChange={e=>edit({action:e.target.value})}/></label>
            </details>}
            <div className="import-tools">
              {to>from && <form onSubmit={e=>{
                e.preventDefault();
                edit({split:Number(new FormData(e.currentTarget).get("split"))});
              }}>
                <label>{t("Tách từ dòng","Split at line")}<input type="number" name="split" min={from+1} max={to} defaultValue={from+1} required/></label>
                <button type="submit" className="secondary">{t("Tách đoạn","Split block")}</button>
              </form>}
              {next && next.role!=="blank" && ["action","dialogue"].includes(role) &&
                <button type="button" className="secondary" onClick={()=>edit({merge:true})}>{t("Gộp với đoạn sau","Merge with next")}</button>}
              {errors.some(e=>e.line===from && e.code==="confirm") &&
                <button type="button" onClick={()=>edit({accept:true})}>{role==="source"?t("Chỉ lưu ở nguồn","Keep only in source"):t("Giữ cách đọc này","Accept reading")}</button>}
            </div>
          </div>}
        </div>;
      })}
    </div>
    {s.rows.length>pageSize && <div className="import-bar">
      <button type="button" className="secondary" disabled={!start} onClick={()=>jump(s.rows[start-pageSize].from)}>{t("Trang trước","Previous")}</button>
      {1+start/pageSize} / {Math.ceil(s.rows.length/pageSize)}
      <button type="button" className="secondary" disabled={start+pageSize>=s.rows.length} onClick={()=>jump(s.rows[start+pageSize].from)}>{t("Trang sau","Next")}</button>
    </div>}
    <div className="import-bar">
      <button type="button" className="secondary" onClick={back}>{t("Quay lại nguồn","Back to source")}</button>
      <button type="button" disabled={!!errors.length} onClick={()=>update(preview(s))}>{t("Xem bản sẽ nhập","Preview import")}</button>
    </div>
  </div>;
}
