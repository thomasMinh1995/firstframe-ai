"use client";
import { guideCopy } from "./guideCopy";
import { SampleTourLink } from "./SampleTourLink";
import { useLabels, useUiLanguage } from "./UiLanguage";
import { useEffect, useState, useSyncExternalStore } from "react";
import { pdfHelp, suggestNext, type GuideContext, type GuideFacts, type GuideTarget } from "./guideRules";
import { useWorkspaceStage } from "./WorkspaceTools";
import { revealWorkspaceTarget } from "./WorkspaceStage";
import { revealSceneInViewport, sceneViewportMargin } from "./sceneViewport";
import { isComposingKey } from "./inputEvents";

// Only this adapter resolves targets. A provider cannot supply selectors or execute workspace actions.
const selectors: Record<GuideTarget, string> = {
  create: '[data-tour="new-project"]', idea: "#idea", analyze: '[data-tour-action="analyze"]',
  choices: "#workspace-choices", answer: ".clarification-current textarea", plan: '[data-tour-action="plan"]',
  draft: "#workspace-draft", outline: "#workspace-outline", source: ".scene-outline .scene-start select", add: ".scene-outline .scene-heading > button",
  scene: ".scene-outline [data-select-scene]", prepare: ".scene-next > button", write: ".screenplay-start > summary",
  script: ".screenplay-author-fields .script-copy-input", reader: ".screenplay-reading .screenplay-version-picker select",
  incomplete: "#workspace-export-incomplete", status: "#save-status", retry: "#save-error", error: "#workspace-error",
  language: "#response-language", run: "#draft-run", history: "#workspace-history",
};

function scriptFallback() {
  // A block editor may be empty. Without a selected scene, keep the choice with the writer.
  return document.querySelector<HTMLElement>(".screenplay-author-fields .script-heading-input")
    ?? document.querySelector<HTMLElement>(".screenplay-scene-list:not([hidden]) [data-script-scene]")
    ?? document.querySelector<HTMLElement>(".screenplay .scene-picker");
}

export function guideElement(target: GuideTarget, context: Pick<GuideContext,"unanswered"|"incomplete">) {
  const index = target === "answer" ? context.unanswered : target === "scene" ? context.incomplete : 0;
  return document.querySelectorAll<HTMLElement>(selectors[target])[index]
    ?? (target === "script" ? scriptFallback() : null);
}

function point(target: GuideTarget, context: GuideContext, indicate?: (node: HTMLElement) => void) {
  const node = guideElement(target, context);
  if (!node || node.closest("[inert]") || node.matches(":disabled")) return false;
  revealWorkspaceTarget(node);
  if (target === "script") {
    // An expanded project picker can leave less than one scene below the sticky toolbar.
    const picker = document.querySelector<HTMLDetailsElement>(".save-toolbar > .project-switcher[open]");
    const bar = picker?.parentElement;
    if (picker && bar && bar.offsetHeight + node.offsetHeight + 2 * sceneViewportMargin > window.innerHeight) {
      picker.open = false;
    }
  }
  node.focus({ preventScroll: true });
  if (document.activeElement !== node) return false;
  indicate?.(node);
  node.classList.add("guide-highlight");
  node.addEventListener("blur", () => node.classList.remove("guide-highlight"), { once: true });
  revealSceneInViewport(node, "center");
  return true;
}

// The reader owns the selected version and PDF eligibility, including historical versions.
function observeReader(update: () => void) {
  const reader = document.querySelector(".screenplay-export");
  const observer = new MutationObserver(update);
  if (reader) observer.observe(reader, { subtree: true, childList: true, attributeFilter: ["disabled"] });
  return () => observer.disconnect();
}
function pdfState(): GuideContext["pdf"] {
  if (document.getElementById("workspace-export-incomplete")) return "incomplete";
  return document.querySelector("#workspace-export-choice:enabled") ? "ready" : "blocked";
}

// Only follow the action or answer while the reader is still there.
function trackGuideViewport(guide: HTMLElement | null) {
  if (!guide) return;
  const help = document.getElementById("tour-help");
  const actions = guide.querySelector<HTMLElement>(".guide-actions");
  let anchor: { target: HTMLElement; focus: Element | null; width: number; y: number } | null = null;

  const show = (target: HTMLElement) => {
    revealSceneInViewport(target);
    // On very short screens the focused opener and the actions may not fit together.
    if (target === actions && help?.matches(":focus-visible")) revealSceneInViewport(help);
    anchor = { target, focus: document.activeElement, width: window.innerWidth, y: window.scrollY };
  };
  const focus = (event: FocusEvent) => {
    const node = event.target;
    if (node instanceof HTMLElement && node.matches(":focus-visible")) {
      show(node.closest<HTMLElement>("details[open]") ?? node);
    }
  };
  const toggle = (event: Event) => {
    if (event.target instanceof HTMLDetailsElement && event.target.open) show(event.target);
  };
  const scroll = () => {
    // Rotation itself can adjust scrollY before the resize event.
    if (anchor?.width === window.innerWidth && anchor.y !== window.scrollY) anchor = null;
  };
  const resize = () => {
    if (anchor && anchor.focus === document.activeElement && guide.contains(anchor.target)) show(anchor.target);
  };

  if (actions && document.activeElement === help) show(actions);
  guide.addEventListener("focusin", focus);
  guide.addEventListener("toggle", toggle, true);
  window.addEventListener("scroll", scroll);
  window.addEventListener("resize", resize);
  return () => {
    guide.removeEventListener("focusin", focus);
    guide.removeEventListener("toggle", toggle, true);
    window.removeEventListener("scroll", scroll);
    window.removeEventListener("resize", resize);
  };
}

export function ContextualGuide({ facts, projectId, busy, failed, close, replay, resume, onRetryRuns, petControls, indicate }: {
  indicate?: (node: HTMLElement) => void;
  petControls?: React.ReactNode;
  onRetryRuns: () => void;
  facts: GuideFacts; projectId?: string; busy: boolean; failed: boolean; close: () => void; replay: () => void; resume?: () => void;
}) {
  const guideText = useLabels(guideCopy);
  const language = useUiLanguage();
  const stage = useWorkspaceStage(projectId);
  const pdf = useSyncExternalStore(observeReader, pdfState, () => "blocked" as const);
  const context = { ...facts, busy, failed, stage, pdf };
  const { title, message, label, target, question, answer, retryRuns } = suggestNext(context, language);
  const [missing, setMissing] = useState<GuideTarget | null>(null);
  useEffect(() => {
    function escape(e: KeyboardEvent) {
      if (e.key !== "Escape" || isComposingKey(e) || e.defaultPrevented || document.querySelector("dialog:modal, :popover-open")) return;
      if (e.target instanceof HTMLElement && !e.target.closest("#tour-help, #workspace-guide, .guide-highlight")) return;
      e.preventDefault();
      close();
    }
    document.addEventListener("keydown", escape);
    return () => document.removeEventListener("keydown", escape);
  }, [close]);

  return <section ref={trackGuideViewport} id="workspace-guide" aria-label={guideText("Trợ lý FirstFrame")}>
    <div className="guide-heading">
      <svg viewBox="0 0 28 28" aria-hidden="true"><path fill="currentColor" d="M2 3h24v18H12l-7 5v-5H2z"/>
        <path stroke="var(--indigo)" strokeWidth="3" d="M9 9v5m10-5v5"/></svg>
      <strong>{guideText("Trợ lý FirstFrame")}</strong>
    </div>
    <div role="status" aria-atomic="true">
      <h2>{title}</h2><p>{message}</p>
      {target && missing === target && <p>{guideText("Chưa thể mở vị trí này. Kiểm tra bước đang chọn rồi thử lại.")}</p>}
    </div>
    <div className="guide-actions">
      {retryRuns && <button type="button" onClick={onRetryRuns}>{guideText("Thử tải lại lượt nháp")}</button>}
      {target && <button type="button" onClick={() => setMissing(point(target, context, indicate) ? null : target)}>{label}</button>}
      {resume && <button type="button" className="secondary" disabled={busy} onClick={resume}>{guideText("Tiếp tục hướng dẫn")}</button>}
      <button type="button" className="secondary" disabled={busy} onClick={replay}>{guideText("Xem tour 7 bước")}</button>
      {petControls}
    </div>
    {!busy && <div className="guide-questions" key={stage}>
      {question && <details key={target}><summary>{question}</summary><p>{answer}</p></details>}
      {stage !== "workspace-export" && <details><summary>{guideText("Làm sao để xuất PDF?")}</summary><p>{pdfHelp(context, language)}</p></details>}
      {facts.hasPdf && <details><summary>{guideText("Tải lại PDF ở đâu?")}</summary><p>{guideText("Trong Đọc & xuất, mở các bản PDF đã giữ, chọn đúng phiên bản rồi bấm Tải lại PDF bản đã chọn.")}</p></details>}
    </div>}
    {!busy && <SampleTourLink/>}
    <button type="button" className="guide-close secondary" aria-label={guideText("Đóng trợ lý")} onClick={close}>×</button>
  </section>;
}
