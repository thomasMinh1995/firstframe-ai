"use client";

import { sketchCopy } from "./sketchCopy";
import { sketchFailure } from "./uiProblems";
import { useLabels, useUiLanguage } from "./UiLanguage";
import {useState} from "react";
import type {Project} from "./projectsApi";
import type {ScriptScene} from "./screenplayTypes";
import {SketchImage, type SketchInput} from "./SceneSketchPanel";

const statusLabels = {ready: "Xem thử", pending: "Đang chờ", failed: "Lượt tạo ảnh lỗi", discarded: "Đã bỏ"} as const;

export type ScreenplaySketchProgress = {sceneId: string; receiving: boolean; label: string};

export function ScreenplaySketchPanel({busy,saved, scriptId, scene, dirty, progress, onGenerate, onDecide, onInspect}: {
  busy?: boolean; saved: Project; scriptId: string; scene: ScriptScene; dirty: boolean;
  progress: ScreenplaySketchProgress | null;
  onGenerate: (input: SketchInput) => void;
  onDecide: (id: string, decision: "keep" | "discard") => void;
  onInspect: () => void;
}) {
  const sketchText = useLabels(sketchCopy);
  const language = useUiLanguage();
  const [previewId, setPreviewId] = useState<string | null>(null);
  const [instructions, setInstructions] = useState("");
  const sceneId = scene.id;
  const all = saved.screenplay_sketches ?? [];
  const hasAction = scene.blocks.some(block => block.kind === "action" && block.text.trim());
  const pending = all.some(sketch => sketch.status === "pending");
  const attempts = all.filter(({source}) =>
    source.target_scene_id === sceneId && source.source_screenplay.id === scriptId);
  const selectedId = saved.selected_screenplay_sketches?.[sceneId];
  if (!attempts.length && !hasAction && progress?.sceneId !== sceneId) return null;

  return <section inert={busy} className="scene-sketches" aria-label={sketchText("Phác hình từ kịch bản")}>
    <details onToggle={event => { if (!event.currentTarget.open) setPreviewId(null); }}>
      <summary>{sketchText("Phác hình từ kịch bản")}</summary>
      <label>{sketchText("Khoảnh khắc muốn phác · tùy chọn")}
        <textarea rows={2} maxLength={1000} value={instructions} onChange={event => setInstructions(event.target.value)} />
      </label>
      <div className="scene-order">
        <button type="button" disabled={!hasAction || !!progress || pending || all.length >= 20}
          onClick={() => onGenerate({request_id: crypto.randomUUID(), scene_id: sceneId, instructions})}>
          {sketchText("Tạo một hình phác")}
        </button>
        <button type="button" className="secondary" disabled={progress?.receiving} onClick={onInspect}>{sketchText("Kiểm tra ảnh đã lưu")}</button>
      </div>
      {progress && <p role="status">{progress.sceneId === sceneId ? progress.label
        : progress.receiving ? sketchText("Đang phác hình cho cảnh khác.") : sketchText("Hãy kiểm tra lượt ảnh đã yêu cầu ở cảnh khác.")}</p>}
      {pending && !progress && <p role="status">{sketchText("Có lượt ảnh đang chờ. Bạn có thể kiểm tra hoặc bỏ lượt đó.")}</p>}
      {all.length >= 20 && <p role="status">{sketchText("Đã đủ 20 lượt phác hình từ kịch bản.")}</p>}
      {[...attempts].reverse().map(sketch => {
        const source = sketch.source.source_screenplay;
        const scene = source.scenes.find(item => item.id === sceneId);
        const canPreview = sketch.status === "ready" && !!sketch.asset_id;
        const applicable = saved.applicable_screenplay_sketch_ids?.includes(sketch.id) === true;
        const selected = selectedId === sketch.id;
        const preview = canPreview && previewId === sketch.id;
        return <article key={sketch.id} data-screenplay-sketch={sketch.id}>
          <p>{sketchText("Kịch bản bản")} {source.version} · {selected ? sketchText("Đang giữ") : sketchText(statusLabels[sketch.status])}
            {canPreview && !applicable && (" " + sketchText("· Nguồn đã đổi"))}</p>
          <div className="scene-order">
            {sketch.status === "failed" && <p role="status">{sketchFailure(sketch.diagnostic, language)}</p>}
            {canPreview && <button type="button" aria-expanded={preview} onClick={() => setPreviewId(preview ? null : sketch.id)}>
              {preview ? sketchText("Đóng hình phác") : sketchText("Xem hình phác")}
            </button>}
            {preview && <button type="button" disabled={dirty || selected || !applicable} onClick={() => onDecide(sketch.id, "keep")}>
              {sketchText("Giữ hình phác này")}
            </button>}
            {sketch.status !== "discarded" && <button type="button" className="secondary" onClick={() => onDecide(sketch.id, "discard")}>
              {selected ? sketchText("Bỏ hình đang giữ") : canPreview ? sketchText("Bỏ hình phác này") : sketchText("Bỏ lượt ảnh")}
            </button>}
          </div>
          {preview && <figure className="screenplay-sketch">
            <SketchImage projectId={saved.id} sketchId={sketch.id} kind="screenplay-sketches" alt={sketchText("Hình phác từ cảnh kịch bản đã lưu")} />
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
