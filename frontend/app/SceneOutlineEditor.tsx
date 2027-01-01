"use client";
import { formatUiTime } from "./language";
import { outlineCopy } from "./outlineCopy";
import { useLabels, useUiLanguage } from "./UiLanguage";
import {isComposingKey} from './inputEvents';

import { useEffect, useId, useLayoutEffect, useRef, useState } from "react";
import type { Project } from "./projectsApi";
import { emptyScene, stagingLabels, type Scene, type SceneOutline, type StagingKey, type SceneSuggestionInput, type StagingUse, stagingGroups } from "./sceneTypes";
import { StoryPath } from "./StoryPlanEditor";
import {FirstSceneStart, type OpenFirstScene} from "./FirstSceneStart";
import { SceneStagingSuggestions } from "./SceneStagingSuggestions";
import { SceneSuggestions } from "./SceneSuggestions";
import {SceneSketchPanel, SketchImage, type SketchInput} from "./SceneSketchPanel";
import { IntentDetails } from "./AuthorIntentCard";
import { SceneHint } from "./SceneHint";
import { revealSceneInViewport } from "./sceneViewport";
import { revealWorkspaceTarget } from "./WorkspaceStage";
import { stepsFor } from "./workspaceToolState";
import type { OutlineSourceTarget, ScreenplaySourceTarget } from "./screenplaySourceNavigation";
import { storySourceChanges } from "./sourceChanges";
import { SourceComparison } from "./SourceComparison";
import "./sceneOutline.css";

type Tab = "content" | "staging" | "sketch";
type StaticLabel = Exclude<keyof typeof outlineCopy, `${string}{${number}}${string}`>;
const tabs: [Tab, StaticLabel][] = [["content", "Nội dung"], ["staging", "Dàn cảnh"], ["sketch", "Phác hình"]];
const groups = stagingGroups;

export function SceneOutlineEditor({onOpenFirstScene, targetHint, project, saved, dirty, sourceDirty, error, onChange, onStart, onPrepare, onSave, onSuggest, onInspect, onDiscard, onPreviewChange, canUseProposal, onStagingEdit, onDiscardIdea, onSketch, onSketchDecision, sourceTarget, onReturnToScreenplay, onOpenSource }: {
  targetHint?: React.ReactNode;
  project: Project; saved: Project; dirty: boolean; sourceDirty: boolean;
  sourceTarget: OutlineSourceTarget | null; onReturnToScreenplay?: () => void;
  onOpenSource: (target: ScreenplaySourceTarget) => void;
  onChange: (outline: SceneOutline, proposalId?: string | null, stagingUse?: StagingUse | null) => void; onStart: (versionId: string, replaceId?: string) => void;
  onOpenFirstScene: OpenFirstScene;
  onPrepare: () => void;
  onSave: () => void;
  onStagingEdit: (id: string, text: string) => void; onDiscardIdea: (proposalId: string, ideaId: string) => void;
  onSketch: (input: SketchInput) => Promise<void>; onSketchDecision: (id: string, action: "keep" | "discard") => void;
  error: string | null; canUseProposal: boolean; onPreviewChange: (id: string, scenes: Scene[]) => void;
  onSuggest: (input: SceneSuggestionInput) => Promise<void>; onInspect: () => Promise<boolean>; onDiscard: (id: string) => void;
}) {
  const outlineText = useLabels(outlineCopy);
  const language = useUiLanguage();
  const outline = project.scene_outline;
  const feature=outline?.source.import_schema_version===2;
  const maxScenes=feature?300:60;
  const changes = outline ? storySourceChanges(project, outline.source, language) : [];
  const needsComparison = changes.length > 0 || (!sourceDirty && project.scene_source_is_current === false);
  const [source, setSource] = useState("current");
  const [showSketches, setShowSketches] = useState(false);
  const [selected, setSelected] = useState<string | null>(null);
  const [tab, setTab] = useState<Tab>("content");
  const [editingChoice, setEditingChoice] = useState<StagingKey | null>(null);
  const workspaceStepLabels = stepsFor(language);
  const [noticeKey, setNotice] = useState<StaticLabel | "">("");
  const notice = noticeKey && outlineText(noticeKey);
  const [undo, setUndo] = useState<{ before: Scene[]; after: string; proposalId?: string; stagingUse?: StagingUse; removedIndex?: number } | null>(null);
  const dialog = useRef<HTMLDivElement>(null);
  const sourceFocus = useRef<OutlineSourceTarget | null>(null);
  const list = useRef<HTMLOListElement>(null);
  const undoButton = useRef<HTMLButtonElement>(null);
  const pendingFocus = useRef<{ kind: "undo" } | { kind: "scene"; id: string } | null>(null);
  const id = useId();
  const selectedScene = outline?.scenes.find(s => s.id === selected);
  const hasSketches = outline?.scenes.some(s => project.selected_scene_sketches?.[s.id]);
  const sourceIndex = saved.versions.findIndex(version => version.id === source);
  const sourceVersion = saved.versions[sourceIndex];
  const sourceDraft = sourceVersion?.draft ?? saved.draft;
  const sourceTime = sourceVersion?.created_at ?? saved.updated_at;
  useEffect(() => {
    if (!dirty) setNotice("");
  }, [dirty]);
  useEffect(() => {
    sourceFocus.current = sourceTarget;
    if (!sourceTarget) return;
    const { sceneId, field } = sourceTarget;
    const choice = field.startsWith("staging:") ? field.slice(8) as StagingKey : null;
    setSelected(sceneId);
    setTab(choice || field === "keep_or_avoid" || field === "viewer_intent" ? "staging" : "content");
    setEditingChoice(choice);
  }, [sourceTarget]);
  useEffect(() => {
    const node = dialog.current;
    if (node && selectedScene && !node.matches(":popover-open")) {
      node.showPopover(); node.querySelector<HTMLButtonElement>("[data-close-scene]")?.focus();
    }
    if (selected && !selectedScene) setSelected(null);
  }, [selected, selectedScene]);
  useEffect(() => {
    if (!sourceFocus.current || sourceFocus.current.sceneId !== selected) return;
    const field = document.getElementById(`${id}-${sourceFocus.current.field}`);
    if (!field || field.closest("[hidden]")) return;
    revealWorkspaceTarget(field);
    revealSceneInViewport(field, "center");
    field.focus({ preventScroll: true });
    sourceFocus.current = null;
  }, [id, editingChoice, selected, tab, sourceTarget]);
  useLayoutEffect(() => {
    const focus = pendingFocus.current;
    if (!focus) return;
    pendingFocus.current = null;
    const target = focus.kind === "undo" ? undoButton.current
      : list.current?.querySelector<HTMLButtonElement>(`[data-select-scene="${CSS.escape(focus.id)}"]`);
    if (!target) return;
    revealSceneInViewport(target);
    target.focus({ preventScroll: true });
  }, [outline, undo]);

  function close() {
    dialog.current?.hidePopover();
    setSelected(null); setEditingChoice(null);
    const focusedAfterClose = document.activeElement;
    requestAnimationFrame(() => {
      if (document.activeElement === focusedAfterClose && selected) {
        list.current?.querySelector<HTMLButtonElement>(`[data-select-scene="${CSS.escape(selected)}"]`)?.focus();
      }
    });
  }
  function choose(sceneId: string) { setTab("content"); setEditingChoice(null); setSelected(sceneId); }
  function changeScene(patch: Partial<Scene>) {
    if (outline && selected) onChange({ ...outline, scenes: outline.scenes.map(s => s.id === selected ? { ...s, ...patch } : s) });
  }
  function replace(scenes: Scene[], message: StaticLabel | "", removedIndex?: number) {
    if (!outline) return;
    setUndo({ before: structuredClone(outline.scenes), after: JSON.stringify(scenes), proposalId: project.pending_scene_proposal_id, stagingUse: project.pending_staging_use, removedIndex });
    onChange({ ...outline, scenes }); setNotice(message);
  }
  function add() {
    if (!outline || outline.scenes.length >= maxScenes) return;
    const scene = emptyScene(); replace([...outline.scenes, scene], "Đã thêm cảnh trong bản chưa lưu."); choose(scene.id);
  }
  function remove(sceneId: string) {
    if (!outline) return;
    const removedIndex = outline.scenes.findIndex(scene => scene.id === sceneId);
    if (removedIndex < 0) return;
    pendingFocus.current = { kind: "undo" };
    replace(outline.scenes.filter(s => s.id !== sceneId), "", removedIndex);
    if (selected === sceneId) close();
  }
  function move(delta: number) {
    if (!outline) return;
    const scenes = [...outline.scenes], from = scenes.findIndex(s => s.id === selected), to = from + delta;
    if (from < 0 || to < 0 || to >= scenes.length) return;
    [scenes[from], scenes[to]] = [scenes[to], scenes[from]];
    replace(scenes, "Đã đổi thứ tự cảnh; ID và nội dung được giữ nguyên.");
  }
  function undoChange() {
    if (!outline || !undo) return;
    if (JSON.stringify(outline.scenes) !== undo.after) {
      setNotice("Bạn đã sửa tiếp. Không tự ghi đè phần mới để hoàn tác."); return;
    }
    if (undo.removedIndex !== undefined) pendingFocus.current = { kind: "scene", id: undo.before[undo.removedIndex].id };
    onChange({ ...outline, scenes: structuredClone(undo.before) }, undo.proposalId ?? null, undo.stagingUse ?? null); setUndo(null); setNotice("Đã hoàn tác trong bản chưa lưu.");
  }
  const fields = (key: keyof Omit<Scene, "id" | "staging_choices">, label: string, maxLength = 2000, rows = 2) => selectedScene &&
    <div className="scene-field" key={key}><label htmlFor={`${id}-${key}`}>{label}</label>
      {key === "title" ? <input id={`${id}-${key}`} value={selectedScene[key]} maxLength={maxLength}
        onChange={e => changeScene({ [key]: e.target.value })} />
        : <textarea id={`${id}-${key}`} value={selectedScene[key]} rows={rows} maxLength={maxLength}
          onChange={e => changeScene({ [key]: e.target.value })} />}</div>;

  const removedIndex = undo?.removedIndex;
  const removedScene = removedIndex === undefined ? undefined : undo?.before[removedIndex];
  const removalUndo = removedScene && <div className="scene-removal-undo">
    <p id={`${id}-removal`} role="status">{notice || (removedScene.title ? outlineText("Đã xóa cảnh “{0}”.", removedScene.title) : outlineText("Đã xóa cảnh chưa đặt tên."))}</p>
    <button type="button" className="secondary" ref={undoButton} aria-describedby={`${id}-removal`}
      onClick={undoChange}>{outlineText("Hoàn tác thao tác cảnh")}</button>
  </div>;

  const guide = <SceneHint title={outlineText("Bắt đầu từ đâu?")}>
      <ol aria-label={outlineText("Ba bước dàn cảnh")}>
        <li>{outlineText("Chọn một story plan đã lưu. Tự thêm cảnh, hoặc nhờ FirstFrame gợi ý danh sách khi chưa có cảnh.")}</li>
        <li>{outlineText("Mở card để viết diễn tiến ở Nội dung. Sang Dàn cảnh nếu muốn cân nhắc cách thể hiện; hai câu hỏi đều tùy chọn. Đọc nguồn và lý do trước khi dùng, chỉnh hoặc bỏ từng góp ý. Góp ý có thể sai; bạn tự quyết định.")}</li>
        <li>{outlineText("Lưu thay đổi rồi đối chiếu bản đã lưu để viết tiếp. Đóng card hoặc Xong giữ phần đang viết, chưa lưu. Bạn không cần gợi ý của Firstframe hoặc hình ảnh để hoàn tất dàn cảnh.")}</li>
      </ol>
      {!outline && <p>{outlineText("Tạo bản dàn cảnh rỗng và giữ nguồn trên máy; không tự tạo cảnh hoặc gọi Firstframe.")}</p>}
      <p>{outlineText("Các thay đổi đang chờ sẽ được lưu trước khi gửi yêu cầu đến Firstframe. Nếu có lỗi, hãy kiểm tra góp ý đã lưu. Yêu cầu sẽ không tự gửi lại.")}</p>
    </SceneHint>;

  return <section className="scene-outline panel" data-workspace-stage="workspace-outline" aria-labelledby="workspace-outline">
    <header className="scene-heading">
      <h2 id="workspace-outline" data-tour="outline" tabIndex={-1}>{workspaceStepLabels.outline}</h2>
      {outline && <button type="button" onClick={add} disabled={outline.scenes.length >= maxScenes}>{outlineText("Tự thêm cảnh")}</button>}</header>
    {!outline && guide}
    {!outline ? <div className="scene-start">
      <label htmlFor={`${id}-source`}>{outlineText("Story plan nguồn")}</label>
      <select id={`${id}-source`} value={sourceVersion?.id ?? "current"} onChange={e => setSource(e.target.value)}
        aria-describedby={sourceDraft ? `${id}-source-info` : undefined}>
        <option value="current" disabled={!saved.draft}>{outlineText("Bản đang lưu")}</option>
        {[...saved.versions].reverse().map((v, i) => <option key={v.id} value={v.id}>{outlineText("Bản lịch sử {0}", saved.versions.length - i)}</option>)}
      </select>
      {sourceDraft && <div className="scene-start-source" id={`${id}-source-info`} role="status">
        <p><strong>{sourceDraft.title.trim() || outlineText("Chưa có tên phim")}</strong></p>
        <p>{sourceVersion ? (outlineText("Bản lịch sử {0}", sourceIndex + 1)) : outlineText("Bản đang lưu")}</p>
        <p>{!sourceVersion && (outlineText("Dự án cập nhật ·") + " ")}<time dateTime={sourceTime}>{formatUiTime(sourceTime, language)}</time></p>
      </div>}
      {!saved.draft && !saved.versions.length && <p>{outlineText("Chưa có story plan đã lưu để chọn làm nguồn.")}</p>}
      <button type="button" disabled={!sourceDraft} onClick={() => onStart(sourceVersion?.id ?? "current")}>
        {dirty ? outlineText("Lưu thay đổi và bắt đầu dàn cảnh") : outlineText("Bắt đầu dàn cảnh từ bản đã chọn")}</button>
    </div> : <>
      {saved.scene_target_changed && <div className="scene-start">
        <p>{outlineText("Thời lượng của dàn cảnh khác Chất liệu.")} {saved.draft
          ? outlineText("Bạn có thể bắt đầu lại từ Story plan đang lưu.") : outlineText("Hãy tạo Story plan cho thời lượng mới.")}</p>
        {saved.draft && <button type="button" disabled={dirty} onClick={() => {
          if (window.confirm(outlineText("Giữ dàn cảnh và kịch bản cũ trong lịch sử, rồi mở dàn cảnh trống theo thời lượng mới?"))) {
            onStart("current", outline.id);
          }
        }}>{outlineText("Tạo lại dàn cảnh theo thời lượng mới")}</button>}
      </div>}
      {needsComparison && <SourceComparison summary={outlineText("Cần đối chiếu · Cả bản dàn cảnh")} changes={changes} onOpen={onOpenSource} />}
      <div className="scene-heading scene-list-heading">
        <h3>{outlineText("Danh sách cảnh")} {!!outline.scenes.length && <small>{outline.scenes.length} {language === "en" && outline.scenes.length === 1 ? "scene" : outlineText("cảnh")}</small>}</h3>
        {hasSketches && <button type="button" className="secondary" aria-pressed={showSketches}
          onClick={() => setShowSketches(!showSketches)}>{outlineText("Hiện hình phác")}</button>}
      </div>
      <div className="scene-canvas"><StoryPath list={list} count={outline.scenes.length} orderKey={outline.scenes.map(s => s.id).join()} />
        <ol ref={list} className="scene-path" aria-label={outlineText("Danh sách cảnh")}>
          {outline.scenes.map((s, i) => <li key={s.id} data-scene-id={s.id}>
            {removedIndex === i && removalUndo}
            <button type="button" className="scene-select" data-select-scene={s.id} aria-haspopup="dialog"
              aria-expanded={selected === s.id} onClick={() => choose(s.id)}>
              <span className="story-card-number"><span className="scene-sr-only">{outlineText("Cảnh")} </span>{i + 1}</span>
              <strong>{s.title || outlineText("Cảnh chưa đặt tên")}</strong>
              <span className="scene-excerpt">{s.goal?.trim() ? <><b>{outlineText("Mục tiêu")}</b> · {s.goal}</>
                : s.purpose?.trim() ? <><b>{outlineText("Đóng góp của cảnh")}</b> · {s.purpose}</>
                : s.action || outlineText("Chọn để viết diễn tiến cảnh.")}</span>
              {s.keep_or_avoid?.trim() && <span className="scene-excerpt"><b>{outlineText("Giữ hoặc tránh")}</b> · {s.keep_or_avoid}</span>}
              {showSketches && project.selected_scene_sketches?.[s.id] &&
                <><SketchImage key={project.selected_scene_sketches[s.id]} projectId={project.id} sketchId={project.selected_scene_sketches[s.id]} alt={outlineText("Hình phác đã giữ: {0}", s.title)} />
                  {(dirty || !(project.applicable_sketch_ids ?? []).includes(project.selected_scene_sketches[s.id])) && <span>{outlineText("Hình phác cần đối chiếu với nguồn hiện tại.")}</span>}</>}
            </button>
            <button type="button" className="secondary" onClick={() => remove(s.id)} aria-label={(outlineText("Xóa cảnh {0}: {1}", i + 1, s.title || outlineText("chưa đặt tên")))}>{outlineText("Xóa cảnh")}</button>
            {i === outline.scenes.length - 1 && removedIndex === outline.scenes.length && removalUndo}
          </li>)}
        </ol>
      </div>
      {!outline.scenes.length && <p className="storage-note">{outlineText("Chưa có cảnh nào. Chọn Tự thêm cảnh để bắt đầu; không cần đủ một số lượng cảnh cố định.")}</p>}
      {!outline.scenes.length && removalUndo}
      {!project.screenplay && !project.import_version_id && !feature && !saved.scene_target_changed &&
        outline.scenes.length === 1 && <FirstSceneStart key={outline.scenes[0].id}
          scene={outline.scenes[0]} revision={saved.revision} ready={!dirty && !!saved.scene_handoff}
          onOpen={onOpenFirstScene} onFix={field => {
            const sceneId = outline.scenes[0].id;
            sourceFocus.current = {sceneId, field};
            choose(sceneId);
          }} />}
      {!removedScene && <div className="scene-heading"><p role="status">{notice}</p>
        {undo && <button type="button" className="secondary" onClick={undoChange}>{outlineText("Hoàn tác thao tác cảnh")}</button>}
      </div>}
      <details className="scene-source"><summary>{outlineText("Story plan và ý đồ nguồn · Dàn cảnh phiên bản")} {outline.version}</summary>
        <p>{outlineText("Nguồn")} {outline.source.version_id === "current" ? outlineText("bản hiện tại khi bắt đầu") : outlineText("bản lịch sử đã chọn")}{outlineText(", revision dự án")} {outline.source.project_revision}.</p>
        <p className="preserve-lines">{outline.source.draft.title}{"\n"}{outline.source.draft.logline}</p>
        <IntentDetails context={outline.source.context} />
        {outline.source.draft.sections.map((s, i) => <div key={i}><h4>{s.title}</h4><p className="preserve-lines">{s.content}</p></div>)}
      </details>
      {targetHint}
      {feature?<p>{language==="en"?"You can edit this imported outline manually. AI suggestions are unavailable for PDF projects.":"Bạn có thể sửa dàn cảnh bằng tay. Gợi ý AI chưa hỗ trợ dự án nhập từ PDF."}</p>:
      <SceneSuggestions project={project} dirty={dirty} onSuggest={onSuggest} onInspect={onInspect} onDiscard={onDiscard}
        onPreviewChange={onPreviewChange} canUse={canUseProposal}
        onKeepManual={() => { onChange(outline, null, null); setUndo(null);
          setNotice("Đã giữ nội dung để tự chỉnh; chưa lưu và không đánh dấu đề xuất đã dùng. Nguồn dàn cảnh vẫn giữ nguyên."); }}
        onUse={(scenes, proposalId) => { setUndo({ before: structuredClone(outline.scenes), after: JSON.stringify(scenes), proposalId: project.pending_scene_proposal_id, stagingUse: project.pending_staging_use });
          onChange({ ...outline, scenes }, proposalId, null);
          setNotice("Đã đưa đề xuất vào bản đang sửa. Bạn tự chỉnh và lưu; Firstframe chưa xác nhận chất lượng."); }} />}
      {guide}
      {selectedScene && <div ref={dialog} popover="auto" className="scene-popover" role="dialog" aria-labelledby={`${id}-dialog-title`}
        onToggle={e => { if (e.target === e.currentTarget && (e.nativeEvent as ToggleEvent).newState === "closed") { setSelected(null); setEditingChoice(null); } }}>
        <header className="scene-heading"><SceneHint title={(outlineText("Chi tiết cảnh {0}", outline.scenes.findIndex(s => s.id === selected) + 1))} heading="h3" titleId={`${id}-dialog-title`}>{outlineText("Đóng hoặc Esc giữ phần đang sửa.")}</SceneHint>
          <button type="button" data-close-scene className="secondary" onClick={close}>{outlineText("Đóng")}</button>
          {onReturnToScreenplay && sourceTarget?.sceneId === selected && <button type="button" className="secondary" onClick={() => {
            close();
            onReturnToScreenplay();
          }}>{outlineText("Về cảnh đang viết")}</button>}</header>
        {error && <p className="error" role="alert">{error}</p>}
        <div className="scene-heading"><div className="scene-order">
          <button type="button" disabled={outline.scenes[0].id === selected} onClick={() => move(-1)}>{outlineText("Lên trước")}</button>
          <button type="button" disabled={outline.scenes.at(-1)?.id === selected} onClick={() => move(1)}>{outlineText("Xuống sau")}</button></div></div>
        {fields("title", outlineText("Tên cảnh"), 200)}
        <div className="scene-tabs" role="tablist" aria-label={outlineText("Các phần nội dung cảnh")} onKeyDown={e => {
          if (isComposingKey(e)) return;
          if (!["ArrowLeft", "ArrowRight", "Home", "End"].includes(e.key)) return;
          e.preventDefault(); const index = tabs.findIndex(([key]) => key === tab);
          const next = e.key === "Home" ? 0 : e.key === "End" ? 2 : (index + (e.key === "ArrowRight" ? 1 : 2)) % 3;
          setTab(tabs[next][0]); document.getElementById(`${id}-tab-${tabs[next][0]}`)?.focus();
        }}>{tabs.map(([key, label]) => <button key={key} type="button" role="tab" id={`${id}-tab-${key}`}
          aria-controls={`${id}-panel-${key}`} aria-selected={tab === key} tabIndex={tab === key ? 0 : -1}
          onClick={() => setTab(key)}>{outlineText(label)}</button>)}</div>
        {tabs.map(([key]) => <div key={key} role="tabpanel" id={`${id}-panel-${key}`} aria-labelledby={`${id}-tab-${key}`} hidden={tab !== key}>
          {key === "content" && <>{fields("action", outlineText("Chuyện gì xảy ra trong cảnh này?"), 10000, 5)}
            <div className="scene-pair">{fields("location", outlineText("Địa điểm"), 500)}{fields("time", outlineText("Thời điểm"), 200)}</div>
            {fields("characters", outlineText("Nhân vật xuất hiện"))}{fields("goal", outlineText("Nhân vật muốn gì?"))}{fields("purpose", outlineText("Cảnh đóng góp gì cho câu chuyện?"))}</>}
          {key === "staging" && <><SceneHint title={outlineText("Kể cảnh này bằng hình ảnh")}>{outlineText("Không cần điền thuật ngữ điện ảnh. Hai câu hỏi dưới đây đều tùy chọn; FirstFrame dựa vào cảnh và ý đồ đã lưu để gợi ý, bạn tự quyết định.")}</SceneHint>
            {fields("viewer_intent", outlineText("Bạn muốn người xem cảm nhận điều gì? · tùy chọn"))}
            {fields("keep_or_avoid", outlineText("Có chi tiết nào muốn giữ hoặc tránh? · tùy chọn"))}
            {targetHint}
            {!feature && <SceneStagingSuggestions project={project} scene={selectedScene} canUse={canUseProposal}
              onSuggest={onSuggest} onInspect={onInspect} onEdit={onStagingEdit} onDiscard={onDiscardIdea} onDiscardBatch={onDiscard}
              onUse={(use, field) => {
                const scenes = outline.scenes.map(s => s.id === selected ? { ...s,
                  staging_choices: { ...s.staging_choices, [field]: use.value } } : s);
                setUndo({ before: structuredClone(outline.scenes), after: JSON.stringify(scenes),
                  proposalId: project.pending_scene_proposal_id, stagingUse: project.pending_staging_use });
                onChange({ ...outline, scenes }, null, use); setNotice("Đã dùng một ý trong bản chưa lưu; chỉ thay mục đã nêu.");
              }} />}
            <details className="scene-choices"><summary>{outlineText("Các lựa chọn đang giữ · xem hoặc tự chỉnh")}</summary>
              {groups.map(group => <section key={group.title}><h4>{outlineText(group.title)}</h4>{group.keys.map(choice => <div className="scene-choice" key={choice}>
                <div className="scene-heading"><span>{outlineText(stagingLabels[choice])}</span>
                  <button type="button" className="secondary" onClick={() => setEditingChoice(editingChoice === choice ? null : choice)}>{editingChoice === choice ? outlineText("Xong") : outlineText("Tự chỉnh")}</button></div>
                {editingChoice === choice ? <textarea id={`${id}-staging:${choice}`} aria-label={outlineText(stagingLabels[choice])} maxLength={2000} rows={2}
                  value={selectedScene.staging_choices[choice] ?? ""} onChange={e => changeScene({ staging_choices: {
                    ...selectedScene.staging_choices, [choice]: e.target.value,
                  } })} /> : <p className="preserve-lines">{selectedScene.staging_choices[choice] || outlineText("Chưa quyết định")}</p>}
              </div>)}</section>)}
            </details></>}
          {key === "sketch" && feature && <p>{language==="en"?"Sketches are unavailable for PDF projects.":"Phác họa chưa hỗ trợ dự án nhập từ PDF."}</p>}
          {key === "sketch" && !feature && <SceneSketchPanel key={selectedScene.id} project={project} scene={selectedScene} dirty={dirty}
            onGenerate={onSketch} onInspect={onInspect} onDecide={onSketchDecision} />}
        </div>)}
        <div className="scene-heading">{dirty && <p className="storage-note">{outlineText("Có thay đổi chưa lưu trong dự án.")}</p>}
          <button type="button" onClick={onSave}>{outlineText("Lưu thay đổi dàn cảnh")}</button></div>
      </div>}
      <div className="scene-next"><button type="button" disabled={!outline.scenes.length || outline.scenes.some(s => !s.title.trim() || !s.action.trim())}
        onClick={onPrepare}>{outlineText("Lưu bản dàn cảnh để viết tiếp")}</button>
        <SceneHint title={outlineText("Viết tiếp từ bản đã lưu")}>{outlineText("Thao tác này lưu bản nguồn để đối chiếu. Sang")} {workspaceStepLabels.script} {outlineText("để viết từng cảnh, rồi sang")} {workspaceStepLabels.export} {outlineText("để đọc và chọn bản PDF. Bạn có thể đi hết đường viết tay, không cần gợi ý của Firstframe hay ảnh. Chọn nguồn chưa phải xuất bản.")}</SceneHint>
        {saved.scene_handoff && <details className="scene-handoff">
          <summary>{outlineText("Đối chiếu bản dàn cảnh đã lưu để viết tiếp")}</summary>
          <p className="storage-note">{outlineText("Bản nguồn đã lưu: Dàn cảnh phiên bản")} {saved.scene_handoff.version}{outlineText(", revision dự án")} {saved.scene_handoff.project_revision} · {saved.scene_handoff.scenes.length} {language === "en" && saved.scene_handoff.scenes.length === 1 ? "scene." : outlineText("cảnh.")}</p>
          {dirty && <p role="status">{outlineText("Có sửa chưa lưu. Bản dưới đây chỉ gồm nội dung đã lưu, chưa nhận các sửa trên màn hình.")}</p>}
          <p className="preserve-lines">{outlineText("Story plan nguồn:")} {saved.scene_outline?.source.draft.title || outlineText("Chưa đặt tên")}</p>
          {!saved.scene_source_is_current && <p role="status">{outlineText("Story plan hoặc ý đồ hiện tại khác nguồn này; bản bàn giao vẫn giữ nguồn đã chọn, không tự đồng bộ.")}</p>}
          <ol aria-label={outlineText("Các cảnh trong bản đã lưu")}>{saved.scene_handoff.scenes.map(s => <li key={s.id} data-handoff-scene={s.id}>
            <h4>{s.title}</h4><p className="preserve-lines">{s.action}</p>
            {(["location", "time", "characters", "goal", "purpose", "viewer_intent", "keep_or_avoid"] as const).map((key, i) => s[key] && <p key={key} className="preserve-lines">
              <strong>{[outlineText("Địa điểm"), outlineText("Thời điểm"), outlineText("Nhân vật"), outlineText("Nhân vật muốn gì"), outlineText("Đóng góp của cảnh"), outlineText("Cảm nhận người xem"), outlineText("Điều muốn giữ/tránh")][i]}: </strong>{s[key]}</p>)}
            {Object.entries(s.staging_choices).map(([key, text]) => text && <p key={key} className="preserve-lines"><strong>{outlineText(stagingLabels[key as StagingKey])}: </strong>{text}</p>)}
          </li>)}</ol>
          <SceneHint title={outlineText("Cách dùng bản nguồn")}>{outlineText("Chỉ những lựa chọn đã đưa vào cảnh và lưu mới có trong bản này; đề xuất riêng không được tự nhận. Sang phần Kịch bản để tự viết hoặc chủ động chọn phương án của Firstframe, rồi lưu và đọc toàn bản trước khi chọn bản để xuất kịch bản.")}</SceneHint>
        </details>}
      </div>

    </>}
  </section>;
}

export function SceneHistory({ project, onRestore }: {project: Project; onRestore: (id: string) => void}) {
  const outlineText = useLabels(outlineCopy);
  const language = useUiLanguage();
  return <>
    {project.scene_versions?.length ? <details open className="scene-history"><summary>{outlineText("Lịch sử dàn cảnh (")}{project.scene_versions.length})</summary>
        <p className="storage-note">{outlineText("Khôi phục sẽ lưu mọi sửa đang chờ trước; chỉ thay dàn cảnh, giữ story plan hiện tại.")}</p>
        {[...project.scene_versions].reverse().map(v => <div key={v.id}><p>{outlineText("Phiên bản")} {v.outline.version} · {formatUiTime(v.created_at, language)} · {v.outline.scenes.length} {language === "en" && v.outline.scenes.length === 1 ? "scene" : outlineText("cảnh")}</p>
          <details><summary>{outlineText("Đọc phiên bản này")}</summary><SavedOutline outline={v.outline} /></details>
          <button type="button" className="secondary" onClick={() => onRestore(v.id)}>{outlineText("Khôi phục dàn cảnh phiên bản")} {v.outline.version}</button></div>)}
      </details> : <p>{outlineText("Chưa có bản lịch sử dàn cảnh.")}</p>}
  </>;
}

export function SavedOutline({outline}: {outline: SceneOutline}) {
  const outlineText = useLabels(outlineCopy);
  return <ol>{outline.scenes.map(scene => <li key={scene.id}><h4>{scene.title || outlineText("Cảnh chưa đặt tên")}</h4>
    <p className="preserve-lines">{scene.action}</p>
    {(["location", "time", "characters", "goal", "purpose", "viewer_intent", "keep_or_avoid"] as const).map(key => scene[key] && <p className="preserve-lines" key={key}>{scene[key]}</p>)}
    {Object.entries(scene.staging_choices).map(([key, value]) => <p key={key}>{outlineText(stagingLabels[key as StagingKey])}: {value}</p>)}
  </li>)}</ol>;
}
