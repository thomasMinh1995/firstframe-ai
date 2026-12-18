import type { UiLanguage } from "./language";
import { sourceCopy } from "./sourceCopy";
import { labelsFor } from "./labels";
import type { Project } from "./projectsApi";
import { stagingLabels, type Scene, type StagingKey } from "./sceneTypes";
import type { Screenplay } from "./screenplayTypes";

type SceneField = keyof Omit<Scene, "id" | "staging_choices">;
export type OutlineSourceTarget = { sceneId: string; field: SceneField | `staging:${StagingKey}` };
export type ScreenplaySourceTarget = { label: string } & (
  | { kind: "outline"; target: OutlineSourceTarget }
  | { kind: "plan"; id: string }
  | { kind: "brief"; id: string; selection?: [number, number] }
);

export function screenplaySourceTarget(project: Project, script: Screenplay, id: string, language: UiLanguage = "vi"): ScreenplaySourceTarget | null {
  const sourceText = labelsFor(sourceCopy, language);
  const outline = script.source_outline;
  const sceneField = /^m2:([^:]+):(action|location|time|characters|goal|purpose|viewer_intent|keep_or_avoid|staging:[a-z]+)$/.exec(id);
  if (sceneField) {
    const [, sceneId, name] = sceneField;
    const original = outline.scenes.find(scene => scene.id === sceneId);
    const current = project.scene_outline?.id === outline.id && project.scene_outline.scenes.find(scene => scene.id === sceneId);
    if (!original || !current) return null;
    if (name.startsWith("staging:")) {
      const key = name.slice(8) as StagingKey;
      if (!Object.hasOwn(stagingLabels, key) || original.staging_choices[key] !== current.staging_choices[key]) return null;
      return { kind: "outline", target: { sceneId, field: `staging:${key}` }, label: sourceText("Mở lựa chọn trong Dàn cảnh") };
    }
    const field = name as SceneField;
    return original[field] === current[field]
      ? { kind: "outline", target: { sceneId, field }, label: sourceText("Mở cảnh trong Dàn cảnh") } : null;
  }

  const { draft, context } = outline.source;
  const section = /^plan:section:(\d+)$/.exec(id);
  if (section) {
    const index = Number(section[1]);
    const original = draft.sections[index], current = project.draft?.sections[index];
    return original && current && original.title === current.title && original.content === current.content
      ? { kind: "plan", id: `section-${index}`, label: sourceText("Mở mục trong Story plan") } : null;
  }
  if (id === "plan:logline" && draft.logline.trim() && project.draft?.logline === draft.logline)
    return { kind: "plan", id: "draft-logline", label: sourceText("Mở tóm tắt trong Story plan") };

  if (!project.idea?.trim() || project.idea.trim() !== context.idea?.trim()) return null;
  if (id === "intent:idea") return { kind: "brief", id: "idea", label: sourceText("Mở ý tưởng trong Chất liệu") };
  const intent = /^intent:(constraint|answer):(\d+)$/.exec(id);
  if (!intent) return null;
  const index = Number(intent[2]);
  if (intent[1] === "constraint") {
    const constraint = project.constraints.map((line, index) => ({ line, index })).filter(({ line }) => line.trim())[index];
    if (!constraint || constraint.line.trim() !== context.constraints[index]?.trim()) return null;
    const start = project.constraints.slice(0, constraint.index).reduce((length, line) => length + line.length + 1, 0);
    return { kind: "brief", id: "constraints", selection: [start, start + constraint.line.length], label: sourceText("Mở điều muốn giữ trong Chất liệu") };
  }
  const answer = context.clarifications[index];
  const input = answer?.input_index;
  return input != null && project.analysis?.missing_information[input] === answer.question && project.answers[input]?.trim() === answer.answer.trim()
    ? { kind: "brief", id: `answer-${input}`, label: sourceText("Mở câu trả lời trong Làm rõ") } : null;
}
