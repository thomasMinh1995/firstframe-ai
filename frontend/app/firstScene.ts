import {emptyScene} from "./sceneTypes";
import {ProjectRequestError, projectRequest, sameJson, type Project, type StoryDraft} from "./projectsApi";
import type {ProjectAutosave} from "./projectAutosave";
import {UiError} from "./uiProblems";

export function firstDraft(title: string): StoryDraft {
  return {
    title: title.trim() === "Dự án chưa đặt tên" ? "" : title,
    logline: "",
    sections: ["Beginning", "Middle", "Ending"].map(title => ({title, purpose: "", content: ""})),
  };
}

function conflict(): never {
  throw new UiError("", {code: "conflict"});
}

async function newOutline(project: Project) {
  const path = "/" + project.id;
  let next: Project;
  try {
    next = await projectRequest(path + "/scene-outline", "POST", {
      revision: project.revision, source_version_id: "current",
    });
  } catch (error) {
    if (error instanceof ProjectRequestError && error.status < 500) throw error;
    // The outline may already exist. Never replay the POST.
    next = await projectRequest(path);
  }
  const outline = next.scene_outline;
  if (next.id !== project.id || next.revision !== project.revision + 1 || next.screenplay
    || !outline || outline.scenes.length || outline.source.version_id !== "current"
    || outline.source.project_revision !== project.revision || !sameJson(next.draft, project.draft)
    || !sameJson(outline.source.draft, project.draft)
    || !sameJson(outline.source.context, project.author_context)
    || outline.source.response_language !== project.response_language) conflict();
  return next;
}

export async function saveFirstScene(autosave: ProjectAutosave, displayed: Project,
  accept: (project: Project) => void, create: boolean) {
  const saved = await autosave.flush();
  if (!saved || saved.id !== displayed.id || saved.screenplay
    || saved.scene_outline?.id !== displayed.scene_outline?.id
    || !sameJson(saved.draft, displayed.draft)) conflict();
  const draft = saved.scene_outline?.source.draft ?? saved.draft;
  const action = draft?.sections[0]?.content;
  if (!action?.trim() || saved.scene_outline?.scenes.length) conflict();
  if (!create) return;
  const next = saved.scene_outline ? saved : await newOutline(saved);
  if (autosave.getSnapshot().project !== saved) conflict();
  if (!saved.scene_outline) accept(next);
  const scene = {...emptyScene(), title: "", action};
  autosave.setProject({...next, scene_outline: {...next.scene_outline!, scenes: [scene]}});
  const confirmed = await autosave.flush();
  const outline = confirmed?.scene_outline;
  if (!outline || outline.id !== next.scene_outline?.id || outline.scenes.length !== 1
    || outline.scenes[0].id !== scene.id || outline.scenes[0].action !== action) conflict();
}
