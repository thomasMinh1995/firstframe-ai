"use client";
import {ImportSource} from "./screenplayImport/ImportSource";
import {pendingImport} from "./screenplayImport/ImportSave";
import {ImportDialog} from "./screenplayImport/ImportDialog";
import {WritingNotice} from "./WritingNotice";
import { libraryCopy } from "./libraryCopy";
import { operationCopy } from "./operationCopy";
import { feedbackCopy } from "./feedbackCopy";
import { planCopy } from "./planCopy";
import { briefCopy } from "./briefCopy";
import { navigationCopy } from "./navigationCopy";
import { useLabels } from "./UiLanguage";
import {UiError, problemText} from "./uiProblems";
import { LanguagePicker, useUiLanguage } from "./UiLanguage";
import { BriefDuration } from "./BriefDuration";
import {selectReadScreenplay,downloadScreenplayPdf} from "./screenplayExport";

import { useCallback, useEffect, useLayoutEffect, useRef, useState } from "react";
import { flushSync } from "react-dom";
import {DraftRunPanel, type DraftRunLookup} from "./DraftRunPanel";
import {confirmedAdoption} from "./draftWorkflowActions";
import {draftRunActionLabel,startOrOpenDraftRun,runRequest,runPath,type DraftRun} from "./draftRunsApi";
import {useProjectAutosave} from "./useProjectAutosave";
import { useRouter } from "next/navigation";
import { googleAuthEnabled } from "./authRequest";
import { WorkspaceStage, openWorkspaceTarget, revealWorkspaceTarget } from "./WorkspaceStage";
import { revealSceneInViewport } from "./sceneViewport";
import type { ScreenplaySourceTarget } from "./screenplaySourceNavigation";
import {WorkspaceNavigation,WorkspaceTools,useWorkspaceStage} from "./WorkspaceTools";
import { SavedLibrary } from "./SavedLibrary";
import { CardFeedback, ReviewPlanButton, storyFeedbackPreviews } from "./CardFeedback";
import { readRevisionNotes, validatedTargets } from "./revisionNotes";
import { StoryFeedback } from "./StoryResultCards";
import { StoryPlanEditor, type DraftField } from "./StoryPlanEditor";
import type { Scene, SceneSuggestionInput } from "./sceneTypes";
import {sceneAfterAdoption} from "./draftWorkflowActions";
import { ScreenplayEditor, ScreenplayHistory } from "./ScreenplayEditor";
import { advanceSceneTask, resolveSceneTask, type SceneTask } from "./SceneProgress";
import type { SketchInput } from "./SceneSketchPanel";
import type { ScreenplaySketchProgress } from "./ScreenplaySketchPanel";
import { SceneHistory, SavedOutline, SceneOutlineEditor } from "./SceneOutlineEditor";
import { ClarificationConversation } from "./ClarificationConversation";
import "./storyWorkspace.css";
import "./workspaceForms.css";
import "./projectNavigation.css";
import "./storyReading.css";
import { AuthorIntentCard, FeedbackIntent, IntentDetails } from "./AuthorIntentCard";
import { OperationProgress } from "./OperationProgress";
import {beginMeasurement} from "./streamMetrics";
import {StreamRecovery} from "./RecoveryPanel";
import {automaticRecovery,recoveryEnabled} from "./recoveryTickets";
import {StreamCancelled} from "./streamReader";
import {createStreamPreview} from "./StreamPreview";
import {useWorkspaceStream} from "./useWorkspaceStream";
import {operationStatus, type AssistantStatus} from "./streamControl";
import {PlanCheckpointReader, PlanSourceChoices, type PlanReading} from "./PlanCheckpointReader";
import { OnboardingTour, useOnboarding } from "./OnboardingTour";
import { guideFacts } from "./guideRules";
import { applyProgress, progressCopy, type OperationStep } from "./progressState";
import { storyPlanActionLabel, workspaceFallbackStage, workspaceNextStep, stepsFor } from "./workspaceToolState";
import { feedbackGuidance, sectionNames } from "./storyLabels";
import { WritingTarget } from "./WritingTarget";
import { formatUiTime, writingLanguageNames, responseLanguageLabels, type ResponseLanguage } from "./language";
import type { EvaluationFinding, RevisionNote } from "./apiClient";
import {
  editableProject, listProjects, projectRequest, streamProjectOperation,
  type PlanGeneration, type Project, type ProjectSummary,
  sameJson,
} from "./projectsApi";

const openingSavedRun = "Đang mở lượt nháp đã lưu…";

export default function Workspace({ library = false }: { library?: boolean }) {
  const libraryText = useLabels(libraryCopy);
  const operationText = useLabels(operationCopy);
  const feedbackText = useLabels(feedbackCopy);
  const planText = useLabels(planCopy);
  const briefText = useLabels(briefCopy);
  const [importing,setImporting] = useState(false);
  const [sourceId,setSourceId] = useState<string|null>(null);
  const [recoverImport,setRecoverImport] = useState(false);
  useEffect(()=>{setRecoverImport(!!pendingImport());},[importing]);
  const [writingHelp, setWritingHelp] = useState(false);
  const tr = useLabels(navigationCopy);
  const router = useRouter();
  const [mobileNavigationHost, setMobileNavigationHost] = useState<HTMLDivElement | null>(null);
  const [tourProgressHost, setTourProgressHost] = useState<HTMLDivElement | null>(null);
  const [secondaryToolsHost, setSecondaryToolsHost] = useState<HTMLDivElement | null>(null);
  const [storyPlanProgressHost, setStoryPlanProgressHost] = useState<HTMLDivElement | null>(null);
  const [projects, setProjects] = useState<ProjectSummary[]>([]);
  const [initialLibraryVersion, setInitialLibraryVersion] = useState<string | null>(null);
  const [busy, setBusy] = useState<OperationKey | null>("Đang mở dự án…");
  const language = useUiLanguage();
  const en = language === "en";
  const workspaceStepLabels = stepsFor(language);
  const sectionLabels = sectionNames(language);
  const {project, saved, saving, error: saveError, problem: saveProblem, autosave} = useProjectAutosave(!busy && !library);
  const {setProject, setSaved} = autosave;
  const operation = useRef(false);
  const timing = useRef<ReturnType<typeof beginMeasurement>>(undefined);
  function measure(kind: Parameters<typeof beginMeasurement>[0]) {
    timing.current?.end("left");
    timing.current = beginMeasurement(kind);
    return timing.current;
  }
  useEffect(() => () => { timing.current?.end("left"); timing.current = undefined; }, [project?.id]);
  const streamEpoch = useRef(0);
  const activeProjectId = useRef(project?.id);
  activeProjectId.current = project?.id;
  const [planReading, setPlanReading] = useState<(PlanReading & {open: boolean}) | null>(null);
  const currentPlanReading = planReading?.projectId === project?.id ? planReading : null;
  const visiblePlanReading = currentPlanReading?.open ? currentPlanReading : null;
  const readingGeneration = visiblePlanReading?.generation.id;
  useEffect(() => {
    if (!readingGeneration) return;
    const progress = document.getElementById("workspace-operation");
    const focus = document.activeElement;
    if (!progress?.contains(focus)) return;
    const frame = requestAnimationFrame(() => {
      if (document.activeElement !== focus) return;
      if (focus === progress) openWorkspaceTarget("workspace-draft");
      else if (focus instanceof HTMLElement) revealSceneInViewport(focus);
    });
    return () => cancelAnimationFrame(frame);
  }, [readingGeneration]);
  const [sketchStatus, setSketchProgress] = useState<(Omit<ScreenplaySketchProgress, "label"> & {
    stage: string;
  }) | null>(null);
  const sketchProgress = sketchStatus && {...sketchStatus, label:
    sketchStatus.stage === "starting" ? (en ? "Sketching from the screenplay…" : "Đang phác hình từ kịch bản…")
    : sketchStatus.stage === "received" ? (en ? "Result received. Check the saved image." : "Đã nhận kết quả. Kiểm tra ảnh đã lưu.")
    : sketchStatus.stage === "unknown" ? (en ? "Outcome unknown. Check before retrying." : "Chưa rõ kết quả. Hãy kiểm tra trước khi thử lại.")
    : progressCopy[language].stages[sketchStatus.stage] ?? progressCopy[language].other};
  const sketchRequest = autosave.sketchRequest;
  useEffect(() => { streamEpoch.current++; sketchRequest.current = null; setPlanReading(null); setSketchProgress(null); }, [project?.id, sketchRequest]);
  useEffect(() => () => { streamEpoch.current++; sketchRequest.current = null; }, [sketchRequest]);
  const candidateFlush = useRef<()=>Promise<void>>(async()=>{});
  const registerCandidateFlush=useCallback((fn:()=>Promise<void>)=>{candidateFlush.current=fn;return()=>{if(candidateFlush.current===fn)candidateFlush.current=async()=>{}}},[]);
  const draftStart = useRef<{projectId:string;revision:number;request_id:string}|null>(null);
  const [startedRunId,setStartedRunId] = useState<string|null>(null);
  const [openedRun,setOpenedRun] = useState<DraftRun|null>(null);
  const [runLookup,setRunLookup] = useState<DraftRunLookup|null>(null);
  const [viewedDraftRun,setViewedDraftRun] = useState<DraftRun|null>(null);
  const lookup = runLookup?.projectId === project?.id ? runLookup : null;
  const projectBlockingRun = lookup?.blocking ?? null;
  const [draftEditorRevision, setDraftEditorRevision] = useState(0);
  const [failure, setError] = useState<OperationKey | UiError | null>(null);
  const error = failure instanceof UiError ? failure.message : failure;
  const displaySaveError = saveProblem ? problemText(saveProblem, language) : saveError;
  const displayError = failure instanceof UiError ? problemText(failure.problem, language) : failure && operationText(failure);
  const [languageSelectionRequired, setLanguageSelectionRequired] = useState(false);
  const [notice, setNotice] = useState<OperationKey | {questions: number} | {outline: number} | null>(null);
  const noticeText = !notice ? null : typeof notice === "string" ? operationText(notice)
    : "questions" in notice ? operationText("Có thêm {0} câu hỏi.", notice.questions)
    : operationText("Đã lưu bản dàn cảnh phiên bản {0}. Mở {1} để bắt đầu soạn từng cảnh.", notice.outline, workspaceStepLabels.script);
  const [selectedFeedback, setSelectedFeedback] = useState<{
    projectId: string; artifactId: string; criterionId: string; message: string;
  } | null>(null);
  const [adoptedScene,setAdoptedScene]=useState<{scriptId:string;sceneId:string}|null>(null);
  const [sourceTrip, setSourceTrip] = useState<{ projectId: string; scriptId: string; sceneId: string | null; target: ScreenplaySourceTarget } | null>(null);
  const activeSourceTrip = sourceTrip && sourceTrip.projectId === project?.id && sourceTrip.scriptId === project.screenplay?.id ? sourceTrip : null;
  const [pendingStage, setPendingStage] = useState<string | null>(null);
  const [selectedCard, setSelectedCard] = useState<{ id: string } | null>(null);
  const [workspaceLoadState, setWorkspaceLoadState] = useState<"loading" | "ready" | "error">("loading");
  const [projectsListed, setProjectsListed] = useState(false);
  const [steps, setSteps] = useState<OperationStep[]>([]);
  const [operationFailed, setOperationFailed] = useState(false);
  const [operationTiming, setOperationTiming] = useState<{
    kind: "analyze" | "plan" | "review" | "scene-suggestions" | "scene-sketches" | "screenplay-proposals" | "screenplay-reviews"; startedAt: number; finishedAt: number | null;
  } | null>(null);
  const planning = operationTiming?.kind === "plan" && operationTiming.finishedAt === null;
  const reviewFailed = operationTiming?.kind === "plan" && currentPlanReading?.status === "failed";
  const dirty = project !== null && saved !== null
    && JSON.stringify(editableProject(project)) !== JSON.stringify(editableProject(saved));
  const briefChanged = project !== null && saved !== null && (project.idea !== saved.idea
    || JSON.stringify(project.constraints) !== JSON.stringify(saved.constraints));
  const needsAnalysis = !project?.analysis || briefChanged;
  const ideaAction = needsAnalysis
    ? draftRunActionLabel(projectBlockingRun, language) ?? briefText("Cùng làm rõ ý tưởng")
    : workspaceNextStep("workspace-idea", project, briefChanged, !!projectBlockingRun, language).label;
  const feedbackChanged = project !== null && saved !== null && JSON.stringify({
    response_language: project.response_language,
    idea: project.idea, constraints: project.constraints, answers: project.answers, draft: project.draft,
    questions: project.analysis?.missing_information ?? [],
  }) !== JSON.stringify({
    response_language: saved.response_language,
    idea: saved.idea, constraints: saved.constraints, answers: saved.answers, draft: saved.draft,
    questions: saved.analysis?.missing_information ?? [],
  });
  const decisionKey = JSON.stringify([project?.id, project?.idea, project?.constraints, project?.response_language,
    project?.analysis?.artifact_id, project?.analysis?.missing_information, project?.answers, project?.draft]);
  const currentFeedback = project?.feedback_is_current && !feedbackChanged;
  const feedbackSource = saved?.feedback_source?.project_id === project?.id
    && saved?.feedback_source?.artifact_id === project?.feedback?.artifact_id ? saved?.feedback_source : null;
  const selectableFeedback = currentFeedback && !busy && !!project?.draft && !!project.feedback?.artifact_id
    && saved?.feedback_source?.project_id === project.id
    && saved.feedback_source.artifact_id === project.feedback.artifact_id;
  const tourContext = { projectId: project?.id ?? null, hasAnalysis: !!project?.analysis,
    hasPlanProposal: project?.plan_generations?.some(generation => generation.applied_revision === null
      && generation.critic_status !== "pending" && project.applicable_plan_ids?.includes(generation.id)),
    hasDraft: !!project?.draft, hasOutline: !!project?.scene_outline, hasScreenplay: !!project?.screenplay, briefChanged };
  const tour = useOnboarding(tourContext, !!busy, error);
  useEffect(() => {
    if (saved) setProjects(items => [saved, ...items.filter(item => item.id !== saved.id)]);
  }, [saved]);
  useEffect(() => { if (dirty) setNotice(null); }, [dirty]);
  useEffect(() => {
    if (!briefChanged) return;
    const workspace = document.querySelector<HTMLElement>('[data-desktop-stage]');
    if (!workspace || workspaceFallbackStage(workspace.dataset.desktopStage ?? "", briefChanged) === workspace.dataset.desktopStage) return;
    revealWorkspaceTarget(document.getElementById("workspace-idea"));
  }, [briefChanged]);
  useEffect(() => {
    if (!selectedFeedback || selectedCard) return;
    const frame = requestAnimationFrame(() => {
      const note = document.getElementById("selected-feedback-title");
      revealWorkspaceTarget(note);
      note?.scrollIntoView({ block: "center" });
      note?.focus({ preventScroll: true });
    });
    return () => cancelAnimationFrame(frame);
  }, [selectedFeedback, selectedCard]);

  useEffect(() => {
    if (selectedCard && !document.querySelector(`[data-card-id="${selectedCard.id}"]`)) setSelectedCard(null);
  }, [selectedCard, saved?.revision, project?.id]);

  useLayoutEffect(() => {
    if (!pendingStage || busy) return;
    function focusStage(id: string) {
      const target = document.getElementById(id);
      if (id === "draft-run") openWorkspaceTarget(id);
      else if (target && !target.closest(".working-draft")?.contains(document.activeElement)) {
        revealWorkspaceTarget(target);
        const focus = id === "workspace-choices"
          ? document.querySelector<HTMLElement>(".clarification-current textarea") ?? target : target;
        focus.scrollIntoView({ block: id === "workspace-draft" ? "start" : "center" });
        focus.focus({ preventScroll: true });
      }
      setPendingStage(null);
    }
    if (pendingStage === "understanding-title" || pendingStage === "workspace-choices") {
      focusStage(pendingStage);
      return;
    }
    const frame = requestAnimationFrame(() => focusStage(pendingStage));
    return () => cancelAnimationFrame(frame);
  }, [busy, pendingStage]);

  useEffect(() => {
    if (!operationTiming || !["plan", "analyze"].includes(operationTiming.kind) || operationTiming.finishedAt !== null) return;
    const frame = requestAnimationFrame(() => {
      if (operation.current) openWorkspaceTarget("workspace-operation");
    });
    return () => cancelAnimationFrame(frame);
  }, [operationTiming]);

  function syncProjectUi(next: Project, previous: Project | null) {
    setSelectedFeedback(current => current?.projectId === next.id
      && current.artifactId === next.feedback?.artifact_id ? current : null);
    if (next.id !== previous?.id) { setSelectedCard(null); setSourceTrip(null); }
    if (JSON.stringify(previous?.draft) !== JSON.stringify(next.draft)
        || (!autosave.dirty && previous?.feedback?.artifact_id !== next.feedback?.artifact_id)) setDraftEditorRevision(n => n + 1);
    setWorkspaceLoadState("ready");
  }
  function accept(next: Project) {
    syncProjectUi(next, autosave.getSnapshot().project);
    autosave.accept(next);
  }
  function openProject(next: Project) {
    accept(next);
    const url = new URL(window.location.href);
    url.searchParams.set("project", next.id);
    url.searchParams.delete("screenplayVersion");
    setInitialLibraryVersion(null);
    window.history.replaceState(null, "", url);
  }
  function openWorkspacePage(href: string) {
    if (busy) return;
    void run("Đang mở trang…", async () => {
      const next = await persist();
      const url = new URL(href, window.location.href);
      if (next) url.searchParams.set("project", next.id);
      router.push(url.pathname + url.search);
    });
  }
  async function inspectProject(refreshSelections = false) {
    const previous = autosave.getSnapshot().project;
    const next = await autosave.inspect(refreshSelections);
    if (next) syncProjectUi(next, previous);
    return next;
  }
  const [draftStopHost, setDraftStopHost] = useState<HTMLDivElement|null>(null);
  const foreground = useWorkspaceStream(project?.id, inspectProject, (status, latest, kind) => {
    setSteps([]);
    setOperationTiming(null);
    if (kind === "plan") setPlanReading(previous => {
      if (!previous) return null;
      const generation = latest?.plan_generations?.find(g => g.id === previous.generation.id);
      if (!generation || generation.critic_status === "pending") return {...previous, status:"unknown"};
      return {...previous, generation, status: status === "cancelled" ? status : generation.critic_status};
    });
  });
  const sketchStream = useWorkspaceStream(project?.id, inspectProject, (_, latest) => {
    if (latest) { sketchRequest.current = null; setSketchProgress(null); }
  });
  useEffect(() => {
    let cancelled = false;
    let resumed=false;
    function resumeLoad(){
      if(!cancelled&&!autosave.getSnapshot().project){resumed=true;setBusy("Đang mở trang…");void openLastProject()}
    }
    async function openLastProject() {
      try {
        const items = await listProjects();
        const query = new URLSearchParams(window.location.search);
        const requested = query.get("project");
        const selected = items.find(item => item.id === requested) ?? items[0];
        const last = selected ? await projectRequest(`/${selected.id}`) : null;
        if (!cancelled) {
          if (library && last?.id === requested) setInitialLibraryVersion(query.get("screenplayVersion"));
          if(resumed&&autosave.getSnapshot().project)return;
          if(resumed)setError(null);
          setProjects(items); autosave.accept(last);
          setProjectsListed(true); setWorkspaceLoadState("ready");
        }
      } catch (caught) {
        if (!cancelled) {
          setError(operationFailure(caught)); setWorkspaceLoadState("error");
          if(!resumed&&automaticRecovery()&&!navigator.onLine)window.addEventListener("online",resumeLoad,{once:true});
        }
      } finally { if (!cancelled) setBusy(null); }
    }
    void openLastProject();
    return () => { cancelled = true;window.removeEventListener("online",resumeLoad); };
  }, [autosave, library]);
  useEffect(() => {
    function warnBeforeLeaving(event: BeforeUnloadEvent) {
      if (dirty || busy || saving || saveError) { event.preventDefault(); event.returnValue = ""; }
    }
    window.addEventListener("beforeunload", warnBeforeLeaving);
    return () => window.removeEventListener("beforeunload", warnBeforeLeaving);
  }, [dirty, busy, saving, saveError]);

  function clearProgress() {
    setPlanReading(null); setSteps([]); setOperationFailed(false); setOperationTiming(null);
  }

  async function run(label: OperationKey, action: () => Promise<void>, showProgress = false,
    {readOnly = false, keepPreviewOnError = false, onFailure}: {
      readOnly?: boolean; keepPreviewOnError?: boolean; onFailure?: (error: unknown) => Promise<void>;
    } = {}) {
    if (operation.current) return;
    operation.current = true;
    if (!readOnly) autosave.setEnabled(false);
    if (!onFailure && sceneTask && !["lost","pending"].includes(sceneTask.status)) setSceneTask(null);
    if (!showProgress) {
      streamEpoch.current++;
      if (!keepPreviewOnError) clearProgress();
    }
    setBusy(label); setError(null); setNotice(null); setLanguageSelectionRequired(false);
    try {
      if (!readOnly) { await autosave.idle(); await candidateFlush.current(); }
      await action();
      // A rejected save must leave the last server checkpoint available for recovery.
      if (!showProgress && keepPreviewOnError) clearProgress();
    } catch (caught) {
      if (onFailure) { await onFailure(caught); return; }
      setError(operationFailure(caught));
      setLanguageSelectionRequired(caught instanceof UiError && caught.problem.code === "response_language_required");
    }
    finally { operation.current = false; setBusy(null); if (!readOnly) autosave.setEnabled(!library); }
  }
  async function startDraftRun(existing?:DraftRun|null) {
    if (!project || (existing && existing.project_id !== project.id)) return;
    if (operation.current) return;
    const metric = existing ? undefined : measure("draft");
    let started = false;
    tour.pause(existing ? undefined : "Theo dõi bản nháp trong công đoạn Tạo bản nháp; bản đang viết vẫn được giữ.");
    await run(existing ? openingSavedRun : "Đang giữ nguồn và khởi động tạo bản nháp…", async () => {
      const next = await persist();
      if (!next || next.id !== project.id) return;
      let opened: DraftRun;
      if (existing) {
        opened = await runRequest(runPath(next.id, existing.id));
      } else {
        if (draftStart.current?.projectId !== next.id || draftStart.current.revision !== next.revision) {
          draftStart.current = {projectId: next.id, revision: next.revision, request_id: crypto.randomUUID()};
        }
        opened = await startOrOpenDraftRun(next.id, {revision: next.revision, request_id: draftStart.current.request_id});
      }
      started = true;
      if (opened.id === draftStart.current?.request_id) metric?.event("progress");
      else metric?.end("left");
      setStartedRunId(!existing && opened.id === draftStart.current?.request_id ? opened.id : null);
      setOpenedRun(opened);
      if (existing || opened.id !== draftStart.current?.request_id) setNotice("Đã mở lượt đang có theo nguồn đã giữ. Ý tưởng, tiến độ và bản đang viết vẫn được giữ; chưa gửi yêu cầu mới đến Firstframe.");
      draftStart.current=null;
      setPendingStage("draft-run");
    });
    if (!started) metric?.end("error");
  }
  const persist = (retry = false) => autosave.flush("autosave", retry);
  const currentRevision = () => autosave.getSnapshot().project!.revision;
  const [lastSceneTask, setSceneTask] = useState<SceneTask | null>(null);
  const sceneTask = lastSceneTask && lastSceneTask.projectId === project?.id && lastSceneTask.scriptId === project.screenplay?.id
    ? lastSceneTask : null;
  const stopScene = useRef<((id:string) => void) | null>(null);
  const reader = sceneTask?.preview?.source;
  useEffect(() => () => reader?.close(), [reader]);
  const assisting = sceneTask?.status === "running" || sceneTask?.status === "stopping" || sceneTask?.status === "checking";
  const currentStage = useWorkspaceStage(project?.id);
  useEffect(() => {
    const metric = timing.current;
    if (!metric) return;
    const allowed = metric.kind === "draft" ? ["draft-run"] : metric.kind === "plan"
      ? ["workspace-choices","workspace-draft"] : ["workspace-script"];
    if (!allowed.includes(currentStage)) metric.end("left");
  },[currentStage]);

  useEffect(() => {
    const metric = timing.current;
    const run = viewedDraftRun;
    if (metric?.kind !== "draft" || !run || run.id !== openedRun?.id) return;
    if (run.workflow_items?.some(item => item.kind === "plan" && item.status === "completed")) {
      metric.event("checkpoint");
      metric.watch(`#run-${CSS.escape(run.id)}-plan > p, #run-${CSS.escape(run.id)}-plan textarea`);
    }
    if (run.status !== "running") metric.end(run.status === "ready" ? "success"
      : run.status === "failed" || run.status === "interrupted" ? "error" : run.status);
  }, [viewedDraftRun,openedRun]);
  const lockFields = !!busy && !(currentStage === "workspace-script" && assisting);

  function startSceneTask(tool: SceneTask["tool"], input: SceneTask["input"]) {
    if (!project?.screenplay || operation.current) return Promise.resolve();
    const metric = measure(tool);
    const review = tool === "feedback";
    const v2 = process.env.NEXT_PUBLIC_ASSISTANT_STREAM_V2 === "true";
    const wantPreview = v2 && !review && process.env.NEXT_PUBLIC_SCREENPLAY_PREVIEW === "true";
    let task: SceneTask = {tool, input, projectId:project.id, scriptId:project.screenplay.id, status:"running", stage:"prepare"};
    setSceneTask(task);
    const controller = new AbortController();
    let reply: AssistantStatus | undefined;
    let sent = false, failed = false, epoch: number | undefined;
    const current = () => activeProjectId.current === task.projectId && (epoch === undefined || epoch === streamEpoch.current)
      && autosave.getSnapshot().project?.screenplay?.id === task.scriptId;
    function clearPreview() {
      task.preview?.source.close();
      if (task.preview) task = {...task, preview:undefined};
    }
    function stop(id: string) {
      if (id !== input.request_id || !current() || stopScene.current !== stop || task.status !== "running") return;
      clearPreview();
      task = {...task, status:"stopping"};
      metric?.stop();
      setSceneTask(task);
      void operationStatus(task, true).then(status => {
        if (status === "cancel_requested" || stopScene.current !== stop) return;
        // A terminal POST can win the race with the last frame. Inspect the saved item once.
        if (status === "completed" || status === "cancelled" || status === "failed") reply = status;
        controller.abort(reply?"settled":undefined);
      }).catch(() => controller.abort());
    }
    return run(review ? "Đang đọc cảnh đã lưu để góp ý…" : "Đang viết thử một cảnh…", async () => {
      epoch = streamEpoch.current;
      const source = await persist();
      if (!current()) return;
      if (!source || source.screenplay?.id !== task.scriptId) throw new UiError("", {code:"revision_stale"});
      sent = true;
      task = {...task, stage:"submitted"};
      setSceneTask(task);
      const result = await streamProjectOperation(source, review ? "screenplay-reviews" : "screenplay-proposals", event => {
        if (!current()) return;
        metric?.event("progress");
        if (event.status === "failed") { failed = true; clearPreview(); }
        if (event.status === "active" || event.completed_excerpts !== undefined) {
          task = advanceSceneTask(task, event);
          setSceneTask(task);
        }
      }, language, input, undefined, false, v2 ? {
        version:2, signal:controller.signal, onMeta:meta => {
          if (!current()) return;
          if (meta.capabilities.includes("cancel")) {
            task = {...task, sourceRevision:meta.source_revision};
            stopScene.current = stop;
          }
          if (wantPreview && meta.capabilities.includes("preview")) {
            task = {...task, preview:{source:createStreamPreview(),revision:meta.source_revision}};
          }
          setSceneTask(task);
        },
        onPreview:wantPreview ? item => {
          if (!current() || task.status !== "running" || !task.preview) return;
          task.preview.source.onPreview(item);
          if (metric && item?.index === 0) {
            const id = CSS.escape(input.request_id);
            metric.event("preview");
            metric.watch(`[data-stream-request="${id}"] .stream-preview-text, [data-proposal-id="${id}"] .screenplay-proposal-text`);
          }
        } : undefined,
      } : {}).finally(clearPreview);
      stopScene.current = null;
      if (!current()) return;
      accept(result);
      const resolved = resolveSceneTask(task, result);
      setSceneTask(resolved);
      if (metric && resolved?.status === "ready") {
        metric.event("result");
        const id = CSS.escape(input.request_id);
        metric.watch(review ? `[data-review-id="${id}"] :is(.script-review-note, p:not([role]))` : `[data-proposal-id="${id}"] .screenplay-proposal-text`);
        metric.end("success");
      } else metric?.end("error");
    }, false, {onFailure: async caught => {
      stopScene.current = null;
      if (!current()) return;
      if(sent&&v2&&recoveryEnabled()&&caught instanceof UiError&&caught.problem.code==="connection"){
        setSceneTask(null);metric?.end("error");return;
      }
      const state = caught instanceof StreamCancelled ? "cancelled" : reply;
      if (state) {
        metric?.end(state === "cancelled" ? "cancelled" : state === "completed" ? "success" : "error");
        const latest = await inspectProject().catch(() => null);
        if (current()) setSceneTask(latest ? resolveSceneTask(task,latest,state) : {...task,status:"lost"});
        return;
      }
      if (task.status !== "stopping") metric?.end("error");
      const problem = caught instanceof UiError ? caught.problem : undefined;
      if (!sent || (problem && ["invalid_request","conflict","response_language_required","access_denied","sign_in_required","rate_limited"].includes(problem.code))) {
        setSceneTask({...task, status:"failed", problem});
        if (problem?.code === "response_language_required") { setError(operationFailure(caught)); setLanguageSelectionRequired(true); }
        return;
      }
      // A failed provider call can advance the server revision. Reconcile before offering retry.
      const latest = failed ? await inspectProject().catch(() => null) : null;
      if (current()) setSceneTask(latest ? resolveSceneTask(task, latest) : {...task, status:"lost"});
    }});
  }

  async function inspectSceneTask() {
    if (operation.current) return false;
    let checked = false;
    const checking = sceneTask && {...sceneTask, status:"checking" as const};
    if (checking) setSceneTask(checking);
    await run(sceneTask?.tool === "writing" ? "Đang kiểm tra phương án đã lưu…" : "Đang kiểm tra góp ý đã lưu…", async () => {
      const state = checking?.sourceRevision !== undefined ? await operationStatus(checking) : undefined;
      const latest = await inspectProject();
      checked = !!latest;
      if (checking) {
        const resolved = latest ? resolveSceneTask(checking, latest, state) : {...checking, status:"lost" as const};
        setSceneTask(resolved);
        if (state === "cancelled" || state === "completed" || state === "failed")
          timing.current?.end(state === "cancelled" ? "cancelled" : state === "completed" ? "success" : "error");
      }
    }, false, {onFailure: async caught => {
      if (sceneTask) setSceneTask({...sceneTask, status:"lost"});
      else setError(operationFailure(caught));
    }});
    return checked;
  }

  async function inspectScreenplaySketches() {
    const request = sketchRequest.current;
    await run("Đang kiểm tra ảnh kịch bản đã lưu…", async () => {
      if (autosave.getSnapshot().project?.id !== project?.id) return;
      const next = await inspectProject();
      if (next && sketchRequest.current === request) {
        sketchRequest.current = null;
        setSketchProgress(null);
      }
    });
  }

  async function createScreenplaySketch(input: SketchInput) {
    if (!project?.screenplay || operation.current || sketchRequest.current) return;
    const scriptId = project.screenplay.id;
    const sceneId = input.scene_id;
    sketchRequest.current = input.request_id;
    const current = () => sketchRequest.current === input.request_id && autosave.getSnapshot().project?.id === project.id;
    const prepared: {source?: Project} = {};
    await run("Đang lưu nguồn hình phác…", async () => {
      await persist();
      const source = autosave.getSnapshot().saved;
      if (!current()) return;
      const scene = source?.screenplay?.scenes.find(item => item.id === sceneId);
      if (!source || source.id !== project.id || source.screenplay?.id !== scriptId || autosave.dirty
        || !scene?.blocks.some(block => block.kind === "action" && block.text.trim())) {
        throw new OperationError("Hãy lưu hành động của cảnh trước khi phác hình.");
      }
      if ((source.screenplay_sketches?.length ?? 0) >= 20 || source.screenplay_sketches?.some(item => item.status === "pending")) {
        throw new OperationError("Hãy kiểm tra lượt ảnh đang chờ hoặc giới hạn 20 lượt của dự án.");
      }
      prepared.source = source;
      setSketchProgress({sceneId, receiving: true, stage: "starting"});
    });
    if (!current()) return;
    const source = prepared.source;
    if (!source) { sketchRequest.current = null; return; }

    const labels: Record<string, string> = progressCopy[language].stages;
    try {
      const result = await sketchStream.send(source, "screenplay-sketches", event => {
        if (current() && event.status === "active" && labels[event.stage]) {
          setSketchProgress({sceneId, receiving: true, stage: event.stage});
        }
      }, language, input);
      if (!current()) return;
      if (!result) {
        setSketchProgress({sceneId, receiving: false, stage: "unknown"});
        return;
      }
      const sketch = result.screenplay_sketches?.find(item => item.id === input.request_id);
      if (sketch?.source.target_scene_id !== sceneId || sketch.source.source_revision !== source.revision
        || sketch.source.source_screenplay.id !== scriptId) throw new OperationError("Kết quả ảnh không khớp yêu cầu.");
      setSketchProgress({sceneId, receiving: false, stage: "received"});
      await inspectScreenplaySketches();
    } catch {
      if (current()) setSketchProgress({sceneId, receiving: false, stage: "unknown"});
    }
  }

  function setPlanReaderOpen(open: boolean) {
    flushSync(() => setPlanReading(reading => reading && {...reading, open}));
    openWorkspaceTarget(open ? "workspace-draft" : "workspace-reopen-plan-reading");
  }

  function action(kind: "analyze" | "plan" | "review", confirmedKey?: string) {
    if (operation.current) return;
    if (!project || (kind === "plan" && (confirmedKey !== decisionKey || needsAnalysis))) return;
    if (kind === "review" && !project.draft?.sections.some(section => section.content.trim())) return;
    const metric = kind === "plan" ? measure("plan") : undefined;
    const epoch = ++streamEpoch.current;
    setPlanReading(null);
    const tourRequest = kind === "review" ? null : tour.begin(kind);
    const labels = { analyze: project?.analysis && !briefChanged ? "Đang đọc câu trả lời và tìm câu hỏi tiếp theo…" : "Đang tìm câu hỏi cần làm rõ…", plan: "Đang phát triển câu chuyện…",
      review: "Đang đọc và góp ý bản đã sửa…" } as const;
    setOperationFailed(false);
    setOperationTiming({ kind, startedAt: performance.now(), finishedAt: null });
    setSteps([{ stage: "prepare", status: "active", occurrence: 1 }]);
    void run(labels[kind], async () => {
      try {
        const next = await persist();
        if (!next) throw new OperationError("Hãy mở dự án trước khi tiếp tục.");
        const current = () => streamEpoch.current === epoch && activeProjectId.current === next.id;
        const localSource = autosave.getSnapshot().project;
        if (!current() || next.id !== project.id || !localSource || localSource.id !== next.id
            || !sameJson(editableProject(localSource), editableProject(next))
            || !sameJson(project.draft, next.draft)
            || (!briefChanged && !sameJson(project.answers, next.answers))
            || project.idea !== next.idea || project.response_language !== next.response_language
            || !sameJson(project.constraints, next.constraints)
            || (kind === "plan" && project.analysis?.artifact_id !== next.analysis?.artifact_id))
          throw new OperationError("Nguồn đã thay đổi. Hãy kiểm tra bản đang viết và thử lại.");
        let receivedCheckpoint = false;
        setSteps((items) => items.map((step) => step.stage === "prepare" ? { ...step, status: "completed" } : step));
        const result = await foreground.send(next, kind, (event) => {
          metric?.event("progress");
          if (current()) setSteps((items) => applyProgress(items, event));
        }, language, undefined, kind === "plan" ? event => {
          if (!current()) return;
          metric?.event("checkpoint");
          metric?.watch("#plan-checkpoint-logline");
          receivedCheckpoint = true;
          setPlanReading({projectId: next.id, generation: event.project.plan_generations!.find(g => g.id === event.generation_id)!, status: "pending", open: true});
        } : undefined, metric);
        if (!current()) return;
        if (!result) {
          tour.failed(tourRequest);
          return;
        }
        metric?.event("result");
        if (receivedCheckpoint) setPlanReading(previous => {
          const generation = result.plan_generations?.find(g => g.id === previous?.generation.id);
          return previous && generation ? {...previous, generation, status: generation.critic_status} : previous;
        });
        const local = autosave.getSnapshot().project;
        if (!local || local.id !== next.id || local.revision !== next.revision
            || JSON.stringify(editableProject(local)) !== JSON.stringify(editableProject(next))) {
          throw new OperationError("Kết quả đã được giữ trên máy chủ. Bản đang sửa đã thay đổi; hãy giữ hoặc tải bản sao trước khi mở lại dự án.");
        }
        if (kind === "analyze") {
          // Publish the result and unlock its fields in the same commit as the focus handoff.
          const finishedAt = performance.now();
          flushSync(() => {
            setOperationTiming(timing => timing ? { ...timing, finishedAt } : timing);
            setBusy(null);
            setPendingStage(next.analysis ? "workspace-choices" : "understanding-title");
            accept(result);
          });
          if (next.analysis) {
            const added = (result.analysis?.missing_information.length ?? 0) - next.analysis.missing_information.length;
            setNotice(added > 0 ? {questions: added} : "Không có câu hỏi mới.");
          }
        } else accept(result);
        if (kind === "plan") {
          const generation = result.plan_generations?.at(-1);
          metric?.end(generation?.critic_status === "reviewed" ? "success" : "partial");
          if (generation && generation.critic_status !== "reviewed") {
            tour.failed(tourRequest);
            setOperationFailed(true);
            // The reader already explains the saved result. Reuse the progress row for its alert.
            if (receivedCheckpoint && generation.critic_status === "failed") return;
            if (generation.critic_error_code === "unsafe_suggestion" || generation.critic_error_code === "generated_language_mismatch") {
              setError(new UiError(generation.critic_error_code, {code: generation.critic_error_code, planReview:true}));
              return;
            }
            setError(generation.applied_revision === null
              ? "Đã giữ bản đề xuất; chưa có góp ý hợp lệ. Bản đang viết vẫn được giữ. Bạn có thể xem và chọn nhận bản đề xuất rồi review riêng."
              : "Đã lưu bản nháp; chưa có góp ý hợp lệ. Bạn có thể đọc, tự sửa và nhận phản hồi trên bản hiện tại mà không tạo lại.");
            return;
          }
          if (generation?.applied_revision === null) {
            if (!receivedCheckpoint) setPendingStage("workspace-draft");
            setNotice("Đã giữ bản đề xuất cùng góp ý riêng. Bạn có thể xem và chọn dùng.");
            tour.succeeded(tourRequest, result.id);
            return;
          }
        }
        if (kind === "plan" && !receivedCheckpoint) setPendingStage("workspace-draft");
        tour.succeeded(tourRequest, result.id);
      } catch (caught) {
        metric?.end("error");
        if (streamEpoch.current !== epoch) return;
        setPlanReading(previous => previous?.status === "pending" ? {...previous, status: "unknown"} : previous);
        tour.failed(tourRequest);
        setOperationFailed(true);
        setSteps((items) => items.map((step) => step.status === "active" ? { ...step, status: "failed" } : step));
        throw caught;
      } finally {
        const finishedAt = performance.now();
        if (streamEpoch.current === epoch) {
          if (document.activeElement?.id === "view-plan-progress") {
            document.getElementById("save-status")?.focus({ preventScroll: true });
          }
          setOperationTiming(timing => timing?.finishedAt === null ? { ...timing, finishedAt } : timing);
        }
      }
      if (kind !== "analyze") {
        setNotice(kind === "plan" ? "Đã tạo và lưu bản phát triển. Bạn có thể sửa trực tiếp bên dưới."
          : "Đã lưu phản hồi và phiên bản cho đúng nội dung hiện tại.");
      }
    }, true);
  }
  function updateDraftField(field: DraftField, value: string) {
    setProject(current => {
      if (!current?.draft) return current;
      const draft = current.draft;
      return { ...current, draft: typeof field === "number"
        ? { ...draft, sections: draft.sections.map((section, index) => index === field ? { ...section, content: value } : section) }
        : { ...draft, [field]: value } };
    });
  }
  function chooseFeedback(finding: EvaluationFinding) {
    if (!selectableFeedback || !project?.feedback?.artifact_id) return;
    setSelectedCard(null);
    setSelectedFeedback({ projectId: project.id, artifactId: project.feedback.artifact_id,
      criterionId: finding.criterion_id, message: finding.message });
  }
  function chooseTarget(note: RevisionNote, targetId: string) {
    if (!selectableFeedback || !project?.feedback
      || !readRevisionNotes(project.feedback)?.includes(note)) return;
    const targets = validatedTargets(note, saved?.feedback_source, project.feedback.artifact_id);
    if (!targets?.some(target => target.target_id === targetId)) return;
    const target = targets.find(item => item.target_id === targetId)!;
    setSelectedFeedback(null);
    setSelectedCard(document.querySelector(`[data-card-id="${targetId}"]`) ? { id: targetId } : null);
    requestAnimationFrame(() => {
      const field = document.querySelector<HTMLElement>(`[data-revision-target="${targetId}"]`);
      revealWorkspaceTarget(field);
      field?.scrollIntoView({ block: "center" });
      const input = field?.querySelector<HTMLInputElement | HTMLTextAreaElement>("input, textarea");
      if (input) input.focus({ preventScroll: true });
      else field?.querySelector<HTMLButtonElement>(".story-edit-button")?.click();
    });
  }
  function openWorkspaceSource(target: ScreenplaySourceTarget) {
    if (target.kind === "outline") {
      revealWorkspaceTarget(document.getElementById("workspace-outline"));
      return;
    }
    if (target.kind === "plan" || target.id === "workspace-draft") setPlanReading(null);
    requestAnimationFrame(() => {
      const field = target.kind === "plan"
        ? document.querySelector<HTMLElement>(`.working-draft [data-revision-target="${target.id}"]`)
        : document.getElementById(target.id);
      if (!field) return;
      revealWorkspaceTarget(field);
      revealSceneInViewport(field, "center");
      if (target.kind === "plan") {
        const input = field.querySelector<HTMLElement>("textarea, input");
        if (input) input.focus({ preventScroll: true });
        else field.querySelector<HTMLButtonElement>(".story-edit-button")?.click();
      } else {
        field.focus({ preventScroll: true });
        if (target.selection && field instanceof HTMLTextAreaElement) field.setSelectionRange(...target.selection);
      }
    });
  }
  function openScreenplaySource(sceneId: string | null, target: ScreenplaySourceTarget) {
    if (!project?.screenplay) return;
    setSourceTrip({ projectId: project.id, scriptId: project.screenplay.id, sceneId, target });
    openWorkspaceSource(target);
  }
  function returnToScreenplay() {
    if (!activeSourceTrip?.sceneId) return;
    const button = document.querySelector<HTMLButtonElement>(`[data-script-scene="${CSS.escape(activeSourceTrip.sceneId)}"]`);
    const target = button ?? document.getElementById("workspace-script");
    revealWorkspaceTarget(target);
    target?.focus({ preventScroll: true });
    button?.click();
    setSourceTrip(null);
  }
  function downloadBackup() {
    if (!project) return;
    const url = URL.createObjectURL(new Blob([JSON.stringify(project, null, 2)],
      { type: "application/json" }));
    const link = document.createElement("a");
    link.href = url; link.download = `firstframe-${project.id}.json`; link.click();
    URL.revokeObjectURL(url);
  }

  const canUsePlan = (generation: PlanGeneration) => !busy && !dirty && generation.critic_status !== "pending"
    && generation.applied_revision === null && !!project?.applicable_plan_ids?.includes(generation.id)
    && generation.source_revision <= project.revision
    && project.plan_generations?.some(item => item.id === generation.id && sameJson(item, generation));
  function adoptPlan(generation: PlanGeneration) {
    if (!project || !canUsePlan(generation)) return;
    const first = !project.draft;
    void run("Đang giữ lịch sử và nhận bản đề xuất…", async () => {
      const local = autosave.getSnapshot().project;
      if (!local || local.id !== project.id || !sameJson(editableProject(local), editableProject(project))
          || !local.applicable_plan_ids?.includes(generation.id)
          || !local.plan_generations?.some(item => item.id === generation.id && sameJson(item, generation)))
        throw new OperationError("Nguồn đã thay đổi. Hãy kiểm tra bản đang viết và thử lại.");
      const applied = await projectRequest(`/${project.id}/plans/${generation.id}/accept`, "POST", {revision: project.revision});
      if (activeProjectId.current !== project.id || applied.id !== project.id || applied.revision !== project.revision + 1
          || !sameJson(applied.draft, generation.draft)
          || !applied.plan_generations?.some(g => g.id === generation.id && g.applied_revision === applied.revision))
        throw new UiError("", {code:"invalid_provider_response"});
      accept(applied);
      setSelectedFeedback(null);
      setPlanReading(null);
      if (first && !library) setPendingStage("workspace-draft");
      setNotice(first ? "Đã dùng khung truyện này làm Story plan đang viết."
        : "Đã nhận bản đề xuất. Bản trước được giữ trong lịch sử; có thể sửa và nhận phản hồi riêng.");
    }, first && !library);
  }

  const proposals = project && <>
        {!!project.plan_generations?.length && <section className="panel version-history" aria-label={planText("Các bản do Firstframe tạo")}>
          <h2>{planText("Các bản do Firstframe tạo")}</h2>
          <p>{planText("Đọc đề xuất và ý đồ đi cùng. Khi bạn chọn dùng, đề xuất trở thành bản đang viết.")}</p>
          {[...project.plan_generations].reverse().filter(g => g.id !== visiblePlanReading?.generation.id).map(generation => <details key={generation.id}>
            <summary>{generation.draft.title} · {generation.applied_revision === null ? planText("Bản đề xuất") : planText("Đã dùng làm bản nháp")}
              {generation.critic_status === "pending" ? (" " + planText("· Đang góp ý"))
                : generation.critic_status !== "reviewed" || !generation.feedback_source ? (" " + planText("· Chưa có góp ý hợp lệ")) : (" " + planText("· Có góp ý riêng"))}</summary>
            <WritingNotice source={generation} stage="planning" />
            <p className="storage-note preserve-lines">{planText("Lượt tạo")} {generation.id} {planText("· nguồn revision")} {generation.source_revision}.
              {generation.applied_revision !== null && (" " + planText("Đã nhận tại revision {0}. Bản đang viết có thể đã được sửa hoặc review sau đó.", generation.applied_revision))}</p>
            {generation.critic_status === "pending" ? <>
              <p role="status">{planText("Đang góp ý. Bạn có thể đọc đề xuất đã lưu.")}</p>
              <button type="button" className="secondary" disabled={!!busy} onClick={event => {
                const summary = event.currentTarget.closest("details")?.querySelector("summary");
                void run("Đang cập nhật góp ý đã lưu…", async () => {
                  await inspectProject();
                  requestAnimationFrame(() => {
                    if (document.activeElement === document.body && summary?.isConnected) summary.focus();
                  });
                }, true, {readOnly: true});
              }}>{planText("Cập nhật góp ý đã lưu")}</button>
            </> : (generation.critic_status !== "reviewed" || !generation.feedback_source) && <p className="form-message">
              {generation.critic_error_code === "unsafe_suggestion" || generation.critic_error_code === "generated_language_mismatch" ? problemText({code: generation.critic_error_code, planReview:true}, language)
                : planText("Bản phác thảo đã được giữ; lượt tạo này chưa có góp ý hợp lệ. Bạn có thể dùng bản này, tự sửa và nhận phản hồi riêng mà không cần tạo lại.")}</p>}
            {!project.draft && generation.applied_revision === null ? <PlanSourceChoices context={generation.context} />
              : <details className="feedback-context">
                <summary>{planText("Ý đồ khi tạo bản này")}</summary>
                <IntentDetails context={generation.context} />
              </details>}
            <p className="preserve-lines">{generation.draft.logline}</p>
            {generation.draft.sections.map((section, i) => <div key={i}>
              <h3>{sectionLabels[section.title] ?? section.title}</h3>
              <p className="preserve-lines">{section.content}</p>
            </div>)}
            {generation.feedback && generation.feedback_source && <>
              <FeedbackIntent source={generation.feedback_source} projectId={project.id} artifactId={generation.feedback.artifact_id} />
              <StoryFeedback evaluation={generation.feedback} uiLanguage={language} source={generation.feedback_source} />
            </>}
            {generation.applied_revision === null && <>
              {!project.applicable_plan_ids?.includes(generation.id) && <p className="form-message">
                {planText("Nguồn hoặc bản đang viết đã thay đổi; đề xuất này chỉ để tham khảo.")}</p>}
              {dirty && <p className="form-message">{planText("Có sửa chưa lưu. Chưa thể nhận đề xuất để bảo vệ bản đang viết.")}</p>}
              <button disabled={!canUsePlan(generation)} onClick={() => adoptPlan(generation)}>
                {project.draft ? planText("Dùng bản đề xuất này") : planText("Dùng khung này")}</button>
            </>}
          </details>)}
        </section>}
  </>;

  // Capture focus before the async request disables its trigger.
  function closeProjectMenuOnSuccess(trigger: HTMLElement) {
    const switcher = trigger.closest<HTMLDetailsElement>(".project-switcher");
    const wasFocused = document.activeElement === trigger;
    return () => {
      if (!switcher?.open) return;
      switcher.open = false;
      if (wasFocused && (document.activeElement === trigger || document.activeElement === document.body)) {
        switcher.querySelector("summary")?.focus({ preventScroll: true });
      }
    };
  }

  const showLanguages = process.env.NEXT_PUBLIC_ENABLE_UI_LANGUAGE === "true";
  const ideaHelp = <p className="storage-note" id="idea-help">{briefText("Một cử chỉ, âm thanh hay chuyện vui/khó xử đều có thể bắt đầu câu chuyện.")}</p>;
  const targetHint = (source: "project" | "outline" | "screenplay", id?: string) => project &&
    <WritingTarget project={project} saved={saved} source={source} id={id} failed={!!saveError} saving={saving} />;
  const writingLanguage = project && <div className="writing-language workspace-form-field">
    <label htmlFor="response-language">{showLanguages ? briefText("Ngôn ngữ sáng tác") : "Ngôn ngữ đầu ra"}</label>
    <select id="response-language" data-tour="language" aria-describedby="writing-target writing-language-hint"
      value={project.response_language} onChange={event =>
        setProject({ ...project, response_language: event.target.value as ResponseLanguage })}>
      {Object.entries(responseLanguageLabels).map(([value, label]) =>
        <option key={value} value={value}>{value === "auto" ? (en ? "Automatic" : "Tự nhận diện") :
          en ? writingLanguageNames[value as ResponseLanguage] : label}</option>)}
    </select>
    <button type="button" className="secondary" aria-expanded={writingHelp} aria-controls="writing-help"
      aria-label={briefText("Về ngôn ngữ sáng tác")} title={briefText("Về ngôn ngữ sáng tác")}
      onClick={() => setWritingHelp(open => !open)}>?</button>
    {targetHint("project", "writing-target")}
    <div id="writing-help" hidden={!writingHelp}>
      <p className="storage-note" id="writing-language-hint">{en
      ? "For new content created by Firstframe. Your current draft stays as written."
      : "Dùng cho nội dung Firstframe tạo mới. Bản đang viết được giữ nguyên."}</p>
      <p className="storage-note">{briefText("Chọn tiếng Việt hoặc tiếng Anh để dùng cho mọi yêu cầu mới. Khi tự nhận diện, Firstframe dựa vào ý tưởng hiện tại, riêng khi làm việc với cảnh sẽ dựa vào ý tưởng của bản nguồn. Lượt tạo nháp đang chạy giữ tiếng đã chọn lúc bắt đầu.")}</p>
    </div>
  </div>;

  const projectToolbar = (
      <nav className="project-toolbar panel" aria-label={tr("Dự án")}>
        <label htmlFor="project-picker">{tr("Dự án của bạn")}</label>
        <select id="project-picker" aria-describedby="project-storage" value={project?.id ?? ""} disabled={!!busy}
          onChange={(event) => {
            const id = event.target.value;
            const close = closeProjectMenuOnSuccess(event.currentTarget);
            tour.pause();
            void run("Đang lưu và mở dự án…", async () => {
              await persist();
              openProject(await projectRequest(`/${id}`));
              close();
            });
          }}>
          <option value="" disabled>{tr("Chọn dự án")}</option>
          {projects.map((item) => <option key={item.id} value={item.id}>{item.title}</option>)}
        </select>
        {!library && <button data-tour="new-project" disabled={!!busy} onClick={event => {
          const close = closeProjectMenuOnSuccess(event.currentTarget);
          const ticket = tour.begin("create");
          void run("Đang tạo dự án…", async () => {
            try {
              await persist();
              const created = await projectRequest("", "POST");
              openProject(created); tour.succeeded(ticket, created.id);
              close();
            } catch (caught) { tour.failed(ticket); throw caught; }
          });
        }}>{tr("Dự án mới")}</button>}
        {!library && (recoverImport || process.env.NEXT_PUBLIC_SCREENPLAY_IMPORT==="true") &&
          <button type="button" className="secondary" disabled={!!busy} aria-haspopup="dialog"
            onClick={()=>{tour.pause();setImporting(true);}}>{en?"Import screenplay":"Nhập kịch bản"}</button>}
        {project?.import_version_id && <button type="button" className="secondary" disabled={!!busy}
          aria-haspopup="dialog" onClick={()=>{tour.pause();setSourceId(project.id);}}>{libraryText("Xem bản gốc")}</button>}
        <p className="storage-note" id="project-storage">{googleAuthEnabled()
          ? tr("Dự án lưu theo tài khoản Google.")
          : tr("Dự án lưu trên máy đang chạy FirstFrame.")}</p>
      </nav>
  );

  const storyPlanProgressSlot = !library && <div className="story-plan-progress-slot" ref={setStoryPlanProgressHost} />;
  const completedPlan = operationTiming?.kind === "plan" && operationTiming.finishedAt !== null && !operationFailed;
  const operationProgress = !!steps.length && operationTiming && <details className="operation-details"
    open={operationTiming.finishedAt === null || operationFailed}
    data-progress-stage={`workspace-${operationTiming.kind === "analyze" ? "choices" : ["plan", "review"].includes(operationTiming.kind) ? "draft" : operationTiming.kind.startsWith("scene-") ? "outline" : "script"}`}>
    <summary>{en
      ? operationTiming.finishedAt === null ? "Working…" : operationFailed ? "See the error and saved work" : "See the last operation"
      : operationTiming.finishedAt === null ? "Đang xử lý…" : operationFailed ? "Xem lỗi và phần đã giữ" : "Xem tiến trình lần vừa hoàn tất"}</summary>
    <OperationProgress steps={steps} failed={operationFailed}
      rejectionShown={failure instanceof UiError && ["author_intent_conflict","generated_language_mismatch","unsafe_suggestion"].includes(failure.problem.code)}
      timing={operationTiming} stopping={foreground.stopping} dirty={dirty} language={language} reading={!!visiblePlanReading} />
  </details>;

  return (
    <main className={`page-shell story-workspace${library ? " library-workspace" : ""}`} data-desktop-stage="workspace-idea"
      onCompositionStartCapture={() => autosave.setComposing(true)} onCompositionEndCapture={() => autosave.setComposing(false)}><div className="workspace">
      {project?.import_version_id && project.id===sourceId && <ImportSource key={project.id}
        projectId={project.id} versionId={project.import_version_id} close={()=>setSourceId(null)}/>}
      {importing && <ImportDialog onClose={()=>setImporting(false)} persist={()=>persist(true)} open={next=>{
        openProject(next);
        setImporting(false);
        const menu=document.querySelector<HTMLDetailsElement>(".project-switcher");
        if(menu) menu.open=false;
        const script=next.screenplay;
        if(script?.scenes[0]) setAdoptedScene({scriptId:script.id,sceneId:script.scenes[0].id});
      }} />}
      <header className="intro">
        <p className="eyebrow">{tr("Câu chuyện của bạn. Kịch bản đầu tiên của bạn.")}</p>
        <h1 id="workspace-title" tabIndex={-1}>
          <svg width="28" height="28" viewBox="0 0 36 36" aria-hidden="true">
            <path fill="currentColor" d="M1 3h23v6H7v21H1zM11 13h23v6H17v14h-6zM21 23h10v6H21z" />
          </svg>
          FirstFrame
        </h1>
        <p className="workspace-mode-label">{library ? tr("Bản đã lưu") : tr("Không gian viết")}</p>
        {!library && <OnboardingTour tour={tour} context={tourContext} ready={workspaceLoadState === "ready"}
          progressHost={tourProgressHost} retryRuns={lookup?.retry}
          openingRun={busy === openingSavedRun ? operationText(busy) : null}
          guide={{ ...guideFacts(project, tourContext), dirty, saving, saveError: !!saveError,
            runStatus: project ? lookup?.status ?? "loading" : "ready",
            languageRequired: !!error && languageSelectionRequired, blocked: !!projectBlockingRun }}
          empty={projectsListed && !projects.length} busy={!!busy} error={error}
          ideaAction={ideaAction} answers={project?.answers ?? []}
          questionCount={project?.analysis?.missing_information.length ?? 0} />}
        <LanguagePicker />
        <a className="workspace-page-link" href={library ? "/workspace" : "/library"} onClick={event => {
          event.preventDefault();
          openWorkspacePage(library ? "/workspace" : "/library");
        }}>{library ? tr("← Quay lại viết") : tr("Bản đã lưu")}</a>
        <p className="tagline">{tr("Một khoảnh khắc nhỏ cũng đủ để bắt đầu.")}</p>
        <p className="summary">{tr("Ghi lại điều bạn thấy, nghe hoặc nhớ. Cùng làm rõ điều muốn kể, đọc bản phác thảo câu chuyện rồi tự sửa theo ý bạn.")}</p>
        {library && projectToolbar}
      </header>
      <div className="workspace-layout">
      {!library && <WorkspaceNavigation mobileHost={mobileNavigationHost} project={project} draftRun={viewedDraftRun?.project_id===project?.id?viewedDraftRun:null} briefChanged={briefChanged}
        tourStep={tour.state.record?.status === "active" && !busy ? tour.state.record.stepId : undefined} />}
      <div className="workspace-content" onFocus={event => {
        // Keep each keyboard stop on the way back to Resume tour below the pinned controls.
        const node = event.target;
        if (tour.state.record?.status === "paused" && tour.state.record.stepId === "save"
          && tourProgressHost?.querySelector(".tour-notice") && node.matches(":focus-visible")
          && !node.closest(".workspace-controls, dialog, [popover]")) revealSceneInViewport(node);
      }}>
      {!library && !project && projectToolbar}
      {busy && !assisting && !steps.length && <p className="operation-status" role="status">{operationText(busy)}</p>}
      {!project && error && <p className="error" role="alert">{displayError}</p>}
      {notice && <p className="operation-status" role="status">{noticeText}</p>}
      {!project && !busy && <section className="panel empty-project">
        <h2>{tr("Ghi lại khoảnh khắc của bạn")}</h2>
        <p>{tr("Chọn “Dự án mới”, kể một khoảnh khắc bạn nhớ rồi lưu để quay lại viết tiếp. Chưa cần biết toàn bộ câu chuyện sẽ đi tới đâu.")}</p>
        {!library && !error && <SampleProjectLink />}
        {error && <button onClick={() => window.location.reload()}>{tr("Thử kết nối lại")}</button>}
      </section>}
      {project && <>
        {!library && <div className="workspace-controls" ref={setTourProgressHost}>
        <div className="save-toolbar" data-tour="save" tabIndex={-1}>
          <details name="project-actions" className="project-switcher">
            <summary><span className="save-project-title" title={project.title}>{project.title}</span><span aria-hidden="true"> · </span>{tr("Đổi hoặc tạo dự án")}</summary>
            {projectToolbar}
          </details>
          <div className="workspace-mobile-nav-slot" ref={setMobileNavigationHost} />
          <p id="save-status" role="status" tabIndex={-1}>{en
            ? saving ? "Saving…" : saveError ? "Could not save · Your edits are preserved" : dirty ? "Changes will save automatically" : "Saved"
            : saving ? "Đang lưu…" : saveError ? "Chưa lưu được · Bản đang sửa vẫn được giữ" : dirty ? "Có thay đổi · Sẽ tự lưu" : "Đã lưu"}</p>
          {visiblePlanReading && <button type="button" className="secondary" style={{minHeight:44}} aria-controls="plan-checkpoint-logline"
            onClick={() => openWorkspaceTarget("plan-checkpoint-logline")}>{tr("Đọc Story plan đã lưu")}</button>}
          {saveError && <>
            <p id="save-error" className="error" role="alert" tabIndex={-1}>{displaySaveError}</p>
            <button type="button" aria-describedby="save-error" disabled={!!busy || saving} onClick={event => {
              const status = document.getElementById("save-status");
              if (event.currentTarget === document.activeElement) status?.focus();
              void run("Đang đối chiếu kết quả lưu…", async () => {
                await persist(true);
                setNotice("Đã lưu thay đổi.");
                status?.focus();
              }, false, {keepPreviewOnError: true});
            }}>{en ? "Retry save" : "Thử lưu lại"}</button>
          </>}
          {activeSourceTrip?.sceneId && <button type="button" className="secondary" disabled={!!busy} onClick={returnToScreenplay}>{tr("Về cảnh đang viết")}</button>}
          <details name="project-actions" className="save-more"><summary>{en ? "Save options" : "Tùy chọn bản lưu"}</summary><div>
          <button data-tour-action="save" disabled={!!busy || saving || !dirty} onClick={() => void run("Đang lưu…", async () => {
            await persist(true); setNotice("Đã lưu thay đổi.");
          }, false, {keepPreviewOnError: true})}>{en ? "Save changes" : "Lưu thay đổi"}</button>
          <button className="secondary" onClick={downloadBackup}>{en ? "Download JSON backup" : "Tải bản sao JSON"}</button>
          <button className="secondary" disabled={!!busy || saving} onClick={() => {
            if ((dirty || saveError) && !window.confirm(en ? "Reopening discards unconfirmed edits. Download a JSON backup first if needed. Reopen the saved version?" : "Mở lại sẽ bỏ phần chưa xác nhận lưu trên màn hình. Hãy tải bản sao JSON trước nếu cần giữ. Bạn muốn mở lại bản trên máy chủ?")) return;
            tour.pause();
            void run("Đang mở lại bản đã lưu…", async () => {
              accept(await projectRequest(`/${project.id}`));
              setNotice("Đã mở lại bản đã lưu. Không tạo lại hoặc gọi Firstframe.");
            }, false, {keepPreviewOnError: true});
          }}>{en ? "Reopen saved version" : "Mở lại bản đã lưu"}</button>
          </div></details>
          <details name="project-actions" className="save-project-context" key={project.id}>
            <summary title={project.title}>{project.title}</summary>
            <p>{project.title}</p>
          </details>
          {sketchStream.button}
          <div ref={setDraftStopHost} style={{display:"contents"}} />
          {(foreground.button || planning || reviewFailed) && <div className={planning || reviewFailed ? "save-plan-progress" : undefined} style={{flexWrap:"wrap"}}>
            {foreground.button}
            {reviewFailed ? <p role="alert">{en ? "No valid feedback yet" : "Chưa có góp ý hợp lệ"}</p>
              : planning && !foreground.stopping && !(visiblePlanReading && foreground.button) && <p role="status">{en ? "Creating the story plan" : "Đang tạo Story plan"}</p>}
            {(planning || reviewFailed) && <button type="button" id="view-plan-progress" className="secondary" aria-controls="workspace-operation"
              onClick={() => openWorkspaceTarget("workspace-operation")}>{en ? "View progress" : "Xem tiến độ"}</button>}
          </div>}
          {error && error !== saveError && <p id="workspace-error" tabIndex={-1} className="error" role="alert">{displayError}</p>}
          {project.draft && !busy && operationFailed && (operationTiming?.kind === "review" || operationTiming?.kind === "plan") &&
            <button type="button" className="secondary" onClick={() => openWorkspaceTarget("draft-editor-title")}>
              {en ? "Continue writing" : "Tiếp tục tự viết"}
            </button>}
          {failure instanceof UiError && failure.problem.code === "author_intent_conflict" &&
            <button type="button" className="secondary" onClick={() => openWorkspaceTarget("idea")}>{operationText("Đối chiếu chất liệu")}</button>}
          {error && languageSelectionRequired && <button type="button" className="secondary"
            onClick={() => openWorkspaceTarget("response-language")}>{showLanguages && !en ? "Chọn ngôn ngữ sáng tác" : briefText("Chọn ngôn ngữ đầu ra")}</button>}
        </div>
        </div>}
        {!library && recoveryEnabled() && <StreamRecovery key={project.id} projectId={project.id}/>}
        {library && error && <p className="error" role="alert">{displayError}</p>}
        {!library && saved && <WorkspaceTools key={project.id} project={project} saved={saved} dirty={dirty} busy={!!busy} hasSaveError={!!saveError} run={projectBlockingRun} steps={steps} timing={operationTiming && {...operationTiming, failed:operationFailed}} briefChanged={briefChanged}
          storyPlanProgressHost={storyPlanProgressHost} secondaryToolsHost={secondaryToolsHost} />}
        {currentPlanReading && <div data-progress-stage="workspace-draft">
          {visiblePlanReading && <PlanCheckpointReader stopping={planning && foreground.stopping} reading={visiblePlanReading} onClose={() => setPlanReaderOpen(false)}
            firstProposal={!project.draft && visiblePlanReading.generation.applied_revision === null}
            onUse={canUsePlan(visiblePlanReading.generation) ? () => adoptPlan(visiblePlanReading.generation) : undefined}
            onEditIntent={() => openWorkspaceTarget("idea")} />}
          <button type="button" className="secondary" id="workspace-reopen-plan-reading" hidden={!!visiblePlanReading}
            onClick={() => setPlanReaderOpen(true)}>{tr("Mở bản đọc sớm")}</button>
        </div>}
        {(!completedPlan || visiblePlanReading || !project.draft) && operationProgress}
        {visiblePlanReading && storyPlanProgressSlot}
        {/* Modal dialogs escape inert ancestors; their own fieldset locks edits while Close stays usable. */}
        {!library && <fieldset inert={lockFields} aria-busy={lockFields} className="project-fields">
          <WorkspaceStage key={`${project.id}:idea`} id="workspace-idea" tourStep="idea" title={workspaceStepLabels.idea}
            complete={!!project.analysis && !briefChanged} preview={project.idea || briefText("Bắt đầu bằng một khoảnh khắc nhỏ.")}>
            {showLanguages && writingLanguage}
            <label htmlFor="idea">{briefText("Khoảnh khắc, kỷ niệm hoặc tình huống của bạn")}</label>
            {!showLanguages && ideaHelp}
            <textarea id="idea" maxLength={5000} value={project.idea} rows={5}
              aria-describedby="idea-help"
              placeholder={briefText("Ví dụ: Tôi về muộn. Mẹ để phần cơm trên bàn, chỉ hỏi có cần hâm lại không. Tôi nhớ tiếng chiếc quạt quay trong lúc hai mẹ con ngồi ăn.")}
              onChange={(event) => setProject({ ...project, idea: event.target.value })} />
            {briefChanged && (project.analysis || project.draft) && <p className="form-message">{briefText("Ý tưởng đã thay đổi. Làm rõ lại trước khi tạo bản phát triển mới; bản thảo và câu trả lời trước đó sẽ được giữ trong lịch sử.")}</p>}
            {needsAnalysis && <button data-tour-action="analyze" disabled={!projectBlockingRun&&!project.idea.trim()}
              onClick={() => projectBlockingRun ? void startDraftRun(projectBlockingRun) : action("analyze")}>{ideaAction}</button>}
            {showLanguages && ideaHelp}
            {!project.analysis && !project.draft && <SampleProjectLink />}
            <label htmlFor="constraints">{briefText("Điều bạn muốn giữ hoặc giới hạn thực hiện (tùy chọn)")}</label>
            <textarea id="constraints" className="short-textarea" rows={3}
              value={project.constraints.join("\n")}
              placeholder={briefText("Mỗi dòng một ý, ví dụ: giữ sự lặng lẽ; chưa cần kết thúc rõ; chỉ hai nhân vật.")}
              onChange={(event) => setProject({ ...project, constraints: event.target.value.split("\n") })} />
            <details className="idea-settings"><summary>{showLanguages ? briefText("Tên dự án và thời lượng (tùy chọn)") : "Tên dự án, ngôn ngữ và thời lượng (tùy chọn)"}</summary>
            <div className="workspace-form-fields">
            <div className="workspace-form-field">
            <label htmlFor="project-title">{briefText("Tên dự án")}</label>
            <input id="project-title" maxLength={200} value={project.title}
              onChange={(event) => setProject({ ...project, title: event.target.value })} />
            </div>
            {!showLanguages && writingLanguage}
            <BriefDuration constraints={project.constraints}
              onChange={constraints => setProject({ ...project, constraints })} />

            </div>
            </details>
          </WorkspaceStage>
          {saved && <details className="workspace-author-context">
            <summary>{briefText("Ý đồ và lựa chọn đã lưu")}{dirty && <span>{briefText("Có thay đổi chưa lưu")}</span>}</summary>
            <AuthorIntentCard context={saved.author_context} revision={saved.revision} dirty={dirty} canEditAnswers={!briefChanged} />
          </details>}
          {project.analysis && !briefChanged && <WorkspaceStage key={`${project.id}:choices:${project.analysis.artifact_id}`}
            id="workspace-choices" tourStep="choices" title={workspaceStepLabels.choices} complete={!!project.draft}
            preview={project.analysis.missing_information.length===0 ? briefText("Đã đủ thông tin để tiếp tục.") :
              briefText("{0}/{1} câu đã trả lời · Mở để xem hoặc sửa", project.analysis.missing_information.filter((_, i) => project.answers[i]?.trim()).length, project.analysis.missing_information.length)}>
            <div>
            {targetHint("project")}
            <WritingNotice source={project.analysis} stage="reasoning" />
            <ClarificationConversation key={`${project.id}:${project.analysis.artifact_id}`}
              aiSuggestions={project.analysis.ai_suggestions ?? []}
              onEditBrief={() => { const input=document.getElementById("idea"); revealWorkspaceTarget(input); input?.focus(); input?.scrollIntoView({block:"center"}); }}
              summary={project.analysis.summary} questions={project.analysis.missing_information} answers={project.answers}
              thinking={!!busy && operationTiming?.kind === "analyze"} confirmationKey={decisionKey} idea={project.idea} constraints={project.constraints} hasDraft={!!project.draft}
              retained={saved?.author_context?.clarifications.filter(item => item.input_index === null) ?? []}
              confirmLabel={storyPlanActionLabel(!!project.draft, language)}
              onAskMore={() => action("analyze")} onConfirm={() => action("plan", decisionKey)}
              onChange={(index, value) => setProject(current => {
                if (!current) return current;
                const answers = Array.from({ length: Math.max(current.answers.length, index + 1) },
                  (_, i) => i === index ? value : current.answers[i] ?? "");
                return { ...current, answers };
              })} />
            </div>
          </WorkspaceStage>}
          <DraftRunPanel startedRunId={startedRunId} stopHost={draftStopHost} targetHint={targetHint("project")} key={`draft-run:${project.id}`} project={project} opened={openedRun?.project_id===project.id?openedRun:null} onStart={startDraftRun} onLookup={setRunLookup} onViewedRun={setViewedDraftRun}
            visible={currentStage==='draft-run'}
            registerFlush={registerCandidateFlush}
            onAdopt={async(selected,revision,sceneId)=>{await run("Đang giữ bản hiện tại và nhận bản nháp…",async()=>{
              const next=await persist();if(!next)return;const adopted=await confirmedAdoption(
                ()=>projectRequest(`${runPath(next.id,selected.id)}/adopt`,"POST",{revision:next.revision,candidate_revision:revision}),
                ()=>runRequest(runPath(next.id,selected.id)),()=>projectRequest(`/${next.id}`),revision);
              accept(adopted);setAdoptedScene(sceneAfterAdoption(adopted.screenplay,sceneId));
            })}}/>
          {!project.draft && !!project.plan_generations?.length && !visiblePlanReading && <section className="panel form-stack" data-workspace-stage="workspace-draft">
            <h2 id="workspace-draft" data-tour="draft" tabIndex={-1}>Story plan</h2>
            {proposals}
          </section>}
          {project.draft && <section hidden={!!visiblePlanReading && visiblePlanReading.generation.applied_revision !== null
            && JSON.stringify(project.draft) === JSON.stringify(visiblePlanReading.generation.draft)} className="panel form-stack working-draft" data-workspace-stage="workspace-draft">
            <h2 id={visiblePlanReading ? undefined : "workspace-draft"} data-tour="draft" tabIndex={-1}>{workspaceStepLabels.draft}</h2>
            {selectedFeedback && !selectedCard && <aside className="revision-note" aria-labelledby="selected-feedback-title">
              <h4 id="selected-feedback-title" tabIndex={-1}>{feedbackText("Góp ý bạn đang cân nhắc")}</h4>
              <p>{feedbackGuidance[language]}</p>
              <p className={currentFeedback ? "operation-status" : "form-message"} role="status">
                {currentFeedback ? feedbackText("Góp ý đọc bản hiện tại. Bạn tự chọn phần muốn sửa bên dưới.")
                  : feedbackText("Góp ý này thuộc bản trước. Giữ làm tham khảo; chưa có đánh giá cho nội dung đang sửa.")}</p>
              <p className="preserve-lines">{selectedFeedback.message}</p>
              <FeedbackIntent source={saved?.feedback_source} projectId={selectedFeedback.projectId} artifactId={selectedFeedback.artifactId} />
              <p>{feedbackText("Sửa trực tiếp theo ý bạn, rồi lưu và nhận phản hồi trên bản mới. Khi đọc lại, hãy tự giải thích vì sao bạn sửa hoặc giữ cách kể của mình.")}</p>
              <button type="button" className="secondary" onClick={() => {
                setSelectedFeedback(null);
                document.getElementById("draft-editor-title")?.focus();
              }}>{feedbackText("Bỏ chọn góp ý này")}</button>
            </aside>}
            <StoryPlanEditor key={`${project.id}:${draftEditorRevision}`} draft={project.draft} disabled={!!busy}
              feedbackPreviews={currentFeedback && project.feedback && feedbackSource
                ? storyFeedbackPreviews(project.feedback, feedbackSource) : undefined}
              dirty={dirty} onChange={updateDraftField} selectedCardId={selectedCard?.id} onSelectCard={card => {
                const previous = selectedCard?.id;
                setSelectedCard(card);
                if (!card && previous) requestAnimationFrame(() => document.querySelector<HTMLButtonElement>(`[data-card-id="${previous}"] .card-feedback-trigger`)?.focus({preventScroll: true}));
              }}
              inspector={label => selectedCard && <CardFeedback draft={project.draft} manual={!project.analysis} cardId={selectedCard.id} label={label}
                evaluation={project.feedback} source={feedbackSource}
                current={!!currentFeedback} selected={selectedFeedback ? { message: selectedFeedback.message } : null}
                onClose={() => {
                  const id = selectedCard.id; setSelectedCard(null); setSelectedFeedback(null);
                  requestAnimationFrame(() => document.querySelector<HTMLButtonElement>(`[data-card-id="${id}"] .card-feedback-trigger`)?.focus());
                }} onReview={() => action("review")} />} />
            {completedPlan && !visiblePlanReading && operationProgress}
            {targetHint("project")}
            {!selectedCard && <ReviewPlanButton draft={project.draft} manual={!project.analysis} onReview={() => action("review")} />}
            {!project.analysis && <p className="storage-note">{en
              ? "Feedback uses your saved plan. You can leave sections blank. Clarification is only needed for another proposal."
              : "Góp ý dùng khung đã lưu, kể cả khi còn phần trống. Chỉ cần làm rõ ý tưởng nếu bạn muốn một phương án khác."}</p>}
            <button type="button" className="secondary" onClick={() => openWorkspaceTarget(needsAnalysis ? "idea" : "workspace-choices")}>
              {needsAnalysis ? (en ? "Clarify the idea for another plan" : "Làm rõ ý tưởng để có phương án khác")
                : (en ? "Review choices for another plan" : "Xem lại lựa chọn để có phương án khác")}
            </button>
        {project.feedback && <details id="workspace-feedback" tabIndex={-1} className="feedback-section" aria-label={feedbackText("Phản hồi")}><summary>{feedbackText("Toàn bộ góp ý")}</summary>
          <p className={currentFeedback ? "operation-status" : "form-message"} role="status">
            {currentFeedback ? feedbackText("Phản hồi cho đúng bản hiện tại.")
              : feedbackText("Nội dung đã thay đổi. Phản hồi dưới đây thuộc bản trước; hãy nhận phản hồi mới.")}
          </p>
          <FeedbackIntent source={saved?.feedback_source} projectId={project.id} artifactId={project.feedback.artifact_id} />
          {!selectableFeedback && !busy && <p className="storage-note">{feedbackText("Góp ý cũ hoặc chưa có đủ nguồn chỉ để tham khảo. Hãy nhận phản hồi cho đúng bản hiện tại trước khi chọn góp ý mới để tự sửa.")}</p>}
          <StoryFeedback evaluation={project.feedback} uiLanguage={language} onChoose={chooseFeedback}
            onTarget={chooseTarget} source={saved?.feedback_source?.project_id === project.id ? saved.feedback_source : null}
            selectedCriterion={selectedFeedback?.criterionId} selectionDisabled={!selectableFeedback} />
        </details>}
            {!visiblePlanReading && storyPlanProgressSlot}
          </section>}
          {saved && <SceneOutlineEditor targetHint={targetHint("outline")} key={project.id} project={project} saved={saved} dirty={dirty} error={displayError || displaySaveError}
            sourceTarget={activeSourceTrip?.target.kind === "outline" ? activeSourceTrip.target.target : null}
            onReturnToScreenplay={activeSourceTrip?.sceneId ? returnToScreenplay : undefined} onOpenSource={openWorkspaceSource}
            onSketch={input => {
              setSteps([{stage:"prepare",status:"active",occurrence:1}]);setOperationFailed(false);
              setOperationTiming({kind:"scene-sketches",startedAt:performance.now(),finishedAt:null});
              return run("Đang phác một cảnh trên máy…",async()=>{
                try {
                  const next=await persist();if(!next)return;
                  setSteps(items=>applyProgress(items,{stage:"prepare",status:"completed"}));
                  const result = await foreground.send(next,"scene-sketches",event=>setSteps(items=>applyProgress(items,event)),language,input);
                  if (!result) return;
                  accept(result);
                  setNotice("Đã giữ ảnh xem trước riêng; chưa thay ảnh đã chọn. Hãy đối chiếu nguồn rồi chọn giữ hoặc bỏ.");
                } catch(caught){setOperationFailed(true);throw caught;}
                finally{setOperationTiming(t=>t?{...t,finishedAt:performance.now()}:t);}
              },true);
            }}
            onSketchDecision={(id,decision)=>void run("Đang lưu lựa chọn hình phác…",async()=>{
              const next=await projectRequest(`/${project.id}/scene-sketches/${id}/${decision}`,"POST",{revision:currentRevision()});
              setSaved(next);setProject(current=>current?{...current,revision:next.revision,scene_sketches:next.scene_sketches,
                selected_scene_sketches:next.selected_scene_sketches,applicable_sketch_ids:next.applicable_sketch_ids}:current);
            })}
            sourceDirty={feedbackChanged}
            canUseProposal={!feedbackChanged && !project.pending_scene_proposal_id && !project.pending_staging_use && JSON.stringify(project.scene_outline) === JSON.stringify(saved.scene_outline)}
            onPreviewChange={(id: string, scenes: Scene[]) => setProject(current => current ? { ...current,
              pending_scene_previews: { ...current.pending_scene_previews, [id]: scenes } } : current)}
            onStagingEdit={(id, value) => setProject(current => current ? { ...current,
              pending_staging_edits: { ...current.pending_staging_edits, [id]: value } } : current)}
            onDiscardIdea={(proposalId, ideaId) => void run("Đang bỏ ý góp ý…", async () => {
              const next = await projectRequest(`/${project.id}/scene-proposals/${proposalId}/ideas/${ideaId}/discard`, "POST", { revision: currentRevision() });
              setSaved(next); setProject(current => {
                if (!current) return current;
                const edits = { ...current.pending_staging_edits }; delete edits[ideaId];
                return { ...current, revision: next.revision, scene_proposals: next.scene_proposals, staging_proposals: next.staging_proposals,
                  applicable_scene_proposal_ids: next.applicable_scene_proposal_ids, pending_staging_edits: edits };
              });
            })}
            onChange={(outline, proposalId, stagingUse) => setProject(current => {
              if (!current) return current;
              const use = stagingUse === undefined ? current.pending_staging_use : stagingUse ?? undefined;
              const owner = use && current.staging_proposals?.find(p => p.id === use.proposal_id);
              const idea = owner?.staging_ideas?.find(i => i.id === use?.idea_id);
              const value = idea && outline.scenes.find(s => s.id === owner?.target_scene_id)?.staging_choices[idea.field];
              return { ...current, scene_outline: outline,
                ...(proposalId !== undefined ? { pending_scene_proposal_id: proposalId ?? undefined } : {}),
                pending_staging_use: use ? { ...use, value: value ?? use.value } : undefined };
            })}
            onSuggest={(input: SceneSuggestionInput) => {
              setSteps([{ stage: "prepare", status: "active", occurrence: 1 }]); setOperationFailed(false);
              setOperationTiming({ kind: "scene-suggestions", startedAt: performance.now(), finishedAt: null });
              return run("Đang gợi ý cảnh từ nguồn đã chọn…", async () => {
                try {
                  const next = await persist(); if (!next) return;
                  setSteps(items => applyProgress(items, { stage: "prepare", status: "completed" }));
                  const result = await foreground.send(next, "scene-suggestions",
                    event => setSteps(items => applyProgress(items, event)), language, input);
                  if (!result) return;
                  accept(result); setNotice("Đã giữ đề xuất riêng. Hãy đọc, tự chỉnh rồi chọn dùng; cảnh đang viết chưa đổi.");
                } catch (caught) {
                  setOperationFailed(true); setSteps(items => items.map(s => s.status === "active" ? { ...s, status: "failed" } : s));
                  throw caught;
                } finally { setOperationTiming(t => t ? { ...t, finishedAt: performance.now() } : t); }
              }, true);
            }}
            onInspect={async()=>{let checked=false;await run("Đang kiểm tra đề xuất đã lưu…",async()=>{
              await inspectProject(false);checked=true;
            });return checked;}}
            onDiscard={proposalId => void run("Đang bỏ đề xuất cảnh…", async () => {
              const next = await persist(); if (!next) return;
              accept(await projectRequest(`/${next.id}/scene-proposals/${proposalId}/discard`, "POST", { revision: next.revision }));
            })}
            onStart={(versionId, replaceId) => void run("Đang giữ nguồn và mở dàn cảnh…", async () => {
              const next = await persist(); if (!next) return;
              accept(await projectRequest(`/${next.id}/scene-outline`, "POST", {
                revision: next.revision, source_version_id: versionId, replace_outline_id: replaceId,
              })); setNotice("Đã giữ nguồn story plan. Bạn có thể tự thêm cảnh; không gọi Firstframe.");
            })}
            onSave={() => void run("Đang lưu dàn cảnh…", async () => {
              await persist(); setNotice("Đã lưu thay đổi dàn cảnh và mọi sửa đang chờ trong dự án.");
            })}
            onPrepare={() => void run("Đang lưu bản nguồn viết tiếp…", async () => {
              const next = await persist();
              if (!next?.scene_handoff) throw new OperationError("Cần tên và diễn tiến cho từng cảnh trước khi chuẩn bị bản viết tiếp.");
              setNotice({outline: next.scene_handoff.version});
              const target=document.getElementById("workspace-script");revealWorkspaceTarget(target);target?.scrollIntoView({block:"start"});target?.focus({preventScroll:true});
            })} />}
          {saved && <ScreenplayEditor task={sceneTask}
            onStopTask={sceneTask && process.env.NEXT_PUBLIC_ASSISTANT_STOP !== "false"
              ? () => stopScene.current?.(sceneTask.input.request_id) : undefined}
            targetHint={targetHint("screenplay")} initialScene={adoptedScene} onInitialSceneOpened={()=>setAdoptedScene(null)} busy={!!busy} key={`script:${project.id}`} project={project} savedProject={saved} dirty={dirty}
            onOpenSource={openScreenplaySource} onOpenSavedVersion={openWorkspacePage}
            sketchProgress={sketchProgress} onSketchGenerate={createScreenplaySketch} onSketchInspect={inspectScreenplaySketches}
            onSketchDecision={(id, decision) => void run("Đang lưu lựa chọn hình phác kịch bản…", async () => {
              const baseline = autosave.getSnapshot().saved;
              if (baseline?.id !== project.id || baseline.screenplay?.id !== project.screenplay?.id) return;
              if (decision === "keep" && (autosave.dirty || !baseline.applicable_screenplay_sketch_ids?.includes(id))) {
                throw new OperationError("Hãy lưu kịch bản và kiểm tra nguồn ảnh trước khi giữ.");
              }
              const next = await projectRequest(`/${baseline.id}/screenplay-sketches/${id}/${decision}`, "POST", {revision: baseline.revision});
              if (next.id !== baseline.id || next.revision !== baseline.revision + 1 || autosave.getSnapshot().saved !== baseline) {
                throw new OperationError("Bản đang xem đã đổi. Hãy kiểm tra ảnh đã lưu.");
              }
              setSaved(next);
              setProject(current => current?.id === next.id ? {...current, revision: next.revision,
                screenplay_sketches: next.screenplay_sketches, selected_screenplay_sketches: next.selected_screenplay_sketches,
                applicable_screenplay_sketch_ids: next.applicable_screenplay_sketch_ids} : current);
            })}
            onDownloadPdf={(id,includeImages)=>run("Đang tải PDF bản đã chọn…",async()=>{
              await downloadScreenplayPdf(project.id,id,includeImages);
              setNotice("Đã tải PDF đúng bản kịch bản đã chọn.");
            },false,{readOnly:true})}
            onSelectSource={(input,read,previewRevision)=>run("Đang chọn đúng bản đã đọc và tải PDF…",async()=>{
              await persist();
              const source=autosave.getSnapshot().saved;if(source?.id!==project.id)return;
              const next=await selectReadScreenplay(source,input,read,previewRevision);
              setSaved(next);setProject(current=>current?{...current,revision:next.revision,screenplay_selections:next.screenplay_selections,screenplay_handoff:next.screenplay_handoff}:current);
              await downloadScreenplayPdf(source.id,input.request_id);
              setNotice("Đã giữ bản đã đọc và tải PDF. Sửa tiếp không đổi PDF của bản chọn này.");
            })}
            onSourceInspect={async()=>{let checked=false;await run("Đang kiểm tra nguồn xuất kịch bản đã lưu…",async()=>{
              await inspectProject(true);checked=true;
            });return checked;}}
            sourceDirty={feedbackChanged || JSON.stringify(project.scene_outline)!==JSON.stringify(saved.scene_outline)}
            onApply={(id,scene)=>void run("Đang kiểm tra phạm vi và nhận phương án…",async()=>{
              const next=await persist();if(!next)return;
              accept(await projectRequest(`/${next.id}/screenplay-proposals/${id}/apply`,"POST",{revision:next.revision,scene}));
              setNotice("Đã nhận đúng phạm vi và giữ bản trước trong lịch sử.");
            })}
            onUndoProposal={id=>void run("Đang đối chiếu và hoàn tác phương án…",async()=>{
              const next=await persist();if(!next)return;
              accept(await projectRequest(`/${next.id}/screenplay-proposals/${id}/undo`,"POST",{revision:next.revision}));
              setNotice("Đã hoàn tác lần nhận, giữ nguyên các phần ngoài cảnh đó.");
            })}
            onStructural={instructions=>void run("Đang tạo candidate cấu trúc riêng…",async()=>{
              const next=await persist();if(!next)return;
              const requestId=crypto.randomUUID();
              const opened=await startOrOpenDraftRun(next.id,{revision:next.revision,request_id:requestId,revision_instructions:instructions});
              setStartedRunId(opened.id===requestId ? requestId : null);
              setOpenedRun(opened);
              if(opened.id!==requestId)setNotice("Đã mở lượt chưa kết thúc. Yêu cầu thay đổi cấu trúc mới chưa gửi đến Firstframe. Bản đang viết vẫn được giữ.");
              setPendingStage("draft-run");
            })}
            onChange={(screenplay,proposalId)=>setProject(current=>current?{...current,screenplay,pending_screenplay_proposal_id:proposalId}:current)}
            canUse={!feedbackChanged&&!project.pending_screenplay_proposal_id&&!project.pending_scene_proposal_id&&!project.pending_staging_use
              &&JSON.stringify(project.screenplay)===JSON.stringify(saved.screenplay)&&JSON.stringify(project.scene_outline)===JSON.stringify(saved.scene_outline)}
            onPreview={(id,scene)=>setProject(current=>current?{...current,pending_screenplay_previews:{...current.pending_screenplay_previews,[id]:scene}}:current)}
            canNavigateReview={!feedbackChanged&&JSON.stringify(project.screenplay)===JSON.stringify(saved.screenplay)&&JSON.stringify(project.scene_outline)===JSON.stringify(saved.scene_outline)}
            onReview={input=>startSceneTask("feedback",input)} onReviewInspect={inspectSceneTask}
            onReviewDiscard={id=>void run("Đang lưu và bỏ lượt góp ý…",async()=>{
              const next=await persist();if(!next)return;
              accept(await projectRequest(`/${next.id}/screenplay-reviews/${id}/discard`,"POST",{revision:next.revision}));
              if (sceneTask?.input.request_id===id) setSceneTask(null);
            })}
            onReviewAssess={(reviewId,noteId,assessment)=>void run("Đang lưu ghi nhận về góp ý…",async()=>{
              const next=await projectRequest(`/${project.id}/screenplay-reviews/${reviewId}/notes/${noteId}/assessment`,"POST",{revision:currentRevision(),assessment});
              setSaved(next);setProject(current=>current?{...current,revision:next.revision,screenplay_reviews:next.screenplay_reviews,current_screenplay_review_ids:next.current_screenplay_review_ids}:current);
              setNotice("Đã lưu ghi nhận về góp ý; không sửa hoặc tự lưu kịch bản đang viết.");
            })}
            onWrite={input=>startSceneTask("writing",input)} onProposalInspect={inspectSceneTask}
            onDiscard={id=>void run("Đang lưu và bỏ phương án…",async()=>{
              const next=await persist();if(!next)return;
              accept(await projectRequest(`/${next.id}/screenplay-proposals/${id}/discard`,"POST",{revision:next.revision}));
              if (sceneTask?.input.request_id===id) setSceneTask(null);
            })}
            onSave={()=>void run("Đang lưu kịch bản…",async()=>{await persist();setNotice("Đã lưu kịch bản và mọi sửa đang chờ.");})}
            onStart={request_id=>run("Đang giữ nguồn dàn cảnh cho kịch bản…",async()=>{
              const next=await persist();if(!next)return;
              accept(await projectRequest(`/${next.id}/screenplay`,"POST",{revision:next.revision,request_id}));
              setNotice("Đã giữ nguồn và khung cảnh kịch bản. Chưa tạo nội dung hoặc gọi Firstframe.");
            })}
            onInspect={async()=>{let checked=false;await run("Đang kiểm tra kịch bản đã lưu…",async()=>{
              await inspectProject(false);checked=true;
            });return checked;}}
          />}
          <section className="panel workspace-local-history" data-workspace-stage="workspace-history">
            <h2 id="workspace-history" tabIndex={-1}>{libraryText("Các phiên bản đã giữ")}</h2>
            <ScreenplayHistory project={saved??project} onRestore={id=>void run("Đang giữ bản hiện tại và khôi phục…",async()=>{
              const next=await persist();if(!next)return;
              accept(await projectRequest(`/${next.id}/screenplay-versions/${id}/restore`,"POST",{revision:next.revision}));
            })}/>
            <details className="workspace-library"><summary>{libraryText("Story plan và dàn cảnh đã giữ")}</summary>
              <SceneHistory project={saved??project} onRestore={id=>void run("Đang khôi phục dàn cảnh…",async()=>{
                const next=await persist();if(!next)return;
                accept(await projectRequest(`/${next.id}/scene-versions/${id}/restore`,"POST",{revision:next.revision}));
              })}/>
              {[...(saved??project).versions].reverse().map(v=><details key={v.id}><summary>{v.draft.title} · {formatUiTime(v.created_at, language)}</summary><p>{v.draft.logline}</p>{v.draft.sections.map((part,i)=><p key={i}>{part.title}: {part.content}</p>)}</details>)}
            </details>
          </section>
        </fieldset>}
        {!library && <div className="secondary-tools-slot" ref={setSecondaryToolsHost} />}
        {library && <SavedLibrary key={project.id} project={saved ?? project} busy={!!busy} initialScreenplayVersion={initialLibraryVersion}
          onRestoreScreenplay={async id => {
            let version: number | null = null;
            await run("Đang khôi phục kịch bản…", async () => {
              const next = await persist(); if (!next) return;
              const restored = await projectRequest(`/${next.id}/screenplay-versions/${id}/restore`, "POST", {revision: next.revision});
              openProject(restored);
              version = restored.screenplay?.version ?? null;
            });
            return version;
          }}
          outline={<>
            <section className="panel"><h3>{libraryText("Dàn cảnh đang lưu")}</h3>
              {project.scene_outline ? <SavedOutline outline={project.scene_outline} /> : <p>{libraryText("Chưa có dàn cảnh đã lưu.")}</p>}
            </section>
        <SceneHistory project={project} onRestore={id => void run("Đang khôi phục dàn cảnh…", async () => {
          const next = await persist(); if (!next) return;
          accept(await projectRequest(`/${next.id}/scene-versions/${id}/restore`, "POST", {revision: next.revision}));
        })} />
          </>}
          storyPlan={<>
            <section className="panel"><h3>{libraryText("Story plan đang lưu")}</h3>
              {project.draft ? <><h4>{project.draft.title}</h4><p className="preserve-lines">{project.draft.logline}</p>
                {project.draft.sections.map((section, i) => <div key={i}><h4>{sectionLabels[section.title] ?? section.title}</h4><p className="preserve-lines">{section.content}</p></div>)}
              </> : <p>{libraryText("Chưa có Story plan đã lưu.")}</p>}
            </section>
        {proposals}
        {!!project.clarification_history.length && <section className="panel version-history">
          <h2>{libraryText("Các lựa chọn trước đây")}</h2>
          <p>{libraryText("Bạn có thể tham khảo và chép lại câu trả lời phù hợp. Các lựa chọn này không tự áp dụng cho ý tưởng mới.")}</p>
          {[...project.clarification_history].reverse().map((version) => <details key={version.id}>
            <summary>{formatUiTime(version.created_at, language)} · {version.idea}</summary>
            <PastAnswers questions={version.questions} answers={version.answers} />
          </details>)}
        </section>}
        {!!project.versions.length && <section className="panel version-history">
          <h2>{libraryText("Các phiên bản đã giữ")}</h2>
          <p>{libraryText("Khôi phục chỉ thay bản phát triển; ý tưởng và câu trả lời hiện tại được giữ. Nhận phản hồi mới sau khi khôi phục.")}</p>
          {[...project.versions].reverse().map((version, index) => <details key={version.id}>
            <summary>{libraryText("Bản")} {project.versions.length - index} · {formatUiTime(version.created_at, language)}
              {version.feedback ? (" " + libraryText("· Có phản hồi")) : (" " + libraryText("· Bản lưu trước khi tạo lại"))}</summary>
            <p className="preserve-lines">{version.draft.title}{"\n"}{version.draft.logline}</p>
            <p className="preserve-lines">{libraryText("Ý tưởng của bản này:")} {version.idea}</p>
            <p>{libraryText("Ngôn ngữ đầu ra:")} {(en ? writingLanguageNames : responseLanguageLabels)[version.response_language ?? "auto"]}</p>
            <PastAnswers questions={version.questions} answers={version.answers} />
            {version.draft.sections.map((section, i) => <div key={i}>
              <h3>{sectionLabels[section.title] ?? section.title}</h3>
              <p className="preserve-lines">{section.content}</p>
            </div>)}
            {version.feedback && <>
              <FeedbackIntent source={version.feedback_source} projectId={project.id} artifactId={version.feedback.artifact_id} />
              <StoryFeedback evaluation={version.feedback} uiLanguage={language} source={version.feedback_source} />
            </>}
            <button disabled={!!busy} onClick={() => void run("Đang giữ bản hiện tại và khôi phục…", async () => {
              const next = await persist();
              if (!next) return;
              accept(await projectRequest(`/${next.id}`, "PUT", {
                ...editableProject(next), draft: version.draft, restore_draft_id: version.id,
              }));
              setSelectedFeedback(null);
              setNotice("Đã dùng lại nội dung bản phát triển. Các phiên bản trước vẫn được giữ.");
            })}>{libraryText("Dùng lại bản phát triển này")}</button>
          </details>)}
        </section>}
          </>}
        />}
      </>}
    </div></div></div></main>
  );
}

type OperationKey = Exclude<keyof typeof operationCopy, `${string}{${number}}${string}`>;
class OperationError extends Error {
  constructor(readonly key: OperationKey) { super(key); }
}

function operationFailure(error: unknown) {
  if (error instanceof UiError) return error;
  if (error instanceof OperationError) return error.key;
  return new UiError(message(error), {code:"request_failed"});
}

function message(error: unknown) {
  return error instanceof Error ? error.message : "Có lỗi xảy ra. Hãy thử lại.";
}

function PastAnswers({ questions, answers }: { questions: string[]; answers: string[] }) {
  const tr = useLabels(navigationCopy);
  return <dl>{questions.map((question, index) => <div key={index}>
    <dt>{question}</dt>
    <dd className="preserve-lines">{answers[index] || tr("Chưa trả lời")}</dd>
  </div>)}</dl>;
}

function SampleProjectLink() {
  const tr = useLabels(navigationCopy);
  return <a className="sample-project-link" href="/sample" target="_blank" rel="noopener"
    aria-label={tr("Xem dự án mẫu (mở trong thẻ mới)")}>{tr("Xem dự án mẫu")}</a>;
}
