import {useId, useLayoutEffect, useRef, useState} from "react";
import type {ExcerptProgress, ProgressEvent, Project} from "./projectsApi";
import type {AssistantStatus} from "./streamControl";
import type {SceneWritingInput} from "./screenplayTypes";
import {sameReviewScript} from "./screenplayReviewTypes";
import {useLabels, useUiLanguage} from "./UiLanguage";
import {problemText, proposalProblem, type Problem} from "./uiProblems";
import {StreamPreview, type StreamPreviewSource} from "./StreamPreview";
import {writerCopy} from "./writerCopy";

export type SceneTask = {
  tool: "feedback" | "writing";
  input: SceneWritingInput;
  scriptId: string;
  projectId: string;
  sourceRevision?: number;
  preview?: {source:StreamPreviewSource; revision:number};
  cancelPending?: boolean;
  status: "stopping" | "cancelled" | "running" | "checking" | "lost" | "pending" | "failed" | "ready" | "absent";
  stage: string;
  excerpts?: ExcerptProgress;
  recovered?: boolean;
  retryRevision?: number;
  problem?: Problem;
};

export function advanceSceneTask(task: SceneTask, event: ProgressEvent): SceneTask {
  const {completed_excerpts, total_excerpts} = event;
  const excerpts = completed_excerpts !== undefined && total_excerpts !== undefined
    ? {completed_excerpts, total_excerpts} : task.excerpts;
  return {...task, stage: event.status === "active" ? event.stage : task.stage, excerpts};
}

export function resolveSceneTask(task: SceneTask, project: Project, state?: AssistantStatus): SceneTask | null {
  const items = task.tool === "feedback" ? project.screenplay_reviews : project.screenplay_proposals;
  const result = items?.find(r => r.id === task.input.request_id && r.target_scene_id === task.input.target_scene_id
    && r.source_screenplay.id === task.scriptId);
  if (task.sourceRevision !== undefined && (task.projectId !== project.id || !result ||
      result.source_revision !== task.sourceRevision || state === "interrupted")) return {...task, status:"lost"};
  if ((state === "failed" && result?.status !== "failed" && result?.status !== "discarded")
      || (state === "completed" && (result?.status === "pending" || result?.status === "failed"))) {
    return {...task, status:"lost"};
  }
  if (state === "cancelled") return {...task, status:result?.status === "discarded" ? "cancelled" : "lost"};
  if (state === "cancel_requested" || state === "running") {
    return {...task, status:"pending", cancelPending:state === "cancel_requested"};
  }
  if (!result) return {...task, status:task.status === "checking" ? "absent" : "lost"};
  if (result.status === "applied" || result.status === "discarded") return null;
  const retry = result.status === "failed" && project.screenplay && sameReviewScript(result.source_screenplay, project.screenplay);
  const problem = result.status === "failed" && task.tool === "writing" ? proposalProblem(result) : undefined;
  return {...task, status:result.status, ...(problem ? {problem} : {}), recovered:task.status === "checking", retryRevision:retry ? project.revision : undefined};
}

export function SceneProgress({task, preview, number, folded, onOpen, onCheck, onStop, onRetry, onContinue}: {
  preview?: StreamPreviewSource;
  task: SceneTask; number: number; folded: boolean;
  onContinue?: () => void; onStop?: () => void; onOpen: () => void; onCheck: () => void; onRetry?: () => void;
}) {
  const t = useLabels(writerCopy);
  const language = useUiLanguage();
  const id = useId();
  const [expanded, setExpanded] = useState(false);
  const button = useRef<HTMLButtonElement>(null);
  const headingRef = useRef<HTMLElement>(null);
  const review = task.tool === "feedback";
  const {status, stage} = task;
  const running = status === "running";
  const checking = status === "checking";
  const stopping = status === "stopping";
  const active = running || checking || stopping;
  const steps = review ? [t("Đọc cảnh đã gửi"), t("Đối chiếu trích dẫn"), t("Lưu góp ý")]
    : [t("Viết thử phần đã chọn"), t("Kiểm tra phạm vi sửa"), t("Lưu phương án riêng")];
  const current = stage.endsWith("_save") ? 2 : stage.endsWith("_validation") ? 1
    : ["screenplay_generation","screenplay_review"].includes(stage) ? 0 : -1;
  const reading = review ? t("Đang đọc Cảnh {0}…",number) : t("Đang viết thử Cảnh {0}…",number);
  const counts = review && task.excerpts;
  const checked = counts && t("Đã kiểm tra {0}/{1} đoạn", counts.completed_excerpts, counts.total_excerpts);
  const heading = {
    running: current === 2 ? (review ? t("Đang lưu góp ý…") : t("Đang lưu phương án…"))
      : counts && counts.completed_excerpts === counts.total_excerpts ? t("Đang tổng hợp góp ý…")
      : checked ? checked
      : current === 1 ? (review ? t("Đang đối chiếu trích dẫn…") : t("Đang kiểm tra phạm vi sửa…"))
      : stage === "prepare" ? t("Đang chuẩn bị cảnh…") : stage === "submitted" ? t("Đang gửi yêu cầu…")
      : current === 0 ? reading : t("Đã nhận yêu cầu"),
    checking: t("Đang kiểm tra kết quả…"),
    lost: t("Mất kết nối"),
    pending: task.cancelPending ? t("Đang dừng…") : t("Đang chờ kết quả"),
    stopping: t("Đang dừng…"),
    cancelled: t("Đã dừng"),
    absent: t("Chưa tìm thấy lượt đã gửi"),
    failed: review ? t("Chưa tạo được góp ý") : t("Chưa tạo được phương án"),
    ready: task.recovered ? (review ? t("Đã tìm thấy góp ý cho Cảnh {0}",number) : t("Đã tìm thấy phương án cho Cảnh {0}",number))
      : review ? t("Đã có góp ý cho Cảnh {0}",number) : t("Đã có phương án cho Cảnh {0}",number),
  }[status];
  const label = review ? t("Góp ý") : t("Sửa");
  const view = review ? t("Xem góp ý") : t("Xem phương án");
  const summary = label + " · " + t("Cảnh {0}",number);
  useLayoutEffect(() => {
    const panel = button.current?.closest("dialog");
    if (panel?.open && active && panel.contains(document.activeElement)) {
      panel.scrollTop = 0;
      button.current?.focus({preventScroll:true});
    }
  }, [active, task.input.request_id]);
  if (folded) return <button type="button" className="secondary scene-progress-mini" data-active={active} onClick={onOpen}>
    <span role="status">{summary} · {heading}</span><strong>{status === "ready" ? view : t("Mở trợ lý")} ↑</strong>
  </button>;
  return <section className="scene-progress" data-state={status} data-active={active}
    data-stream-request={preview ? task.input.request_id : undefined}
    onKeyDown={event=>{
      if (expanded && event.key === "Escape" && !event.nativeEvent.isComposing) {
        event.stopPropagation(); event.preventDefault(); setExpanded(false);
      }
    }}>
    <span>{summary}</span>
    <strong ref={headingRef} role="status" tabIndex={-1} aria-atomic="true">{heading}</strong>
    {checked && (status === "failed" || status === "lost" || (running && heading !== checked)) && <span>{checked}</span>}
    {running && <>
      <div className="scene-progress-track" aria-hidden="true">{steps.map((step,i)=>
        <i key={i} data-filled={i <= current}/>)}</div>
    </>}
    {(stopping || (running && !expanded)) && <p>{t("Bạn có thể thu gọn trợ lý để đọc tiếp.")}</p>}
    {status === "cancelled" && <p>{t("Bản đang viết vẫn được giữ nguyên.")}</p>}
    {status === "lost" && <p>{t("Bản viết vẫn được giữ. Kiểm tra lượt vừa gửi trước khi thử lại.")}</p>}
    {status === "failed" && <p>{task.problem ? problemText(task.problem,language) : onRetry ? t("Bản đang viết vẫn được giữ nguyên.") : t("Hãy kiểm tra lại nguồn và phạm vi trước khi gửi.")}</p>}
    {onContinue && ["failed","cancelled","lost","absent"].includes(status) && <>
      {(status==="absent" || (status==="failed" && !!task.problem)) && <p>{t("Bản đang viết vẫn được giữ nguyên.")}</p>}
      <button type="button" className="secondary" onClick={onContinue}>
        {language==="en"?"Continue writing":"Tiếp tục tự viết"}
      </button>
    </>}
    {!stopping && status !== "cancelled" && <button ref={button} type="button" className={active ? "secondary" : undefined}
      aria-expanded={running ? expanded : undefined} aria-controls={running ? id : undefined}
      onClick={running ? ()=>setExpanded(!expanded) : checking ? undefined : status === "ready" ? onOpen
        : status === "failed" ? onRetry : onCheck} hidden={status === "failed" && !onRetry} aria-disabled={checking}>
      {running ? expanded ? t("Thu gọn chi tiết") : t("Xem chi tiết") : checking ? t("Đang kiểm tra kết quả…")
        : status === "ready" ? view : status === "failed" ? t("Thử lại") : t("Kiểm tra kết quả")}
    </button>}
    {running && task.sourceRevision !== undefined && onStop && <button type="button" className="secondary assistant-stop"
      onClick={()=>{
        setExpanded(false);
        headingRef.current?.focus({preventScroll:true});
        onStop();
      }}>{review ? t("Dừng góp ý") : t("Dừng tạo")}</button>}
    {running && <ol id={id} hidden={!expanded}>{steps.map((step,i)=>
      <li key={i} aria-current={i === current ? "step" : undefined}>
        <span aria-hidden="true">{i < current ? "✓" : i === current ? "◉" : "○"}</span> <span>{step}</span>
      </li>)}</ol>}
    {running && !review && preview && <StreamPreview key={task.input.request_id} source={preview} heading={headingRef}/>}
  </section>;
}
