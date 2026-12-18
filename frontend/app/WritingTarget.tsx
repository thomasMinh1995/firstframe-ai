import { responseLanguageLabels, writingLanguageNames, type WritingTargets } from "./language";
import type { Project } from "./projectsApi";
import { useUiLanguage } from "./UiLanguage";

export function WritingTarget({project, saved, source, id, failed, saving}: {
  project: Project; saved: Project | null; source: keyof WritingTargets;
  id?: string; failed: boolean; saving: boolean;
}) {
  const en = useUiLanguage() === "en";
  const names = en ? writingLanguageNames : responseLanguageLabels;
  const auto = project.response_language === "auto";
  const pending = !saved || saved.id !== project.id || project.response_language !== saved.response_language
    || (source === "project" && project.idea !== saved.idea)
    || (source === "outline" && project.scene_outline?.id !== saved.scene_outline?.id)
    || (source === "screenplay" && project.screenplay?.id !== saved.screenplay?.id);
  const target = saved?.writing_targets?.[source];
  const current = source === "screenplay" && saved?.screenplay?.writing_language;
  function hint() {
    if (pending || saving) {
      if (failed && !saving) return en ? "Writing language not saved" : "Chưa lưu được ngôn ngữ sáng tác";
      return en ? "Saving…" : "Đang lưu…";
    }
    if (target === undefined) return en ? "Writing language unknown" : "Chưa xác định ngôn ngữ sáng tác";
    if (!target) return en ? "Choose a writing language" : "Hãy chọn ngôn ngữ sáng tác";
    if (auto && source !== "project") return (en ? "From the source idea" : "Theo ý tưởng của bản nguồn") + " · " + names[target];
    return (en ? "Next request" : "Lần viết tiếp theo") + " · " + names[target];
  }
  return <p className="storage-note" data-writing-target={source} id={id} aria-live={id ? "polite" : undefined}>
    {current && <>{en ? "This version" : "Bản này"} · {names[current]}<br /></>}
    {source === "project" && !project.idea.trim() && !pending ? null : hint()}
  </p>;
}
