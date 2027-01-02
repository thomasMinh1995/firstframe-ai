import { useUiLanguage } from "./UiLanguage";
import type { Project } from "./projectsApi";
import type { WritingReturn } from "./useWorkspaceStream";

type Kind = WritingReturn["kind"];

export function writingTarget(project: Project, kind: Kind, briefChanged: boolean) {
  if (kind === "draft" || kind === "screenplay-sketches" || kind === "assistant") {
    if (project.screenplay) return "workspace-script";
    if (project.scene_outline) return "workspace-outline";
  }
  if (kind === "scene-suggestions" || kind === "scene-sketches") {
    if (project.scene_outline || project.draft) return "workspace-outline";
  }
  if (kind !== "clarify" && project.draft) return "workspace-draft";
  if (kind !== "draft" && project.analysis && !briefChanged) return "workspace-choices";
  return "idea";
}

export function ContinueWriting({target, unknown, separateDraft, disabled, onContinue}: {
  target: ReturnType<typeof writingTarget>; unknown?: boolean; separateDraft?: boolean;
  disabled?: boolean; onContinue: () => void;
}) {
  const en = useUiLanguage() === "en";
  const kept = {
    idea: en ? "Your idea is still here." : "Ý tưởng của bạn vẫn được giữ.",
    "workspace-choices": en ? "Your answers are still here." : "Các câu trả lời vẫn được giữ.",
    "workspace-draft": en ? "Your story plan is still here." : "Khung truyện đang viết vẫn được giữ.",
    "workspace-outline": en ? "Your outline is still here." : "Dàn cảnh đang viết vẫn được giữ.",
    "workspace-script": en ? "Your screenplay is still here." : "Kịch bản đang viết vẫn được giữ.",
  };
  return <div className="form-message" data-writing-return={target}>
    <p>{kept[target]} {separateDraft && (en ? "The draft stays separate." : "Bản nháp vẫn được giữ riêng.")}
      {unknown && (en ? " The task may still be running. Check before retrying." : " Tác vụ có thể vẫn đang chạy. Hãy kiểm tra trước khi thử lại.")}</p>
    <button type="button" className="secondary" aria-controls={target} disabled={disabled}
      onClick={onContinue}>{en ? "Continue writing" : "Tiếp tục tự viết"}</button>
  </div>;
}
