"use client";

import {useState} from "react";
import type {Project} from "./projectsApi";
import {SketchImage} from "./SceneSketchPanel";

const statusLabels = {ready: "Xem thử", pending: "Đang chờ", failed: "Lượt tạo ảnh lỗi", discarded: "Đã bỏ"};

export function ScreenplaySketchPanel({saved, scriptId, sceneId, dirty, onDecide, onInspect}: {
  saved: Project; scriptId: string; sceneId: string; dirty: boolean;
  onDecide: (id: string, decision: "keep" | "discard") => void;
  onInspect: () => Promise<boolean>;
}) {
  const [previewId, setPreviewId] = useState<string | null>(null);
  const attempts = (saved.screenplay_sketches ?? []).filter(({source}) =>
    source.target_scene_id === sceneId && source.source_screenplay.id === scriptId);
  const selectedId = saved.selected_screenplay_sketches?.[sceneId];
  if (!attempts.length) return null;

  return <section className="scene-sketches" aria-label="Phác hình từ kịch bản">
    <details onToggle={event => { if (!event.currentTarget.open) setPreviewId(null); }}>
      <summary>Phác hình từ kịch bản</summary>
      <button type="button" className="secondary" onClick={() => void onInspect()}>Kiểm tra ảnh đã lưu</button>
      {[...attempts].reverse().map(sketch => {
        const source = sketch.source.source_screenplay;
        const scene = source.scenes.find(item => item.id === sceneId);
        const canPreview = sketch.status === "ready" && !!sketch.asset_id;
        const applicable = saved.applicable_screenplay_sketch_ids?.includes(sketch.id) === true;
        const selected = selectedId === sketch.id;
        const preview = canPreview && previewId === sketch.id;
        return <article key={sketch.id} data-screenplay-sketch={sketch.id}>
          <p>Kịch bản bản {source.version} · {selected ? "Đang giữ" : statusLabels[sketch.status]}
            {canPreview && !applicable && " · Nguồn đã đổi"}</p>
          <div className="scene-order">
            {canPreview && <button type="button" aria-expanded={preview} onClick={() => setPreviewId(preview ? null : sketch.id)}>
              {preview ? "Đóng hình phác" : "Xem hình phác"}
            </button>}
            {preview && <button type="button" disabled={dirty || selected || !applicable} onClick={() => onDecide(sketch.id, "keep")}>
              Giữ hình phác này
            </button>}
            {sketch.status !== "discarded" && <button type="button" className="secondary" onClick={() => onDecide(sketch.id, "discard")}>
              {selected ? "Bỏ hình đang giữ" : canPreview ? "Bỏ hình phác này" : "Bỏ lượt ảnh"}
            </button>}
          </div>
          {preview && <figure className="screenplay-sketch">
            <SketchImage projectId={saved.id} sketchId={sketch.id} kind="screenplay-sketches" alt="Hình phác từ cảnh kịch bản đã lưu" />
            <figcaption>
              {scene?.heading && <strong>{scene.heading}</strong>}
              {scene?.blocks.filter(block => block.kind === "action" && block.text.trim()).map(block =>
                <p className="preserve-lines" key={block.id}>{block.text}</p>)}
            </figcaption>
          </figure>}
        </article>;
      })}
    </details>
  </section>;
}
