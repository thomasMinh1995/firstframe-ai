"use client";
import {useLayoutEffect, useRef, useState} from "react";
import {revealSceneInViewport} from "./sceneViewport";
import {useUiLanguage} from "./UiLanguage";
import {openWorkspaceTarget} from "./WorkspaceStage";
import {isComposingKey} from "./inputEvents";
import {firstDraft} from "./firstScene";
import {sameJson, type Project, type StoryDraft} from "./projectsApi";

export function FirstSceneEntry({project, change, save, busy, saved}: {
  project: Project;
  saved: Project | null;
  change: (next: Project, draftChanged: boolean) => void;
  save: (create: boolean, done: () => void) => void;
  busy: boolean;
}) {
  const en = useUiLanguage() === "en";
  const [open, setOpen] = useState(false);
  const [review, setReview] = useState(false);
  // Only edit a draft authored through this entry. Reopening an existing plan
  // never infers authorship from its section names or its shape.
  const [authored, setAuthored] = useState<StoryDraft | null>(null);
  const trigger = useRef<HTMLButtonElement>(null);
  const pendingFocus = useRef<string | null>(null);
  // A frame can run before React removes inert from the workspace after a save.
  useLayoutEffect(() => {
    if (!pendingFocus.current || busy || !open) return;
    const field = document.getElementById("first-scene-" + pendingFocus.current);
    if (!field) return;
    pendingFocus.current = null;
    field.focus({preventScroll: true});
    revealSceneInViewport(field, "center");
  });
  const outline = project.scene_outline;
  const scene = outline?.scenes[0];
  const draft = outline?.source.draft ?? project.draft ?? firstDraft(project.title);
  const editable = !outline && (!project.draft || sameJson(authored, project.draft));
  const action = scene?.action ?? draft.sections[0]?.content ?? "";
  const target = project.screenplay ? "workspace-script"
    : outline && (outline.scenes.length > 1 || outline.source.import_schema_version === 2)
      ? "workspace-outline" : null;
  if (target) return <button type="button" className="secondary" onClick={() => openWorkspaceTarget(target)}>
    {project.screenplay ? (en ? "Continue screenplay" : "Tiếp tục viết kịch bản")
      : (en ? "Continue outline" : "Tiếp tục dàn cảnh")}</button>;
  if (!open && !project.idea.trim() && !project.draft && !outline) return null;

  if (scene && !saved?.scene_outline?.scenes.some(item => item.id === scene.id))
    return <p role="status" className="storage-note">{en ? "Waiting for scene save confirmation."
      : "Chờ xác nhận lưu cảnh trước khi đặt tiêu đề."}</p>;

  function close() {
    pendingFocus.current = null;
    setOpen(false);
    setReview(false);
    trigger.current?.focus();
  }
  function edit(field: "title" | "action", value: string) {
    if (scene && outline) {
      change({...project, scene_outline: {...outline, scenes: [{...scene, [field]: value}]}}, false);
    } else if (editable) {
      const next = field === "title" ? {...draft, title: value}
        : {...draft, sections: draft.sections.map((s,i) => i ? s : {...s, content: value})};
      setAuthored(next);
      change({...project, draft: next}, true);
    }
  }
  function advance() {
    if (!action.trim()) return;
    save(review, () => {
      pendingFocus.current = review ? "title" : "film";
      setReview(true);
    });
  }
  return <>
    <button type="button" className="secondary" id="first-scene-entry" ref={trigger}
      aria-expanded={open} onClick={() => {
        if (open) return close();
        pendingFocus.current = scene ? "title" : "action";
        setOpen(true);
      }}>
      {scene ? (en ? "Continue first scene" : "Tiếp tục cảnh đầu") : (en ? "Write the first scene" : "Viết cảnh đầu")}
    </button>
    {open && <div className="form-stack" onKeyDown={e => {
      if (e.key === "Escape" && !isComposingKey(e)) close();
    }}>
      {scene ? <>
        <label htmlFor="first-scene-title">{en ? "Scene heading" : "Tiêu đề cảnh"}</label>
        <input id="first-scene-title" value={scene.title} maxLength={200}
          onChange={e => edit("title", e.target.value)} />
        <p className="storage-note">{en ? "Add a heading before writing. Scene edits leave the plan unchanged."
          : "Cần tiêu đề trước khi sang trang viết. Sửa diễn tiến ở đây không đổi khung truyện."}</p>
      </> : <p className="storage-note">{editable
        ? (en ? "This becomes the opening beat. You can use it as the first action later."
          : "Diễn tiến sẽ được lưu vào phần mở đầu của khung truyện. Bạn có thể dùng làm hành động mở đầu khi viết.")
        : (en ? "Use the first beat of the selected plan. You can edit the scene separately after saving."
          : "Dùng phần đầu của khung đã chọn. Sau khi lưu, bạn có thể sửa riêng diễn tiến của cảnh.")}</p>}
      <label htmlFor="first-scene-action">{en ? "What happens" : "Diễn tiến"}</label>
      <textarea id="first-scene-action" rows={5} maxLength={10000} value={action}
        readOnly={!scene && (!editable || review)} onChange={e => edit("action", e.target.value)} />
      <label htmlFor="first-scene-film">{en ? "Film title (optional)" : "Tên phim (tùy chọn)"}</label>
      <input id="first-scene-film" maxLength={200} value={draft.title} readOnly={!editable}
        onChange={e => edit("title", e.target.value)} />
      {(review || scene || !editable) && <p className="storage-note">{draft.title.trim()
        ? (en ? "Film title in the PDF" : "Tên phim trên PDF") + " · " + draft.title
        : (en ? "The PDF will have no film title." : "PDF sẽ không in tên phim.")}</p>}
      {!scene && !action.trim() && <p className="storage-note">{editable
        ? (en ? "Write what happens before naming the scene." : "Hãy nhập diễn tiến trước khi đặt tên cảnh.")
        : (en ? "The opening is blank. Continue in the outline." : "Phần đầu còn trống. Hãy tiếp tục trong Dàn cảnh.")}</p>}
      {scene || (!editable && !action.trim())
        ? <button type="button" onClick={() => openWorkspaceTarget("workspace-outline")}>
          {en ? "Open outline" : "Mở dàn cảnh"}</button>
        : <button type="button" disabled={busy || !action.trim()} onClick={advance}>
          {review ? (en ? "Save first scene" : "Lưu cảnh đầu") : (en ? "Name the scene" : "Đặt tên cảnh")}</button>}
      {review && editable && <button type="button" className="secondary" onClick={() => {
        pendingFocus.current = "action"; setReview(false);
      }}>{en ? "Edit opening" : "Sửa diễn tiến"}</button>}
      <button type="button" className="secondary" onClick={close}>{en ? "Close" : "Đóng phần viết cảnh đầu"}</button>
    </div>}
  </>;
}
