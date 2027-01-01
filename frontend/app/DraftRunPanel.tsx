"use client";
import {createPortal} from "react-dom";
import {enabledFor, StopControl} from "./useWorkspaceStream";
import { formatUiTime, writingLanguageNames, responseLanguageLabels } from "./language";
import { candidateCopy } from "./candidateCopy";
import { UiError, problemOf, problemText, type Problem } from "./uiProblems";
import { sourceCopy } from "./sourceCopy";
import {automaticRecovery} from "./recoveryTickets";
import {Component,useCallback,useEffect,useEffectEvent,useRef,useState,useSyncExternalStore,useId} from 'react';
import type {Project} from './projectsApi';
import {PendingScene} from './PendingScene';
import {DraftWorkflow,WorkflowSkeleton} from './DraftWorkflow';
import { useLabels, useUiLanguage } from "./UiLanguage";
import { runEvidence, runFailure, continueMessage, repairStopped } from "./runMessages";
import { runCopy } from "./runCopy";
import {newerRun,draftRunSummary,nextDraftFollow,draftReaderHeading,currentWorkflowItem,workflowItemLabel,type WorkflowItem} from './draftWorkflowState';
import {automaticBody,retryDeadline,runCapabilities,continuationBody,sceneAfterAdoption} from './draftWorkflowActions';
import {DraftRunPoller} from './draftRunPolling';
import {WorkflowReveals} from './draftWorkflowReveal';
import {CandidateAutosave} from './candidateAutosave';
import {blockingDraftRun,draftRunActionLabel,candidateReader,candidateRequest,listenDraft,listRuns,runPath,runRequest,statusLabels,stepLabels,type DraftRun} from './draftRunsApi';
import {revealWorkspaceTarget} from './WorkspaceStage';
import {revealSceneInViewport} from './sceneViewport';
import {ClarificationConversation} from './ClarificationConversation';
import {sameReviewScript} from './screenplayReviewTypes';
import {provenanceLabel} from './provenance';
import {ScreenplaySceneText} from './ScreenplayText';
import {ContinueWriting, writingTarget} from "./ContinueWriting";
import {guideCopy} from './guideCopy';

export type DraftRunLookup = {projectId:string;status:'loading'|'ready'|'error';blocking:DraftRun|null;retry:()=>void};
type Props={onContinueWriting:()=>void;startedRunId?:string|null;visible:boolean;stopHost?:HTMLElement|null;targetHint?:React.ReactNode;project:Project;opened:DraftRun|null;onStart:(existing?:DraftRun|null)=>Promise<void>;onLookup:(lookup:DraftRunLookup)=>void;onViewedRun?:(run:DraftRun)=>void;onAdopt:(run:DraftRun,revision:number,sceneId?:string|null)=>Promise<void>;registerFlush:(flush:()=>Promise<void>)=>()=>void};
export function DraftRunPanel(props:Props){
  const candidateText = useLabels(candidateCopy);
 const language = useUiLanguage(), runText = useLabels(runCopy);
 const guideText=useLabels(guideCopy);
 const [list,setList]=useState<'loading'|'ready'|Problem>('loading');
 const listStatus=typeof list==='string'?list:'error';
 const [attempt,setAttempt]=useState(0);
 const retry=useCallback(()=>{setList('loading');setAttempt(n=>n+1)},[]);
 const channel=useRef<BroadcastChannel|null>(null);
 const startButton=useRef<HTMLButtonElement>(null);
 const picker=useRef<HTMLSelectElement>(null);
 const focusPicker=useRef(false);
 const [runs,setRuns]=useState<DraftRun[]>([]),[active,setActive]=useState<string|null>(null),[error,setError]=useState<Problem|null>(null);
 const flush=useRef<()=>Promise<void>>(async()=>{});
 const createdAtId=useId();
 const {onLookup,registerFlush}=props;
 const blocking=blockingDraftRun(runs);
 useEffect(()=>onLookup({projectId:props.project.id,status:listStatus,blocking,retry}),
   [props.project.id,listStatus,blocking,retry,onLookup]);
 useEffect(()=>{
   const projectId=props.project.id;
   let pending:symbol|null=null;
   // Only a hint crosses tabs. The server authenticates and validates every list.
   async function refresh(replace=false){
    if(pending&&!replace)return;
    // Only the latest lookup for this mounted project may update the picker.
    const request=Symbol();
    pending=request;
    try{
     const rows=await listRuns(projectId);
     if(pending!==request)return;
     let remembered:string|null=null;
     try{remembered=sessionStorage.getItem(`firstframe-draft-run:${projectId}`)}catch{}
     if(blockingDraftRun(rows)&&document.activeElement===startButton.current)focusPicker.current=true;
     setRuns(current=>[
       ...current.filter(run=>!rows.some(row=>row.id===run.id)),
       ...rows.map(row=>newerRun(current.find(run=>run.id===row.id)??null,row)),
     ]);
     setActive(current=>current??rows.find(row=>row.id===remembered)?.id??rows[0]?.id??null);
     setList('ready');
    }catch(e){
     if(pending===request)setList(problemOf(e));
    }finally{
     if(pending===request)pending=null;
    }
   }
   const resume=()=>{if(!document.hidden)void refresh()};
   try{
    channel.current=new BroadcastChannel(`firstframe-draft-runs:${projectId}`);
    channel.current.onmessage=event=>{if(event.data==='refresh')void refresh(true)};
   }catch{/* Returning to a tab still checks the server when messaging is unavailable. */}
   window.addEventListener('focus',resume);
   document.addEventListener('visibilitychange',resume);
   void refresh();
   return ()=>{
    pending=null;
    channel.current?.close();channel.current=null;
    window.removeEventListener('focus',resume);
    document.removeEventListener('visibilitychange',resume);
   };
 },[props.project.id,attempt]);
 useEffect(()=>{
   if(!focusPicker.current)return;
   focusPicker.current=false;
   if(document.activeElement===document.body)picker.current?.focus();
 },[runs]);
 useEffect(()=>{if(active)try{sessionStorage.setItem(`firstframe-draft-run:${props.project.id}`,active)}catch{}},[active,props.project.id]);
 useEffect(()=>{
   const opened=props.opened;
   if(!opened)return;
   setRuns(rows=>rows.some(row=>row.id===opened.id)
     ?rows.map(row=>row.id===opened.id?opened:row)
     :[opened,...rows]);
   setActive(opened.id);
   channel.current?.postMessage('refresh');
 },[props.opened]);
 const register=useCallback((fn:()=>Promise<void>)=>{flush.current=fn;const remove=registerFlush(fn);return()=>{flush.current=async()=>{};remove()}},[registerFlush]);
 const onStatus=useCallback((r:DraftRun)=>setRuns(rows=>rows.map(row=>row.id===r.id?newerRun(row,r):row)),[]);
 const activeRun=runs.find(r=>r.id===active);
 const {visible,onViewedRun}=props;
 // Keep the navigation hint from the run list without monitoring a hidden reader.
 useEffect(()=>{if(!visible&&activeRun)onViewedRun?.(activeRun)},[visible,activeRun,onViewedRun]);
 const createdAt=activeRun?.created_at??undefined;
 const createdDate=createdAt?new Date(createdAt):null;
 return <section id="draft-run" data-tour="draft-run" className="panel draft-run-panel" data-workspace-stage="draft-run" tabIndex={-1}>
   <h2>{candidateText("Tạo bản nháp")}</h2>
   {!activeRun&&<p>{candidateText("Một lượt tạo story plan, dàn cảnh và nội dung từng cảnh. Bản nháp Firstframe được giữ riêng để bạn đọc, sửa và chọn dùng. Phạm vi hiện tại tối đa 6 cảnh.")}</p>}
   {activeRun && <p className="storage-note" data-writing-target="run">
     {language === "en" ? "This draft" : "Bản nháp này"} · {activeRun.target_language
       ? (language === "en" ? writingLanguageNames : responseLanguageLabels)[activeRun.target_language]
       : language === "en" ? "Language unknown" : "Chưa xác định ngôn ngữ"}
   </p>}
   {!blocking && props.targetHint}
   {(blocking?blocking.id!==active:listStatus==='ready')&&<button ref={startButton} type="button" disabled={!blocking&&!props.project.idea.trim()} onClick={()=>void props.onStart(blocking)}>{draftRunActionLabel(blocking,language)??candidateText("Tạo bản nháp mới")}</button>}
   {typeof list!=='string'&&<div role="alert">
     <p className="error">{problemText(list,language)}</p>
     <button type="button" onClick={retry}>{guideText("Thử tải lại lượt nháp")}</button>
   </div>}
   {!!runs.length&&<label className="draft-run-picker">{candidateText("Lượt tạo đã lưu")}
     <select ref={picker} value={active??''} aria-describedby={activeRun?createdAtId:undefined} onChange={e=>{
       const id=e.target.value;
       void flush.current().then(()=>setActive(id)).catch(e=>setError(problemOf(e)));
     }}>
       {runs.map((run,index)=><option key={run.id} value={run.id}>{candidateText("Nháp")} {runs.length-index} · {runText(statusLabels[run.status])}</option>)}
     </select>
   </label>}
   {activeRun&&<p id={createdAtId} className="draft-run-created-at" role="status">
     {createdDate&&!Number.isNaN(createdDate.getTime())
       ?<>{candidateText("Tạo lúc")} <time dateTime={createdAt}>{formatUiTime(createdDate, language)}</time></>
       :candidateText("Chưa có ngày giờ tạo lượt này.")}
   </p>}
   {error&&<p role="alert" className="error">{problemText(error,language)}</p>}
   {active&&<RunCandidate key={active} {...props} initialRun={activeRun} id={active} onStatus={onStatus} registerFlush={register}/>}
 </section>;
}
type AnchorProps={id?:string;live?:boolean;following?:boolean;pendingTurn?:boolean;outlineRejected?:boolean};
// Progress cards above the reader can change height in the same commit.
class ReaderAnchor extends Component<AnchorProps> {
 private pausedRow:HTMLElement|null=null;
 private watch:ResizeObserver|null=null;
 componentWillUnmount(){this.watch?.disconnect()}
 componentDidMount(){
  if(!this.props.id&&!this.props.live&&!this.props.following)this.pausedRow=document.querySelector('#draft-run .draft-workflow-children [aria-current="step"]');
 }
 private visiblePlanCard(){
  const workflow=document.querySelector('#draft-run .draft-workflow');
  if(!workflow)return null;
  const step=workflow.querySelector<HTMLElement>('[data-workflow-id][aria-current="step"]')?.dataset.workflowId;
  const follow=workflow.querySelector<HTMLElement>('.draft-workflow-follow input:focus');
  // A saved result can arrive between two running steps, while the follow
  // control still has focus but no card has aria-current.
  if(step&&!['analysis','intent','plan','plan_review','outline'].includes(step))return null;
  if(!step&&!follow)return null;
  const top=workflow.querySelector('.draft-workflow-current')?.getBoundingClientRect().bottom??0;
  for(const card of workflow.querySelectorAll<HTMLElement>('.draft-workflow-card')){
   const rect=card.getBoundingClientRect();
   if(rect.height&&rect.top>=Math.max(0,top)&&rect.top<innerHeight)return card;
  }
  return follow;
 }
 private visibleRow(){
  // Keep the row that was visible at pause, even after aria-current moves to a new scene.
  const row=this.pausedRow;
  if(!row?.isConnected)return null;
  const list=row?.parentElement?.getBoundingClientRect();
  const header=document.querySelector('.draft-workflow-current')?.getBoundingClientRect();
  const rect=row.getBoundingClientRect();
  if(!list||!rect.height||rect.top<Math.max(list.top,header?.bottom??0)||rect.top>=Math.min(list.bottom,innerHeight))return null;
  return row;
 }
 getSnapshotBeforeUpdate(){
  const restoreFocus=this.props.pendingTurn||this.props.outlineRejected;
  const follow=restoreFocus?document.querySelector('#draft-run .draft-workflow-follow input:focus'):null;
  const element=this.props.following?null:this.props.id?document.getElementById(this.props.id):this.visibleRow()??this.visiblePlanCard();
  const rect=element?.getBoundingClientRect();
  const anchor=element&&rect&&rect.top<innerHeight&&rect.bottom>0?{element,top:rect.top}:null;
  return {anchor,follow};
 }
 componentDidUpdate(previous:AnchorProps,_state:unknown,snapshot:ReturnType<ReaderAnchor['getSnapshotBeforeUpdate']>){
  const {anchor,follow}=snapshot;
  const rejected=this.props.outlineRejected&&!previous.outlineRejected;
  if((previous.pendingTurn&&!this.props.pendingTurn)||(previous.outlineRejected&&!this.props.outlineRejected)){
   this.watch?.disconnect();this.watch=null;
  }
  let replacement:HTMLInputElement|null=null;
  if(follow&&!follow.isConnected&&document.activeElement===document.body){
   const toggle=document.querySelector<HTMLInputElement>('#draft-run .draft-workflow-toggle input');
   if(toggle){
    toggle.focus({preventScroll:true});
    replacement=toggle;
   }
  }
  // The rejection message above the cards can push a focused read button below the fold.
  const reading=rejected?document.querySelector<HTMLElement>('#draft-run .draft-workflow-card [data-read-target]:focus-visible'):null;
  if(this.pausedRow&&!anchor)this.pausedRow=null;
  const fallback=anchor?.element.isConnected?null:replacement;
  const focus=reading??replacement;
  const target=fallback??anchor?.element;
  if(!target?.isConnected||!target.getClientRects().length){
   if(reading)revealSceneInViewport(reading);
   return;
  }
  const restore=()=>{
   // If no card was visible, keep the replacement control in view while it has focus.
   if(fallback){revealSceneInViewport(fallback);return}
   if(!anchor)return;
   const delta=target.getBoundingClientRect().top-anchor.top;
   if(Math.abs(delta)>=0.5)window.scrollBy({top:delta,behavior:'instant'});
   if(rejected&&focus)revealSceneInViewport(focus);
  };
  restore();
  // The saved plan and its warning can arrive after the follow control disappears.
  // Stop compensating as soon as the reader scrolls away from this position.
  if((this.props.pendingTurn&&!previous.pendingTurn)||rejected){
   const status=target.closest('#draft-run')?.querySelector('.draft-run-status');
   if(!status)return;
   let y=window.scrollY;
   this.watch=new ResizeObserver((_entries,observer)=>{
    if(y!==window.scrollY||!target.getClientRects().length||(focus&&document.activeElement!==focus)){
     observer.disconnect();return;
    }
    restore();
    y=window.scrollY;
   });
   this.watch.observe(status,{box:'border-box'});
  }
 }
 render(){return null}
}

function RunCandidate({id,initialRun,onStatus,onViewedRun,registerFlush,...props}:Props&{id:string;initialRun?:DraftRun;onStatus:(run:DraftRun)=>void}){
  const candidateText = useLabels(candidateCopy);
 const path=runPath(props.project.id,id);
 const [readCandidate]=useState(()=>candidateReader(path));
 const [queue]=useState(()=>new CandidateAutosave(body=>candidateRequest(path+'/candidate','PUT',body),readCandidate));
 const [session,restart]=useState(0),[live,setLive]=useState(true);
 const state=useSyncExternalStore(queue.subscribe,queue.getSnapshot,queue.getSnapshot);
 const language = useUiLanguage(), runText = useLabels(runCopy);
 const sourceText = useLabels(sourceCopy);
 const [run,setRun]=useState<DraftRun|null>(null),[error,setError]=useState<Problem|null>(null),[working,setWorking]=useState(false);
 const [sceneLocked,setSceneLocked]=useState(false);
 const sceneGuard=useRef(false);
 const lockScene=useCallback((value:boolean)=>{sceneGuard.current=value;setSceneLocked(value)},[]);
 const [decision,setDecision]=useState<DraftRun|null>(null);
 const decisionStatus=useRef<HTMLParagraphElement>(null);
 useEffect(()=>{if(decision)decisionStatus.current?.focus()},[decision]);
 const [adopting,setAdopting]=useState(false);
 const followRef=useRef({enabled:true,manual:false}),[follow,setFollow]=useState(followRef.current);
 const changeFollowing=useCallback((enabled:boolean,manual=true)=>{const next=nextDraftFollow(followRef.current,enabled,manual);if(next.enabled===followRef.current.enabled&&next.manual===followRef.current.manual)return;followRef.current=next;setFollow(next)},[]);
 const [cardsPreference,setCards]=useState(false);
 const cards=cardsPreference&&!!run?.workflow_items?.length;
 const [reveals,setReveals]=useState<string[]>([]),[revealHistory]=useState(()=>new WorkflowReveals());
 const [syncError,setSyncError]=useState<string|null>(null);
 const latest=useRef<DraftRun|null>(initialRun?.status==="running"?initialRun:null);
 const lastRead=useRef<string|null>(null),pendingRead=useRef<string|null>(null),restoreRead=useRef<string|null>(null);
 const readTrigger=useRef<HTMLButtonElement|null>(null),readOpener=useRef<string|null>(null);
 const workingNow=useRef(false),lastScene=useRef<string|null>(null);
 const readerKey=`firstframe-draft-read:${id}`,openerKey=`firstframe-draft-read-opener:${id}`;
 function rememberScene(sceneId:string){lastScene.current=sceneId;try{sessionStorage.setItem(`firstframe-draft-scene:${id}`,sceneId)}catch{}}
 const readerSelectId=useId();
 const [selectedTarget,setSelectedTarget]=useState<string|null>(null),[editing,setEditing]=useState(false);
 useEffect(()=>{
  try{
   setCards(sessionStorage.getItem(`firstframe-draft-cards:${id}`)==='1');
   lastRead.current=sessionStorage.getItem(readerKey);
   readOpener.current=sessionStorage.getItem(openerKey);
   lastScene.current=sessionStorage.getItem(`firstframe-draft-scene:${id}`);
  }catch{}
 },[id,readerKey,openerKey]);
 const [wait,setWait]=useState<{offer:DraftRun;deadline:number}|null>(null);
 const [seconds,setSeconds]=useState(0);
 const receive=useCallback((next:DraftRun)=>{
   const before=latest.current,accepted=newerRun(before,next);
   if(before&&before.status!=='running'&&accepted.status==='running')restart(n=>n+1);
   if(props.startedRunId===accepted.id && before?.status==='running' && accepted.status!=='running'){
     const deadline=retryDeadline(before,accepted,Date.now(),Math.random());
     if(deadline && !document.hidden && navigator.onLine){
       setSeconds(Math.ceil((deadline-Date.now())/1000));
       setWait({offer:accepted,deadline});
     }
   }
   latest.current=accepted;setRun(accepted);
 },[props.startedRunId]);
 // The workspace and its completion metric must also wait for the saved final revision.
 useEffect(()=>{
   if(!run||run.status==='ready'&&(state.saved?.revision??-1)<run.candidate_revision)return;
   onStatus(run);onViewedRun?.(run);
 },[run,state.saved?.revision,onStatus,onViewedRun]);
 const focusRead=useCallback((target:string,focus=true)=>{
  const el=document.getElementById(`run-${id}-${target}`);if(!el)return;
  if(el instanceof HTMLDetailsElement)el.open=true;
  if(focus)el.focus({preventScroll:true});
  if(!el.getClientRects().length)return;
  const reader=cards?el.closest<HTMLElement>('.draft-candidate-reader')??el:el;
  if(matchMedia('(max-width: 760px)').matches)revealSceneInViewport(reader,'start');
  else reader.scrollIntoView({block:'start',behavior:'auto'});
 },[id,cards]);
 function readCard(target:string,trigger?:HTMLButtonElement){
  if(target.startsWith('scene:'))rememberScene(target.slice(6));
  if(trigger){
   readTrigger.current=trigger;
   readOpener.current=trigger.dataset.readOpener??null;
  }
  try{
   sessionStorage.setItem(readerKey,target);
   if(readOpener.current)sessionStorage.setItem(openerKey,readOpener.current);
   else sessionStorage.removeItem(openerKey);
  }catch{}
  setEditing(false);
  if(selectedTarget===target)focusRead(target);
  else{pendingRead.current=target;setSelectedTarget(target)}
 }
 useEffect(()=>{if(selectedTarget===pendingRead.current&&selectedTarget){focusRead(selectedTarget);pendingRead.current=null}else if(selectedTarget===restoreRead.current&&selectedTarget){focusRead(selectedTarget,false);restoreRead.current=null}},[selectedTarget,focusRead]);
 const edited=state.local?.project,dirty=queue.dirty;
 const manual=useRef<AbortController|null>(null);
 async function inspect(){
  const signal=manual.current?.signal;
  const r=await runRequest(path,'GET',undefined,signal);
  signal?.throwIfAborted();
  receive(r);
  const c=await readCandidate(signal);
  signal?.throwIfAborted();
  queue.accept(c);
  return latest.current!;
 }
 const [paused,pause]=useState(false);
 const events=live&&process.env.NEXT_PUBLIC_DRAFT_RUN_EVENTS==='true';
 const [canStopHere,setCanStopHere]=useState(false);
 useEffect(()=>{
   if(!props.visible){setCanStopHere(false);return}
   let denied=false;pause(false);
   const poller=new DraftRunPoller({
     readRun:signal=>runRequest(path,'GET',undefined,signal),readCandidate,
     current:()=>latest.current,receive:r=>{receive(r);setCanStopHere(true)},candidateRevision:()=>queue.getSnapshot().saved?.revision??-1,
     accept:queue.accept,onError:setSyncError,denied:e=>{denied=true;setCanStopHere(false);setError(problemOf(e))},
     exhausted:automaticRecovery()?()=>pause(true):undefined,
     listen:events?listenDraft:undefined,
   });
   const reconnect=()=>{if(!denied)restart(n=>n+1)};
   if(automaticRecovery())window.addEventListener("online",reconnect);
   void poller.start();
   return ()=>{window.removeEventListener("online",reconnect);poller.stop()};
 },[path,queue,readCandidate,receive,session,events,props.visible]);
 useEffect(()=>{
   const scope=new AbortController();
   manual.current=scope;
   return ()=>{scope.abort();queue.stop()};
 },[queue]);
 useEffect(()=>{if(run){const changed=revealHistory.update(run,state.saved);setReveals(cards?changed.slice(0,3):[])}},[run,state.saved,revealHistory,cards]);
 useEffect(()=>{if(state.saved&&lastRead.current){const target=lastRead.current;lastRead.current=null;if(cards){restoreRead.current=target;setSelectedTarget(target)}else focusRead(target,false)}},[state.saved,id,cards,focusRead]);
 useEffect(()=>registerFlush(async()=>{
  if(sceneGuard.current)throw new UiError('Pending scene edits',{code:'pending_scene_edit'});
  await queue.flush();
 }),[queue,registerFlush]);
 useEffect(()=>{const warn=(e:BeforeUnloadEvent)=>{if(sceneGuard.current||dirty||state.saving||state.error){e.preventDefault();e.returnValue=''}};window.addEventListener('beforeunload',warn);return()=>window.removeEventListener('beforeunload',warn)},[dirty,state.saving,state.error]);
 async function action(fn:()=>Promise<void>,flush=true){if(workingNow.current)return;workingNow.current=true;setWorking(true);setError(null);try{if(flush)await queue.flush();await fn()}catch(e){setError(problemOf(e))}finally{workingNow.current=false;setWorking(false)}}
 const capabilities=run?runCapabilities(run,state.saved):null;
 const savedDraft=state.saved?.project;
 const currentStep=run&&currentWorkflowItem(run.workflow_items??[]);
 const runningStep=run&&(currentStep?.scene_id?workflowItemLabel(currentStep,state.saved,language):Object.hasOwn(stepLabels,run.step)?runText(stepLabels[run.step as keyof typeof stepLabels]):language==="en"?"Create draft":candidateText("Tạo bản nháp"));
 const needsDecision=run?.status==='needs_input';
 const pending=run?.continue_block_reason==='pending_scene';
 const canResume=!!run&&!pending&&run.continue_block_reason!=='pending_discarded'&&['partial','failed','interrupted'].includes(run.status);
 const savedParts=[
  savedDraft?.analysis&&candidateText("Làm rõ"),
  savedDraft?.draft&&'Story plan',
  savedDraft?.scene_outline?.scenes.length&&candidateText("Dàn cảnh"),
  run&&run.completed_scenes>0&&candidateText("{0}/{1} cảnh đã viết", run.completed_scenes, run.total_scenes||'…'),
 ].filter(Boolean);
 const decisionId=`run-${id}-decisions`;
 function openDecisions(){
  const decisions=document.getElementById(decisionId);
  const target=decisions?.querySelector('textarea')??decisions;
  target?.scrollIntoView({block:'center',behavior:'auto'});
  target?.focus({preventScroll:true});
 }
 const editable=!!capabilities?.canEdit&&(!cards||editing);
 const show=(target:string)=>!cards||selectedTarget===target;
 const showScript=!cards||selectedTarget==='script'||!!selectedTarget?.startsWith('scene:');
 async function continueRun(auto?:{offer:DraftRun;signal:AbortSignal}){
   await action(async()=>{
     const fresh=await inspect();
     const saved=queue.getSnapshot().saved;
     const body=auto?automaticBody(auto.offer,fresh,saved):continuationBody(fresh,saved,run);
     if(!body || (auto && (auto.signal.aborted||document.hidden||!navigator.onLine||queue.dirty
       ||queue.getSnapshot().saving||queue.getSnapshot().error||sceneGuard.current)))return;
     try{
       const next=await runRequest(path+'/continue','POST',body);
       receive(next);
       if(fresh.status==='needs_input'&&next.status==='running'&&!followRef.current.manual)changeFollowing(true,false);
     }catch(e){
       // A lost acknowledgement might already have launched the worker. Reconcile by GET only.
       if(auto && !auto.signal.aborted)await inspect().catch(()=>{});
       throw e;
     }
   },!auto);
 }
 const retryNow=useEffectEvent(async(offer:DraftRun,signal:AbortSignal)=>{
   if(!workingNow.current&&!queue.dirty&&!state.saving&&!sceneGuard.current&&!signal.aborted)
     await continueRun({offer,signal});
 });
 const waiting=wait && run && props.visible && props.startedRunId===id && !editing && !dirty
   && !state.saving && !state.error && !error && !syncError && !sceneLocked && !paused
   && run.auto_continue_at===wait.offer.auto_continue_at && run.can_continue && !run.cancel_requested
   && run.candidate_revision===wait.offer.candidate_revision && run.status===wait.offer.status;
 useEffect(()=>{
   if(!wait)return;
   if(!waiting||document.hidden||!navigator.onLine){setWait(null);return}
   const scope=new AbortController();
   const skip=()=>{scope.abort();setWait(null)};
   const timer=window.setInterval(()=>{
     const left=Math.ceil((wait.deadline-Date.now())/1000);
     if(left>0 && left<=95){setSeconds(left);return}
     clearInterval(timer);
     if(left!==0||document.hidden||!navigator.onLine){skip();return}
     void retryNow(wait.offer,scope.signal).finally(skip);
   },500);
   document.addEventListener('visibilitychange',skip);
   window.addEventListener('offline',skip);
   return ()=>{
     clearInterval(timer);scope.abort();
     document.removeEventListener('visibilitychange',skip);
     window.removeEventListener('offline',skip);
   };
 },[wait,waiting]);
 const [stop,setStop]=useState<"sent"|"lost"|null>(null);
 const cancelRun=()=>action(async()=>{
   if(pending&&!window.confirm(language==='en'?'End this run and discard the pending scene?':'Kết thúc lượt này và bỏ cảnh chờ?'))return;
   const next=await runRequest(path+'/cancel','POST');
   if(next.id!==id||next.project_id!==props.project.id)throw new Error();
   receive(next);
 });
 const adoptRun=(sceneId?:string|null)=>action(async()=>{setAdopting(true);try{const c=queue.getSnapshot().saved;const fresh=await runRequest(path);receive(fresh);if(!c||c.revision!==fresh.candidate_revision||!runCapabilities(fresh,c).canAdopt)throw new UiError('Bản nháp đã đổi hoặc chưa thể nhận. Hãy kiểm tra và đọc lại bản đã lưu.', {code:'candidate_changed'});await props.onAdopt(fresh,c.revision,sceneId??lastScene.current);const checked=await inspect();if(checked.adopted_revision===null)throw new UiError('Chưa xác nhận nhận bản nháp. Phần đang sửa vẫn được giữ.', {code:'candidate_unconfirmed'});setEditing(false)}finally{setAdopting(false)}});
 const readerScene=sceneAfterAdoption(state.saved?.project.screenplay,selectedTarget?.startsWith('scene:')?selectedTarget.slice(6):lastScene.current);
 const readerOptions=[...(edited?.analysis?[{value:'understanding',label:candidateText("Ý tưởng và ý đồ đã lưu")}]:[]),...(state.saved?.plan_review?[{value:'plan-review',label:candidateText("Góp ý Story plan")}]:[]),...(edited?.draft?[{value:'plan',label:'Story plan'}]:[]),...(edited?.scene_outline?.scenes.length?[{value:'outline',label:candidateText("Dàn cảnh")}]:[]),...(edited?.screenplay?[{value:'script',label:candidateText("Toàn bộ kịch bản")},...edited.screenplay.scenes.map((scene,index)=>({value:`scene:${scene.id}`,label:candidateText("Cảnh {0} · {1}", index+1, scene.heading||candidateText("Cảnh chưa đặt tên"))}))]:[]),...(edited?.screenplay_reviews?.length?[{value:'reviews',label:candidateText("Góp ý kịch bản")}]:[])];
 const adoptLabel=adopting?candidateText("Đang nhận toàn bộ nháp…"):candidateText("Nhận toàn bộ nháp ({0} cảnh)", state.saved?.project.screenplay?.scenes.length??0);
 function adoptionChoice(sceneId?:string){
  if(!run||!capabilities?.canAdopt||!savedDraft)return null;
  const workingScript=props.project.screenplay;
  const workingPlan=props.project.draft;
  const workingTitle=workingScript?.source_outline.source.draft.title||workingPlan?.title;
  const destination=savedDraft.screenplay?.scenes.find(scene=>scene.id===sceneId);
  return <div className="draft-adoption" role="group" aria-label={candidateText("Chọn nhận bản nháp")}>
    <div className="draft-adoption-versions">
      <div><strong>{candidateText("Bản nháp Firstframe")}</strong>
        <p>{savedDraft.draft?.title||savedDraft.title}</p>
        <p>{candidateText("Đã viết")} {run.completed_scenes}/{run.total_scenes||'…'} {candidateText("cảnh")}</p>
      </div>
      <div><strong>{candidateText("Bản đang viết")}</strong>
        {workingTitle&&<p>{workingTitle}</p>}
        <p>{workingScript?candidateText("Phiên bản {0} · {1} cảnh", workingScript.version, workingScript.scenes.length)
          :workingPlan?candidateText("Đã có Story plan"):candidateText("Chưa có kịch bản đang viết")}</p>
      </div>
    </div>
    <p className="storage-note">{workingPlan||workingScript||props.project.scene_outline
      ?candidateText("Khi nhận, bản nháp Firstframe trở thành bản đang viết. Bản trước đó được giữ trong Bản đã lưu.")
      :candidateText("Nội dung nháp sẽ trở thành bản đang viết trong Workspace.")}</p>
    {destination?.heading&&<p className="storage-note">{candidateText("Sau khi nhận, bạn sẽ mở cảnh “")}{destination.heading}”.</p>}
    <button type="button" disabled={working||state.saving||!!state.error} onClick={()=>void adoptRun(sceneId)}>{adoptLabel}</button>
  </div>;
 }
 const closeReader=()=>action(async()=>{
  setSelectedTarget(null);
  setEditing(false);
  const openers=Array.from(document.querySelectorAll<HTMLButtonElement>('#draft-run [data-read-opener]'));
  const button=readTrigger.current?.isConnected?readTrigger.current
   :openers.find(node=>node.dataset.readOpener===readOpener.current)
     ??openers.find(node=>node.dataset.readTarget===selectedTarget);
  readTrigger.current=null;
  readOpener.current=null;
  try{sessionStorage.removeItem(readerKey);sessionStorage.removeItem(openerKey)}catch{}
  const details=button?.closest('details');
  if(details)details.open=true;
  button?.focus();
  button?.scrollIntoView({block:'nearest',behavior:'auto'});
 });
 const warning=runEvidence(run,state.saved,language);
 const saveStatus=state.saving?candidateText("Đang lưu bản nháp riêng…"):state.error?candidateText("Chưa xác nhận lưu bản nháp riêng")
   :dirty?candidateText("Chờ tự lưu bản nháp riêng"):candidateText("Bản nháp riêng đã lưu");
 const shared=enabledFor("draft") && run?.adopted_revision===null && (run.status==="running" || stop) && props.stopHost;
 const cancelButton=(!waiting||working)&&canStopHere&&!shared&&run&&capabilities?.canCancel&&<button type="button" className="secondary" disabled={working||sceneLocked} onClick={()=>void cancelRun()}>{run.status==='running'?candidateText("Hủy các bước tiếp theo"):candidateText("Kết thúc lượt này")}</button>;
 const controls=run&&<div className="draft-run-actions">
  {run.status!=='running'&&run.status!=='needs_input'&&cancelButton}
  {adoptionChoice()}
  {run.cancel_requested&&<p>{run.status==='running'?candidateText("Đang dừng sau bước hiện tại; lần gọi đã gửi có thể vẫn trả kết quả."):candidateText("Lượt này đã được kết thúc. Phần đã lưu vẫn đọc được.")}</p>}
  {run.adopted_revision!==null&&<p>{candidateText("Đã nhận vào không gian viết. Các sửa tiếp theo lưu tại bản đang viết.")}</p>}
 </div>;
 const clarification=run?.status==='needs_input'&&edited?.analysis&&<ClarificationConversation idPrefix={`run-${id}-`} creatingScreenplay thinking={working} summary={edited.analysis.summary} questions={edited.analysis.missing_information} answers={edited.answers}
  onEditBrief={()=>void action(async()=>{receive(await runRequest(path+'/cancel','POST'));const input=document.getElementById('idea');revealWorkspaceTarget(input);input?.focus();input?.scrollIntoView({block:'center'})})}
  aiSuggestions={edited.analysis.ai_suggestions} idea={edited.idea} constraints={edited.constraints}
  onChange={(i,v)=>queue.edit({...edited,answers:edited.answers.map((a,j)=>j===i?v:a)})}
  confirmLabel={cards&&!follow.manual?candidateText("Tiếp tục và theo dõi"):undefined}
  onConfirm={capabilities?.canContinue&&!state.error?()=>void continueRun():undefined}/>;
 const intentActions=needsDecision&&<div id={decisionId} tabIndex={-1} className="draft-workflow-decisions">{clarification}{!edited?.analysis&&<p>{candidateText("Đang tải câu hỏi đã lưu…")}</p>}{capabilities?.continueReason&&<p>{continueMessage(run,language,capabilities.continueReason)}</p>}{cancelButton}</div>;
 function cardActions(item:WorkflowItem){
  if(item.kind==='intent'&&run?.status==='needs_input')return intentActions;
  if([item.id,...item.children.map(child=>child.id)].includes(run?.workflow_items?.find(i=>i.status==='running')?.id??''))return <div className="draft-workflow-decisions">{cancelButton}{run?.cancel_requested&&<p>{candidateText("Đang dừng sau bước hiện tại; kết quả đã gửi vẫn có thể được giữ.")}</p>}</div>;
  if(item.kind==='draft'&&run?.status!=='running'&&run?.status!=='needs_input')return controls;
  return null;
 }
 return <div onFocusCapture={e=>{const scene=(e.target as HTMLElement).closest<HTMLElement>('[data-candidate-scene]')?.dataset.candidateScene;if(scene)rememberScene(scene)}} onPointerDownCapture={()=>{lastRead.current=null;restoreRead.current=null}} onKeyDownCapture={()=>{lastRead.current=null;restoreRead.current=null}} onCompositionStartCapture={()=>queue.composition(true)} onCompositionEndCapture={()=>queue.composition(false)}>
   {paused&&<p role="status">{runText("Chưa cập nhật được tiến độ.")} {!run&&<button type="button" className="secondary" onClick={()=>restart(n=>n+1)}>{candidateText("Kiểm tra tiến độ")}</button>}</p>}
   {!paused&&syncError&&<p role="status" className="draft-workflow-network">{candidateText("Chưa cập nhật được tiến độ. Bản đã tải vẫn được giữ; FirstFrame sẽ tự thử kết nối lại.")} {syncError}</p>}
   {!run&&!syncError&&!error&&<div role="status"><p>{candidateText("Đang tải lượt tạo đã lưu…")}</p><WorkflowSkeleton/></div>}
   {run&&<>
     {props.visible&&canStopHere&&shared&&createPortal(<StopControl control={{kind:"draft",
       phase:run.status==="cancelled"?"cancelled":run.status==="ready"?"completed":run.status!=="running"?"failed"
         :run.cancel_requested?"stopping":stop==="lost"?"lost":stop?"stopping":"running",
       activate:()=>{
         if (workingNow.current) return;
         if (run.status!=="running") { setStop(null); return; }
         if (!capabilities?.canCancel) return;
         if (stop==="lost") { void action(async()=>{await inspect();setStop(null)}); return; }
         if (stop) return;
         setStop("sent");
         void cancelRun().then(()=>{if(!latest.current?.cancel_requested)setStop("lost")});
       },
     }} />,shared)}
     <section className="draft-run-status" aria-label={candidateText("Tiến độ lượt tạo")}>
       <div className="draft-run-status-row">
         <div role="status">
           <p><strong>{needsDecision?candidateText("Chờ bạn xem câu hỏi làm rõ")
             :run.status==='running'&&!run.cancel_requested?candidateText("Đang chạy · {0}", runningStep)
             :draftRunSummary(run,state.saved,language)}</strong></p>
           <p className="storage-note">{savedParts.length?candidateText("Đã lưu trong lượt này · {0}", savedParts.join(' · '))
             :savedDraft?candidateText("Chưa có phần nào được lưu trong lượt này."):candidateText("Đang tải phần đã lưu…")}</p>
         </div>
         {needsDecision&&<button type="button" aria-controls={decisionId} disabled={!edited?.analysis||working}
           onClick={openDecisions}>{candidateText("Tiếp tục làm rõ")}</button>}
         {!waiting&&canResume&&!repairStopped(run)&&!['outline_rejected','pending_turn','call_limit','unknown_result','generated_language_mismatch','author_intent_conflict'].includes(run.continue_block_reason??'')&&<button type="button" disabled={working||!capabilities?.canContinue||!!state.error}
           onClick={()=>void continueRun()}>{run.provider_rejection?candidateText("Thử lại bước bị từ chối")
             :run.continue_block_reason?candidateText("Tiếp tục"):candidateText("Tiếp tục bước chưa gửi")}</button>}
       </div>
       {warning&&<p className="form-message" data-writing-warning="" role="status">{warning}</p>}
       {waiting&&!working&&<DraftRetryNotice run={run} seconds={seconds} skip={()=>setWait(null)}
         stop={()=>{setWait(null);void cancelRun()}}/>}
       {!waiting&&run.error&&!repairStopped(run)&&<p role="alert" className="error">{runFailure(run,language)}</p>}
       {!waiting&&run.provider_rejection&&capabilities?.canContinue&&<p className="storage-note">
         {run.provider_rejection==='rate_limited'?candidateText("Chờ hạn mức được cấp lại."):candidateText("Chờ dịch vụ sẵn sàng.")} {candidateText("FirstFrame chỉ thử lại khi bạn chọn, mỗi lần đều tính vào giới hạn của lượt này.")}
       </p>}
       {canResume&&capabilities?.continueReason&&<p className="storage-note">{continueMessage(run,language,capabilities.continueReason)}</p>}
       {run.total_scenes>0&&<progress aria-label={candidateText("Số cảnh đã lưu")} max={run.total_scenes} value={run.completed_scenes}/>}
     </section>
     {["cancelled","failed","partial","interrupted"].includes(run.status)&&run.adopted_revision===null&&
       <ContinueWriting target={writingTarget(props.project,"draft",false)} separateDraft
         unknown={run.continue_block_reason==="unknown_result"}
         disabled={working||sceneLocked||state.saving||!!state.error||dirty}
         onContinue={()=>{
           if(workingNow.current||sceneGuard.current||queue.dirty)return;
           setWait(null);
           props.onContinueWriting();
         }}/>}
     {pending&&<PendingScene run={run} disabled={working} lock={lockScene} readCandidate={()=>readCandidate(manual.current?.signal)} refresh={inspect} update={(next,saved)=>{queue.accept(saved);receive(next)}} finish={next=>{
       receive(next);setDecision(next);void action(async()=>{await inspect()});
     }}/>}
     {decision&&run.status==='partial'&&run.candidate_revision===decision.candidate_revision&&
       <p ref={decisionStatus} tabIndex={-1} role="status">{run.continue_block_reason==='pending_discarded'
         ?(language==='en'?'You can end this run.':'Bạn có thể kết thúc lượt này.')
         :(language==='en'?'Scene added to the separate draft. Your working draft is unchanged.':'Đã dùng cảnh trong bản nháp riêng. Bản đang viết vẫn giữ nguyên.')}</p>}
     <label className="draft-workflow-toggle"><input type="checkbox" disabled={!run.workflow_items?.length} checked={cards} onChange={e=>{setReveals([]);setCards(e.target.checked);try{sessionStorage.setItem(`firstframe-draft-cards:${id}`,e.target.checked?'1':'0')}catch{}}}/>{candidateText("Xem thử tiến độ dạng card")}</label>
     {cards&&<DraftWorkflow run={run} candidate={state.saved} following={follow.enabled} onFollowingChange={changeFollowing} onToggleLive={setLive} reading={!!selectedTarget} reveals={reveals} actions={cardActions} onRead={(target,trigger)=>void action(async()=>{readCard(target,trigger)})}/>}
     {run.revision_instructions&&<p className="preserve-lines">{candidateText("Yêu cầu thay đổi cấu trúc:")} {run.revision_instructions} · {run.affected_scene_ids?.length??0} {candidateText("cảnh nguồn có thể bị ảnh hưởng. Bản đang viết được giữ nguyên cho đến khi bạn nhận bản nháp mới.")}</p>}
     <p>{candidateText("Tiến độ được giữ trên máy chủ. Mở lại trang không gọi Firstframe lần nữa.")}</p>
     {run.review_error&&<p className="form-message preserve-lines">{runFailure(run,language,true)}</p>}
     {run.adopted_revision===null&&run.source_revision!==props.project.revision&&<p className="storage-note">{candidateText("Bản nguồn đã thay đổi từ khi khởi động. Khi nhận, hệ thống sẽ đối chiếu lại nội dung; phần bản nháp riêng vẫn giữ.")}</p>}
     <button type="button" className="secondary" disabled={working||sceneLocked} onClick={()=>paused?restart(n=>n+1):void action(async()=>{await inspect()})}>{candidateText("Kiểm tra tiến độ")}</button>
     {!cards&&<>{controls}{run.status==='running'&&cancelButton}</>}
   </>}
   {error&&<p role="alert" className="error">{problemText(error,language)}</p>}
   {state.local&&!pending&&!(cards&&selectedTarget)&&<p role="status">{saveStatus}</p>}
   {state.error&&<div role="alert"><p>{problemText(state.error,language)}</p><button type="button" onClick={()=>void queue.flush(true).catch(e=>setError(problemOf(e)))}>{candidateText("Thử lưu lại bản nháp")}</button><button type="button" disabled={state.saving} onClick={()=>{if(window.confirm(candidateText("Mở lại sẽ bỏ phần candidate chưa xác nhận lưu. Hãy tải bản sao trước nếu cần giữ.")))void queue.reopen().then(()=>setError(null)).catch(e=>setError(problemOf(e)))}}>{candidateText("Mở lại bản nháp đã lưu")}</button><button type="button" onClick={()=>{const blob=new Blob([JSON.stringify(state.local,null,2)],{type:'application/json'});const url=URL.createObjectURL(blob);const a=document.createElement('a');a.href=url;a.download=`draft-${id}.json`;a.click();URL.revokeObjectURL(url)}}>{candidateText("Tải bản sao bản nháp")}</button></div>}
   {!cards&&intentActions}
   {cards&&!selectedTarget&&!editing&&<ReaderAnchor key={follow.enabled?'following':live?'live':'paused'}
     live={live} following={follow.enabled} pendingTurn={run.continue_block_reason==='pending_turn'}
     outlineRejected={run.error_code==='outline_rejected'||run.continue_block_reason==='outline_rejected'}/>}
   {cards&&selectedTarget&&!follow.enabled&&!editing&&<ReaderAnchor key={selectedTarget} id={`run-${id}-${selectedTarget}`}/>}
   <div className={cards?'draft-candidate-reader':undefined} role={cards?'region':undefined} aria-label={cards?candidateText("Đọc và sửa bản nháp"):undefined} hidden={cards&&!selectedTarget}>
   {cards&&selectedTarget&&<header className="draft-candidate-reader-header" aria-busy={adopting}>
     <h3>{run?draftReaderHeading(run,state.saved,selectedTarget,editing,language):candidateText("Bản nháp đang xem")}</h3>
     {state.local&&<p role="status">{saveStatus}</p>}
     {adopting&&<p role="status">{candidateText("Đang nhận toàn bộ nháp…")}</p>}
     <div className="draft-reader-picker">
       <label htmlFor={readerSelectId}>{candidateText("Phần cần xem hoặc sửa")}</label>
       <select id={readerSelectId} value={selectedTarget} disabled={working||state.saving} onChange={event=>{
         const target=event.target.value;
         void action(async()=>readCard(target));
       }}>
         {readerOptions.map(option=><option key={option.value} value={option.value}>{option.label}</option>)}
       </select>
     </div>
     <div className="draft-run-actions">
       <button type="button" className="secondary" disabled={working} onClick={()=>void closeReader()}>{candidateText("Quay lại card")}</button>
       {capabilities?.canEdit&&(selectedTarget==='plan'||showScript)&&<button type="button" disabled={working||!!state.error} onClick={()=>{
         if(editing)void action(async()=>setEditing(false));else setEditing(true);
       }}>{editing?candidateText("Lưu và đọc lại"):candidateText("Chỉnh bản nháp")}</button>}
     </div>
   </header>}
   {edited?.analysis&&<details hidden={!show('understanding')} open={cards?true:undefined} id={`run-${id}-understanding`} tabIndex={-1}><summary>{candidateText("Điều đã hiểu và ý đồ đã lưu")}</summary><p>{edited.analysis.summary}</p><p>{edited.constraints.join(' · ')}</p></details>}
   {!!state.saved?.plan_review&&<details hidden={!show('plan-review')} open={cards?true:undefined} id={`run-${id}-plan-review`} tabIndex={-1}><summary>{candidateText("Góp ý story plan đã lưu")}</summary><p>{candidateText("Góp ý thuộc nguồn lúc tạo story plan; chỉ dùng tham khảo nếu bạn đã sửa bản.")}</p>{typeof state.saved.plan_review==='object'&&state.saved.plan_review!==null&&'findings' in state.saved.plan_review&&Array.isArray(state.saved.plan_review.findings)&&state.saved.plan_review.findings.map((f:unknown,i:number)=>f&&typeof f==='object'&&'message' in f&&typeof f.message==='string'?<p key={i}>{f.message}</p>:null)}</details>}
   {edited?.draft&&<details hidden={!show('plan')} open={cards?true:undefined} id={`run-${id}-plan`} tabIndex={-1}><summary>Story plan · {edited.draft.title}</summary>{cards&&editable?<div className="draft-plan-fields"><label>{candidateText("Tên story plan")}<input disabled={working} maxLength={200} value={edited.draft.title} onChange={e=>queue.edit({...edited,draft:{...edited.draft!,title:e.target.value}})}/></label><label>{candidateText("Tóm tắt story plan")}<textarea disabled={working} rows={3} maxLength={2000} value={edited.draft.logline} onChange={e=>queue.edit({...edited,draft:{...edited.draft!,logline:e.target.value}})}/></label>{edited.draft.sections.map((section,i)=><label key={i}>{section.title}<textarea disabled={working} rows={4} maxLength={10000} value={section.content} onChange={e=>queue.edit({...edited,draft:{...edited.draft!,sections:edited.draft!.sections.map((s,j)=>j===i?{...s,content:e.target.value}:s)}})}/></label>)}</div>:<><p className="preserve-lines">{edited.draft.logline}</p>{edited.draft.sections.map((s,i)=><p key={i} className="preserve-lines"><strong>{s.title}</strong><br/>{s.content}</p>)}</>}</details>}
   {!!edited?.scene_outline?.scenes.length&&<details hidden={!show('outline')} open={cards?true:undefined} id={`run-${id}-outline`} tabIndex={-1}><summary>{candidateText("Dàn cảnh ·")} {edited.scene_outline.scenes.length} {candidateText("cảnh")}</summary><ol>{edited.scene_outline.scenes.map(s=><li key={s.id}><strong>{s.title}</strong><p className="preserve-lines">{s.action}</p></li>)}</ol></details>}
   {edited?.screenplay&&<div className="candidate-scenes" hidden={!showScript} id={`run-${id}-script`} tabIndex={-1}><h3>{cards?candidateText("Nội dung kịch bản"):run?draftReaderHeading(run,state.saved):candidateText("Kịch bản nháp")}</h3>{edited.screenplay.scenes.map((scene,index)=><section key={scene.id} hidden={cards&&selectedTarget!=='script'&&selectedTarget!==`scene:${scene.id}`} id={`run-${id}-scene:${scene.id}`} tabIndex={-1} className="candidate-scene" data-candidate-scene={scene.id}>
     {editable?<><h4 className="script-heading">{index+1}. {scene.heading}</h4>
       {scene.blocks.map((block,blockIndex)=><div key={block.id}>
         {block.speaker&&<strong className="script-speaker">{block.speaker}</strong>}
         <label>{candidateText("Cảnh")} {index+1} · {block.kind==='dialogue'?candidateText("Lời thoại"):candidateText("Hành động")} {candidateText("· đoạn")} {blockIndex+1}<small className="candidate-origin">{sourceText(provenanceLabel(edited.screenplay?.provenance?.[`block:${block.id}:text`]))}</small><textarea className="script-copy-input" disabled={working} rows={3} maxLength={10000} value={block.text} onChange={e=>queue.edit({...edited,screenplay:{...edited.screenplay!,scenes:edited.screenplay!.scenes.map(s=>s.id===scene.id?{...s,blocks:s.blocks.map(b=>b.id===block.id?{...b,text:e.target.value}:b)}:s)}})}/></label>
       </div>)}
     </>:<ScreenplaySceneText scene={scene} number={index+1}/>}
     {!scene.blocks.length&&<p>{candidateText("Chưa có nội dung cảnh này.")}</p>}
   </section>)}</div>}
   {!!edited?.screenplay_reviews?.length&&<details hidden={!show('reviews')} open={cards?true:undefined} id={`run-${id}-reviews`} tabIndex={-1}><summary>{candidateText("Góp ý của Firstframe · để bạn cân nhắc")}</summary>{edited.screenplay_reviews.map(r=><div key={r.id}><p className="storage-note">{edited.screenplay&&sameReviewScript(edited.screenplay,r.source_screenplay)&&JSON.stringify(edited.draft)===JSON.stringify(r.source_screenplay.source_outline.source.draft)?candidateText("Góp ý đọc bản này. Bạn tự cân nhắc."):candidateText("Góp ý thuộc bản trước khi sửa; chỉ dùng tham khảo.")}</p>{r.notes.map(n=><div key={n.id}><p>{n.observation} {n.suggestion}</p>{n.evidence.map((e,i)=><blockquote lang="" key={i}>{e.quote}</blockquote>)}</div>)}<details><summary>{candidateText("Đọc bản nguồn của góp ý")}</summary>{r.source_screenplay.scenes.filter(scene=>scene.id===r.target_scene_id).map(scene=><section key={scene.id}><h4>{scene.heading}</h4>{scene.blocks.map(block=><p className="preserve-lines" key={block.id}>{block.speaker&&<strong>{block.speaker}<br/></strong>}{block.text}</p>)}</section>)}</details></div>)}</details>}
   {cards&&selectedTarget&&readerScene&&adoptionChoice(readerScene.sceneId)}
   </div>
 </div>;
}

export function DraftRetryNotice({run,seconds,skip,stop}:{
  run:DraftRun; seconds:number; skip:()=>void; stop:()=>void;
}) {
  const english = useUiLanguage() === "en";
  const text = useLabels(runCopy);
  const step = run.step === "write"
    ? (english ? "Write scene " : "Viết cảnh ") + (run.completed_scenes + 1)
    : text(stepLabels[run.step as keyof typeof stepLabels]);
  return <div className="storage-note">
    <p role="status">{english ? "AI is busy. FirstFrame will retry once." : "AI đang bận. FirstFrame sẽ thử lại một lần."}</p>
    <p role="timer">{step} · {english
      ? `Retrying in ${seconds} second${seconds === 1 ? "" : "s"}`
      : `Thử lại sau ${seconds} giây`}</p>
    <div className="draft-run-actions">
      <button type="button" className="secondary" onClick={skip}>{english ? "Skip retry" : "Bỏ qua lần thử lại"}</button>
      <button type="button" className="secondary" onClick={stop}>{english ? "Stop drafting" : "Dừng tạo kịch bản"}</button>
    </div>
  </div>;
}
