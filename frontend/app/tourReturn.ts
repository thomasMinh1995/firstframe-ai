import { flushSync } from "react-dom";
import { showWorkspaceStage } from "./WorkspaceStage";
import { revealSceneInViewport } from "./sceneViewport";

export type WritingScroll = { field: Element; y: number; beforeHelp?: number };

// The writer may have to scroll away from the caret just to reach Help.
export function trackWritingScroll(ref: {current: WritingScroll | null}) {
  const track = (event: Event) => {
    const field = document.activeElement;
    if (!field?.matches(".workspace-content textarea, .workspace-content input")) return;
    const box = field.getBoundingClientRect();
    if (box.height && box.top >= 0 && box.bottom <= window.innerHeight) {
      // At 390px both the field and Help can fit after scrolling to the header.
      // Keep the writing position even when scroll arrives before pointerdown.
      const help = document.getElementById("tour-help")?.getBoundingClientRect();
      const previous = event.type === "scroll" && ref.current?.field === field ? ref.current : null;
      const beforeHelp = help && help.bottom <= 0 ? window.scrollY : previous?.beforeHelp;
      ref.current = {field, y:window.scrollY, beforeHelp};
    }
  };
  document.addEventListener("focusin",track);
  window.addEventListener("scroll",track);
  return () => {
    document.removeEventListener("focusin",track);
    window.removeEventListener("scroll",track);
    ref.current = null;
  };
}

// Keep references only for this preview. Never persist an author's text or caret.
export function rememberWritingPlace(project: string | null, trigger: HTMLElement, last: WritingScroll | null) {
  const root = trigger.closest<HTMLElement>("[data-desktop-stage]");
  const stage = root?.dataset.desktopStage;
  const active = document.activeElement;
  const field = (active instanceof HTMLInputElement || active instanceof HTMLTextAreaElement)
    && root?.contains(active) ? active : null;
  const selection = field && field.selectionStart !== null
    ? {start:field.selectionStart,end:field.selectionEnd,scroll:field.scrollTop} : null;
  const panels = Array.from(root?.querySelectorAll<HTMLDetailsElement>(
    ".save-toolbar > details, details.workspace-stage, details.workspace-library"
  ) ?? [], panel => ({panel, open:panel.open}));
  // A floating trigger never requires scrolling to the header.
  const y = last && last.field === field && trigger.id === "tour-help"
    ? last.beforeHelp ?? last.y : window.scrollY;
  return {project, restore() {
    if (!root?.isConnected || !stage) return;
    flushSync(() => showWorkspaceStage(root, stage, true));
    for (const {panel,open} of panels) if (panel.isConnected) panel.open = open;
    if (field?.isConnected && field.getClientRects().length && !field.matches(":disabled")) {
      field.focus({preventScroll:true});
      if (selection) {
        field.setSelectionRange(selection.start,selection.end);
        field.scrollTop = selection.scroll;
      }
      window.scrollTo({top:y,behavior:"instant"});
      revealSceneInViewport(field);
      return;
    }
    window.scrollTo({top:y,behavior:"instant"});
    const target = trigger.isConnected ? trigger : document.getElementById("tour-help");
    target?.focus({preventScroll:true});
    if (target && (target.getBoundingClientRect().top < 0 || target.getBoundingClientRect().bottom > innerHeight)) {
      target.scrollIntoView({block:"nearest"});
    }
  }};
}
