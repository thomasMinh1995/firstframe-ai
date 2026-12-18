"use client";

import { libraryCopy } from "./libraryCopy";
import { formatUiTime } from "./language";
import { useLabels, useUiLanguage } from "./UiLanguage";
import { useId } from "react";
import type { Project } from "./projectsApi";
import type { ScreenplayVersion } from "./screenplayTypes";

export function screenplayVersions(project: Project): ScreenplayVersion[] {
  return [
    ...(project.screenplay ? [{ id: "current", screenplay: project.screenplay, created_at: project.updated_at }] : []),
    ...[...(project.screenplay_versions ?? [])].reverse(),
  ];
}

export const screenplayVersionKind = (id: string) => id === "current" ? "Bản hiện tại" : "Bản lịch sử";
export const formatScreenplayVersionTime = formatUiTime;

export function ScreenplayVersionSelect({ versions, selectedId, onChange, infoId }: {
  versions: ScreenplayVersion[]; selectedId: string; onChange: (id: string) => void; infoId: string;
}) {
  const libraryText = useLabels(libraryCopy);
  const id = useId();
  return <>
    <label htmlFor={id}>{libraryText("Bản để đọc và đối chiếu")}</label>
    <select id={id} value={selectedId} aria-describedby={infoId} onChange={event => onChange(event.target.value)}>
      {versions.map(version => <option key={version.id} value={version.id}>
        {libraryText("{0} · Bản {1}", version.id === "current" ? libraryText("Hiện tại") : libraryText("Lịch sử"), version.screenplay.version)}
      </option>)}
    </select>
  </>;
}

export function ScreenplayVersionInfo({ id, version, label, pdf = false }: {
  id: string; version: ScreenplayVersion; label?: string; pdf?: boolean;
}) {
  const libraryText = useLabels(libraryCopy);
  const language = useUiLanguage();
  const script = version.screenplay;
  const title = script.source_outline.source.draft.title.trim();
  return <div id={id} className="screenplay-version-info" role="status">
    <p className="screenplay-version-summary"><strong>{label ?? libraryText("Đang đọc · {0}", libraryText(screenplayVersionKind(version.id)))}</strong>
      {" "}<span>{libraryText("· Phiên bản")} {script.version}</span>
    </p>
    <p>{version.id === "current" && (libraryText("Dự án cập nhật ·") + " ")}<time dateTime={version.created_at}>{formatUiTime(version.created_at,language)}</time></p>
    <p><strong>{title || libraryText("Chưa có tên phim")}</strong> · {script.scenes.length} {libraryText("cảnh · Dàn cảnh phiên bản")} {script.source_outline.version}</p>
    {pdf && !title && <p>{libraryText("PDF dùng tên tệp trung tính.")}</p>}
  </div>;
}
