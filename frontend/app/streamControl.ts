import {request} from "./projectsApi";
import type {SceneTask} from "./SceneProgress";

const states = ["running","cancel_requested","cancelled","completed","failed","interrupted"] as const;
export type AssistantStatus = typeof states[number];

export async function operationStatus(task: SceneTask, stop = false): Promise<AssistantStatus> {
  const {projectId, sourceRevision, input:{request_id:id}} = task;
  if (sourceRevision === undefined) throw new Error("Missing assistant metadata");
  const path = `/${encodeURIComponent(projectId)}/operations/${encodeURIComponent(id)}`;
  const data = await request(stop ? path + "/cancel" : path, stop ? "POST" : "GET");
  if (!data || typeof data !== "object" || !("status" in data) || !("request_id" in data)
      || !("project_id" in data) || !("operation" in data) || !("source_revision" in data)
      || !("result_id" in data)) throw new Error("Missing assistant status");
  const status = states.find(state => state === data.status);
  const kind = task.tool === "feedback" ? "screenplay-reviews" : "screenplay-proposals";
  if (!status || data.project_id !== projectId || data.request_id !== id || data.operation !== kind ||
      data.source_revision !== sourceRevision || data.result_id !== (status === "completed" ? id : null))
    throw new Error("Invalid assistant status");
  return status;
}
