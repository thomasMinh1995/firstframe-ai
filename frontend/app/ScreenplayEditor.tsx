"use client";
import { formatUiTime } from "./language";

import { writerCopy } from "./writerCopy";
import { outlineCopy } from "./outlineCopy";
import { useLabels, useUiLanguage } from "./UiLanguage";
import {openWorkspaceTarget,revealWorkspaceTarget} from "./WorkspaceStage";
import {revealSceneInViewport} from "./sceneViewport";
import {ReviewPanel} from "./ReviewPanel";
import {SceneProgress, type SceneTask} from "./SceneProgress";
import {isComposingKey} from "./inputEvents";
import {sampleIdea} from "./sampleProject";
import Image from "next/image";
import {ScreenplaySceneText} from "./ScreenplayText";
import {reviewNoteSupported, sameReviewScript} from "./screenplayReviewTypes";
import {stepsFor,type WorkspaceToolSelection} from "./workspaceToolState";
import {useEffect,useId,useMemo,useRef,useState} from "react";
import {matchesOutline, type Project, type WritingWarning} from "./projectsApi";
import {MissingSceneFields} from "./MissingSceneFields";
import type {Screenplay, ScriptScene, SceneWritingInput, ScreenplaySelectionInput} from "./screenplayTypes";
import {ScreenplayReading, SavedScript} from "./ScreenplayReading";
import {stagingLabels, type StagingKey} from "./sceneTypes";
import {screenplaySketches} from "./screenplaySketches";
import {SketchImage, type SketchInput} from "./SceneSketchPanel";
import {ScreenplaySketchPanel, type ScreenplaySketchProgress} from "./ScreenplaySketchPanel";
import {ScriptSceneFields} from "./ScriptSceneFields";
import {ContinuousSceneEditor} from "./ContinuousSceneEditor";
import {ScreenplayProposals} from "./ScreenplayProposals";
import {ScreenplayFeedback} from "./ScreenplayFeedback";
import type {ReviewAssessment,ReviewSource} from "./screenplayReviewTypes";
import {screenplaySourceTarget, type ScreenplaySourceTarget} from "./screenplaySourceNavigation";
import {screenplaySourceChanges, storySourceChanges} from "./sourceChanges";
import {SourceComparison} from "./SourceComparison";
import {SceneHint} from "./SceneHint";
import "./screenplay.css";
import "./screenplayWriter.css";

const undoContent = (script: Screenplay) => JSON.stringify({id:script.id, scenes:script.scenes, source:script.source_outline.id});

export function ScreenplayEditor({task,onStopTask,targetHint,initialScene,onInitialSceneOpened,project, savedProject, onSelectSource, onDownloadPdf, onSourceInspect, dirty, sourceDirty, onChange, onStart, onSave, onInspect, sketchProgress, onSketchGenerate, onSketchInspect, onSketchDecision, onWrite, onProposalInspect, onPreview, onDiscard, canUse, onReview, onReviewInspect, onReviewDiscard, onReviewAssess, canNavigateReview,onApply,onUndoProposal,onStructural,onOpenSource,onOpenSavedVersion,busy=false}: {
  task?: SceneTask | null;
  onStopTask?: () => void;
  targetHint?: React.ReactNode;
  initialScene?:{scriptId:string;sceneId:string}|null;
  onInitialSceneOpened?:()=>void;
  onOpenSource:(sceneId:string|null,target:ScreenplaySourceTarget)=>void;
  onOpenSavedVersion:(href:string)=>void;
  busy?:boolean;onApply?:(id:string,scene:ScriptScene)=>void;onUndoProposal?:(id:string)=>void;onStructural?:(instructions:string)=>void;
  savedProject:Project;onSelectSource:(input:ScreenplaySelectionInput,read:Screenplay,previewRevision?:number)=>Promise<void>;onDownloadPdf?:(selectionId:string,includeImages?:boolean)=>Promise<void>;onSourceInspect:()=>Promise<boolean>;
  onReview:(input:SceneWritingInput)=>Promise<void>;onReviewInspect:()=>Promise<boolean>;onReviewDiscard:(id:string)=>void;
  onReviewAssess:(reviewId:string,noteId:string,value:ReviewAssessment)=>void;canNavigateReview:boolean;
  project: Project; dirty: boolean; sourceDirty: boolean;
  onChange: (script: Screenplay, proposalId?: string) => void;
  onWrite:(input:SceneWritingInput)=>Promise<void>;onProposalInspect:()=>Promise<boolean>;
  onPreview:(id:string,scene:ScriptScene)=>void;onDiscard:(id:string)=>void;canUse:boolean; onStart: (requestId: string,
    confirmation?: WritingWarning["confirmation"]) => Promise<WritingWarning | "unknown" | null>;
  onSave: () => void; onInspect: () => Promise<boolean>;
  sketchProgress: ScreenplaySketchProgress | null;
  onSketchGenerate: (input: SketchInput) => void; onSketchInspect: () => void;
  onSketchDecision: (id: string, decision: "keep" | "discard") => void;
}) {
  const writerText = useLabels(writerCopy);
  const language = useUiLanguage();
  const workspaceStepLabels = stepsFor(language);
  const outlineText = useLabels(outlineCopy);
  const editorId=useId();
  const [toolsOpen,setToolsOpen]=useState(false);
  const [focused,setFocused]=useState(false);
  const [collapsed,setCollapsed]=useState(false);
  const lastField=useRef<HTMLInputElement|HTMLTextAreaElement|null>(null);
  const [previewHost,setPreviewHost]=useState<HTMLDivElement|null>(null);
  function toggleFocus(){
    setFocused(value=>!value);
    const field=lastField.current;
    if(field?.isConnected){
      field.focus({preventScroll:true});
      requestAnimationFrame(()=>{if(document.activeElement===field)revealSceneInViewport(field)});
    }
  }
  const toolsOpener=useRef<HTMLElement|null>(null);
  const toolsButton=useRef<HTMLButtonElement>(null);
  useEffect(()=>{
    const wide=matchMedia('(min-width:1001px)');
    const update=()=>{
      if(wide.matches)toolsOpener.current=toolsButton.current;
      setToolsOpen(wide.matches);
    };
    update();wide.addEventListener('change',update);
    return()=>wide.removeEventListener('change',update);
  },[]);
  function closeTools(){setToolsOpen(false)}

  const editOrigin=useRef<Element|null>(null);
  const [pendingReference,setPendingReference]=useState<ReviewSource|null>(null);
  const [pendingEdit,setPendingEdit]=useState<string|null>(null);
  const [selected, setSelected] = useState<{scriptId:string;sceneId:string;restoring?:boolean} | null>(null);
  const [received,setReceived]=useState<{scriptId:string;count:number}|null>(null);
  const [useBlockEditor, setUseBlockEditor] = useState(false);
  const [replace, setReplace] = useState(false);
  const [undo, setUndo] = useState<{before: Screenplay; after: string; label:"Hoàn tác xóa khối" | "Hoàn tác dùng phương án"} | null>(null);
  const [sent, setSent] = useState<string | null>(null);
  const [pending,setPending]=useState<{id:string; warning:WritingWarning}|null>(null);
  const cancelWarning=useRef<HTMLButtonElement>(null);
  const outline=project.scene_outline;
  const script = project.screenplay;
  const compareOutline=outline && (!script || replace);
  const changes=compareOutline ? storySourceChanges(project,outline.source,language) : [];
  const warning=pending && !dirty && (!script || replace) && matchesOutline(project,pending.warning)
    ? pending.warning : null;
  if(pending && !warning) { setPending(null); setReplace(false); }
  useEffect(()=>{
    if(warning && !busy) cancelWarning.current?.focus();
  },[warning,busy]);

  async function begin() {
    const id=pending?.id ?? crypto.randomUUID();
    setPending(null);
    const result=await onStart(id,warning?.confirmation);
    if(result && result!=="unknown") {
      setPending({id,warning:result});
    } else {
      setReplace(false);
      setSent(result==="unknown" ? id : null);
    }
  }
  const feature=script?.source_outline.source.import_schema_version===2;
  const scriptId = script?.id;
  const sceneStorageKey = `firstframe-screenplay-scene:${project.id}:${scriptId}`;
  const comparison = script && screenplaySourceChanges(project, script, language);
  const fallbackComparison = comparison && !comparison.changes.length && !sourceDirty && project.screenplay_source_is_current === false;
  const uncertain = sent !== null && script?.id !== sent && !project.screenplay_versions?.some(v=>v.screenplay.id===sent);
  const scene = selected?.scriptId===script?.id ? script?.scenes.find(s=>s.id===selected?.sceneId) : undefined;
  const blockLimit=Math.min(feature?500:200,(feature?10000:1000)-
    (script?.scenes.reduce((n,s)=>n+(s.id===scene?.id?0:s.blocks.length),0)??0));
  const sceneId = scene?.id;
  const position=scene && script ? script.scenes.indexOf(scene) : -1;
  const words=scene?.blocks.reduce((sum,b)=>sum+(b.text.match(/\S+/gu)?.length??0),0);
  const currentReview=canNavigateReview && script && scene && project.screenplay_reviews?.findLast(r=>
    r.status==='ready' && r.target_scene_id===scene.id && project.current_screenplay_review_ids?.includes(r.id)
    && sameReviewScript(r.source_screenplay,script));
  const notes=currentReview ? currentReview.notes.filter(note=>
    note.assessment!=='dismissed' && reviewNoteSupported(currentReview,note)) : [];
  const cited=new Map<string,string>();
  if(currentReview)for(const note of notes)for(const evidence of note.evidence){
    const ref=currentReview.sources.find(s=>s.id===evidence.source_id && s.scene_id===sceneId);
    if(ref?.block_id && !cited.has(ref.block_id))cited.set(ref.block_id,note.id);
  }
  const pastScenes=sceneId ? (savedProject.screenplay_versions??[]).flatMap(v=>{
    const past=v.screenplay.id===scriptId && v.screenplay.scenes.find(s=>s.id===sceneId);
    return past ? [{version:v,scene:past}] : [];
  }).reverse() : [];
  const sourceOutline = script?.source_outline;
  const sketches = useMemo(()=>savedProject.id===project.id && sourceOutline ? screenplaySketches(savedProject,sourceOutline) : {},[savedProject,project.id,sourceOutline]);
  const sketch = scene ? sketches[scene.source_scene_id] : undefined;
  const source = script?.source_outline.scenes.find(s=>s.id===scene?.source_scene_id);
  function openSource(sceneId: string | null, target: ScreenplaySourceTarget) {
    setToolsOpen(false);
    onOpenSource(sceneId, target);
  }
  function sourceLink(id:string) {
    if (!script || !scene) return null;
    const target = screenplaySourceTarget(project, script, id, language);
    if (target?.kind === "brief" && target.id.startsWith("answer-") && sourceDirty) return null;
    return target && <button type="button" className="secondary" onClick={() => openSource(scene.id, target)}>{target.label}</button>;
  }
  const edit = (next: ScriptScene) => script && onChange({...script,scenes:script.scenes.map(s=>s.id===next.id?next:s)});
  const openedInitialScene=useRef<string|null>(null);
  useEffect(() => {
    let remembered: string | null = null;
    if (scriptId) {
      try { remembered = sessionStorage.getItem(sceneStorageKey); } catch {}
    }
    setSelected(scriptId && remembered ? {scriptId, sceneId:remembered, restoring:true} : null);
    setReceived(null);
    setUseBlockEditor(false);
    setFocused(false);
    setCollapsed(false);
    setPendingReference(null);
    setPendingEdit(null);
  }, [scriptId, sceneStorageKey]);
  useEffect(() => {
    if (!sceneId) return;
    try { sessionStorage.setItem(sceneStorageKey, sceneId); } catch {}
  }, [sceneId, sceneStorageKey]);
  useEffect(() => {
    if (busy || !selected?.restoring || selected.sceneId !== sceneId) return;
    const frame = requestAnimationFrame(() => {
      const heading = document.getElementById(editorId)?.querySelector<HTMLElement>(".screenplay-writing-heading");
      if (heading?.getClientRects().length && document.activeElement === document.body) {
        revealSceneInViewport(heading, "start");
      }
      setSelected(current => current === selected ? {...selected, restoring:false} : current);
    });
    return () => cancelAnimationFrame(frame);
  }, [busy, editorId, sceneId, selected]);
  const initialScriptId=initialScene?.scriptId,initialSceneId=initialScene?.sceneId,sceneCount=script?.scenes.length;
  const initialSceneExists=!!script?.scenes.some(s=>s.id===initialSceneId);
  useEffect(()=>{if(initialScriptId&&initialSceneId&&initialScriptId===scriptId&&initialSceneExists){setSelected({scriptId:initialScriptId,sceneId:initialSceneId});setReceived({scriptId:initialScriptId,count:sceneCount??0})}},[scriptId,initialScriptId,initialSceneId,initialSceneExists,sceneCount]);
  useEffect(()=>{
    if(busy||!initialScriptId||!initialSceneId||initialScriptId!==script?.id||initialSceneId!==scene?.id)return;
    const key=`${initialScriptId}:${initialSceneId}`;
    if(openedInitialScene.current===key)return;
    const frame=requestAnimationFrame(()=>{
      const host=document.getElementById(editorId),heading=host?.querySelector<HTMLElement>('.screenplay-writing-heading');
      if(!heading)return;
      revealWorkspaceTarget(heading);revealSceneInViewport(heading,'start');
      host?.querySelector<HTMLInputElement>('.screenplay-author-fields input')?.focus({preventScroll:true});
      openedInitialScene.current=key;onInitialSceneOpened?.();
    });
    return()=>cancelAnimationFrame(frame);
  },[busy,script?.id,scene?.id,initialScriptId,initialSceneId,editorId,onInitialSceneOpened]);
  const repairOnOpen=useRef(false);
  function chooseScene(id:string, focus=true, repair=false) {
    repairOnOpen.current=repair;
    if(!script?.scenes.some(s=>s.id===id))return;
    setSelected({scriptId:script.id,sceneId:id});
    if(focus){editOrigin.current=document.activeElement;setPendingEdit(id);}
  }
  useEffect(()=>{
    if(!pendingEdit||scene?.id!==pendingEdit)return;
    const frame=requestAnimationFrame(()=>{
      const host=document.getElementById(editorId)?.querySelector('.screenplay-author-fields');
      // Focus only while the author has not moved elsewhere since requesting navigation.
      if(host&&document.activeElement===editOrigin.current&&!host.contains(document.activeElement)){
        const fields=host.querySelectorAll<HTMLInputElement|HTMLTextAreaElement>(".script-heading-input,.script-speaker-input,.script-copy-input");
        const missing=repairOnOpen.current && scene.blocks.length ? Array.from(fields).find(field=>!field.value.trim()) : null;
        const node=missing ?? fields[0];
        node?.scrollIntoView({block:'center'});
        node?.focus({preventScroll:true});
      }
      setPendingEdit(null);
    });
    return()=>cancelAnimationFrame(frame);
  },[pendingEdit,scene,editorId]);
  useEffect(()=>{document.querySelectorAll(".review-highlight").forEach(node=>node.classList.remove("review-highlight"));},[script,canNavigateReview]);
  useEffect(()=>{
    if(!pendingReference||!canNavigateReview)return;
    const frame=requestAnimationFrame(()=>{
      const ref=pendingReference;
      const owner=script?.scenes.find(s=>s.id===ref.scene_id),block=owner?.blocks.find(b=>b.id===ref.block_id);
      const text=ref.field==='heading'?owner?.heading:ref.field==='speaker'?block?.speaker:block?.text;
      if(text===ref.text){
        const node=ref.block_id?document.querySelector<HTMLElement>(`.screenplay-author-fields [data-script-block="${ref.block_id}"] ${ref.field==='speaker'?'input':'textarea'}`)
          :document.querySelector<HTMLElement>('.screenplay-author-fields input');
        node?.closest('[data-script-block]')?.classList.add('review-highlight');
        node?.scrollIntoView({block:'center'});node?.focus({preventScroll:true});
      }
      setPendingReference(null);
    });return()=>cancelAnimationFrame(frame);
  },[pendingReference,scene?.id,script,canNavigateReview]);
  const requestedReview=useRef(false);
  useEffect(()=>{
    const openTool=(event:Event)=>{
      const {tool,opener}=(event as CustomEvent<WorkspaceToolSelection>).detail;
      if(tool!=='review'||!script)return;
      setFocused(false);
      requestedReview.current=true;
      if(!scene&&script.scenes[0])setSelected({scriptId:script.id,sceneId:script.scenes[0].id});
      toolsOpener.current=opener;
      setToolsOpen(true);
      const target=document.getElementById(editorId)?.querySelector<HTMLDetailsElement>('.screenplay-feedback-tools');
      if(target){target.open=true;requestedReview.current=false;}
    };
    document.addEventListener('workspace-tool-change',openTool);
    return()=>document.removeEventListener('workspace-tool-change',openTool);
  },[script,scene,editorId]);
  useEffect(()=>{
    if(!requestedReview.current||!toolsOpen||!scene?.id)return;
    const target=document.getElementById(editorId)?.querySelector<HTMLDetailsElement>('.screenplay-feedback-tools');
    if(target){target.open=true;requestedReview.current=false;}
  },[toolsOpen,scene?.id,editorId]);
  function openSupport(kind:"feedback"|"writing", opener:HTMLButtonElement) {
    setFocused(false);
    toolsOpener.current=opener.closest('.assistant-start')?toolsButton.current:opener;
    setToolsOpen(true);
    const host=opener.closest('.screenplay')?.querySelector('.screenplay-tools');
    const target=host?.querySelector<HTMLDetailsElement>(`.screenplay-${kind}-tools`);
    host?.querySelectorAll<HTMLDetailsElement>(':scope > details').forEach(details => {
      details.open=details===target;
    });
    target?.querySelector('summary')?.scrollIntoView({block:'nearest'});
    target?.querySelector<HTMLElement>('summary')?.focus({preventScroll:true});
  }
  const [viewed, setViewed] = useState<string>();
  const uncertainTask = task?.status === "lost" || task?.status === "pending";
  const target = script?.scenes.findIndex(s=>s.id === task?.input.target_scene_id) ?? -1;
  const canRetry = task?.status === "failed" && task.retryRevision === project.revision && !dirty
    && !(project.screenplay_reviews??[]).some(r=>r.status==="pending")
    && !(project.screenplay_proposals??[]).some(p=>p.status==="pending");
  function openTask() {
    if (!task) return;
    if (task.status === "ready" || task.status === "failed") chooseScene(task.input.target_scene_id, false);
    if (task.status === "ready") setViewed(task.input.request_id);
    setToolsOpen(true);
    setFocused(false);
    const host = document.getElementById(editorId);
    const tab = host?.querySelector<HTMLDetailsElement>(".screenplay-" + task.tool + "-tools");
    if (tab) tab.open = true;
    requestAnimationFrame(()=>{
      const id = CSS.escape(task.input.request_id);
      const result = tab?.querySelector<HTMLDetailsElement>('[data-review-id="' + id + '"], [data-proposal-id="' + id + '"]');
      if (result) result.open = true;
      // Tab may already have moved focus to Stop before this animation frame.
      const progressPanel = host?.querySelector(".scene-progress");
      if (!result && progressPanel?.matches(":focus-within")) return;
      const control = result?.querySelector("summary") ?? progressPanel?.querySelector("button")
        ?? progressPanel?.querySelector<HTMLElement>('[role="status"]');
      control?.focus({preventScroll:true});
      const panel = control?.closest<HTMLElement>(".review-side-panel, .review-sheet .review-panel-body");
      if (result && panel) {
        const inset = panel.querySelector(".assistance-title")?.clientHeight ?? 0;
        panel.scrollTop += result.getBoundingClientRect().top - panel.getBoundingClientRect().top - inset - 8;
      }
    });
  }
  const progress = task && !(task.status==="ready" && viewed===task.input.request_id) && target >= 0 && !focused && <SceneProgress key={task.input.request_id} task={task}
    number={target+1} folded={!toolsOpen} onStop={onStopTask} onOpen={openTask} onCheck={onReviewInspect}
    preview={!dirty && task.projectId === project.id && task.scriptId === scriptId && task.input.target_scene_id === sceneId
      && task.preview?.revision === savedProject.revision && project.revision === savedProject.revision
      ? task.preview.source : undefined}
    onRetry={canRetry ? ()=>void (task.tool==="feedback" ? onReview : onWrite)({...task.input,request_id:crypto.randomUUID()}) : undefined}/>;
  function openNote(opener:HTMLButtonElement, noteId?:string){
    openSupport("feedback",opener);
    if(!currentReview || !noteId)return;
    const host=document.getElementById(editorId);
    const note=Array.from(host?.querySelectorAll<HTMLElement>('[data-review-note]')??[]).find(n=>
      n.dataset.reviewNote===noteId && n.closest('[data-review-id]')?.getAttribute('data-review-id')===currentReview.id);
    if(!note)return;
    const container=note.closest('details');
    if(container)container.open=true;
    requestAnimationFrame(()=>{
      if(note.getClientRects().length){
        note.focus({preventScroll:true});
        note.scrollIntoView({block:'start'});
      }
    });
  }
  function remove(id: string) {
    if (!scene || !script) return;
    const next={...script,scenes:script.scenes.map(s=>s.id===scene.id?{...s,blocks:s.blocks.filter(b=>b.id!==id)}:s)};
    setUndo({before:structuredClone(script),after:undoContent(next),label:"Hoàn tác xóa khối"});onChange(next);
  }
  return <><section className="panel screenplay" data-focus={focused && !!scene}
    onKeyDown={event=>{
      if(focused && event.key==='Escape' && !event.defaultPrevented && !isComposingKey(event)){
        event.preventDefault();
        toggleFocus();
      }
    }} data-workspace-stage="workspace-script" aria-label={writerText("Kịch bản")}
    onFocus={event => {
      const node = event.target;
      if (node.matches(":focus-visible") && !node.closest(".review-sheet,.scene-progress,.scene-progress-mini")) revealSceneInViewport(node);
    }}>
    <header className="screenplay-heading">
      <div>
        <h2 id="workspace-script" data-tour="script" tabIndex={-1}>{workspaceStepLabels.script}</h2>
        {script && <p>{writerText("Kịch bản · Phiên bản")} {script.version}{dirty&&(" " + writerText("· Có sửa chưa lưu trong dự án"))}</p>}
      </div>
      <div className="screenplay-actions">
        <button ref={toolsButton} type="button" className="secondary" disabled={!scene} aria-expanded={toolsOpen&&!focused&&!!scene} aria-haspopup="dialog" aria-controls={scene?`${editorId}-support`:undefined} onClick={e=>openSupport("feedback",e.currentTarget)}>{writerText("Dàn cảnh & góp ý")}</button>
        {scene&&!feature&&<button type="button" className="secondary" aria-haspopup="dialog" aria-controls={`${editorId}-support`}
          onClick={e=>openSupport("writing",e.currentTarget)}>{writerText("Phương án sửa")}</button>}
        <button type="button" className="secondary" disabled={busy||savedProject.id!==project.id||!savedProject.screenplay} onClick={()=>openWorkspaceTarget('workspace-export')}>{writerText("Đọc & xuất PDF")}</button>
      </div>
    </header>
    {script && <>
      {comparison && (comparison.changes.length > 0 || fallbackComparison) && <SourceComparison changes={comparison.changes}
        summary={writerText("Cần đối chiếu · {0}", comparison.whole ? writerText("Cả bản kịch bản") : comparison.affectedSceneIds.size ? writerText("{0} cảnh kịch bản", comparison.affectedSceneIds.size) : writerText("Nguồn kịch bản"))}
        onOpen={(target, sourceSceneId) => {
          const origin = script.scenes.find(item => item.source_scene_id === sourceSceneId) ?? scene ?? script.scenes[0];
          openSource(origin?.id ?? null, target);
        }} />}
      <div className="writing-studio">
      <div className="scene-rail">
        <div className="film-title">
          {project.idea===sampleIdea && <Image src="/vai-dau-mua.webp" alt="" width={1440} height={1040} unoptimized/>}
          <h3>{project.title || script.source_outline.source.draft.title}</h3>
        </div>
        <button type="button" className="secondary scene-picker" aria-expanded={!collapsed}
          aria-controls={editorId+'-scenes'} onClick={()=>setCollapsed(!collapsed)}>
          {writerText("Danh sách cảnh (")}{script.scenes.length}) <span aria-hidden="true">{collapsed?'▾':'▴'}</span>
        </button>
      <nav id={editorId+'-scenes'} className="screenplay-scene-list" hidden={collapsed} aria-label={writerText("Các cảnh kịch bản")}><ol>{script.scenes.map((s,i)=><li key={s.id}>
        {i>0&&<span className="screenplay-scene-arrow" aria-hidden="true">→</span>}
        <button type="button" aria-pressed={s.id===scene?.id} aria-controls={editorId} data-script-scene={s.id}
          onFocus={e=>e.currentTarget.scrollIntoView({block:'nearest',inline:'nearest'})} onClick={()=>chooseScene(s.id)}>
          <span>{writerText("Cảnh")} {i+1}</span>
          {sketches[s.source_scene_id]?.matches ? <SketchImage key={sketches[s.source_scene_id].sketch.id} projectId={project.id} sketchId={sketches[s.source_scene_id].sketch.id} alt={writerText("Phác họa dàn cảnh tham khảo cho cảnh {0}", i+1)}/> : sketches[s.source_scene_id] && <span>{writerText("Ảnh dàn cảnh khác nguồn")}</span>}
          <strong>{s.heading || writerText("Cảnh chưa đặt tiêu đề")}</strong>
          <span>{s.blocks.some(b=>b.text.trim())?writerText("Đang viết"):writerText("Chưa viết")}
            {comparison?.affectedSceneIds.has(s.id) && <b> {writerText("· Cần đối chiếu")}</b>}</span>
        </button>
      </li>)}</ol></nav>
      </div>
      <div className="screenplay-columns screenplay-layout">
        <div className="screenplay-scene" id={editorId} data-scene={sceneId}>
          {scene ? <>
            <div className="screenplay-writing-heading" inert={busy}>
              <h3>{writerText("Cảnh")} {position+1} / {script.scenes.length}</h3>
              <button type="button" className="focus-writing" aria-pressed={focused} onClick={toggleFocus}>
                <svg viewBox="0 0 20 20" width="16" height="16" fill="none" stroke="currentColor" strokeWidth="1.6" aria-hidden="true">
                  <path d={focused?'M2 7h5V2m6 0v5h5M2 13h5v5m6 0v-5h5':'M2 7V2h5m6 0h5v5M2 13v5h5m6 0h5v-5'}/>
                </svg>{focused?writerText("Thoát tập trung"):writerText("Tập trung")}
              </button>
              {source && sourceLink(`m2:${source.id}:action`)}
            </div>
            {received?.scriptId===script.id&&<p role="status" className="operation-status">{writerText("Đã nhận toàn bộ")} {received.count} {writerText("cảnh vào workspace · Đang sửa “")}{scene.heading||writerText("Cảnh {0}", script.scenes.indexOf(scene)+1)}”.</p>}
            <div className="writing-preview" ref={setPreviewHost}/>
            <div className="screenplay-author-fields" inert={busy} onFocus={event=>{
              if(event.target instanceof HTMLInputElement || event.target instanceof HTMLTextAreaElement)lastField.current=event.target;
            }}>
            <button type="button" aria-pressed={useBlockEditor} onClick={()=>setUseBlockEditor(!useBlockEditor)}>
              {useBlockEditor?writerText("Dùng editor liền mạch"):writerText("Dùng editor dạng khối")}
            </button>
            {useBlockEditor
              ? <ScriptSceneFields key={`${script.id}:${scene.id}`} scene={scene} blockLimit={blockLimit} onChange={edit} onDelete={remove}/>
              : <ContinuousSceneEditor key={`${script.id}:${scene.id}`} scene={scene} scope={script.id}
                  hasFeedback={id=>!focused && cited.has(id)} onFeedback={(opener,id)=>openNote(opener,cited.get(id))}
                  blockLimit={blockLimit} onChange={edit}/>}
            </div>
            <footer className="writing-footer">
              <button type="button" className="secondary" disabled={!position} onClick={()=>chooseScene(script.scenes[position-1].id)}>{writerText("Cảnh trước")}</button>
              <span>{words} {writerText("từ")}</span>
              <button type="button" className="secondary" disabled={position===script.scenes.length-1} onClick={()=>chooseScene(script.scenes[position+1].id)}>{writerText("Cảnh sau")}</button>
            </footer>
            <button type="button" disabled={busy} onClick={onSave}>{writerText("Lưu kịch bản")}</button>
            <p>{writerText("Chuyển cảnh giữ phần đang viết. Thay đổi tự lưu khi dừng gõ; bản nháp không cần đủ mọi cảnh.")}</p>
            {!feature && savedProject.id === project.id && savedProject.screenplay?.id === script.id &&
              <ScreenplaySketchPanel busy={busy} key={`${project.id}:${script.id}:${scene.id}`} saved={savedProject} scriptId={script.id}
                scene={scene} dirty={dirty} progress={sketchProgress} onGenerate={onSketchGenerate}
                onDecide={onSketchDecision} onInspect={onSketchInspect}/>}
            <ReviewPanel progress={progress} minimizeLabel={writerText("Thu gọn trợ lý")} disabled={busy} open={toolsOpen&&!focused} onClose={closeTools} title={writerText("Trợ lý Firstframe")} returnFocusTo={toolsOpener} label={writerText("Góp ý và phương án sửa")}><div className="screenplay-tools" id={`${editorId}-support`} aria-label={writerText("Hỗ trợ cảnh đang viết")}>
              <section aria-label={writerText("Cảnh và bản kịch bản đang viết")} className="screenplay-assistance-context">
                <strong>{writerText("Cảnh")} {script.scenes.indexOf(scene)+1} · {scene.heading||writerText("Cảnh chưa đặt tên")}</strong>
                <p>{writerText("Bản đang viết · Phiên bản")} {script.version}{dirty&&(" " + writerText("· Có sửa chưa lưu"))}</p>
                {targetHint}
              </section>
            {feature?<p>{language==="en"?"AI feedback and rewrites are unavailable for PDF projects. You can edit and export manually.":"Góp ý và viết lại bằng AI chưa hỗ trợ dự án nhập từ PDF. Bạn có thể tự sửa và xuất bản viết."}</p>:<>
            <details name={editorId} className="screenplay-feedback-tools"><summary>{writerText("Góp ý")}</summary>
            <ScreenplayFeedback blocked={uncertainTask} uncertain={uncertainTask && task.tool==="feedback"} key={`review:${script.id}:${scene.id}`} project={project} scene={scene} canNavigate={canNavigateReview}
              sourceLink={sourceLink}
              onRevise={uncertainTask ? undefined : input=>{
                const target=document.getElementById(editorId)?.querySelector<HTMLDetailsElement>(".screenplay-writing-tools");
                if(target)target.open=true;
                return onWrite(input);
              }} onReview={onReview} onInspect={onReviewInspect} onDiscard={onReviewDiscard} onAssess={onReviewAssess}
              onNavigate={source=>{if(canNavigateReview&&source.scene_id){chooseScene(source.scene_id,false);setUseBlockEditor(true);setToolsOpen(false);setPendingReference(source);}}}/>
            </details>
            <details name={editorId} className="screenplay-writing-tools"><summary>{writerText("Sửa")}</summary>
            <ScreenplayProposals activeFailure={progress && toolsOpen && task?.problem ? task.input.request_id : undefined}
              blocked={uncertainTask} uncertain={uncertainTask && task.tool==="writing"} previewHost={previewHost} key={`${script.id}:${scene.id}`} project={project} scene={scene} canUse={canUse}
              onChooseScene={id=>chooseScene(id,false)} onWrite={onWrite} onUndo={onUndoProposal} onStructural={onStructural} onInspect={onProposalInspect} onPreview={onPreview} onDiscard={onDiscard}
              onUse={(id,replacement)=>{
                if(onApply){onApply(id,replacement);return;}
                const next={...script,scenes:script.scenes.map(s=>s.id===replacement.id?replacement:s)};
                setUndo({before:structuredClone(script),after:undoContent(next),label:"Hoàn tác dùng phương án"});onChange(next,id);
              }}/>
            </details>
            </>}
              <details name={editorId} className="screenplay-source"><summary>{writerText("Nguồn")}</summary>
                <p>{writerText("Đây là nguồn được giữ lúc bắt đầu, không phải bản soạn.")}</p>
                {source && <><h3>{source.title}</h3><p className="preserve-lines">{source.action}</p>
                  {(["location","time","characters","goal","purpose","viewer_intent","keep_or_avoid"] as const).map((key,i)=>source[key]&&<p key={key} className="preserve-lines"><strong>{[writerText("Địa điểm"),writerText("Thời điểm"),writerText("Nhân vật"),writerText("Mục tiêu"),writerText("Đóng góp"),writerText("Cảm nhận"),writerText("Giữ/tránh")][i]}: </strong>{source[key]}</p>)}
                  {Object.entries(source.staging_choices).map(([key,value])=><p key={key} className="preserve-lines"><strong>{outlineText(stagingLabels[key as StagingKey])}: </strong>{value}</p>)}
                </>}
                <p>{writerText("Ảnh tham khảo theo lựa chọn dàn cảnh đang lưu, có thể đổi khi bạn chọn ảnh khác. Ảnh không được giữ riêng cùng phiên bản kịch bản và có thể sai chi tiết.")}</p>
                {sketch ? sketch.matches ? <figure className="screenplay-sketch">
                  <SketchImage key={`${project.id}:${sketch.sketch.id}:${sketch.sketch.asset_id}`} projectId={project.id} sketchId={sketch.sketch.id} alt={writerText("Phác họa dàn cảnh khớp nguồn kịch bản")}/>
                  <figcaption>{writerText("Ảnh dàn cảnh đang giữ · nguồn dàn cảnh bản")} {sketch.sketch.source_outline.version} · {sketch.sketch.model}</figcaption>
                </figure> : <details className="screenplay-sketch-other"><summary>{writerText("Đối chiếu ảnh dàn cảnh khác nguồn")}</summary>
                  <p role="status">{writerText("Ảnh này không khớp nguồn kịch bản. Không dùng làm minh họa xác nhận cho cảnh đang viết.")}</p>
                  <SketchImage key={`${project.id}:${sketch.sketch.id}:${sketch.sketch.asset_id}`} projectId={project.id} sketchId={sketch.sketch.id} alt={writerText("Ảnh dàn cảnh khác nguồn, chỉ để đối chiếu")}/>
                  <p>{writerText("Nguồn ảnh: dàn cảnh bản")} {sketch.sketch.source_outline.version} · {sketch.sketch.source_outline.scenes.find(s=>s.id===sketch.sketch.scene_id)?.action}</p>
                </details> : <p>{writerText("Chưa có ảnh phù hợp. Bạn vẫn viết và lưu bình thường.")}</p>}
                <details><summary>{writerText("Story plan và ý đồ đi cùng nguồn")}</summary>
                  <h4>{script.source_outline.source.draft.title}</h4><p className="preserve-lines">{script.source_outline.source.draft.logline}</p>
                  {sourceLink("plan:logline")}
                  {script.source_outline.source.draft.sections.map((s,i)=><div key={i}><p className="preserve-lines">{s.title}: {s.content}</p>{sourceLink(`plan:section:${i}`)}</div>)}
                  <p className="preserve-lines">{script.source_outline.source.context.idea}</p>
                  {sourceLink("intent:idea")}
                  {script.source_outline.source.context.constraints.map((c,i)=><div key={i}><p className="preserve-lines">{c}</p>{sourceLink(`intent:constraint:${i}`)}</div>)}
                  {script.source_outline.source.context.pending_questions.map((q,i)=><p key={i}>{writerText("Chưa quyết định:")} {q.question}</p>)}
                  {script.source_outline.source.context.clarifications.map((c,i)=><div key={i}><p className="preserve-lines">{c.question} — {c.answer}</p>{sourceLink(`intent:answer:${i}`)}</div>)}
                </details>
              </details>
            <details name={editorId} className="scene-history">
              <summary>{writerText("Lịch sử")}</summary>
              <h3>{writerText("Bản đã giữ của cảnh")} {position+1}</h3>
              {pastScenes.map(({version:v,scene:past})=><details key={v.id}>
                <summary>{writerText("Bản")} {v.screenplay.version} · {formatUiTime(v.created_at, language)}</summary>
                <ScreenplaySceneText scene={past}/>
              </details>)}
              {!pastScenes.length && <p>{writerText("Chưa có phiên bản trước của cảnh này.")}</p>}
            </details>
            {!feature && <div className="assistant-start">
              {notes.length ? <>
                <h4>{writerText("Góp ý gần nhất")}</h4>
                <blockquote lang="">{notes[0].evidence[0].quote}</blockquote>
                <p>{notes[0].observation}</p>
                <button type="button" onClick={e=>openNote(e.currentTarget,notes[0].id)}>{writerText("Đọc góp ý này")}</button>
              </> : <>
                <h4>{writerText("Đọc lại cảnh cùng Firstframe")}</h4>
                <p>{writerText("Bạn có thể xem nguồn, yêu cầu góp ý hoặc thử cách viết khác trước khi quyết định.")}</p>
                <button type="button" onClick={e=>openSupport("feedback",e.currentTarget)}>{writerText("Mở phần góp ý")}</button>
              </>}
            </div>}
            {undo && undoContent(script)===undo.after && <button type="button" onClick={()=>{onChange({...script,scenes:undo.before.scenes});setUndo(null);}}>{writerText(undo.label)}</button>}
            </div></ReviewPanel>
          </> : <div className="screenplay-empty" role="status"><h3>{writerText("Chọn một cảnh để viết")}</h3><p>{writerText("Chọn cảnh trong danh sách để bắt đầu viết. Bản đối chiếu chưa có những thay đổi bạn chưa lưu.")}</p></div>}
        </div>
        <details className="screenplay-saved" aria-label={writerText("Kịch bản đã lưu để đối chiếu")}><summary>{writerText("Đối chiếu bản đã lưu khi cần")}</summary>
          <h3>{writerText("Kịch bản đã lưu")}</h3>
          {savedProject.id===project.id&&savedProject.screenplay?.id===script.id ? <>
            <p>{writerText("Phiên bản")} {savedProject.screenplay.version} · {savedProject.screenplay.scenes.length} {writerText("cảnh.")}</p>
            {dirty&&<p role="status">{writerText("Có sửa chưa lưu trong dự án. Cột này vẫn giữ bản server đã xác nhận.")}</p>}
            <SavedScript script={savedProject.screenplay} activeSceneId={scene?.id}/>
          </> : <p>{writerText("Chưa có bản đã lưu tương ứng để đối chiếu. Phần đang viết vẫn được giữ.")}</p>}
        </details>
      </div>
      </div>
    </>}
    <SceneHint title={writerText("Bắt đầu viết từ đâu?")}>{writerText("Chọn cảnh → viết và sửa → đợi tự lưu; mở bản đã lưu để đối chiếu khi cần. Không bắt buộc có lời thoại hoặc hình phác. Mở nguồn, ảnh và góp ý khi cần; bạn có thể tự viết hoặc nhờ Firstframe viết thử một cảnh. Quyết định vẫn thuộc về bạn.")}</SceneHint>
    <details className="screenplay-start" inert={busy}><summary>{writerText("Bắt đầu từ dàn cảnh nào?")}</summary>
      <p>{writerText("Lưu mọi sửa đang chờ trước khi bắt đầu. Nguồn dàn cảnh được giữ riêng; sửa dàn cảnh sau đó không tự thay kịch bản. Muốn đổi cấu trúc cảnh, sửa dàn cảnh rồi chủ động bắt đầu bản khác.")}</p>
      {compareOutline && (changes.length>0 || project.scene_source_is_current===false) &&
        <SourceComparison summary={outlineText("Cần đối chiếu · Cả bản dàn cảnh")} changes={changes}
          onOpen={target=>onOpenSource(null,target)} />}
      {savedProject.scene_target_changed && <button type="button" className="secondary"
        onClick={()=>openWorkspaceTarget("workspace-outline")}>{outlineText("Kiểm tra lại thời lượng trong Dàn cảnh")}</button>}
      {dirty && outline && sourceDirty ? <p>{outlineText("Đang sửa dàn cảnh. Khi bắt đầu viết, các thay đổi sẽ được lưu trước.")}</p>
        : project.scene_handoff ? <p>{writerText("Dàn cảnh phiên bản")} {project.scene_handoff.version} · {project.scene_handoff.scenes.length} {writerText("cảnh ·")} {project.scene_outline?.source.draft.title}</p>
        : <p>{writerText("Cần lưu tên và diễn tiến cho mọi cảnh trong dàn cảnh trước khi bắt đầu. Bạn vẫn lưu nháp dàn cảnh được.")}</p>}
      {project.scene_outline?.scenes.map((s,i)=><p key={s.id} className="preserve-lines">{i+1}. {s.title}: {s.action}</p>)}
      {outline && <MissingSceneFields scenes={outline.scenes} onFix={(sceneId,field,label)=>
        onOpenSource(null,{kind:"outline",target:{sceneId,field},label})}/>}
    {script && <label><input type="checkbox" checked={replace} onChange={e=>setReplace(e.target.checked)} />{writerText("Tôi muốn bắt đầu bản khác từ dàn cảnh đã lưu; bản kịch bản hiện tại sẽ giữ trong lịch sử.")}</label>}
    {warning ? <div className="manual-warning">
      <div role="status" id={editorId+"-warning"}>
        {warning.confirmation.codes.includes("scene_count_below_minimum") &&
          <p>{outlineText("Số cảnh đã lưu là {0}. Ý tưởng yêu cầu ít nhất {1}.",warning.scene_count,warning.minimum_scenes)}</p>}
        {warning.confirmation.codes.includes("cut_point") && <p>{outlineText("Điểm cắt cảnh có thể khác ý định ban đầu.")}</p>}
        <p>{outlineText("Bản mới chỉ gồm các cảnh đã lưu. Bạn có thể tự viết ngay.")}</p>
      </div>
      <button type="button" className="secondary" ref={cancelWarning} aria-describedby={editorId+"-warning"}
        onClick={()=>{setPending(null);setReplace(false);requestAnimationFrame(()=>{
          document.querySelector<HTMLElement>('.screenplay-start input[type="checkbox"], #workspace-script-start')?.focus();
        });}}>
        {outlineText("Quay lại kiểm tra")}</button>
      <button type="button" aria-describedby={editorId+"-warning"} onClick={begin}>
        {outlineText("Vẫn mở bản để tự viết")}</button>
    </div> : <button id="workspace-script-start" type="button" disabled={uncertain || (!!script&&!replace) || savedProject.scene_target_changed ||
      !outline?.scenes.length || outline.scenes.some(s=>!s.title.trim()||!s.action.trim())}
      onClick={begin}>{script?writerText("Bắt đầu bản kịch bản khác"):writerText("Bắt đầu viết từ bản dàn cảnh này")}</button>}
    <button type="button" className="secondary" onClick={async()=>{setPending(null);if(await onInspect())setSent(null);}}>{writerText("Kiểm tra kịch bản đã lưu")}</button>
    {uncertain && <p role="status">{writerText("Chưa rõ kết quả bắt đầu bản mới. Kiểm tra bản đã lưu trước; không tự gửi lại.")}</p>}
    </details>
  </section><section className="panel screenplay-export" data-workspace-stage="workspace-export" aria-labelledby="workspace-export">
    <h2 id="workspace-export" data-tour="export" tabIndex={-1}>{workspaceStepLabels.export}</h2><ScreenplayReading saved={savedProject} dirty={dirty} onSelect={onSelectSource} onDownload={onDownloadPdf} onInspect={onSourceInspect} onOpenSavedVersion={onOpenSavedVersion}
      onEdit={id=>{revealWorkspaceTarget(document.getElementById("workspace-script"));chooseScene(id,true,true)}}/>

  </section></>;
}

export function ScreenplayHistory({ project, onRestore }: {project: Project; onRestore: (id: string) => void}) {
  const writerText = useLabels(writerCopy);
  return <>
    {project.screenplay_versions?.length ? <details open className="screenplay-history"><summary>{writerText("Lịch sử kịch bản (")}{project.screenplay_versions.length})</summary>
      <p>{writerText("Khôi phục sẽ lưu mọi sửa đang chờ trước, giữ bản hiện tại trong lịch sử; không thay Story plan và Dàn cảnh.")}</p>
      {[...project.screenplay_versions].reverse().map(v=><div key={v.id}><span>{writerText("Bản")} {v.screenplay.version} · {v.created_at} {writerText("· nguồn dàn cảnh")} {v.screenplay.source_outline.version}</span>
        <details><summary>{writerText("Đọc phiên bản này")}</summary>{v.screenplay.scenes.map(s=><div key={s.id}><h4>{s.heading}</h4>{s.blocks.map(b=><p key={b.id} className="preserve-lines">{b.kind==="dialogue"&&<strong>{b.speaker}: </strong>}{b.text}</p>)}</div>)}</details>
        <button type="button" onClick={()=>onRestore(v.id)}>{writerText("Khôi phục kịch bản này")}</button></div>)}
    </details> : <p>{writerText("Chưa có bản lịch sử kịch bản.")}</p>}
  </>;
}
