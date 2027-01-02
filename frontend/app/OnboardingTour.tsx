"use client";
import { beside, MucFocus, MucGuide } from "./MucGuide";
import { useMucReminder } from "./useMucReminder";
import { MucPet, useMucTrial } from "./MucTrial";
import { tourCopy } from "./tourCopy";
import { SampleTourLink } from "./SampleTourLink";
import { useLabels } from "./UiLanguage";
import { labelsFor } from "./labels";
import {isComposingKey} from './inputEvents';

import { useCallback, useEffect, useLayoutEffect, useRef, useState } from "react";
import { revealWorkspaceTarget } from "./WorkspaceStage";
import { useWorkspaceStage } from "./WorkspaceTools";
import { revealSceneInViewport } from "./sceneViewport";
import { ContextualGuide, guideElement } from "./ContextualGuide";
import { rememberWritingPlace, trackWritingScroll, type WritingScroll } from "./tourReturn";
import { runLookupHelp, suggestNext, type GuideFacts, type GuideTarget } from "./guideRules";
import { guideCopy } from "./guideCopy";
import type {UiLanguage} from "./language";
import {useUiLanguage} from "./UiLanguage";
import { storyPlanActionLabel, stepsFor, workspaceStepLabels } from "./workspaceToolState";
import { createPortal, flushSync } from "react-dom";
import {
  available, continuation, initialTour, nextStep, previousStep, reduceTour, tourSteps, tourStorageKey, validAnalysis,
  type TourContext, type TourRecord, type TourOperation, type TourRequest, type TourStep,
} from "./onboardingState";

export function useOnboarding(context: TourContext, busy: boolean, error: string | null) {
  const muc = useMucTrial();
  const [state, setState] = useState(initialTour);
  const current = useRef(state);
  const contextRef = useRef(context);
  contextRef.current = context;
  const mounted = useRef(false);
  const update = useCallback((action: Parameters<typeof reduceTour>[1], persist = true) => {
    if (!mounted.current) return current.current;
    const before = current.current;
    const next = reduceTour(before, action);
    current.current = next;
    if (next !== before) setState(next);
    if (persist && next.record && next.record !== before.record) {
      try { localStorage.setItem(tourStorageKey, JSON.stringify(next.record)); } catch { /* Keep this session usable. */ }
    }
    return next;
  }, []);
  useEffect(() => {
    mounted.current = true;
    let raw: string | null | undefined;
    try { raw = localStorage.getItem(tourStorageKey); } catch { raw = undefined; }
    update({ type: "load", raw }, false);
    function changed(event: StorageEvent) {
      if (event.key === tourStorageKey || event.key === null) update({ type: "external", raw: event.newValue }, false);
    }
    window.addEventListener("storage", changed);
    return () => { mounted.current = false; window.removeEventListener("storage", changed); };
  }, [update]);
  useEffect(() => {
    const r = current.current.record, activeContext = contextRef.current;
    if (r && ["active", "waiting"].includes(r.status) && r.projectId !== activeContext.projectId) update({ type: "pause" });
    else if (r?.status === "active" && (busy || !available(r.stepId, activeContext))) {
      update({ type: "pause", hint: busy ? undefined : "Chưa thể mở bước này. Bạn có thể thử lại." });
    }
  }, [context.projectId, context.hasAnalysis, context.hasDraft, context.hasPlanProposal, context.hasScreenplay, context.hasOutline, context.briefChanged, busy, update]);
  // A pre-existing error must not close help the user explicitly opens to correct it.
  useEffect(() => { if (error) update({ type: "pause" }); }, [error, update]);

  const dismiss = useCallback(() => update({ type: "dismiss", context: contextRef.current }), [update]);
  const retryEdit = useCallback((record: TourRecord) => update({type:"retryEdit",record}), [update]);
  const advance = useCallback((record: TourRecord) => {
    update({type:"advance", record, context:contextRef.current});
  }, [update]);
  return {
    state, muc, advance, retryEdit,
    open: (resume = false) => update({ type: "open", resume, context: contextRef.current }),
    navigate: (step: TourStep) => update({ type: "navigate", step, context: contextRef.current }),
    practice: () => update({ type: "practice", context: contextRef.current }),
    dismiss,
    complete: () => update({ type: "complete", context: contextRef.current }),
    pause: (hint?: string) => update({ type: "pause", hint }),
    begin: (kind: TourOperation) => {
      const before = current.current.request;
      const next = update({ type: "begin", kind, context: contextRef.current });
      return next.request !== before ? next.request : null;
    },
    succeeded: (ticket: TourRequest | null, resultId: string) => {
      const before = current.current;
      const after = update({ type: "success", ticket, resultId });
      return after === before ? null : after.record;
    },
    failed: (ticket: TourRequest | null) => update({ type: "failed", ticket }),
  };
}

type Tour = ReturnType<typeof useOnboarding>;
type Props = {
  guide: GuideFacts;
  petHost?: HTMLDivElement | null;
  progressHost: HTMLDivElement | null;
  openingRun: string | null;
  retryRuns?: () => void;
  tour: Tour; context: TourContext; ready: boolean; empty: boolean; busy: boolean; error: string | null;
  ideaAction: string; answers: string[]; questionCount: number;
};
const titles: Record<TourStep, string> = {
  "new-project": "Dự án mới", ...workspaceStepLabels, save: "Lưu",
};
const targetLabels: Record<TourStep, string> = {
  "new-project": "Dự án mới", idea: `Vùng ${workspaceStepLabels.idea}`, choices: `Vùng ${workspaceStepLabels.choices}`,
  draft: `Vùng ${workspaceStepLabels.draft}`, outline: `Vùng ${workspaceStepLabels.outline}`,
  script: `Vùng ${workspaceStepLabels.script}`, save: "Thanh lưu",
};
function copy(step: TourStep, p: Props, language: UiLanguage) {
  const tourText = labelsFor(tourCopy, language);
  switch (step) {
    case "new-project": return p.context.projectId ? tourText("Tạo câu chuyện mới; thay đổi hiện tại sẽ được lưu trước.") : tourText("Tạo nơi viết cho câu chuyện của bạn.");
    case "idea": return tourText("Ghi lại khoảnh khắc, điều muốn giữ và giới hạn nếu có.");
    case "choices": return p.questionCount ? tourText("Chọn điều bạn muốn quyết định cho câu chuyện.") : tourText("Đã đủ thông tin để tiếp tục.");
    case "draft": return p.context.hasDraft ? tourText("Đọc lại tóm tắt và các mốc truyện.") : tourText("Đọc Story plan do Firstframe đề xuất.");
    case "outline": return writingHelp(step,p,language).title;
    case "script": return p.guide.saveError || p.guide.saving || p.error ? writingHelp(step,p,language).title
      : p.guide.script ? tourText("Chọn một cảnh để viết và lưu kịch bản.")
      : canWrite(p.guide) ? tourText("Đối chiếu dàn cảnh trước khi bắt đầu.") : tourText("Hoàn thiện dàn cảnh trước khi viết.");
    case "save": return tourText("Lưu thay đổi trước khi rời đi hoặc mở lại dự án.");
  }
}

function ideaInstruction({ context, guide, ideaAction }: Props, language: UiLanguage) {
  const text = labelsFor(tourCopy, language);
  const lookup = runLookupHelp(guide.runStatus, language);
  if (lookup) return lookup.title;
  if (guide.blocked) return text("Chọn “{0}” để xử lý lượt tạo nháp đang dở.", ideaAction);
  if (validAnalysis(context)) return text("Chọn “{0}” nếu muốn kiểm tra thông tin đã có.", ideaAction);
  if (!guide.hasIdea) return text("Nhập một khoảnh khắc rồi chọn “{0}”.", ideaAction);
  return text("Chọn “{0}” rồi chờ kết quả để tiếp tục.", ideaAction);
}

function writingHelp(step: "outline" | "script" | "draft", p: Props, language: UiLanguage) {
  return suggestNext({...p.guide,stage:"workspace-"+step,busy:p.busy,failed:!!p.error,pdf:"blocked"},language);
}

function practiceMessage(p: Props, resumeLabel: string | null, language: UiLanguage) {
  const text = labelsFor(tourCopy, language);
  const { state } = p.tour;
  if (!p.ready) return p.error ? text("Chưa tải được dự án. Hãy tải lại trang để thử lại.") : text("Đang tải dự án…");
  if (p.openingRun) return p.openingRun;
  if (p.busy) return state.request?.kind === "plan"
    ? text("Đang tạo khung truyện. Theo dõi tiến trình bên dưới và tiếp tục khi có kết quả.")
    : text("Đang xử lý. Bạn có thể tiếp tục hướng dẫn khi thao tác hoàn tất.");
  if (state.hint) return language === "vi" ? state.hint : text("Hướng dẫn tạm dừng. Kiểm tra bước hiện tại trước khi tiếp tục.");
  if (state.record?.status === "waiting") {
    const step = state.record.stepId;
    if (step === "save") return p.guide.saveError ? text("Bước 7/7 · Thử lưu lại") : text("Bước 7/7 · Chờ lưu");
    if (p.tour.muc.enabled && step === "draft" && p.context.hasDraft && !p.guide.saveError && !p.guide.saving)
      return text("Sửa một mục rồi chọn Xong.");
    if (step === "script" || step === "outline" || (step === "draft" && (p.guide.saveError || p.guide.saving))) {
      if (step === "script" && p.guide.script && !p.guide.saveError && !p.guide.saving && !p.error) return text("Chọn cảnh để viết rồi chờ Đã lưu.");
      return writingHelp(step,p,language).message;
    }
  }
  if (resumeLabel && (!p.tour.muc.enabled || state.record?.status !== "waiting")) return state.record?.status === "paused"
    ? text("Hướng dẫn đang tạm dừng. Chọn Tiếp tục hướng dẫn để xem lại bước {0}.", resumeLabel)
    : text("Khi sẵn sàng, chọn Tiếp tục hướng dẫn để sang bước {0}.", resumeLabel);
  switch (state.record?.stepId) {
    case "new-project": return text("Chọn Dự án mới để tạo nơi viết trước khi sang Chất liệu.");
    case "idea": return ideaInstruction(p, language);
    case "choices": return text("Chọn {0} và chờ có kết quả để tiếp tục.", storyPlanActionLabel(p.context.hasDraft, language));
    case "draft": return text("Đọc đề xuất và chọn Dùng khung này khi bạn muốn tiếp tục sang Dàn cảnh.");
    default: return text("Mở Hướng dẫn sử dụng để xem phần cần hoàn thành trước khi tiếp tục.");
  }
}

function reminderFor(p: Props, step: TourStep, language: UiLanguage) {
  const text = labelsFor(tourCopy, language);
  const find = (selector: string) => document.querySelector<HTMLElement>(selector);
  const point = (target: GuideTarget) => guideElement(target, p.guide);
  const stage = "workspace-" + step;
  switch (step) {
    case "new-project": return {stage, message:text("Chọn Dự án mới để bắt đầu."), target:() => point("create")};
    case "idea": {
      const ready = p.guide.hasIdea && !validAnalysis(p.context);
      return {stage, message:validAnalysis(p.context) ? text("Sửa Chất liệu nếu muốn làm rõ lại.")
        : ideaInstruction(p,language), target:() => ready ? point("analyze") ?? point("idea") : point("idea")};
    }
    case "choices": return {stage, message:text("Chọn {0} khi đã sẵn sàng.",storyPlanActionLabel(p.context.hasDraft,language)),
      target:() => point("plan") ?? point("choices")};
    case "draft": return p.context.hasDraft
      ? {stage, message:text("Sửa một mục rồi chọn Xong."), target:() => find(".story-field textarea, .story-field input")
        ?? find('[data-draft-open="logline"]') ?? point("draft")}
      : {stage, message:text("Mở đề xuất. Chọn Dùng khung này nếu bạn muốn lấy đề xuất làm bản đang viết."), target:() => point("draft")};
    case "outline": case "script": {
      const help = writingHelp(step,p,language);
      const destination = help.target;
      if (p.guide.script && (step === "script" || destination === "write")) {
        const select = step === "outline";
        return {stage:"workspace-script", message:select ? text("Chọn một cảnh trong danh sách.") : text("Chọn cảnh rồi sửa một dòng."),
          target:() => select ? find(".screenplay-scene-list:not([hidden]) [data-script-scene]") ?? find(".screenplay .scene-picker") : point("script")};
      }
      return {stage:destination === "write" ? "workspace-script" : "workspace-outline",
        message:help.message, target:() => destination && point(destination)};
    }
    case "save": return null;
  }
}

function instructions(step: TourStep, props: Props, language: UiLanguage): string[] {
  const { context: { hasDraft }, questionCount } = props;
  const tourText = labelsFor(tourCopy, language);
  switch (step) {
    case "new-project": return [tourText("Chọn Dự án mới để bắt đầu.")];
    case "idea": return [ideaInstruction(props, language)];
    case "choices": {
      const action = tourText("Chọn {0} khi đã sẵn sàng.", storyPlanActionLabel(hasDraft, language));
      return questionCount ? [tourText("Trả lời phần bạn muốn quyết định. Bỏ trống để Firstframe đề xuất."), action] : [action];
    }
    case "draft": return [props.guide.saveError || props.guide.saving ? writingHelp(step,props,language).message
      : hasDraft ? tourText("Sửa từng mốc rồi chọn Xong để đóng ô sửa. FirstFrame tự lưu khi bạn dừng gõ. Chờ Đã lưu trước khi rời trang.")
      : tourText("Mở đề xuất. Chọn Dùng khung này nếu bạn muốn lấy đề xuất làm bản đang viết.")];
    case "outline": case "script": return [writingHelp(step,props,language).message];
    case "save": return [tourText("Chờ trạng thái Đã lưu trước khi đóng hoặc chuyển dự án. Mở Tùy chọn bản lưu để lưu ngay hoặc tải bản sao JSON.")];
  }
}

function canWrite(g: GuideFacts) {
  return g.script || (g.scenes > 0 && g.incomplete < 0);
}

function needsOutline(p: Props) {
  return !canWrite(p.guide) && !p.guide.saveError && !p.guide.saving && !p.error;
}

const historyTarget = ".workspace-library > summary";
const outlineTarget = ".scene-outline .scene-info";

export function OnboardingTour(props: Props) {
  const language = useUiLanguage();
  const guideText = useLabels(guideCopy);
  const labels: Record<TourStep, string> = language === "vi" ? titles
    : { "new-project": "New project", ...stepsFor(language), save: "Save" };
  const tourText = useLabels(tourCopy);
  const { tour, context, ready, empty, busy, error } = props;
  const stage = useWorkspaceStage(context.projectId ?? undefined);
  const muc = tour.muc;
  const [indicated, setIndicated] = useState<HTMLElement | null>(null);
  const clear = useCallback(() => setIndicated(null), [setIndicated]);
  const enabled = !!muc.enabled && ready && !busy;
  const [guiding, setGuiding] = useState(false);
  const help = useRef<HTMLButtonElement>(null);
  const { state, dismiss: dismissTour } = tour;
  const record = state.record;
  const focusFrame = useRef(0);
  const opener = useRef<HTMLElement | null>(null);
  const place = useRef<ReturnType<typeof rememberWritingPlace> | null>(null);
  const closeGuide = useCallback(() => {
    setGuiding(false);
    const origin = place.current;
    if (opener.current?.matches(".muc-pet") && origin?.project === context.projectId && !help.current?.disabled) {
      place.current = null;
      cancelAnimationFrame(focusFrame.current);
      focusFrame.current = requestAnimationFrame(origin.restore);
    } else if (help.current?.disabled) document.getElementById("workspace-title")?.focus();
    else help.current?.focus();
  }, [setGuiding, context.projectId]);
  const lastScroll = useRef<WritingScroll | null>(null);
  useEffect(() => trackWritingScroll(lastScroll), [context.projectId]);
  const remember = (button:HTMLElement) => { place.current = rememberWritingPlace(context.projectId,button,lastScroll.current); };
  useEffect(() => {
    place.current = null;
    clear();
    cancelAnimationFrame(focusFrame.current);
  }, [context.projectId, clear]);
  useEffect(() => () => cancelAnimationFrame(focusFrame.current), []);
  const afterEditorOpens = useCallback((id: string) => {
    if (!enabled) return;
    focusFrame.current = requestAnimationFrame(() => {
      const field = document.getElementById(id);
      if (field && document.activeElement === field) setIndicated(field);
    });
  }, [enabled, setIndicated]);
  const focusAfter = useCallback((destination: string | HTMLElement | null, point = true) => {
    cancelAnimationFrame(focusFrame.current);
    focusFrame.current = requestAnimationFrame(() => {
      const active = document.activeElement;
      if (active?.matches("input, textarea, select")
        && !(typeof destination === "string" ? active.matches(destination) : active === destination)) return;
      if (typeof destination === "string" && destination.startsWith("#answer-") && !document.querySelector(destination)) {
        const opener = document.querySelector<HTMLButtonElement>(`[data-answer-open="${destination.slice(1)}"]`);
        revealWorkspaceTarget(opener); opener?.click();
        afterEditorOpens(destination.slice(1));
        return;
      }
      const element = typeof destination === "string" ? document.querySelector<HTMLElement>(destination) : destination;
      // Changing stages can move the tools from below the screenplay to above the destination.
      // Measure only after React commits the tools and the sticky tour notice.
      flushSync(() => revealWorkspaceTarget(element));
      const target = element?.isConnected && element !== document.body && element.getClientRects().length
        && !element.matches(":disabled") ? element : document.getElementById("workspace-title");
      const stage = target?.closest("[data-workspace-stage]");
      if (target && stage) revealSceneInViewport(target, "center", stage.querySelector<HTMLElement>("#workspace-history"));
      else target?.scrollIntoView({ block: "center", behavior: "auto" });
      target?.focus({ preventScroll: true });
      if (point && enabled && element && element === document.activeElement && element.id !== "tour-help") setIndicated(element);
    });
  }, [enabled, afterEditorOpens, setIndicated]);
  const open = (button: HTMLElement, resume = false) => { remember(button); opener.current = button; tour.open(resume); };
  const showGuide = (button: HTMLElement) => {
    opener.current = button;
    setGuiding(true);
    help.current?.focus();
  };
  const dismiss = useCallback(() => {
    const destination = record?.status === "active" ? opener.current : document.activeElement as HTMLElement | null;
    const origin = place.current;
    place.current = null;
    dismissTour();
    if (record?.status === "active" && origin?.project === context.projectId) {
      cancelAnimationFrame(focusFrame.current);
      focusFrame.current = requestAnimationFrame(origin.restore);
    } else focusAfter(destination, false);
  }, [record?.status, dismissTour, focusAfter, context.projectId]);
  const practice = () => {
    if (!record) return;
    const step = record.stepId;
    place.current = null;
    if (step === "script" && needsOutline(props)) {
      tour.pause(); setGuiding(true); focusAfter("#tour-help");
      return;
    }
    if (step === "outline" || step === "script" || (step === "draft" && (props.guide.saveError || props.guide.saving))) {
      const {target} = writingHelp(step,props,language);
      const node = target && guideElement(target,props.guide);
      if (!node || node.matches(":disabled") || node.closest("[inert]")) {
        tour.pause(); setGuiding(true); focusAfter("#tour-help");
        return;
      }
      tour.practice(); focusAfter(node);
      return;
    }
    let selector = `[data-tour="${step}"]`;
    if (step === "idea") selector = props.guide.blocked && !validAnalysis(context) ? '[data-tour-action="analyze"]' : "#idea";
    if (step === "choices") {
      const index = Array.from({ length: props.questionCount }, (_, i) => i).find(i => !props.answers[i]?.trim());
      selector = index === undefined ? "#clarification-complete" : `#answer-${index}`;
    }
    if (step === "draft") {
      const editor = document.querySelector<HTMLButtonElement>('[data-draft-open="logline"]');
      if (editor && !editor.disabled) {
        tour.practice();
        cancelAnimationFrame(focusFrame.current);
        focusFrame.current = requestAnimationFrame(() => {
          if (!document.activeElement?.matches("input, textarea, select")) { revealWorkspaceTarget(editor); editor.click(); afterEditorOpens("draft-logline"); }
        });
        return;
      }
      selector = context.hasDraft ? "#draft-logline" : "#workspace-draft";
    }
    tour.practice(); focusAfter(selector);
  };
  const welcome = state.initialized && state.offerAllowed && !record && ready && empty && !context.projectId && !busy && !error;
  const resumable = record?.status === "waiting" || record?.status === "paused";
  const resumeStep = resumable ? continuation(state, context) : null;
  const next = record ? nextStep(record.stepId, context) : null;
  const previous = record ? previousStep(record.stepId, context) : null;
  const active = record?.status === "active" && ready && !busy;
  const savingStep = record?.status === "waiting" && record.stepId === "save";
  useEffect(() => {
    if (savingStep && !muc.enabled) tour.pause();
  }, [savingStep, muc.enabled, tour]);
  const attempt = muc.enabled && record?.status === "waiting" && !savingStep && record.projectId === context.projectId
    ? record : null;
  const hint = attempt && reminderFor(props,attempt.stepId,language);
  const reminder = useMucReminder(attempt, !enabled || guiding || !!error || !!state.request || !!props.openingRun
    || props.guide.saveError || props.guide.saving || props.guide.dirty || props.guide.runStatus !== "ready"
    || props.guide.blocked, hint?.stage ?? "");
  const prompt = reminder.visible && hint;
  const pointing = enabled && !active && (guiding || resumable);
  useLayoutEffect(() => { if (!pointing) clear(); }, [pointing, clear]);
  useEffect(() => {
    if (guiding || (!welcome && !resumable)) return;
    const escape = (event: KeyboardEvent) => {
      if (event.key !== "Escape" || event.defaultPrevented || isComposingKey(event) || document.querySelector("dialog:modal")) return;
      event.preventDefault(); dismiss();
    };
    document.addEventListener("keydown", escape);
    return () => document.removeEventListener("keydown", escape);
  }, [welcome, resumable, dismiss, guiding]);

  const exploreTarget = record?.stepId !== "save" ? null
    : stage === "workspace-history" ? historyTarget : stage === "workspace-outline" ? outlineTarget : null;
  const progress = !guiding && resumable && <section className="tour-notice" data-exploring={exploreTarget ? "" : undefined} aria-label={tourText("Tiến độ hướng dẫn")}>
    {/* The workspace already announces the same operation while loading the saved run. */}
    <p id="tour-progress" tabIndex={-1} role="status" aria-live={props.openingRun ? "off" : undefined}>
      {prompt ? <><strong>{tourText("Mực nhắc")} · </strong>{prompt.message}</> : practiceMessage(props, resumeStep ? labels[resumeStep] : null, language)}
    </p>
    <div className="tour-notice-actions">
      {prompt ? <>
        <button aria-describedby="tour-progress" onClick={() => {
          reminder.close();
          const node = prompt.target();
          if (node?.isConnected && !node.matches(":disabled") && !node.closest("[inert]")) focusAfter(node);
          else focusAfter(document.getElementById(prompt.stage));
        }}>{tourText("Chỉ lại")}</button>
        <button className="secondary" onClick={() => {
          reminder.close();
          document.getElementById("tour-progress")?.focus({preventScroll:true});
        }}>{tourText("Để sau")}</button>
      </> : !savingStep && <button aria-describedby="tour-progress" disabled={!ready || busy || !resumeStep}
        onClick={event => open(event.currentTarget, true)}>{record?.status === "waiting" && record.stepId === "script" && !props.guide.script
          ? tourText("Xem bước Lưu") : tourText("Tiếp tục hướng dẫn")}</button>}
      <button className="secondary" onClick={dismiss}>{tourText("Bỏ qua")}</button>
    </div>
  </section>;
  const viewingRun = record?.stepId === "idea" && (!!props.openingRun || stage === "draft-run");
  const pinProgress = record && record.stepId !== "new-project" && record.projectId === context.projectId
    && (record.status === "waiting" || viewingRun || !!exploreTarget || !!error);
  const trackedTarget = pinProgress && resumable && !guiding
    && (viewingRun && stage === "draft-run" ? "#draft-run" : exploreTarget);
  useLayoutEffect(() => {
    if (!trackedTarget || !props.progressHost) return;
    const panel = document.querySelector<HTMLElement>(trackedTarget);
    const notice = props.progressHost.querySelector(".tour-notice");
    if (!panel || !notice) return;
    const heading = trackedTarget === historyTarget ? document.getElementById("workspace-history") : null;
    let anchor: {width: number; y: number} | null = null;
    const remember = () => { anchor = {width: window.innerWidth, y: window.scrollY}; };
    const onScroll = () => {
      // Mobile Chrome adjusts scrollY on rotation before ResizeObserver runs.
      // Only a scroll in the existing layout means the reader moved away.
      if (anchor?.width === window.innerWidth && anchor.y !== window.scrollY) anchor = null;
    };
    const resize = new ResizeObserver(() => {
      if (!anchor || document.activeElement !== panel) return;
      revealSceneInViewport(panel, trackedTarget === "#draft-run" ? "start" : "center", heading);
      remember();
    });
    if (document.activeElement === panel) remember();
    panel.addEventListener("focus", remember);
    window.addEventListener("scroll", onScroll);
    resize.observe(props.progressHost);
    resize.observe(notice);
    // The tools above the destination can expand after the mobile/desktop layout switches.
    const tools = panel.closest(".workspace-content")?.querySelector(".workspace-tools-at-hand");
    if (trackedTarget !== "#draft-run" && tools) resize.observe(tools);
    return () => {
      panel.removeEventListener("focus", remember);
      window.removeEventListener("scroll", onScroll);
      resize.disconnect();
    };
  }, [trackedTarget, props.progressHost, context.projectId]);

  const counter = record && <span>{tourText("Bước")} {tourSteps.indexOf(record.stepId) + 1}/{tourSteps.length}</span>;
  const footer = active && <>
    <div className="tour-footer">
      {record.stepId !== "save" && counter}
      <button className="secondary" disabled={!previous} onClick={() => previous && tour.navigate(previous)}>{tourText("Trước")}</button>
      {record.stepId === "idea" && props.guide.runStatus === "error"
        ? <button onClick={props.retryRuns}>{guideText("Thử tải lại lượt nháp")}</button>
        : record.stepId !== "save" && <button className={next ? "secondary" : ""} onClick={practice}
          disabled={record.stepId === "idea" && props.guide.runStatus === "loading"}>{tourText("Thực hành")}</button>}
      {next && <button onClick={() => tour.navigate(next)}>{tourText("Tiếp")}</button>}
      {record.stepId === "save" && <button onClick={() => {
        tour.complete(); focusAfter(document.querySelector('[data-tour-action="save"]:enabled') ? '[data-tour-action="save"]' : "#save-status");
      }}>{tourText("Hoàn tất hướng dẫn")}</button>}
    </div>
    <button className="tour-skip" onClick={dismiss}>{tourText("Bỏ qua hướng dẫn")}</button>
  </>;

  return <>
    <button id="tour-help" className="secondary tour-help" ref={help} disabled={!ready || busy || !state.initialized}
      onPointerDown={event => { if (!guiding) remember(event.currentTarget); }}
      onKeyDown={event => { if (!guiding && ["Enter"," "].includes(event.key)) remember(event.currentTarget); }}
      aria-expanded={guiding} aria-controls={guiding ? "workspace-guide" : undefined}
      onClick={event => guiding ? closeGuide() : showGuide(event.currentTarget)} aria-label={tourText("Hướng dẫn sử dụng")} title={tourText("Hướng dẫn sử dụng")}>
      <span aria-hidden="true">?</span><span>{tourText("Hướng dẫn sử dụng")}</span>
    </button>
    {/* Keep the fixed button outside the clipped header and next to it in tab order. */}
    {muc.enabled && props.petHost && createPortal(<MucPet point={muc.point} move={muc.move}
      hidden={guiding || active || savingStep || !ready || busy || !state.initialized || !!indicated || !!prompt}
      open={button => { remember(button); showGuide(button); }} />, props.petHost)}
    {pointing && savingStep && !guiding && props.petHost && createPortal(
      <MucFocus status home={muc.point} clear={clear}/>, props.petHost)}
    {pointing && !savingStep && (prompt || indicated) && props.petHost && createPortal(
      <MucFocus reminder={prompt ? prompt.target : undefined} node={indicated ?? undefined} home={muc.point} clear={clear}/>, props.petHost)}
    {guiding && <ContextualGuide indicate={enabled ? setIndicated : undefined} petControls={muc.controls} key={context.projectId} projectId={context.projectId ?? undefined}
      facts={props.guide} busy={busy} failed={!!error} close={closeGuide}
      onRetryRuns={() => { help.current?.focus(); props.retryRuns?.(); }}
      resume={resumeStep ? () => { setGuiding(false); tour.open(true); } : undefined}
      replay={() => {
        if (!place.current && help.current) remember(help.current);
        setGuiding(false); tour.open();
      }} />}
    {!guiding && welcome && <section className="tour-notice" aria-label={tourText("Chào mừng đến với FirstFrame")}>
      <div><strong>{tourText("Bắt đầu cùng FirstFrame")}</strong><p>{tourText("Nhờ trợ lý chỉ bước tiếp theo hoặc xem tour 7 bước.")}</p></div>
      <button onClick={event => { remember(event.currentTarget); showGuide(event.currentTarget); }}>{tourText("Bắt đầu hướng dẫn")}</button>
      <button className="secondary" onClick={dismiss}>{tourText("Bỏ qua")}</button>
      <SampleTourLink/>
    </section>}
    {progress && pinProgress && props.progressHost ? createPortal(progress, props.progressHost) : progress}
    {active && createPortal(<TourDialog muc={enabled} home={muc.point} step={record.stepId} title={labels[record.stepId]} description={copy(record.stepId, props, language)}
      control={record.stepId==="outline" || record.stepId==="script" ? writingHelp(record.stepId,props,language).target : undefined}
      overview={!!context.hasScreenplay} ideaAction={props.guide.hasIdea || props.guide.blocked} unanswered={props.guide.unanswered}
      incomplete={props.guide.incomplete}
      onMissing={() => tour.pause("Chưa thể mở bước này. Bạn có thể thử lại hoặc bỏ qua.")}
      onDismiss={dismiss} headingCounter={record.stepId === "save" && counter} footer={footer}>
      <ol aria-label={tourText("Cách thực hiện")} className="tour-instructions">
        {record.stepId === "script" && needsOutline(props)
          ? <li>{tourText("Chọn Thực hành để trợ lý chỉ phần còn thiếu, hoặc Tiếp để xem cách lưu.")}</li>
          : instructions(record.stepId, props, language).map(instruction => <li key={instruction}>{instruction}</li>)}
      </ol>
      {record.stepId === "draft" && context.hasDraft && !props.guide.saveError && !props.guide.saving && <button className="secondary" onClick={() => {
        tour.practice();
        focusAfter(document.querySelector(".card-feedback-trigger") ? ".card-feedback-trigger" : "[data-tour-review]");
      }}>{tourText("Thử xem góp ý")}</button>}
      {record.stepId === "save" && <button className="secondary" onClick={() => {
        tour.pause(); focusAfter(historyTarget);
      }}>{tourText("Khám phá đề xuất và lịch sử")}</button>}
      {record.stepId === "save" && <button className="secondary" onClick={() => {
        tour.pause();
        const guide = document.querySelector<HTMLButtonElement>(outlineTarget);
        if (guide?.getAttribute("aria-expanded") === "false") guide.click();
        focusAfter(guide ?? "#workspace-outline");
      }}>{tourText("Khám phá dàn cảnh")}</button>}
    </TourDialog>, document.body)}
  </>;
}

type Placement = { cue?: ReturnType<typeof beside>; left: number; top: number; width: number; maxHeight: number; hole: { left: number; top: number; width: number; height: number } | null };

function saveBounds(toolbar: HTMLElement) {
  const status = toolbar.querySelector("#save-status")?.getBoundingClientRect();
  const options = toolbar.querySelector(".save-more > summary")?.getBoundingClientRect();
  if (!status || !options) return toolbar.getBoundingClientRect();
  const left = Math.min(status.left, options.left), top = Math.min(status.top, options.top);
  return new DOMRect(left, top, Math.max(status.right, options.right) - left, Math.max(status.bottom, options.bottom) - top);
}

function TourDialog({ muc, home, overview, ideaAction, unanswered, step, control, incomplete, title, description, onMissing, onDismiss, children, headingCounter, footer }: {
  muc: boolean; home: { x: number; y: number } | null; overview: boolean; ideaAction: boolean; unanswered: number;
  step: TourStep; control?: GuideTarget; incomplete:number; title: string; description: string; onMissing: () => void; onDismiss: () => void;
  children: React.ReactNode; headingCounter: React.ReactNode; footer: React.ReactNode;
}) {
  const tourText = useLabels(tourCopy);
  const targetName = useUiLanguage() === "vi" ? targetLabels[step]
    : step === "save" ? "Save toolbar" : step === "new-project" ? "New project" : title + " section";
  const dialog = useRef<HTMLDialogElement>(null);
  const card = useRef<HTMLDivElement>(null);
  const missing = useRef(onMissing);
  missing.current = onMissing;
  const [placement, setPlacement] = useState<Placement | null>(null);
  useLayoutEffect(() => {
    // Rotation switches between a scrolling body and a scrolling card. Leave ordinary reading scrolls alone.
    if (step === "save") card.current?.querySelector("button:focus")?.scrollIntoView({ block: "nearest", behavior: "instant" });
  }, [step, placement?.width, placement?.maxHeight]);
  useLayoutEffect(() => {
    const layer = dialog.current!;
    const panel = card.current!;
    const heading = panel.querySelector("h2")!;
    const closeButton = panel.querySelector<HTMLButtonElement>(".tour-close")!;
    const targets = document.querySelectorAll<HTMLElement>(`[data-tour="${step}"]`);
    const section = targets.length === 1 ? targets[0] : null;
    // Step one opens the picker. Leave the sticky bar compact for all subsequent targets.
    const picker = document.querySelector<HTMLDetailsElement>(".save-toolbar > .project-switcher[open]");
    if (picker && step !== "new-project") picker.open = false;
    revealWorkspaceTarget(section,true);
    // A handoff may lead to a different stage. Only Practice can take that shortcut.
    const direct = step === "idea" ? (ideaAction ? "analyze" : "idea")
      : step === "choices" ? (unanswered < 0 ? "plan" : "answer") : undefined;
    // Existing screenplays review earlier sections. Practice resolves the actual editing control.
    const showAction = muc && !overview;
    const key = control ?? (showAction ? direct : undefined);
    const action = key ? guideElement(key,{incomplete,unanswered})
      : showAction && step === "draft" ? document.querySelector<HTMLElement>('[data-draft-open="logline"]') : null;
    const target = action && action.closest("[data-workspace-stage]") === section?.closest("[data-workspace-stage]")
      && action.getClientRects().length && !action.matches(":disabled") && !action.closest("[inert]")
      && getComputedStyle(action).visibility === "visible" ? action : section;
    if (!target || !target.getClientRects().length || getComputedStyle(target).visibility === "hidden") { missing.current(); return; }
    target.scrollIntoView({ block: step === "save" ? "start" : "center", behavior: "auto" });
    layer.showModal();
    let frame = 0;
    const viewport = window.visualViewport;
    let previousWidth = window.innerWidth;
    function measure() {
      if (!target?.isConnected || !target.getClientRects().length || getComputedStyle(target).visibility === "hidden") { missing.current(); return; }
      if (muc && previousWidth !== window.innerWidth) {
        previousWidth = window.innerWidth;
        target.scrollIntoView({ block:step === "save" ? "start" : "center", behavior:"instant" });
      }
      const r = step === "save" ? saveBounds(target) : target.getBoundingClientRect();
      if (!r.width || !r.height) { missing.current(); return; }
      const x = viewport?.offsetLeft ?? 0, y = viewport?.offsetTop ?? 0;
      const w = viewport?.width ?? window.innerWidth, h = viewport?.height ?? window.innerHeight;
      const margin = 16, gap = 16, width = Math.min(380, w - 2 * margin);
      panel.style.width = `${width}px`;
      let maxHeight = h - 2 * margin;
      // A centered multiline field can leave less than 190px on either side.
      const tallField = muc && target.matches("textarea") && r.height > 100;
      if (step !== "save" && h >= 480 && (w <= 600 || tallField)) {
        const space = Math.floor(Math.max(r.top - y, y + h - r.bottom) - gap - margin);
        if (space >= (tallField ? 136 : 190)) maxHeight = Math.min(maxHeight,space);
      }
      if (step === "save") {
        // The toolbar can wrap with different fonts. Only the header needs to fit before scrolling.
        const below = Math.floor(y + h - r.bottom - gap - margin);
        const header = Math.max(heading.offsetTop + heading.offsetHeight, closeButton.offsetTop + closeButton.offsetHeight);
        if (below >= header + 8) maxHeight = Math.min(maxHeight, below);
      }
      panel.style.maxHeight = `${maxHeight}px`;
      const height = panel.getBoundingClientRect().height;
      const clampX = (v: number) => Math.max(x + margin, Math.min(v, x + w - width - margin));
      const clampY = (v: number) => Math.max(y + margin, Math.min(v, y + h - height - margin));
      let left = clampX(r.left), top = 0, fits = true;
      if (w <= 600 && r.bottom + gap <= y + h - height - margin) top = y + h - height - margin;
      else if (w > 600 && r.right + gap + width <= x + w - margin) { left = r.right + gap; top = clampY(r.top); }
      else if (w > 600 && r.left - gap - width >= x + margin) { left = r.left - gap - width; top = clampY(r.top); }
      else if (r.bottom + gap + height <= y + h - margin) top = r.bottom + gap;
      else if (r.top - gap - height >= y + margin) top = r.top - gap - height;
      else { fits = false; left = clampX(x + (w - width) / 2); top = clampY(y + (h - height) / 2); }
      const visible = r.top >= y && r.bottom <= y + h && r.left >= x && r.right <= x + w;
      // Resizing can move the target outside the viewport before scroll catches up.
      const hole = fits && visible
        ? { left: r.left - 6, top: r.top - 6, width: r.width + 12, height: r.height + 12 } : null;
      const bounds = { left:clampX(left), top:clampY(top), width, height };
      const cue = muc && hole && !target.matches(":disabled") ? beside(hole,[bounds]) : undefined;
      setPlacement({ ...bounds, maxHeight, hole, cue });
    }
    function schedule() { cancelAnimationFrame(frame); frame = requestAnimationFrame(measure); }
    measure();
    const focusFrame = requestAnimationFrame(() => {
      panel.scrollTop = 0;
      heading.focus({ preventScroll: true });
    });
    const resize = new ResizeObserver(schedule);
    resize.observe(target); resize.observe(panel);
    const mutations = new MutationObserver(schedule);
    const workspace = document.querySelector(".workspace");
    if (workspace) mutations.observe(workspace, { childList: true, subtree: true, attributes: true, attributeFilter: ["hidden", "class", "style"] });
    window.addEventListener("scroll", schedule, true);
    window.addEventListener("resize", schedule);
    viewport?.addEventListener("resize", schedule); viewport?.addEventListener("scroll", schedule);
    return () => {
      cancelAnimationFrame(frame); cancelAnimationFrame(focusFrame); resize.disconnect(); mutations.disconnect();
      window.removeEventListener("scroll", schedule, true); window.removeEventListener("resize", schedule);
      viewport?.removeEventListener("resize", schedule); viewport?.removeEventListener("scroll", schedule);
      layer.close();
      if (document.activeElement === document.body || document.activeElement?.matches(":disabled")) {
        document.getElementById("workspace-title")?.focus({ preventScroll: true });
      }
    };
  }, [step,control,incomplete,muc,overview,ideaAction,unanswered]);
  return <dialog ref={dialog} className="tour-layer" aria-labelledby="tour-title" aria-describedby="tour-description"
    onCancel={event => { event.preventDefault(); onDismiss(); }}
    onKeyDown={event => {
      if (event.key !== "Tab") return;
      const buttons = [...card.current!.querySelectorAll<HTMLButtonElement>("button:enabled")];
      const index = buttons.indexOf(document.activeElement as HTMLButtonElement);
      // WebKit's default keyboard navigation may skip buttons even inside a modal.
      event.preventDefault();
      const next = index < 0 ? (event.shiftKey ? buttons.length - 1 : 0)
        : (index + (event.shiftKey ? -1 : 1) + buttons.length) % buttons.length;
      buttons[next]?.focus();
    }}>
    {placement?.hole ? <div className="tour-spotlight" aria-hidden="true" style={placement.hole} /> : <div className="tour-dim" aria-hidden="true" />}
    {placement?.cue && <MucGuide at={placement.cue} home={home}/>}
    <div ref={card} className="tour-card" data-step={step} style={placement ? { left: placement.left, top: placement.top, width: placement.width, maxHeight: placement.maxHeight } : { visibility: "hidden" }}>
      <button className="tour-close" aria-label={tourText("Đóng hướng dẫn")} onClick={onDismiss}>×</button>
      <p className="eyebrow">{tourText("FirstFrame · Hướng dẫn")}</p>
      <div className="tour-body" key={step}>
        <div className="tour-heading">
          <h2 id="tour-title" tabIndex={-1}>{title}</h2>
          {headingCounter}
        </div>
        <p id="tour-description"><strong>{targetName}.</strong> {description}</p>
        {children}
      </div>
      {footer}
    </div>
  </dialog>;
}
