import { useEffect, useRef, useState } from "react";
import type { TourRecord } from "./onboardingState";

const idleMs = 30_000;

// One offer per practice attempt. Never inspect keystrokes or retain authored content.
export function useMucReminder(attempt: TourRecord | null, paused: boolean, expected: string) {
  const [offer, setOffer] = useState<{ attempt: TourRecord; open: boolean } | null>(null);
  const composing = useRef(false);
  const spent = offer?.attempt === attempt;
  const visible = spent && !!offer?.open && !paused;

  useEffect(() => {
    if (!attempt) return;
    const start = () => { composing.current = true; };
    const end = () => { composing.current = false; };
    document.addEventListener("compositionstart", start, true);
    document.addEventListener("compositionend", end, true);
    return () => {
      end();
      document.removeEventListener("compositionstart", start, true);
      document.removeEventListener("compositionend", end, true);
    };
  }, [attempt]);

  useEffect(() => {
    if (!attempt || paused || (spent && !visible)) return;
    let timer: number | undefined;
    let miss: string | null = null;
    const blocked = () => composing.current || document.hidden || !document.hasFocus()
      || !!document.querySelector("dialog[open], [aria-modal=true]:not([hidden])");
    const show = () => {
      if (spent || blocked() || document.activeElement?.closest(".tour-notice")) return;
      window.clearTimeout(timer);
      setOffer({attempt, open:true});
    };
    const restart = () => {
      window.clearTimeout(timer);
      if (!spent && !blocked()) timer = window.setTimeout(show, idleMs);
    };
    const reset = () => {
      miss = null;
      if (visible) setOffer({attempt, open:false});
      restart();
    };
    const activity = (event: Event) => {
      if (blocked() || !(event.target instanceof Element)) return;
      const node = event.target;
      let wrong: string | null = null;
      if (event.type === "click") {
        const stage = node.closest(".workspace-stage-nav button")?.getAttribute("aria-controls");
        if (stage && stage !== expected) wrong = stage;
        if (stage === expected || node.closest("[data-script-scene],[data-select-scene]")) reset();
      }
      if (event.type === "pointerdown" && event instanceof PointerEvent && event.isPrimary && event.button === 0) {
        if (attempt.stepId === "idea" && node.closest('[data-tour-action="analyze"]:disabled')) wrong = "analyze";
        if (attempt.stepId === "outline" && node.closest(".scene-next > button:disabled")) wrong = "prepare";
      }
      if (wrong && wrong === miss) return show();
      if (wrong) miss = wrong;
      restart();
    };
    const events = new AbortController();
    const options = {capture:true, signal:events.signal};
    for (const type of ["compositionstart","compositionend","input","visibilitychange"])
      document.addEventListener(type, reset, options);
    for (const type of ["pointerdown","click","keydown"]) document.addEventListener(type, activity, options);
    document.addEventListener("focusin", restart, options);
    document.addEventListener("wheel", restart, {passive:true, signal:events.signal});
    window.addEventListener("blur", reset, {signal:events.signal});
    window.addEventListener("focus", restart, {signal:events.signal});
    // Closing a dialog starts a fresh interval, even if it was open when the timer expired.
    const dialogs = new MutationObserver(changes => {
      if (changes.some(c => c.target instanceof HTMLDialogElement || c.attributeName === "aria-modal"
        || [...c.addedNodes,...c.removedNodes].some(n => n instanceof Element &&
          (n.matches('dialog,[aria-modal=true]') || n.querySelector('dialog,[aria-modal=true]'))))) reset();
    });
    dialogs.observe(document.body,{subtree:true, childList:true, attributeFilter:["open","aria-modal"]});
    restart();
    return () => {
      window.clearTimeout(timer);
      events.abort();
      dialogs.disconnect();
    };
  }, [attempt,paused,expected,spent,visible]);

  return {visible, close: () => setOffer(current => current && {...current,open:false})};
}
