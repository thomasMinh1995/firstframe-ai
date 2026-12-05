"use client";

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
export const formatScreenplayVersionTime = (value: string) => new Date(value).toLocaleString("vi-VN");

export function ScreenplayVersionSelect({ versions, selectedId, onChange, infoId }: {
  versions: ScreenplayVersion[]; selectedId: string; onChange: (id: string) => void; infoId: string;
}) {
  const id = useId();
  return <>
    <label htmlFor={id}>Bản để đọc và đối chiếu</label>
    <select id={id} value={selectedId} aria-describedby={infoId} onChange={event => onChange(event.target.value)}>
      {versions.map(version => <option key={version.id} value={version.id}>
        {`${version.id === "current" ? "Hiện tại" : "Lịch sử"} · Bản ${version.screenplay.version}`}
      </option>)}
    </select>
  </>;
}

export function ScreenplayVersionInfo({ id, version, label, pdf = false }: {
  id: string; version: ScreenplayVersion; label?: string; pdf?: boolean;
}) {
  const script = version.screenplay;
  const title = script.source_outline.source.draft.title.trim();
  return <div id={id} className="screenplay-version-info" role="status">
    <p className="screenplay-version-summary"><strong>{label ?? `Đang đọc · ${screenplayVersionKind(version.id)}`}</strong>
      {" "}<span>· Phiên bản {script.version}</span>
    </p>
    <p>{version.id === "current" && "Dự án cập nhật · "}<time dateTime={version.created_at}>{formatScreenplayVersionTime(version.created_at)}</time></p>
    <p><strong>{title || "Chưa có tên phim"}</strong> · {script.scenes.length} cảnh · Dàn cảnh phiên bản {script.source_outline.version}</p>
    {pdf && !title && <p>PDF dùng tên tệp trung tính.</p>}
  </div>;
}
