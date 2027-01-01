"use client";

import { libraryCopy } from "./libraryCopy";
import { outlineCopy } from "./outlineCopy";
import { useLabels, useUiLanguage } from "./UiLanguage";
import {useEffect, useId, useRef, useState, type ReactNode} from "react";
import {createPortal} from "react-dom";
import type {Project} from "./projectsApi";
import {stagingLabels, type StagingKey, type Scene, type SceneSketch} from "./sceneTypes";
import {unfinishedScriptScenes, type Screenplay, type ScreenplaySelectionInput} from "./screenplayTypes";
import {matchesSelection} from "./ScreenplayReading";
import {readingCopy} from "./readingCopy";
import {SketchImage} from "./SceneSketchPanel";
import {screenplaySketches} from "./screenplaySketches";
import {ScreenplayBlockText} from "./ScreenplayText";
import {formatScreenplayVersionTime, screenplayVersionKind, screenplayVersions, ScreenplayVersionInfo, ScreenplayVersionSelect} from "./ScreenplayVersions";
import "./savedLibrary.css";

export function SavedLibrary({project, busy, outline, storyPlan, initialScreenplayVersion, onRestoreScreenplay,
  onSelect, onDownload, onInspect}: {
  onSelect: (input: ScreenplaySelectionInput, read: Screenplay) => Promise<void>;
  onDownload: (id: string) => Promise<void>;
  onInspect: () => Promise<boolean>;
  initialScreenplayVersion: string | null;
  project: Project; busy: boolean; outline: ReactNode; storyPlan: ReactNode;
  onRestoreScreenplay: (id: string) => Promise<number | null>;
}) {
  const libraryText = useLabels(libraryCopy);
  const language = useUiLanguage();
  const readingText = useLabels(readingCopy);
  const [sent,setSent] = useState<string|null>(null);
  const versions = screenplayVersions(project);
  const requestedVersion = versions.find(version => version.id === initialScreenplayVersion);
  const initial = requestedVersion ?? versions[0];
  const initialVersionId = initial?.id ?? "current";
  const firstSceneId = initial?.screenplay.scenes[0]?.id ?? null;
  const [tab, setTab] = useState("script");
  const [versionId, setVersionId] = useState(initialVersionId);
  const [restoredVersion, setRestoredVersion] = useState<number | null>(null);
  const [sourceId, setSourceId] = useState<string | null>(firstSceneId);
  const [preview, setPreview] = useState<{sketch: SceneSketch; number: number; trigger: HTMLButtonElement} | null>(null);
  const sourceClose = useRef<HTMLButtonElement>(null);
  const restoreNotice = useRef<HTMLParagraphElement>(null);
  const documentHeading = useRef<HTMLDivElement>(null);
  const mobileClose = useRef<HTMLButtonElement>(null);
  const sourceOpener = useRef<HTMLButtonElement | null>(null);
  const sourceTriggers = useRef(new Map<string, HTMLButtonElement>());
  const versionInfoId = useId();
  const selected = versions.find(version => version.id === versionId) ?? versions[0];
  const script = selected?.screenplay;
  const selections = project.screenplay_selections ?? [];
  const uncertain = sent !== null && !selections.some(s=>s.id===sent);
  const matching = selected && selections.find(s=>matchesSelection(s,selected.id,selected.screenplay,null));
  const confirmedVersion = selected?.id === "current" && script?.version === restoredVersion ? restoredVersion : null;
  const selectedScene = script?.scenes.find(scene => scene.id === sourceId);
  const source = script?.source_outline.scenes.find(scene => scene.id === selectedScene?.source_scene_id);
  const images = script ? screenplaySketches(project, script.source_outline) : {};

  function chooseVersion(id: string) {
    const version = versions.find(item => item.id === id);
    if (!version) return;
    sourceOpener.current = null;
    setRestoredVersion(null);
    setVersionId(id);
    setSourceId(version.screenplay.scenes[0]?.id ?? null);
    setPreview(null);
  }

  useEffect(() => {
    sourceOpener.current = null;
    setVersionId(initialVersionId);
    setSourceId(firstSceneId);
    setPreview(null);
  }, [project.screenplay?.id, project.screenplay?.version, firstSceneId, initialVersionId]);

  useEffect(() => {
    if (initialVersionId !== "current") documentHeading.current?.focus();
  }, [initialVersionId]);

  useEffect(() => {
    if (confirmedVersion !== null) restoreNotice.current?.focus();
  }, [confirmedVersion]);

  function closeSource() {
    const opener = sourceOpener.current;
    const fallback = sourceId ? sourceTriggers.current.get(sourceId) : undefined;
    sourceOpener.current = null;
    setSourceId(null);
    (opener?.isConnected ? opener : fallback)?.focus();
  }
  function openSource(id: string, opener: HTMLButtonElement) {
    sourceOpener.current = opener;
    setSourceId(id);
    // Let the responsive detail panel mount before moving keyboard focus.
    requestAnimationFrame(() => {
      if (sourceOpener.current !== opener || !opener.isConnected) return;
      const desktopClose = sourceClose.current;
      if (desktopClose?.getClientRects().length) {
        desktopClose.focus();
        return;
      }
      const close = mobileClose.current;
      close?.closest(".library-mobile-source")?.scrollIntoView({block:"start"});
      close?.focus({preventScroll:true});
    });
  }
  return <fieldset className="workspace-library saved-library" disabled={busy} aria-label={libraryText("Quản lý bản đã lưu")}>
    <header className="library-heading"><h2>{libraryText("Bản đã lưu")}</h2><p>{project.title}</p></header>
    <nav className="library-tabs" aria-label={libraryText("Loại nội dung đã lưu")}>
      {([["script",libraryText("Kịch bản")],["outline",libraryText("Dàn cảnh")],["plan","Story plan"]] as const).map(([id,label]) =>
        <button key={id} type="button" aria-pressed={tab===id} onClick={() => {setTab(id); setPreview(null); setRestoredVersion(null);}}>{label}</button>)}
    </nav>
    {tab === "script" && (selected && script ? <div className="library-layout">
      <aside className="library-versions" aria-label={libraryText("Các phiên bản kịch bản")}>
        <div className="library-version-select">
          <ScreenplayVersionSelect versions={versions} selectedId={selected.id} onChange={chooseVersion} infoId={versionInfoId} />
        </div>
        <div className="library-version-buttons">
          <p className="library-overline">{libraryText("Phiên bản kịch bản")}</p>
          {versions.map(version => <button type="button" key={version.id} aria-pressed={selected.id===version.id}
            onClick={() => chooseVersion(version.id)}>
            <strong>{libraryText("Phiên bản")} {version.screenplay.version}</strong>
            <small>{libraryText(screenplayVersionKind(version))}</small>
            {version.id !== "current" && <small><time dateTime={version.created_at}>{formatScreenplayVersionTime(version.created_at,language)}</time></small>}
            <small>{version.screenplay.scenes.length} {libraryText("cảnh")}</small>
          </button>)}
        </div>
      </aside>
      <section className="library-document" aria-label={libraryText("Nội dung kịch bản đã lưu")}>
        <div className="library-document-heading" ref={documentHeading} tabIndex={-1} aria-describedby={versionInfoId}>
          <ScreenplayVersionInfo id={versionInfoId} version={selected} />
          <span className="library-tag">{libraryText("Chỉ đọc")}</span>
        </div>
        {confirmedVersion !== null && <p ref={restoreNotice} className="library-restore-notice" role="status" tabIndex={-1}>
          {libraryText("Đã khôi phục kịch bản. Bản hiện tại ·")} <strong>{libraryText("Phiên bản")} {confirmedVersion}.</strong>
        </p>}
        {!script.scenes.length && <p className="library-empty">{libraryText("Kịch bản này chưa có cảnh.")}</p>}
        <div className={`library-reading-layout${source ? " has-source" : ""}`}>
          <div className="library-scenes">{script.scenes.map((scene,index) => {
            const image = images[scene.source_scene_id];
            const hasSource = script.source_outline.scenes.some(item => item.id === scene.source_scene_id);
            return <article className={`library-scene${sourceId === scene.id ? " is-selected" : ""}`} key={scene.id} data-library-scene={scene.id}>
              <div className="library-script-text">
                <span className="library-scene-kicker">{libraryText("CẢNH")} {String(index+1).padStart(2,"0")}</span>
                <h4 className="script-heading">{scene.heading.trim() || libraryText("Cảnh chưa có tiêu đề")}</h4>
                {!scene.blocks.length && <span className="script-copy">{libraryText("Cảnh chưa viết.")}</span>}
                {scene.blocks.map(block => <ScreenplayBlockText key={block.id} block={block}/>)}
              </div>
              <figure className="library-attachment" aria-label={libraryText("Hình đính kèm cảnh {0}", index+1)}>
                {image?.matches ? <button type="button" className="library-image-button" aria-label={libraryText("Xem hình phác cảnh {0}", index+1)}
                  onClick={event => setPreview({sketch:image.sketch,number:index+1,trigger:event.currentTarget})}>
                  <SketchImage key={image.sketch.asset_id} projectId={project.id} sketchId={image.sketch.id} alt={libraryText("Hình dàn cảnh đính kèm cảnh {0}: {1}", index+1, scene.heading)} />
                </button> : <div className="library-image-empty" aria-label={libraryText("Chưa có hình phù hợp cho cảnh {0}", index+1)}>{libraryText("Chưa có hình đính kèm")}</div>}
                <figcaption>{image?.matches && <span>{libraryText("Hình dàn cảnh đính kèm")}</span>}<span>{image?.matches ? libraryText("Dàn cảnh nguồn · phiên bản {0}", image.sketch.source_outline.version)
                  : image ? libraryText("Ảnh đang chọn khác nguồn của kịch bản này.") : libraryText("Chọn hình cho cảnh tại phần Dàn cảnh.")}</span></figcaption>
              </figure>
              <div className="library-scene-footer"><span>{libraryText("Dàn cảnh nguồn · bản")} {script.source_outline.version}</span>
                {hasSource && <button type="button" className="library-link library-source-trigger"
                  ref={node => {if(node)sourceTriggers.current.set(scene.id,node);else sourceTriggers.current.delete(scene.id);}}
                  aria-label={libraryText("Xem dàn cảnh nguồn của cảnh {0}: {1}", index+1, scene.heading || libraryText("Chưa có tiêu đề"))}
                  aria-expanded={sourceId===scene.id} onClick={event => openSource(scene.id, event.currentTarget)}>
                  {libraryText("Xem dàn cảnh nguồn")}
                </button>}
              </div>
              {sourceId===scene.id && source && <div className="library-mobile-source" onKeyDown={event => {if(event.key === "Escape")closeSource();}}><SourceDetails source={source} script={script}
                index={index} onClose={closeSource} closeRef={mobileClose} /></div>}
            </article>;
          })}</div>
          {source && selectedScene && <aside className="library-source" aria-label={libraryText("Dàn cảnh nguồn của cảnh đang chọn")} onKeyDown={event => {if(event.key === "Escape")closeSource();}}>
            <SourceDetails source={source} script={script} index={script.scenes.indexOf(selectedScene)} onClose={closeSource} closeRef={sourceClose} />
          </aside>}
        </div>
        {!project.screenplay && selected.id !== "current" && <div className="library-restore">
          {unfinishedScriptScenes(script).length ? <p>{readingText("Để sửa cảnh, hãy xem lại bản lịch sử rồi chọn Khôi phục kịch bản này.")}</p>
            : <button type="button" disabled={uncertain || (!matching && selections.length>=100)}
              onClick={()=>{
                if (matching) return void onDownload(matching.id);
                const request_id=crypto.randomUUID();
                setSent(request_id);
                void onSelect({request_id,source_version_id:selected.id},script);
              }}>{readingText("Chọn bản đã đọc & tải PDF")}</button>}
          {uncertain && <button type="button" className="secondary" onClick={async()=>{
            if(await onInspect()) setSent(null);
          }}>{readingText("Kiểm tra nguồn xuất kịch bản đã lưu")}</button>}
          {!matching && selections.length>=100 && <p>{readingText("Đã đủ 100 lần chọn nguồn; bạn vẫn tự viết/lưu và đọc nguồn đã chọn được.")}</p>}
        </div>}
        {selected.id !== "current" && <div className="library-restore"><p>{project.screenplay
          ? libraryText("Khi khôi phục, bản hiện tại được giữ trong lịch sử. Story plan và Dàn cảnh vẫn như cũ.")
          : libraryText("Chưa có bản đang viết. Khôi phục bản này sẽ giữ nguyên khung truyện, dàn cảnh và PDF đã chọn.")}</p>
          <button type="button" onClick={async () => setRestoredVersion(await onRestoreScreenplay(selected.id))}>{libraryText("Khôi phục kịch bản này")}</button></div>}
        <p className="library-history-note">{libraryText("Đang đọc bản đã lưu. Đối chiếu Dàn cảnh không thay đổi nội dung hoặc khôi phục phiên bản.")}</p>
      </section>
    </div> : <section className="library-empty"><h3>{libraryText("Chưa có kịch bản đã lưu")}</h3><p>{libraryText("Bắt đầu viết từ Dàn cảnh, rồi lưu kịch bản để đọc và đối chiếu tại đây.")}</p>
      <button type="button" className="library-link" onClick={() => setTab("outline")}>{libraryText("Xem các bản Dàn cảnh →")}</button></section>)}
    {tab === "outline" && <section className="library-other" aria-label={libraryText("Các bản Dàn cảnh")}>{outline}</section>}
    {tab === "plan" && <section className="library-other" aria-label={libraryText("Các bản Story plan")}>{storyPlan}</section>}
    {preview && <ImagePreview projectId={project.id} preview={preview} onClose={() => setPreview(null)} />}
  </fieldset>;
}

function SourceDetails({source,script,index,onClose,closeRef}: {
  source: Scene; script: Screenplay; index: number; onClose: () => void; closeRef?: React.Ref<HTMLButtonElement>;
}) {
  const libraryText = useLabels(libraryCopy);
  const outlineText = useLabels(outlineCopy);
  const fields: [string,string][] = [[libraryText("Diễn tiến"),source.action],[libraryText("Không gian"),[source.location,source.time].filter(Boolean).join(" · ")],
    [libraryText("Nhân vật"),source.characters],[libraryText("Mục tiêu"),source.goal],[libraryText("Vai trò của cảnh"),source.purpose],[libraryText("Cảm nhận người xem"),source.viewer_intent],[libraryText("Điều muốn giữ"),source.keep_or_avoid],
    ...Object.entries(source.staging_choices).map(([key,value]):[string,string] => [outlineText(stagingLabels[key as StagingKey]),value])];
  return <><div className="library-source-top"><span className="library-tag">{libraryText("Dàn cảnh nguồn")}</span><button type="button" className="library-icon-button" aria-label={libraryText("Đóng Dàn cảnh")} ref={closeRef} onClick={onClose}>×</button></div>
    <p className="library-source-meta">{libraryText("Phiên bản")} {script.source_outline.version} {libraryText("· Cảnh")} {index+1}</p><h3>{source.title}</h3>
    <dl>{fields.filter(([,value]) => value.trim()).map(([label,value]) => <div className="library-field" key={label}><dt>{label}</dt><dd className="preserve-lines">{value}</dd></div>)}</dl>
    <p className="library-source-foot">{libraryText("Nguồn đi cùng bản kịch bản này.")}</p><button type="button" className="library-link" onClick={onClose}>{libraryText("← Quay lại kịch bản")}</button></>;
}

function ImagePreview({projectId,preview,onClose}: {projectId:string;preview:{sketch:SceneSketch;number:number;trigger:HTMLButtonElement};onClose:()=>void}) {
  const libraryText = useLabels(libraryCopy);
  const dialog = useRef<HTMLDialogElement>(null);
  useEffect(() => {
    const element=dialog.current;element?.showModal();
    return () => {element?.close();if(preview.trigger.isConnected)preview.trigger.focus({preventScroll:true});};
  }, [preview]);
  return createPortal(<dialog ref={dialog} className="library-image-preview" aria-label={libraryText("Hình phác · Cảnh {0}",preview.number)} onCancel={event => {event.preventDefault();onClose();}}>
    <div className="library-source-top"><h2>{libraryText("Hình phác · Cảnh {0}",preview.number)}</h2><button type="button" className="library-icon-button" aria-label={libraryText("Đóng hình phác")} onClick={onClose}>×</button></div>
    <SketchImage projectId={projectId} sketchId={preview.sketch.id} alt={libraryText("Hình phác · Cảnh {0}",preview.number)} />
    <p>{libraryText("Dàn cảnh nguồn · phiên bản")} {preview.sketch.source_outline.version}</p>
  </dialog>, document.body);
}
