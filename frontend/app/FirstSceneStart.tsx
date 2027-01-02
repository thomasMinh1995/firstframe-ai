"use client";
import {useRef, useState} from "react";
import type {Opening} from "./openingRequest";
import type {Scene} from "./sceneTypes";
import {useUiLanguage} from "./UiLanguage";

export type OpenFirstScene = (request: Opening, inspect: boolean) => Promise<boolean>;

export function FirstSceneStart({scene, revision, ready, onOpen, onFix}: {
  scene: Scene; revision: number; ready: boolean; onOpen: OpenFirstScene;
  onFix: (field: "title" | "action") => void;
}) {
  const en = useUiLanguage() === "en";
  const [approved, setApproved] = useState<number | null>(null);
  const [pending, setPending] = useState<Opening | null>(null);
  const sending = useRef(false);
  const copy = ready && revision === approved;
  const missing = !scene.title.trim() ? "title" : !scene.action.trim() ? "action" : null;
  if (missing) return <button type="button" className="secondary" onClick={() => onFix(missing)}>
    {missing === "title" ? (en ? "Add a scene heading" : "Bổ sung tiêu đề cảnh")
      : (en ? "Add the scene action" : "Bổ sung diễn tiến")}</button>;

  async function submit() {
    if (sending.current || !ready) return;
    sending.current = true;
    const request = pending ?? {request_id: crypto.randomUUID(), revision,
      first_scene: {scene_id: scene.id, copy_action: copy}};
    try {
      const resolved = await onOpen(request, !!pending);
      setPending(resolved ? null : request);
    } finally {
      sending.current = false;
    }
  }

  return <div className="scene-start first-scene-start">
    <p className="preserve-lines">{scene.action}</p>
    <label><input type="checkbox" disabled={!ready || !!pending} checked={copy}
      onChange={event => setApproved(event.target.checked ? revision : null)} />
      {en ? "Use this as the opening action" : "Dùng diễn tiến làm hành động mở đầu"}</label>
    <p className="storage-note">{!ready
      ? (en ? "Save the outline before opening the page." : "Cần lưu dàn cảnh trước khi mở trang viết.")
      : copy ? (en ? "Copy the exact text into one action block." : "Giữ nguyên câu chữ trong một đoạn hành động.")
        : (en ? "Start with an empty page and keep the source for reference."
          : "Trang viết sẽ để trống. Diễn tiến vẫn còn để đối chiếu.")}</p>
    <button type="button" disabled={!ready || !!pending} onClick={submit}>
      {en ? "Open writing page" : "Mở trang viết"}</button>
    {pending && <>
      <p role="status">{en ? "Check the saved screenplay before trying again."
        : "Chưa xác nhận được kịch bản. Hãy kiểm tra bản đã lưu trước khi thử lại."}</p>
      <button type="button" className="secondary" disabled={!ready} onClick={submit}>
        {en ? "Check saved version again" : "Kiểm tra lại bản đã lưu"}</button>
    </>}
  </div>;
}
