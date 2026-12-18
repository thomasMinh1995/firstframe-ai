import type {UiLanguage} from "./language";
import type {SceneOutline} from "./sceneTypes";

const sceneFields: Record<string, string> = {
  title: "Scene title", action: "Action", location: "Location", time: "Time", characters: "Characters",
  goal: "Character goal", purpose: "Scene purpose", viewer_intent: "Audience response", keep_or_avoid: "Keep or avoid",
};

export function stagingSourceLabel(source: {id: string; label: string} | undefined, sceneId: string,
  language: UiLanguage, outline: SceneOutline) {
  if (!source || language === "vi") return source?.label;
  const [kind, field, index] = source.id.split(":");
  if (kind === "intent" && field === "idea") return "Author’s idea";
  if (kind === "intent" && field === "constraint" && /^\d+$/.test(index)) return `Constraint ${Number(index) + 1}`;
  if (kind === "plan" && field === "logline") return "Source logline";
  if (kind === "scene") {
    if (field !== sceneId) {
      const adjacent = outline.scenes.find(scene => scene.id === field);
      if (adjacent) return `Adjacent scene: ${adjacent.title}`;
    } else if (index === "staging") return "Saved staging choice";
    else if (Object.hasOwn(sceneFields, index)) return sceneFields[index];
  }
  // Clarification questions and legacy section titles are part of the saved source.
  return source.label;
}

export function proposalFailure(error: string | null, language: UiLanguage) {
  if (error === "TimeoutError" || error === "ProviderTimeoutError") return language === "en" ? "timeout" : "quá thời gian";
  if (error === "ValidationError" || error === "ValueError") return language === "en" ? "invalid result" : "kết quả không hợp lệ";
  return language === "en" ? "no usable result" : "chưa có kết quả dùng được";
}
