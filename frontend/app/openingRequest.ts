import {ProjectRequestError, projectRequest, sameJson, type Project} from "./projectsApi";
import {UiError} from "./uiProblems";

export type Opening = {
  request_id: string;
  revision: number;
  first_scene: {scene_id: string; copy_action: boolean};
};

export function matchesOpening(before: Project, request: Opening, after: Project) {
  const outline = before.scene_outline;
  const script = after.screenplay;
  const source = outline?.scenes[0];
  const scene = script?.scenes[0];
  if (!outline || !source || !script || !scene || before.screenplay || before.id !== after.id
    || request.revision !== before.revision || after.revision !== before.revision + 1
    || script.id !== request.request_id || script.version !== 1 || script.source_revision !== before.revision
    || outline.scenes.length !== 1 || script.scenes.length !== 1 || source.id !== request.first_scene.scene_id
    || scene.source_scene_id !== source.id || scene.heading !== source.title
    || !sameJson(outline, after.scene_outline) || !sameJson(outline, script.source_outline)
    || !sameJson(before.screenplay_versions, after.screenplay_versions)
    || !sameJson(before.screenplay_selections, after.screenplay_selections)) return false;
  const [block] = scene.blocks;
  return request.first_scene.copy_action
    ? scene.blocks.length === 1 && block.kind === "action" && block.text === source.action && block.speaker === ""
    : scene.blocks.length === 0;
}

export async function startFirstScene(before: Project, request: Opening, inspect: boolean) {
  const path = "/" + before.id;
  let after: Project | undefined;
  if (!inspect) {
    try {
      after = await projectRequest(path + "/screenplay", "POST", request);
    } catch (error) {
      if (error instanceof ProjectRequestError && error.status < 500) throw error;
      // The transaction may have committed. Only read back, never replay.
    }
  }
  if (!after) {
    after = await projectRequest(path);
    if (after.id === before.id && after.revision === before.revision && !after.screenplay
      && sameJson(after.scene_outline, before.scene_outline)) return null;
  }
  if (!matchesOpening(before, request, after)) throw new UiError("", {code:"conflict"});
  return after;
}
