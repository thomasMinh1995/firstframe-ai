import { sourceCopy } from "./sourceCopy";
import { labelsFor } from "./labels";
import type { AuthorContext, Project } from "./projectsApi";
import { stagingLabels, type SceneOutline, type StagingKey } from "./sceneTypes";
import type { OutlineSourceTarget, ScreenplaySourceTarget } from "./screenplaySourceNavigation";
import type { Screenplay } from "./screenplayTypes";
import { outlineCopy } from "./outlineCopy";
import type { UiLanguage } from "./language";
import { sectionNames } from "./storyLabels";

export type SourceChange = { key: string; label: string; target?: ScreenplaySourceTarget; sourceSceneId?: string };

const sameOrder = (a: readonly string[], b: readonly string[]) => a.length === b.length && a.every((value, i) => value === b[i]);

function savedQuestions(context: AuthorContext) {
  return new Map([
    ...context.pending_questions.map(({ question }) => [question, ""] as const),
    ...context.clarifications.map(({ question, answer }) => [question, answer] as const),
  ]);
}

export function storySourceChanges(project: Project, source: SceneOutline["source"], language: UiLanguage = "vi"): SourceChange[] {
  const sectionLabels = sectionNames(language);
  const sourceText = labelsFor(sourceCopy, language);
  const changes: SourceChange[] = [];
  const brief = (id: string, label: string, action: string) => changes.push({ key: id, label, target: { kind: "brief", id, label: action } });
  if (project.idea !== source.context.idea) brief("idea", sourceText("Chất liệu · Ý tưởng"), sourceText("Mở ý tưởng trong Chất liệu"));
  if (!sameOrder(project.constraints ?? [], source.context.constraints))
    brief("constraints", sourceText("Chất liệu · Điều muốn giữ"), sourceText("Mở điều muốn giữ trong Chất liệu"));
  if (project.response_language && project.response_language !== source.response_language)
    brief("response-language", sourceText("Chất liệu · Ngôn ngữ sáng tác"), sourceText("Mở ngôn ngữ sáng tác"));

  if (project.author_context || project.analysis) {
    const previous = savedQuestions(source.context);
    const context = project.author_context;
    const sameBrief = !context || (context.idea === project.idea && sameOrder(context.constraints, project.constraints));
    const questions = sameBrief ? project.analysis?.missing_information ?? [] : [];
    const retained = sameBrief ? context?.clarifications.filter(answer => answer.input_index === null) ?? [] : [];
    const current = new Map(retained.map(({ question, answer }) => [question, answer]));
    questions.forEach((question, i) => current.set(question, project.answers[i] ?? ""));
    for (const question of new Set([...previous.keys(), ...current.keys()])) {
      if (previous.get(question) === current.get(question)) continue;
      const i = questions.indexOf(question);
      if (i >= 0) brief(`answer-${i}`, sourceText("Làm rõ · {0}", question), sourceText("Mở câu trả lời trong Làm rõ"));
      else changes.push({ key: `question:${question}`, label: sourceText("Làm rõ · {0}", question) });
    }
  }

  if (!project.draft) {
    if (project.draft === null) changes.push({ key: "draft", label: sourceText("Story plan · Chưa có bản hiện tại") });
    return changes;
  }
  const { draft } = project;
  const plan = (id: string, label: string, action: string) => changes.push({
    key: id, label: `Story plan · ${label}`, target: { kind: "plan", id, label: action },
  });
  if (draft.title !== source.draft.title) plan("draft-title", sourceText("Tên phim tạm thời"), sourceText("Mở tên phim trong Story plan"));
  if (draft.logline !== source.draft.logline) plan("draft-logline", sourceText("Tóm tắt"), sourceText("Mở tóm tắt trong Story plan"));
  const previousSections = source.draft.sections;
  const sameTitles = sameOrder(previousSections.map(s => s.title), draft.sections.map(s => s.title));
  if (!sameTitles) changes.push({ key: "draft-sections", label: sourceText("Story plan · Danh sách hoặc thứ tự các mục đã đổi"),
    target: { kind: "brief", id: "workspace-draft", label: sourceText("Mở Story plan") } });
  previousSections.forEach((section, i) => {
    if (!draft.sections.some(item => item.title === section.title))
      changes.push({ key: `removed-section-${i}`, label: sourceText("Story plan · {0} đã bỏ", sectionLabels[section.title] ?? section.title) });
  });
  draft.sections.forEach((section, i) => {
    const matches = previousSections.filter(item => item.title === section.title);
    const original = sameTitles ? previousSections[i] : matches.length === 1 ? matches[0] : undefined;
    if (original?.content !== section.content)
      plan(`section-${i}`, sectionLabels[section.title] ?? section.title, sourceText("Mở mục trong Story plan"));
  });
  return changes;
}

type SceneChangeField = Exclude<OutlineSourceTarget["field"], `staging:${string}`>;
export const sceneLabels = {
  title: "Tên cảnh", action: "Diễn tiến", location: "Địa điểm", time: "Thời điểm",
  characters: "Nhân vật", goal: "Mục tiêu", purpose: "Vai trò của cảnh",
  viewer_intent: "Cảm nhận người xem", keep_or_avoid: "Điều muốn giữ/tránh",
} as const satisfies Record<SceneChangeField, string>;

export function screenplaySourceChanges(project: Project, script: Screenplay, language: UiLanguage = "vi") {
  const outlineText = labelsFor(outlineCopy, language);
  const sourceText = labelsFor(sourceCopy, language);
  const original = script.source_outline;
  const changes = storySourceChanges(project, original.source, language);
  const current = project.scene_outline;
  const replaced = current && (current.id !== original.id || current.source.id !== original.source.id);
  const whole = changes.length > 0 || !current || !!replaced;
  const affected = new Set<string>();
  if (!current) changes.push({ key: "outline", label: sourceText("Dàn cảnh · Chưa có bản hiện tại") });
  else {
    if (replaced) changes.push({ key: "outline", label: sourceText("Dàn cảnh · Bản nguồn đã đổi"),
      target: { kind: "brief", id: "workspace-outline", label: sourceText("Mở Dàn cảnh hiện tại") } });
    const oldScenes = new Map(original.scenes.map(scene => [scene.id, scene]));
    const newScenes = new Map(current.scenes.map(scene => [scene.id, scene]));
    const oldOrder = [...oldScenes.keys()].filter(id => newScenes.has(id));
    const newOrder = [...newScenes.keys()].filter(id => oldScenes.has(id));
    const add = (sceneId: string, title: string, detail: string, field?: OutlineSourceTarget["field"]) => {
      changes.push({ key: sceneId, label: sourceText("Dàn cảnh · {0} · {1}", title || sourceText("Cảnh chưa đặt tên"), detail), sourceSceneId: sceneId,
        ...(field && { target: { kind: "outline", target: { sceneId, field }, label: sourceText("Mở cảnh trong Dàn cảnh") } }) });
    };
    for (const scene of original.scenes) {
      const next = newScenes.get(scene.id);
      if (!next) {
        affected.add(scene.id);
        add(scene.id, scene.title, sourceText("Đã bỏ khỏi bản hiện tại"));
        continue;
      }
      const fields = (Object.keys(sceneLabels) as SceneChangeField[]).filter(field => scene[field] !== next[field]);
      const staged = (Object.keys(stagingLabels) as StagingKey[]).filter(key => scene.staging_choices[key] !== next.staging_choices[key]);
      const labels = [...fields.map(field => sourceText(sceneLabels[field])), ...staged.map(key => outlineText(stagingLabels[key]))];
      if (oldOrder.indexOf(scene.id) !== newOrder.indexOf(scene.id)) labels.push(sourceText("Thứ tự"));
      if (!labels.length) continue;
      affected.add(scene.id);
      add(scene.id, next.title, labels.join(", "), fields[0] ?? (staged[0] ? `staging:${staged[0]}` : "title"));
    }
    for (const scene of current.scenes) {
      if (!oldScenes.has(scene.id)) add(scene.id, scene.title, sourceText("Cảnh mới"), "title");
    }
  }
  return { changes, whole, affectedSceneIds: new Set(script.scenes.filter(scene => whole || affected.has(scene.source_scene_id)).map(scene => scene.id)) };
}
