"use client";

import { navigationCopy } from "./navigationCopy";
import { useLabels } from "./UiLanguage";
import { useEffect, useRef, type ReactNode } from "react";
import { flushSync } from "react-dom";
import { revealSceneInViewport } from "./sceneViewport";

export function showWorkspaceStage(workspace: HTMLElement, stage: string, preview = false) {
  workspace.dataset.desktopStage = stage;
  workspace.dispatchEvent(new CustomEvent(preview ? "workspace-stage-preview" : "workspace-stage-change", {detail: stage}));
}

export function revealWorkspaceTarget(target: HTMLElement | null, preview = false) {
  const workspace = target?.closest<HTMLElement>("[data-desktop-stage]");
  const stage = target?.closest<HTMLElement>("[data-workspace-stage]")?.dataset.workspaceStage
    ?? target?.closest<HTMLElement>("[data-progress-stage]")?.dataset.progressStage;
  if (workspace && stage) {
    // Reveal synchronously so tour measurements and focus see the selected panel immediately.
    showWorkspaceStage(workspace, stage, preview);
  }
  for (let parent = target?.parentElement; parent; parent = parent.parentElement) {
    if (parent instanceof HTMLDetailsElement) parent.open = true;
  }
}

export function openWorkspaceTarget(id: string, focusFallback?: HTMLElement | null) {
  const target = document.getElementById(id);
  if (!target) return;
  const reveal = () => {
    revealWorkspaceTarget(target);
    if (target instanceof HTMLDetailsElement) target.open = true;
  };
  if (id === "response-language" || id === "draft-run" || id === "workspace-export" || id === "workspace-operation" || target.closest('[data-progress-stage="workspace-draft"]')
      || matchMedia("(max-width: 760px)").matches) {
    // Commit the new step before measuring the toolbar and scroll target.
    flushSync(reveal);
    revealSceneInViewport(target, "start");
  } else {
    reveal();
    target.scrollIntoView({ block: "start" });
  }
  const focus = target.closest("[inert]") ? focusFallback : target;
  focus?.focus({ preventScroll: true });
}

export function WorkspaceStage({ id, title, preview, complete, children, tourStep }: {
  id: string; title: string; preview: string; complete: boolean; children: ReactNode; tourStep?: "idea" | "choices";
}) {
  const tr = useLabels(navigationCopy);
  const element = useRef<HTMLDetailsElement>(null);
  const wasComplete = useRef(complete);
  useEffect(() => {
    if (complete && !wasComplete.current && element.current) element.current.open = false;
    wasComplete.current = complete;
  }, [complete]);
  return <details ref={element} className="panel workspace-stage" data-workspace-stage={id} open={!complete}>
    <summary><h2 id={id} tabIndex={-1} data-tour={tourStep}>{title}</h2><span className="stage-preview">{preview}</span>
      <span className="stage-toggle" aria-hidden="true">{tr("Mở / thu gọn")}</span></summary>
    <div className="form-stack">{children}</div>
  </details>;
}
