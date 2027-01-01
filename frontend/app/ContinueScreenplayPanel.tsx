import {useRef, useState} from "react";
import type {Project} from "./projectsApi";
import {appendRequest, continuation, type Continue, type Outcome} from "./continueScreenplay";
import {openWorkspaceTarget} from "./WorkspaceStage";
import {useUiLanguage} from "./UiLanguage";

const messages = {
  check: ["Chưa rõ kết quả. Kiểm tra bản đã lưu trước khi thử lại.", "Check the saved draft before trying again."],
  rejected: ["Máy chủ chưa nhận lệnh nối cảnh. Bản đang viết vẫn được giữ.", "The server did not accept the request. Your draft is unchanged."],
  changed: ["Bản lưu đã thay đổi. Mở lại dự án để đối chiếu.", "The saved draft changed. Reopen the project to compare."],
  history: ["Bản nối đã có trong lịch sử. Mở lại dự án để xem bản hiện tại.", "The extended draft is in history. Reopen the project to see the current draft."],
  retry: ["Chưa ghi nhận cảnh mới trong kịch bản. Bạn có thể thử lại.", "No new scenes were saved in the script. You can try again."],
};

export function ContinueScreenplay({project, dirty, onContinue}: {
  project: Project; dirty: boolean; onContinue: Continue;
}) {
  const en = useUiLanguage() === "en";
  const [pending, setPending] = useState<ReturnType<typeof appendRequest>>(null);
  const [status, setStatus] = useState<Outcome | null>(null);
  const sending = useRef(false);
  const change = continuation(project);
  if (!change || !project.scene_outline) return null;
  const {count, added, compatible} = change;
  const outline = project.scene_outline;
  const timing = outline.scene_budgets;
  async function submit() {
    if (dirty || sending.current) return;
    const request = pending ?? appendRequest(project);
    if (!request) return;
    sending.current = true;
    try {
      const result = await onContinue(project, request, !!pending);
      setStatus(result);
      setPending(result === "check" ? request : null);
    } finally { sending.current = false; }
  }
  return <div id="continue-script" className="scene-start" tabIndex={-1}>
    {compatible ? <>
      <strong>{en ? `Keep ${count} · Add ${added}` : `Giữ ${count} cảnh · Thêm ${added} cảnh cuối`}</strong>
      <p>{en ? "The current draft stays in history. Only the new scenes start empty."
        : "Bản đang viết sẽ được giữ trong lịch sử. Chỉ các cảnh mới bắt đầu trống."}</p>
      {timing && <p>{en ? "Seconds per scene" : "Số giây dự kiến theo thứ tự cảnh"} · {outline.scenes.map(s => timing[s.id]).join(" · ")}</p>}
      {dirty || !project.scene_handoff ? <p role="status">{en ? "Save a heading and action for every scene first."
        : "Cần lưu tên và diễn tiến cho từng cảnh trước khi viết tiếp."}</p>
        : <button type="button" disabled={status === "changed" || status === "history"} onClick={submit}>
          {pending ? (en ? "Check saved draft" : "Kiểm tra bản đã lưu")
            : (en ? "Continue and keep written scenes" : "Viết tiếp, giữ các cảnh đã viết")}</button>}
    </> : <p>{en ? "The source or earlier scenes changed. Compare them before continuing."
      : "Nguồn hoặc cảnh cũ đã thay đổi. Hãy đối chiếu trước khi viết tiếp."}</p>}
    {status && status !== "opened" && <p role="status">{messages[status][en ? 1 : 0]}</p>}
    <button type="button" className="secondary" onClick={()=>openWorkspaceTarget("workspace-script")}>
      {en ? "Review current draft" : "Đối chiếu bản đang viết"}</button>
    <button type="button" className="secondary" disabled={dirty || !!pending || !project.scene_handoff
        || status === "changed" || status === "history"}
      onClick={()=>openWorkspaceTarget("confirm-blank-script")}>
      {en ? "Start a separate blank draft" : "Bắt đầu bản trắng khác"}</button>
  </div>;
}
