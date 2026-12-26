import {useEffect,useRef,useState} from "react";
import {useLabels} from "./UiLanguage";
import {recoveryCopy} from "./recoveryCopy";
import {changed,forget,tickets,type Ticket} from "./recoveryTickets";
import {recover,savedProject,type Snapshot,type Update} from "./streamRecovery";
import {sameJson,type Project} from "./projectsApi";
import {SketchImage} from "./SceneSketchPanel";
import {PlanCheckpointReader} from "./PlanCheckpointReader";

const tools={clarify:"Làm rõ",review:"Góp ý khung","scene-suggestions":"Dàn cảnh",
  "scene-sketches":"Phác hình","screenplay-sketches":"Phác hình",
  "screenplay-reviews":"Góp ý","screenplay-proposals":"Viết & sửa"} as const;
function Saved({ticket:t,state:s,project:p,close}:{ticket:Ticket;state:Snapshot;project:Project;close:()=>void}){
  const text=useLabels(recoveryCopy);
  const missing=<p role="alert">{text("Không tìm thấy bản khớp nguồn.")}</p>;
  const id=s.result_id,rev=t.source_revision,scene=t.scene_id;
  const ready=(i:{id:string;status:string})=>i.id===id&&["ready","applied"].includes(i.status);
  switch(t.operation){
    case "plan":{
      const g=p.plan_generations?.find(g=>g.id===id&&g.source_revision===rev);
      if(!g||s.status==="completed"&&g.critic_status==="pending")return missing;
      return <PlanCheckpointReader isolated reading={{projectId:p.id,generation:g,
        status:s.status==="cancelled"?"cancelled":s.status==="interrupted"?"unknown":g.critic_status}} onClose={close}/>;
    }
    case "clarify":return p.analysis?.artifact_id===id?<p>{p.analysis.summary}</p>:missing;
    case "review":return p.feedback?.artifact_id===id?<>{p.feedback.findings.map((f,i)=><p key={i}>{f.message}</p>)}</>:missing;
    case "scene-suggestions":{
      const item=[...p.scene_proposals??[],...p.staging_proposals??[]].find(i=>ready(i)&&
        i.source_revision===rev&&(i.target_scene_id??undefined)===scene);
      return item?<>{item.scenes.map(x=><p key={x.id}>{x.title} · {x.action}</p>)}
        {item.staging_ideas?.map(x=><p key={x.id}>{x.suggestion}</p>)}</>:missing;
    }
    case "screenplay-proposals":{
      const item=p.screenplay_proposals?.find(i=>ready(i)&&i.source_revision===rev&&i.target_scene_id===scene&&
        i.source_screenplay.id===t.script_id&&(i.scope??"scene")===t.scope&&sameJson(i.block_ids??[],t.block_ids??[]));
      const script=item?.preview_scene??item?.scene;
      return script?<><h3>{script.heading}</h3>{script.blocks.map(b=><p key={b.id}>{b.speaker} {b.text}</p>)}</>:missing;
    }
    case "screenplay-reviews":{
      const item=p.screenplay_reviews?.find(i=>ready(i)&&i.source_revision===rev&&i.target_scene_id===scene&&i.source_screenplay.id===t.script_id);
      return item?<>{item.notes.map(n=><p key={n.id}>{n.observation} {n.impact} {n.suggestion}</p>)}<p>{item.question}</p></>:missing;
    }
    case "scene-sketches":case "screenplay-sketches":{
      const image=t.operation==="scene-sketches"
        ? p.scene_sketches?.find(i=>ready(i)&&i.source_revision===rev&&i.scene_id===scene)
        : p.screenplay_sketches?.find(i=>ready(i)&&i.source.source_revision===rev&&i.source.target_scene_id===scene&&i.source.source_screenplay.id===t.script_id);
      return image?.asset_id?<SketchImage projectId={p.id} sketchId={image.id} kind={t.operation} alt={text("Phác hình")}/>:missing;
    }
    default:return missing;
  }
}

function RecoveryRow({ticket}:{ticket:Ticket}){
  const [t]=useState(ticket);
  const text=useLabels(recoveryCopy);
  const [state,set]=useState<Update>({label:"Mất kết nối"});
  const [round,retry]=useState(0);
  const [view,display]=useState<Project|"loading"|"missing"|null>(null);
  const opener=useRef<HTMLButtonElement>(null),reader=useRef<HTMLDivElement>(null);
  const read=useRef<AbortController|null>(null);
  useEffect(()=>recover(t,next=>{
    if(!next.snapshot){read.current?.abort();display(null)}
    set(next);
  },round>0),[t,round]);
  useEffect(()=>()=>read.current?.abort(),[]);
  function close(){
    read.current?.abort();display(null);
    opener.current?.focus({preventScroll:true});
  }
  async function open(s:Snapshot){
    const controller=read.current=new AbortController();
    display("loading");
    try{display(await savedProject(t,s,controller.signal))}
    catch{if(!controller.signal.aborted)display("missing")}
  }
  useEffect(()=>{if(view==="loading")reader.current?.focus()},[view]);
  const s=state.snapshot;
  const title=t.operation==="plan"?"Story plan":text(Object.hasOwn(tools,t.operation)
    ?tools[t.operation as keyof typeof tools]:"Lượt đã lưu");
  return <section data-recovery="" className="panel form-stack" style={{overflowWrap:"anywhere"}}>
    <strong role="status" data-following={state.following||undefined}>{title} · {text(state.label)}</strong>
    <div className="intent-actions">
      {!state.following&&["Mất kết nối","Chưa rõ kết quả"].includes(state.label)&&
        <button type="button" onClick={()=>{close();retry(n=>n+1)}}>{text(round?"Kiểm tra kết quả":"Kết nối lại")}</button>}
      {s?.saved_revision&&s.result_id&&<button type="button" ref={opener} className="secondary"
        aria-expanded={!!view} onClick={()=>view?close():void open(s)}>{text("Xem phần đã lưu")}</button>}
      <button type="button" className="secondary" onClick={()=>{forget(t);document.getElementById("save-status")?.focus({preventScroll:true})}}>{text("Bỏ theo dõi")}</button>
    </div>
    {view&&<div ref={reader} tabIndex={-1} className="preserve-lines" onKeyDown={e=>{if(e.key==="Escape")close()}}>
      <p>{text("Chỉ đọc · Bản đang viết vẫn được giữ")}</p>
      {typeof view==="string"||!s?<p role="status">{text(view==="loading"?"Đang tải…":"Không tìm thấy bản khớp nguồn.")}</p>
        :<Saved ticket={t} state={s} project={view} close={close}/>}
      <button type="button" className="secondary" onClick={close}>{text("Đóng")}</button>
    </div>}
  </section>;
}

export function StreamRecovery({projectId}:{projectId:string}){
  const [items,set]=useState<Ticket[]>([]);
  useEffect(()=>{
    const refresh=()=>set(tickets(projectId));
    refresh();window.addEventListener(changed,refresh);
    return ()=>window.removeEventListener(changed,refresh);
  },[projectId]);
  return items.map(t=><RecoveryRow key={t.request_id} ticket={t}/>);
}
