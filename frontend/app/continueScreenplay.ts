import {projectRequest, ProjectRequestError, sameJson, type Project} from "./projectsApi";
import type {Screenplay} from "./screenplayTypes";

export function continuation(p: Project) {
  const script = p.screenplay, target = p.scene_outline;
  if (!script || !target || p.import_version_id || target.source.import_version_id
      || script.source_outline.source.import_version_id) return null;
  const frozen = script.source_outline;
  const count = script.scenes.length;
  const added = target.scenes.length - count;
  const oldFields = (fields: typeof target.provenance) => {
    const ids = new Set(frozen.scenes.map(s => s.id));
    return Object.fromEntries(Object.entries(fields ?? {}).filter(([key]) => ids.has(key.split(":")[1])));
  };
  const matches = !p.scene_target_changed && frozen.id === target.id && sameJson(frozen.source, target.source)
    && frozen.scenes.length === count && sameJson(frozen.scenes, target.scenes.slice(0, count))
    && script.scenes.every((s, i) => s.source_scene_id === frozen.scenes[i].id)
    && sameJson(oldFields(frozen.provenance), oldFields(target.provenance));
  if (matches && added === 0) return null;
  return {count, added, compatible: matches && added > 0 && target.version > frozen.version};
}

export function appendRequest(p: Project) {
  const script = p.screenplay, outline = p.scene_outline, handoff = p.scene_handoff;
  if (!script || !outline || !handoff || !continuation(p)?.compatible
      || handoff.outline_id !== outline.id || handoff.version !== outline.version
      || handoff.project_revision !== p.revision || !sameJson(handoff.scenes, outline.scenes)) return null;
  return {mode: "append" as const, request_id: crypto.randomUUID(), revision: p.revision,
    screenplay_id: script.id, screenplay_version: script.version,
    outline_id: outline.id, outline_version: outline.version};
}

type Request = NonNullable<ReturnType<typeof appendRequest>>;
export type Outcome = "check" | "rejected" | "changed" | "history" | "retry" | "opened";
export type Continue = (before: Project, request: Request, inspect: boolean) => Promise<Outcome>;

export function verifyAppend(before: Project, request: Request, after: Project) {
  const old = before.screenplay, outline = before.scene_outline;
  if (!old || !outline || before.id !== after.id || request.revision !== before.revision
      || request.screenplay_id !== old.id || request.screenplay_version !== old.version
      || request.outline_id !== outline.id || request.outline_version !== outline.version) return "changed";
  const prior = before.screenplay_versions ?? [], history = after.screenplay_versions ?? [];
  const matches = (script?: Screenplay | null) => script?.id === request.request_id
    && script.source_revision === before.revision && sameJson(script.source_outline, outline);
  const script = after.screenplay;
  if (!script || !matches(script)) {
    if (history.some(v => matches(v.screenplay))) return "history";
    return after.revision === before.revision && sameJson(script, old)
      && sameJson(after.scene_outline, outline) ? "retry" : "changed";
  }
  const count = old.scenes.length;
  if (after.revision !== before.revision + 1 || script.version !== 1 || script.writing_language !== old.writing_language
      || !sameJson(after.scene_outline, outline) || !sameJson(script.scenes.slice(0, count), old.scenes)
      || script.scenes.length !== outline.scenes.length || script.scenes.length <= count
      || !script.scenes.slice(count).every((s, i) => s.source_scene_id === outline.scenes[count+i].id
        && s.heading === outline.scenes[count+i].title && !s.blocks.length)
      || !Object.entries(old.provenance ?? {}).every(([k,v]) => sameJson(script.provenance?.[k], v))
      || !sameJson(after.screenplay_selections, before.screenplay_selections)
      || history.length !== prior.length + 1 || !sameJson(history.slice(0,-1), prior)
      || !sameJson(history[prior.length].screenplay, old)) return "changed";
  return after;
}

export async function continueScreenplay(before: Project, request: Request, inspect: boolean) {
  const path = "/" + before.id;
  if (!inspect) {
    try {
      return verifyAppend(before, request, await projectRequest(path + "/screenplay", "POST", request));
    } catch (error) {
      if (error instanceof ProjectRequestError && error.status < 500 && error.status !== 409) {
        if (error.status === 422 && Array.isArray(error.detail)) return "rejected" as const;
        throw error;
      }
    }
  }
  // A failed write response can mask a successful commit. Never retry as a blank start.
  return verifyAppend(before, request, await projectRequest(path));
}
