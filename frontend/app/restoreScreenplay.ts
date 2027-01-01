import {ProjectRequestError, projectRequest, sameJson, type Project} from "./projectsApi";
import {UiError} from "./uiProblems";

export function matchesRestore(before: Project, versionId: string, after: Project) {
  const versions = before.screenplay_versions ?? [];
  const source = versions.find(v => v.id === versionId)?.screenplay;
  const highest = versions.reduce((n,v) => Math.max(n,v.screenplay.version), before.screenplay?.version ?? 0);
  return !!source && before.id === after.id && after.revision === before.revision + 1
    && sameJson(after.screenplay, {...source,version:highest+1})
    && sameJson(after.scene_outline, before.scene_outline) && sameJson(after.draft, before.draft)
    && sameJson(after.screenplay_selections, before.screenplay_selections)
    && after.screenplay_versions?.some(v => v.id === versionId && sameJson(v.screenplay,source)) === true;
}

export async function restoreScreenplay(project: Project, versionId: string) {
  const path = "/" + project.id;
  try {
    return await projectRequest(path + "/screenplay-versions/" + versionId + "/restore", "POST", {
      revision: project.revision,
    });
  } catch (error) {
    if (error instanceof ProjectRequestError && error.status < 500) throw error;
    // The POST may have committed. Never replay it with a newer revision.
    const saved = await projectRequest(path).catch(() => null);
    if (saved && matchesRestore(project,versionId,saved)) return saved;
    throw new UiError("",{code:"restore_unconfirmed"});
  }
}
