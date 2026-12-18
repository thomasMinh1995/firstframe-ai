"use client";
import {useEffect,useLayoutEffect,useState,useId,useRef} from 'react';
import {createPortal} from 'react-dom';
import type {Project} from './projectsApi';
import type {DraftRun} from './draftRunsApi';
import type {TourStep} from './onboardingState';
import {useUiLanguage} from './UiLanguage';
import {progressCopy,type OperationKind,type OperationStep} from './progressState';
import {openWorkspaceTarget,revealWorkspaceTarget} from './WorkspaceStage';
import {workspaceGroup,workspaceJourney,workspaceNextStep,workspaceToolSteps,workspaceStepLabels,toolOperations,type WorkspaceTool,type WorkspaceToolSelection} from './workspaceToolState';
import './workspaceTools.css';

const changedClarificationLabel='Nguồn đã thay đổi · cần làm rõ lại';

export function useWorkspaceStage(projectId?:string) {
  const [stage,setStage]=useState('workspace-idea');
  useLayoutEffect(()=>{
    const workspace=document.querySelector<HTMLElement>('[data-desktop-stage]');
    setStage(workspace?.dataset.desktopStage??'workspace-idea');
    const change=(e:Event)=>setStage((e as CustomEvent<string>).detail);
    workspace?.addEventListener('workspace-stage-change',change);
    return()=>workspace?.removeEventListener('workspace-stage-change',change);
  },[projectId]);
  return stage;
}
function useWorkspaceWideLayout() {
  const [wideLayout,setWideLayout]=useState(false);
  useEffect(()=>{
    const narrow=window.matchMedia('(max-width: 760px)');
    const update=()=>setWideLayout(!narrow.matches);
    update();
    narrow.addEventListener('change',update);
    return()=>narrow.removeEventListener('change',update);
  },[]);
  return wideLayout;
}
export function WorkspaceNavigation({project,tourStep,draftRun,briefChanged,mobileHost}: {
  project:Project|null;draftRun?:DraftRun|null;tourStep?:TourStep;briefChanged:boolean;mobileHost:HTMLDivElement|null;
}) {
  const stage=useWorkspaceStage(project?.id);
  const [expanded,setExpanded]=useState(false);
  const toggleRef=useRef<HTMLButtonElement>(null);
  const menuId=useId();
  const wideLayout=useWorkspaceWideLayout();
  useEffect(()=>{
    setExpanded(false);
    const workspace=document.querySelector<HTMLElement>('[data-desktop-stage]');
    const remember=(e:Event)=>{try{sessionStorage.setItem(`firstframe-stage:${project?.id}`,(e as CustomEvent<string>).detail)}catch{}};
    workspace?.addEventListener('workspace-stage-change',remember);
    let previous:string|null=null;
    try{previous=sessionStorage.getItem(`firstframe-stage:${project?.id}`)}catch{}
    revealWorkspaceTarget(document.getElementById(previous??'workspace-idea')??document.getElementById('workspace-idea'));
    return()=>workspace?.removeEventListener('workspace-stage-change',remember);
  },[project?.id]);
  const shown=tourStep&&['idea','choices','draft','outline','script'].includes(tourStep)?`workspace-${tourStep}`:stage;
  const hasPrivateDraft=!!draftRun&&draftRun.project_id===project?.id&&draftRun.adopted_revision===null&&draftRun.completed_scenes>0;
  const finishHint=hasPrivateDraft?(project?.screenplay?'Bản đang lưu · Nháp mới chưa nhận':'Chưa nhận nháp vào workspace'):null;
  const items=workspaceJourney(project,briefChanged);
  const historyLabel='Các phiên bản đã giữ';
  const draftRunLabel='Tiến độ bản nháp';
  const currentLabel=items.find(item=>item.id===shown)?.label
    ??(shown==='draft-run'?draftRunLabel:shown==='workspace-history'?historyLabel:items[0].label);
  function navigate(id:string,trigger:HTMLButtonElement) {
    if (!expanded) {
      openWorkspaceTarget(id,trigger);
      return;
    }
    setExpanded(false);
    // Measure the target after the mobile list has collapsed.
    requestAnimationFrame(()=>openWorkspaceTarget(id,toggleRef.current));
  }
  const rail=<aside className="workspace-rail" onKeyDown={event=>{
    if(wideLayout||!expanded)return;
    if(event.key==="Tab"){
      const rail=event.currentTarget;
      // Check after the browser has moved focus in its normal Tab order.
      requestAnimationFrame(()=>{
        if(!rail.contains(document.activeElement))setExpanded(false);
      });
      return;
    }
    if(event.key!=="Escape")return;
    event.preventDefault();
    event.stopPropagation();
    setExpanded(false);
    toggleRef.current?.focus({preventScroll:true});
  }}>
    <p className="eyebrow">Câu chuyện của bạn</p>
    <button ref={toggleRef} type="button" className="secondary workspace-mobile-toggle" aria-expanded={expanded} aria-controls={menuId} onClick={()=>setExpanded(!expanded)}>
      <strong>{currentLabel}</strong><span>Đổi bước <span aria-hidden="true">{expanded?'▴':'▾'}</span></span>
    </button>
    <div id={menuId} className="workspace-navigation-menu" data-expanded={expanded}>
      <nav className="workspace-stage-nav" aria-label="Hành trình câu chuyện">
        {items.map((item,i)=>
          <button key={item.id} type="button" disabled={!item.available} aria-controls={item.id}
            aria-current={shown===item.id&&(item.available||tourStep==='script')?'step':undefined} onClick={event=>navigate(item.id,event.currentTarget)}>
            <span className="workspace-stage-number" aria-hidden="true">{String(i+1).padStart(2,'0')}</span>
            <span>{item.label}<small>{item.id==='workspace-choices'&&project?.analysis&&briefChanged?changedClarificationLabel:item.id==='workspace-export'&&finishHint?finishHint:!item.available?(item.id==='workspace-export'?'Chưa có kịch bản':'Chưa có nội dung'):shown===item.id?'Đang làm việc':'Xem lại'}</small></span>
          </button>
        )}
      </nav>
      <button type="button" className="secondary workspace-run-link" disabled={!project} onClick={event=>navigate('draft-run',event.currentTarget)}>Tùy chọn: tạo nháp tự động</button>
      <button type="button" className="secondary workspace-run-link" disabled={!project} onClick={event=>navigate('workspace-history',event.currentTarget)}>{historyLabel}</button>
    </div>
  </aside>;
  return !wideLayout&&mobileHost ? createPortal(rail,mobileHost) : rail;
}

type Tool={id:WorkspaceTool;label:string;target:string;available:boolean};
type NavigationRun=DraftRun&{workflow_items?:{id:string;kind:string;status:string;children:{id:string;kind:string;status:string}[]}[]};
export function WorkspaceTools({project,saved,dirty,busy,hasSaveError,run,steps,timing,briefChanged,storyPlanProgressHost,secondaryToolsHost}: {
  project:Project;saved:Project;dirty:boolean;busy:boolean;hasSaveError:boolean;run:NavigationRun|null;steps:OperationStep[];
  timing:{kind:OperationKind;finishedAt:number|null;failed:boolean}|null;briefChanged:boolean;storyPlanProgressHost:HTMLDivElement|null;secondaryToolsHost:HTMLDivElement|null;
}) {
  const stage=useWorkspaceStage(project.id),group=workspaceGroup(stage),selectId=useId();
  const [selected,setSelected]=useState<{stage:string;tool:WorkspaceTool}|null>(null);
  const wideLayout=useWorkspaceWideLayout();
  const tools:Tool[]=group==='idea'?[
    {id:'moment',label:workspaceStepLabels.idea,target:'idea',available:true},
    {id:'clarify',label:workspaceStepLabels.choices,target:'workspace-choices',available:!!project.analysis&&!briefChanged},
    {id:'limits',label:'Điều muốn giữ',target:'constraints',available:true},
  ]:group==='finish'?[
    {id:'reader',label:workspaceStepLabels.export,target:'workspace-export',available:!!saved.screenplay},
    {id:'selection',label:'Chọn bản xuất',target:'workspace-export-choice',available:!!saved.screenplay},
    {id:'pdf',label:'Bản PDF đã giữ',target:'workspace-export-pdf',available:!!saved.screenplay_handoff},
  ]:[
    {id:'plan',label:workspaceStepLabels.draft,target:'workspace-draft',available:!!project.draft||!!project.plan_generations?.length},
    {id:'outline',label:workspaceStepLabels.outline,target:'workspace-outline',available:!!project.draft||!!project.scene_outline},
    {id:'write',label:workspaceStepLabels.script,target:'workspace-script',available:!!project.scene_outline||!!project.screenplay},
    {id:'review',label:'Góp ý AI',target:project.screenplay?'workspace-script':'workspace-draft',available:!!project.draft||!!project.screenplay},
    {id:'history',label:'Phiên bản',target:'workspace-history',available:true},
  ];
  const temporaryReview=!wideLayout&&!!project.screenplay&&selected?.tool==='review';
  const current=selected?.stage===stage&&!temporaryReview&&tools.some(t=>t.id===selected.tool)?selected.tool
    :stage==='workspace-outline'?'outline':stage==='workspace-draft'?'plan':stage==='workspace-history'?'history':stage==='workspace-choices'?'clarify':group==='draft'?'write':tools[0].id;
  const process=group==='draft'?workspaceToolSteps(current,saved,dirty):[];
  const toolTiming=timing&&toolOperations[current]?.includes(timing.kind)?timing:null;
  const live=toolTiming?steps:[];
  const runKinds:Partial<Record<WorkspaceTool,string[]>>={plan:['plan','plan_review'],outline:['outline'],write:['write'],review:['review','review_scene']};
  const runSteps=run?.workflow_items?.filter(item=>runKinds[current]?.includes(item.kind)).flatMap(item=>item.children.length?item.children:[item])??[];
  const processing=live.some(step=>step.status==='active')||runSteps.some(step=>step.status==='running');
  const planRunNeedsAttention=current==='plan'&&runSteps.some(step=>
    ['running','needs_input','warning','failed','interrupted'].includes(step.status));
  const planProgressTarget=stage==='workspace-draft'&&current==='plan'&&!planRunNeedsAttention
    ?storyPlanProgressHost:null;
  const runLabels:Record<string,string>={plan:'Tạo Story plan',plan_review:'Đối chiếu Story plan',outline:'Tạo dàn cảnh',write:'Viết nội dung cảnh',review:'Góp ý kịch bản',review_scene:'Góp ý cảnh'};
  const runStates:Record<string,string>={pending:'Chờ bước trước',running:'Đang xử lý',completed:'Đã có kết quả',needs_input:'Cần bạn xem',warning:'Cần kiểm tra',failed:'Chưa hoàn tất',interrupted:'Gián đoạn',cancelled:'Đã hủy',skipped:'Chưa thực hiện',unknown:'Chưa rõ trạng thái'};
  const language=useUiLanguage();
  const copy=progressCopy[language];
  function openToolTarget(id:string) {
    if(id==='workspace-export-choice'&&hasSaveError) document.getElementById('save-error')?.focus();
    else if(id==='workspace-export-choice'&&document.getElementById('workspace-export-incomplete')) openWorkspaceTarget('workspace-export-incomplete');
    else openWorkspaceTarget(id);
  }
  function choose(tool:Tool, opener:HTMLElement) {
    openToolTarget(tool.target);
    const target=document.getElementById(tool.target);
    const nextStage=target?.closest<HTMLElement>('[data-workspace-stage]')?.dataset.workspaceStage??stage;
    setSelected({stage:nextStage,tool:tool.id});
    document.dispatchEvent(new CustomEvent<WorkspaceToolSelection>('workspace-tool-change',{detail:{tool:tool.id,opener}}));
  }
  const next=workspaceNextStep(stage,project,briefChanged,!!run);
  const exportNeedsRetry=next.target==='workspace-export-choice'&&hasSaveError;
  const nextCopy=next.hint??(
    stage==='workspace-idea'?'Bắt đầu từ một quan sát, hành động hoặc chi tiết đời sống.':
    stage==='workspace-draft'?'Đọc và sửa Story plan; bạn quyết định khi nào chuyển sang dàn cảnh.':
    stage==='workspace-outline'?'Tự dựng cảnh hoặc yêu cầu gợi ý, rồi lưu bản nguồn bạn muốn viết tiếp.':
    stage==='workspace-script'?'Tự viết và sửa từng cảnh; yêu cầu AI hỗ trợ khi cần.':
    'Đọc đúng bản đã lưu, chọn phiên bản rồi xuất PDF.'
  );
  const writingWithScript=stage==='workspace-script'&&!!project.screenplay;
  const completedOutlineProgress=current==='outline'
    &&process.every(step=>step.status==='available')
    &&(!toolTiming||(toolTiming.finishedAt!==null&&!toolTiming.failed))
    &&live.every(step=>step.status==='completed')
    &&runSteps.every(step=>step.status==='completed'||step.status==='skipped');
  const processOpen=planRunNeedsAttention||(!planProgressTarget&&wideLayout&&!completedOutlineProgress&&(!writingWithScript||processing));
  const processDetails=process.length>0&&<details className="workspace-tool-process" key={`${project.id}:${current}`} open={processOpen}>
      <summary>Tiến trình · {tools.find(t=>t.id===current)?.label}{(processing||planRunNeedsAttention)&&<span>{processing?'Đang xử lý':'Cần bạn xem'}</span>}</summary>
      <ol>{process.map(step=><li key={step.label} data-state={step.status}><span aria-hidden="true">{step.status==='available'?'✓':step.status==='unsaved'?'…':'○'}</span><div>{step.label}<small>{step.detail}</small></div><em>{step.status==='available'?'Đã có':step.status==='unsaved'?'Chờ lưu':'Chưa có'}</em></li>)}</ol>
      {live.length>0&&<details open={timing?.finishedAt===null}><summary>{language==='en'?'Steps in the latest operation':'Các bước của lượt xử lý gần nhất'}</summary><ol>{live.map(s=><li key={`${s.stage}:${s.occurrence}`}><span aria-hidden="true">{s.status==='completed'?'✓':s.status==='failed'?'!':'…'}</span><div>{copy.stages[s.stage]??copy.other}</div><em>{copy[s.status]}</em></li>)}</ol></details>}
      {runSteps.length>0&&<details open><summary>Các bước của lượt tạo đang có</summary><ol>{runSteps.map((s,i)=><li key={s.id}><span aria-hidden="true">{s.status==='completed'?'✓':s.status==='running'?'…':'○'}</span><div>{runLabels[s.kind]??'Xử lý bản nháp'}{s.scene_id?` · ${project.screenplay?.scenes.find(scene=>scene.id===s.scene_id)?.heading||saved.screenplay?.scenes.find(scene=>scene.id===s.scene_id)?.heading||`Cảnh ${i+1}`}`:runSteps.length>1?` · ${i+1}`:''}</div><em>{runStates[s.status]??'Chưa rõ trạng thái'}</em></li>)}</ol></details>}
      {run&&<p className="storage-note">Lượt tạo hiện có: {run.completed_scenes}/{run.total_scenes||'…'} cảnh đã giữ. <button type="button" className="secondary" onClick={()=>openWorkspaceTarget('draft-run')}>Mở đúng tiến độ</button></p>}
    </details>;
  const picker=<div className="workspace-tool-picker">
      <label htmlFor={selectId}>{group==='finish'?'Phần cần xem':'Phần cần sửa'}</label>
      <select id={selectId} value={current} disabled={busy} onChange={event=>{const tool=tools.find(item=>item.id===event.target.value);if(tool?.available)choose(tool,event.currentTarget)}}>
        {tools.map(tool=><option key={tool.id} value={tool.id} disabled={!tool.available}>{tool.label}{tool.id==='clarify'&&project.analysis&&briefChanged?` · ${changedClarificationLabel}`:!tool.available?' · Chưa có nội dung':''}</option>)}
      </select>
      <div className="workspace-tool-actions">
        <button type="button" className="workspace-open-tool" disabled={busy||!tools.find(tool=>tool.id===current)?.available} onClick={event=>{const tool=tools.find(item=>item.id===current);if(tool)choose(tool,event.currentTarget)}}>Mở {tools.find(tool=>tool.id===current)?.label}</button>
        <button type="button" className="secondary" disabled={busy} onClick={()=>openWorkspaceTarget('draft-run')}>Tiến độ bản nháp</button>
      </div>
    </div>;
  const pickerHost=stage==='workspace-idea'||writingWithScript?secondaryToolsHost:null;
  const urgent=processing||toolTiming?.failed||runSteps.some(step=>['needs_input','warning','failed','interrupted'].includes(step.status));
  const progressBelow=writingWithScript&&pickerHost&&!urgent;
  const awaitingClarification=stage==='workspace-choices'&&timing?.kind==='analyze'&&(timing.finishedAt===null||timing.failed);
  const showNext=!writingWithScript&&!awaitingClarification&&next.target!=='analyze';
  const contents=<>
    {showNext&&<div className="workspace-next"><div><span>Bước tiếp theo</span><p>{exportNeedsRetry?'Thử lưu lại trước khi chọn bản xuất.':nextCopy}</p></div>
      <button type="button" disabled={busy} onClick={()=>openToolTarget(next.target)}>
        {exportNeedsRetry?'Xem lỗi lưu':next.label} <span aria-hidden="true">→</span>
      </button>
    </div>}
    {!pickerHost&&picker}
    {planProgressTarget ? createPortal(processDetails,planProgressTarget) : !progressBelow&&processDetails}
  </>;
  return <>
    {(!pickerHost||showNext||(writingWithScript&&urgent))&&<section className="workspace-tools-at-hand" aria-label="Công cụ trong workspace">{contents}</section>}
    {pickerHost&&createPortal(<section className="workspace-tools-at-hand" aria-label={writingWithScript?"Công cụ viết kịch bản":"Phần cần sửa"}>{picker}{progressBelow&&processDetails}</section>,pickerHost)}
  </>;
}
