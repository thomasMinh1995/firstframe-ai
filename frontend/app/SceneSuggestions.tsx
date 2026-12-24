"use client";
import {WritingNotice} from "./WritingNotice";
import { formatUiTime } from "./language";

import { problemText, proposalProblem } from "./uiProblems";
import { proposalFailure } from "./sceneSourceLabels";
import { suggestionCopy } from "./suggestionCopy";
import { useLabels, useUiLanguage } from "./UiLanguage";
import { useId, useState } from "react";
import type { Project } from "./projectsApi";
import type { Scene, SceneProposal, SceneSuggestionInput } from "./sceneTypes";

export function SceneSuggestions({ project, dirty, onSuggest, onInspect, onDiscard, onUse, onPreviewChange, canUse, onKeepManual }: {
  project: Project; dirty: boolean; canUse: boolean; onKeepManual: () => void; onPreviewChange: (id: string, scenes: Scene[]) => void; onSuggest: (input: SceneSuggestionInput) => Promise<void>;
  onInspect: () => Promise<boolean>; onDiscard: (id: string) => void;
  onUse: (scenes: Scene[], proposalId: string) => void;
}) {
  const suggestionText = useLabels(suggestionCopy);
  const language = useUiLanguage();
  const id = useId();
  const [mode, setMode] = useState<"append" | "develop">("append");
  const [target, setTarget] = useState("");
  const [instructions, setInstructions] = useState("");
  const [sent, setSent] = useState<string | null>(null);
  const outline = project.scene_outline!;
  const proposals = project.scene_proposals ?? [];
  const allProposals = [...proposals, ...(project.staging_proposals ?? [])];
  const uncertain = sent !== null && !proposals.some(p => p.id === sent);
  const pending = allProposals.some(p => p.status === "pending");
  const targetExists = outline.scenes.some(s => s.id === target);
  const chosenTarget = targetExists ? target : "";
  return <details className="scene-suggestions">
    <summary>{suggestionText("FirstFrame gợi ý cảnh")}{uncertain || pending ? (" " + suggestionText("· Kiểm tra lượt đã gửi"))
      : proposals.some(proposal => proposal.status === "ready") ? (" " + suggestionText("· Có đề xuất để xem")) : ""}</summary>
    <p className="storage-note">{suggestionText("Khi yêu cầu gợi ý, FirstFrame lưu các sửa đang chờ. Bạn có thể đọc, chỉnh hoặc chọn dùng từng đề xuất riêng.")}</p>
    {!!outline.scenes.length && <div className="scene-pair">
      <div><label htmlFor={`${id}-mode`}>{suggestionText("Loại gợi ý")}</label><select id={`${id}-mode`} value={mode} onChange={e => setMode(e.target.value as typeof mode)}>
        <option value="append">{suggestionText("Thêm một cảnh")}</option><option value="develop">{suggestionText("Phát triển một cảnh")}</option></select></div>
      <div><label htmlFor={`${id}-target`}>{mode === "append" ? suggestionText("Thêm sau cảnh") : suggestionText("Cảnh cần phát triển")}</label>
        <select id={`${id}-target`} value={chosenTarget} onChange={e => setTarget(e.target.value)}>
          <option value="">{mode === "append" ? suggestionText("Cuối danh sách") : suggestionText("Chọn một cảnh")}</option>
          {outline.scenes.map((s, i) => <option key={s.id} value={s.id}>{i + 1}. {s.title || suggestionText("Chưa đặt tên")}</option>)}
        </select></div>
    </div>}
    <label htmlFor={`${id}-request`}>{suggestionText("Bạn muốn gợi ý thêm điều gì? · tùy chọn")}</label>
    <textarea id={`${id}-request`} rows={2} maxLength={2000} value={instructions} onChange={e => setInstructions(e.target.value)} />
    <div className="scene-heading"><button type="button" disabled={uncertain || pending ||
      (!!outline.scenes.length && (mode === "develop" ? !chosenTarget : outline.scenes.length >= 60))}
      onClick={() => { const request_id = crypto.randomUUID(); setSent(request_id);
        void onSuggest({ request_id, mode: outline.scenes.length ? mode : "list", target_scene_id: chosenTarget || null, instructions });
      }}>{outline.scenes.length ? mode === "append" ? suggestionText("Gợi ý thêm một cảnh") : suggestionText("Gợi ý phát triển cảnh") : suggestionText("Gợi ý danh sách cảnh ban đầu")}</button>
      <button type="button" className="secondary" onClick={async () => { if (await onInspect()) setSent(null); }}>{suggestionText("Kiểm tra đề xuất đã lưu")}</button>
    </div>
    {(uncertain || pending) && <p role="status">{suggestionText("Yêu cầu đã gửi hoặc chưa rõ kết quả. Không tự chạy lại. Kiểm tra đề xuất đã lưu; nếu còn đang xử lý, bạn vẫn có thể tự viết và lưu cảnh.")}</p>}
    {dirty && <p className="storage-note">{suggestionText("Có sửa chưa lưu, gồm cả chỉnh trong bản xem trước. Nút Lưu thay đổi giữ bản xem trước riêng; chỉ Dùng mới đưa vào dàn cảnh.")}</p>}
    {(project.pending_scene_proposal_id || project.pending_staging_use) && <div><p className="storage-note">{suggestionText("Đề xuất đang nằm trong bản sửa, chưa đánh dấu đã dùng cho tới khi lưu. Nếu muốn tiếp tục tự chỉnh cả story plan/ý đồ, có thể giữ cảnh như bản tự sửa; nguồn cũ và đề xuất gốc vẫn được giữ.")}</p>
      <button type="button" className="secondary" onClick={onKeepManual}>{suggestionText("Giữ cảnh đang sửa như bản tự chỉnh")}</button></div>}
    {[...proposals].reverse().map(p => {
      const problem = proposalProblem(p);
      return <details key={p.id} className="scene-proposal" open={p.status === "ready"}>
      <summary>{suggestionText("Đề xuất")} {p.mode === "list" ? suggestionText("danh sách") : p.mode === "append" ? suggestionText("thêm cảnh") : suggestionText("phát triển cảnh")} · {suggestionText(statusLabels[p.status])} · {formatUiTime(p.created_at, language)}</summary>
      <p className="storage-note">{suggestionText("Nguồn dàn cảnh phiên bản")} {p.source_outline.version} · {p.model ?? suggestionText("chưa gọi được model")} · {p.prompt_version}.</p>
      {p.status === "ready" && <WritingNotice source={p} stage="scene_generation"
        scene={p.mode === "develop" ? p.source_outline.scenes.findIndex(s => s.id === p.target_scene_id) + 1 : undefined} />}
      {p.status === "failed" && (problem
        ? <p role="status" className="form-message">{problemText(problem,language)}</p>
        : <p role="status">{suggestionText("Lượt này lỗi (")}{proposalFailure(p.error, language)}{suggestionText("). Cảnh đang viết vẫn được giữ. Không tự retry.")}</p>)}
      {p.status === "pending" && <p role="status">{suggestionText("Chưa có kết quả được lưu. Không coi đây là thất bại hay tự gọi lại model.")}</p>}
      <details><summary>{suggestionText("Đối chiếu story plan và ý đồ đã dùng")}</summary>
        <p className="preserve-lines">{p.source_outline.source.draft.title}{"\n"}{p.source_outline.source.draft.logline}</p>
        <p className="preserve-lines">{p.source_outline.source.context.idea}{"\n"}{p.source_outline.source.context.constraints.join("\n")}</p>
        {p.source_outline.source.context.clarifications.map((a, i) => <p key={i} className="preserve-lines">{a.question}: {a.answer}</p>)}
        {p.source_outline.source.draft.sections.map((s, i) => <p key={i} className="preserve-lines">{s.title}{"\n"}{s.content}</p>)}
        {p.source_outline.scenes.map((s, i) => <p key={s.id} className="preserve-lines">{suggestionText("Cảnh")} {i + 1}: {s.title}{"\n"}{s.action}</p>)}
        <p className="preserve-lines">{suggestionText("Yêu cầu thêm:")} {p.instructions || suggestionText("Không có")}</p>
      </details>
      {!!p.scenes.length && <SceneProposalPreview proposal={p} outline={outline.scenes} onUse={onUse}
        scenes={project.pending_scene_previews?.[p.id] ?? p.preview_scenes ?? p.scenes}
        onEdit={scenes => onPreviewChange(p.id, scenes)} eligible={canUse && (project.applicable_scene_proposal_ids ?? []).includes(p.id)} />}
      {!dirty && p.status === "ready" && !(project.applicable_scene_proposal_ids ?? []).includes(p.id) && <p role="status">{suggestionText("Nguồn đã đổi; chỉ đọc để tham khảo, không tự gắn lại nguồn hoặc áp dụng.")}</p>}
      {p.status === "pending" && <p className="storage-note">{suggestionText("Bỏ yêu cầu chỉ dừng chờ và không dùng kết quả; model trên máy chủ có thể vẫn chạy. Không tự gọi lại.")}</p>}
      {p.status !== "applied" && p.status !== "discarded" && <button type="button" className="secondary" onClick={() => onDiscard(p.id)}>{p.status === "pending" ? suggestionText("Lưu sửa và bỏ yêu cầu đang chờ") : suggestionText("Lưu sửa đang chờ và bỏ đề xuất")}</button>}
      </details>;
    })}
  </details>;
}
const statusLabels = { pending: "chờ kết quả", ready: "chờ tác giả chọn", failed: "lỗi", applied: "đã dùng và lưu", discarded: "đã bỏ" } as const;

function SceneProposalPreview({ proposal, outline, eligible, onUse, scenes, onEdit }: {
  proposal: SceneProposal; outline: Scene[]; eligible: boolean; scenes: Scene[]; onEdit: (scenes: Scene[]) => void;
  onUse: (scenes: Scene[], proposalId: string) => void;
}) {
  const suggestionText = useLabels(suggestionCopy);
  const id = useId();
  const [tooMany, setTooMany] = useState(false);
  const editable = proposal.status === "ready";
  function applyProposal() {
    if (!eligible || !scenes.length || scenes.some(s => !s.title.trim() || !s.action.trim())) return;
    let next: Scene[];
    if (proposal.mode === "list") next = scenes;
    else if (proposal.mode === "develop") next = outline.map(s => s.id === proposal.target_scene_id ? scenes[0] : s);
    else {
      const after = proposal.target_scene_id ? outline.findIndex(s => s.id === proposal.target_scene_id) + 1 : outline.length;
      next = [...outline.slice(0, after), ...scenes, ...outline.slice(after)];
    }
    if (next.length > 60) { setTooMany(true); return; }
    onUse(next, proposal.id);
  }
  return <div className="scene-proposal-preview">
    <p>{proposal.mode === "list" ? suggestionText("Dùng sẽ đưa danh sách xem trước vào dàn cảnh rỗng.") : proposal.mode === "develop"
      ? suggestionText("Dùng sẽ thay nội dung cảnh được chọn; giữ ID, ghi chú tác giả và các lựa chọn dàn cảnh.")
      : proposal.target_scene_id ? suggestionText("Dùng sẽ thêm sau cảnh đã chọn; giữ mọi cảnh đang có.") : suggestionText("Dùng sẽ thêm ở cuối; giữ mọi cảnh đang có.")} {suggestionText("Chưa lưu cho tới khi bạn bấm Lưu thay đổi.")}</p>
    <ol>{scenes.map((scene, i) => <li key={scene.id}>
      <h4>{suggestionText("Cảnh đề xuất")} {i + 1}</h4>
      {([ ["title", suggestionText("Tên cảnh"), 200], ["action", suggestionText("Diễn tiến cảnh"), 10000], ["location", suggestionText("Địa điểm"), 500],
        ["time", suggestionText("Thời điểm"), 200], ["characters", suggestionText("Nhân vật"), 2000], ["goal", suggestionText("Nhân vật muốn gì?"), 2000], ["purpose", suggestionText("Mục đích cảnh"), 2000] ] as const).map(([field, label, maxLength]) =>
        <div key={field}><label htmlFor={`${id}-${scene.id}-${field}`}>{label}</label><textarea id={`${id}-${scene.id}-${field}`} rows={field === "action" ? 4 : 2} maxLength={maxLength} value={scene[field]}
          readOnly={!editable} onChange={e => onEdit(scenes.map(s => s.id === scene.id ? { ...s, [field]: e.target.value } : s))} /></div>)}
      <p className="preserve-lines">{suggestionText("Nhịp nối đề xuất:")} {proposal.transitions[scene.id] || suggestionText("Chưa quyết định")}</p>
      {editable && <button type="button" className="secondary" onClick={() => onEdit(scenes.filter(s => s.id !== scene.id))}>{suggestionText("Bỏ cảnh đề xuất")} {i + 1}</button>}
    </li>)}</ol>
    {editable && <button type="button" disabled={!eligible || !scenes.length || scenes.some(s => !s.title.trim() || !s.action.trim())} onClick={applyProposal}>
      {proposal.mode === "list" ? suggestionText("Dùng danh sách này") : suggestionText("Dùng cảnh đề xuất này")}</button>}
    {tooMany && <p role="alert">{suggestionText("Tối đa 60 cảnh. Hãy bớt cảnh trong bản xem trước.")}</p>}
  </div>;
}
