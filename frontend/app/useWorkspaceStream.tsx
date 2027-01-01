import {useEffect, useLayoutEffect, useRef, useState} from "react";
import {useUiLanguage} from "./UiLanguage";
import {streamProjectOperation, type Project} from "./projectsApi";
import {StreamCancelled} from "./streamReader";
import {recoveryEnabled} from "./recoveryTickets";
import {readOperation} from "./streamControl";
import {aiInterruption, UiError} from "./uiProblems";
import type {beginMeasurement} from "./streamMetrics";

const labels = {
  clarify: ["Làm rõ", "Clarification"], plan: ["Khung truyện", "Story plan"], review: ["Góp ý khung", "Plan feedback"],
  "scene-suggestions": ["Gợi ý cảnh", "Scene suggestions"], "scene-sketches": ["Phác hình cảnh", "Scene sketch"],
  "screenplay-sketches": ["Phác hình kịch bản", "Screenplay sketch"],
};
type Kind = keyof typeof labels;
export type WritingReturn = {projectId:string; kind:Kind|"draft"|"assistant"; phase:"failed"|"lost"|"cancelled"};
type Phase = "running" | "stopping" | "checking" | "lost" | "cancelled" | "completed" | "failed";
type Control = {kind:Kind|"draft"; phase:Phase; activate:()=>void};
type Args = Parameters<typeof streamProjectOperation>;
type Receipt = Awaited<ReturnType<typeof readOperation>>;

export function enabledFor(kind:Control["kind"]) {
  const flags = process.env.NEXT_PUBLIC_WORKSPACE_STREAM_V2;
  return flags === "true" || !!flags?.split(",").includes(kind);
}

export function StopControl({control}:{control:Control}) {
  const en = useUiLanguage() === "en";
  const {phase, kind} = control;
  const slot = useRef<HTMLDivElement>(null);
  useLayoutEffect(() => {
    const node = slot.current;
    return () => { if (node?.contains(document.activeElement)) document.getElementById("save-status")?.focus({preventScroll:true}); };
  }, []);
  useLayoutEffect(() => {
    if (kind !== "scene-suggestions" && kind !== "scene-sketches") return;
    const toolbar = slot.current?.closest(".save-toolbar");
    const panel = document.querySelector<HTMLElement>(".scene-popover:popover-open");
    if (!toolbar || !panel) return;
    const fit = () => {
      panel.style.top = toolbar.getBoundingClientRect().bottom + 12 + "px";
      panel.style.maxHeight = `calc(100dvh - ${panel.style.top} - 12px)`;
    };
    const observer = new ResizeObserver(fit);
    observer.observe(toolbar);
    fit();
    return () => { observer.disconnect(); panel.style.top = panel.style.maxHeight = ""; };
  }, [kind]);
  const title = kind === "draft" ? (en ? "Draft" : "Bản nháp") : labels[kind][en ? 1 : 0];
  const text = {
    running: en ? "Stop" : "Dừng", stopping: en ? "Stopping…" : "Đang dừng…",
    cancelled: en ? "Stopped" : "Đã dừng", completed: en ? "Completed" : "Đã hoàn tất",
    checking: en ? "Checking…" : "Đang kiểm tra…", lost: en ? "Check result" : "Kiểm tra kết quả",
    failed: en ? "Did not finish" : "Chưa hoàn tất",
  }[phase];
  const final = phase === "cancelled" || phase === "completed" || phase === "failed";
  return <div ref={slot} data-workspace-stop={kind} role="status">
    <button type="button" className="secondary" style={{minHeight:44}} onClick={control.activate}
      aria-label={final ? text + " · " + title + (en ? " · Dismiss" : " · Đóng") : undefined}
      aria-disabled={phase === "stopping" || phase === "checking"}>{text} · {title}{final && " ×"}</button>
  </div>;
}

// A screenplay sketch can outlive the save lock and overlap a foreground operation.
export function useWorkspaceStream(projectId:string | undefined, inspect:()=>Promise<Project|null>,
  settled:(phase:Phase, latest:Project|null, kind:Kind)=>void,
  onInterruption:(item:WritingReturn)=>void) {
  const active = useRef<AbortController | null>(null);
  const [control, setControl] = useState<(Control & {projectId:string}) | null>(null);
  useEffect(() => {
    setControl(null);
    return () => { active.current?.abort(); active.current = null; };
  }, [projectId]);

  async function send(source:Project, action:Exclude<Kind,"clarify">|"analyze", progress:Args[2],
    language:Args[3], input?:Args[4], checkpoint?:Args[5], metric?:ReturnType<typeof beginMeasurement>) {
    const kind = action === "analyze" ? "clarify" : action;
    const enabled = enabledFor(kind);
    active.current?.abort();
    const controller = active.current = new AbortController();
    const current = () => active.current === controller;
    setControl(null);
    const id = input?.request_id ?? (enabled ? crypto.randomUUID() : "");
    const read = (stop:boolean) => readOperation(source.id, kind, id, source.revision, stop);
    let phase:Phase | undefined, stopping = false, ended = false, receipt:Receipt | undefined;
    function show(next:Phase) {
      phase = next;
      if (current()) setControl({projectId:source.id, kind, phase, activate});
    }
    function activate() {
      if (!current()) return;
      if (phase === "lost") { void check(); return; }
      if (ended) { if (phase !== "checking") setControl(null); return; }
      if (phase !== "running" || stopping) return;
      stopping = true;
      show("stopping");
      metric?.stop();
      void read(true).then(reply => {
        if (!current() || ended || reply.status === "cancel_requested") return;
        if (reply.status === "running") { show("lost"); return; }
        if (reply.status !== "interrupted") receipt = reply;
        controller.abort(receipt?"settled":undefined);
      }).catch(() => { if (!ended) show("lost"); });
    }
    function finish(state:Phase, latest:Project|null) {
      if (!current()) return;
      if (state === "cancelled" || state === "lost" || state === "failed")
        onInterruption({projectId:source.id,kind,phase:state});
      settled(state,latest,kind);
    }
    function lost() { show("lost"); if (ended) finish("lost", null); }
    async function check(confirmed = false) {
      show("checking");
      const streamEnded = ended;
      try {
        const reply = confirmed ? undefined : receipt ?? await read(false);
        if (!current() || ended !== streamEnded) return;
        const state = reply?.status ?? "cancelled";
        if (state !== "cancelled" && state !== "completed" && state !== "failed") return lost();
        if (!ended) { receipt = reply; controller.abort("settled"); return; }
        const latest = await inspect();
        if (!current()) return;
        if (!latest || latest.id !== source.id) throw new Error();
        const result = reply?.resultId;
        if (state === "completed" && !(kind === "clarify" ? latest.analysis?.artifact_id === result
          : kind === "review" ? latest.feedback?.artifact_id === result
          : kind === "plan" ? latest.plan_generations?.some(g => g.id === result && g.source_revision === source.revision && g.critic_status !== "pending")
          : kind === "scene-suggestions" ? [...latest.scene_proposals ?? [], ...latest.staging_proposals ?? []].some(p => p.id === id && p.source_revision === source.revision)
          : kind === "scene-sketches" ? latest.scene_sketches?.some(s => s.id === id && s.source_revision === source.revision)
          : latest.screenplay_sketches?.some(s => s.id === id && s.source.source_revision === source.revision))) throw new Error();
        show(state);
        finish(state, latest);
        return state;
      } catch {
        if (current() && ended === streamEnded) lost();
      }
    }
    try {
      const result = await streamProjectOperation(source,action,
        event=>{if(current()&&!ended)progress(event)},language,input,
        checkpoint ? event=>{if(current()&&!ended)checkpoint(event)} : undefined,action === "plan",
        enabled ? {version:2, requestId:id, signal:controller.signal, onMeta:meta => {
          if (meta.capabilities.includes("cancel")) show("running");
        }} : {});
      ended = true;
      if (!current()) return null;
      if (stopping) show("completed");
      else setControl(null);
      return result;
    } catch (error) {
      ended = true;
      if (!current()) return null;
      if (enabled && recoveryEnabled() && error instanceof UiError && error.problem.code==="connection") {
        setControl(null);finish("lost",null);metric?.end("error");
        return null;
      }
      if (phase && (stopping || error instanceof StreamCancelled || error instanceof UiError && error.problem.code === "connection")) {
        const outcome = await check(error instanceof StreamCancelled);
        metric?.end(outcome === "cancelled" ? outcome : outcome === "completed" ? "success" : "error");
        return null;
      }
      setControl(null);
      const reason = aiInterruption(error);
      if (reason) onInterruption({projectId:source.id,kind,phase:reason});
      throw error;
    }
  }
  return {send, stopping:control?.phase === "stopping",
    button:control && control.projectId === projectId && <StopControl control={control} />};
}
