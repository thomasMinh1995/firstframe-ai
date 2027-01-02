import {remember,recoveryEnabled} from "./recoveryTickets";
import {readStream, StreamProtocolError, type StreamOptions} from "./streamReader";
import { authenticatedFetch } from "./authRequest";
import type { GenerateResponse, StoryPlanSection } from "./apiClient";
import { progressCopy } from "./progressState";
import {isProvenanceMap} from './provenance';
import {UiError, apiProblem, type Problem} from "./uiProblems";
import {
  validChoice, validTarget, isWritingLanguage, type UiLanguage, type ResponseLanguage,
  type WritingTargets, type WritingLanguage,
} from "./language";
import { stagingLabels, type Scene, type SceneOutline, type SceneVersion, type SceneHandoff, type SceneProposal, type SceneSuggestionInput, type StagingIdea, type StagingUse, type SceneSketch, type ScreenplaySketch, type SketchAttempt } from "./sceneTypes";

import {unfinishedScriptScenes,type Screenplay, type ScreenplayVersion, type ScreenplayProposal, type ScriptScene, type SceneWritingInput, type ScreenplaySelection} from "./screenplayTypes";

import {reviewNoteSupported,reviewSourceMatches,type ScreenplayReview,type ReviewSource,type ReviewNote} from "./screenplayReviewTypes";

export type StoryDraft = { title: string; logline: string; sections: StoryPlanSection[] };
export type Feedback = GenerateResponse["evaluation"] & { artifact_id?: string };
export type AuthorContext = {
  idea: string; constraints: string[];
  clarifications: { question: string; answer: string; input_index: number | null }[];
  pending_questions: { question: string; input_index: number }[];
};
export type FeedbackSource = {
  project_id: string; artifact_id: string; revision: number; content_key: string;
  context: AuthorContext; draft: StoryDraft;
};
export type ClarificationVersion = {
  response_language: ResponseLanguage;
  id: string; created_at: string; idea: string; constraints: string[]; answers: string[];
  questions: string[];
};
export type DraftVersion = ClarificationVersion & {
  draft: StoryDraft; feedback: Feedback | null; feedback_source?: FeedbackSource | null;
};
const criticErrors = ["invalid_card", "invalid_decision", "invalid_quote", "unsafe_suggestion",
  "generated_language_mismatch", "invalid_schema", "timeout", "configuration", "rate_limited",
  "unavailable", "provider_error", "unknown"] as const;
export type PlanGeneration = {
  critic_error_code?: typeof criticErrors[number];
  target_language?: WritingLanguage;
  id: string; created_at: string; source_revision: number; source_content: string;
  context: AuthorContext; draft: StoryDraft; critic_status: "pending" | "failed" | "reviewed";
  applied_revision: number | null; feedback: Feedback | null; feedback_source: FeedbackSource | null;
};
export type Project = {
  import_version_id?: string;
  writing_targets?: WritingTargets;
  last_save_id?: string | null;
  last_save_revision?: number | null;
  response_language: ResponseLanguage;
  id: string; revision: number; updated_at: string; title: string; idea: string;
  constraints: string[]; analysis: (GenerateResponse["analysis"] & { artifact_id: string }) | null; answers: string[];
  draft: StoryDraft | null; feedback: Feedback | null; feedback_is_current: boolean;
  author_context?: AuthorContext; feedback_source?: FeedbackSource | null;
  versions: DraftVersion[];
  clarification_history: ClarificationVersion[];
  plan_generations?: PlanGeneration[]; applicable_plan_ids?: string[];
  screenplay_reviews?:ScreenplayReview[];current_screenplay_review_ids?:string[];
  screenplay_proposals?:ScreenplayProposal[];applicable_screenplay_proposal_ids?:string[];
  pending_screenplay_proposal_id?:string;pending_screenplay_previews?:Record<string,ScriptScene>;
  manual_warning_screenplay_ids?: string[];
  screenplay?: Screenplay | null; screenplay_versions?: ScreenplayVersion[]; screenplay_source_is_current?: boolean;
  screenplay_selections?:ScreenplaySelection[];screenplay_handoff?:ScreenplaySelection|null;
  scene_outline?: SceneOutline | null; scene_versions?: SceneVersion[];
  staging_proposals?: SceneProposal[];
  scene_sketches?: SceneSketch[]; selected_scene_sketches?: Record<string, string>; applicable_sketch_ids?: string[];
  screenplay_sketches?: ScreenplaySketch[]; selected_screenplay_sketches?: Record<string, string>; applicable_screenplay_sketch_ids?: string[];
  scene_proposals?: SceneProposal[]; applicable_scene_proposal_ids?: string[];
  pending_staging_use?: StagingUse; pending_staging_edits?: Record<string, string>;
  pending_scene_proposal_id?: string; pending_scene_previews?: Record<string, Scene[]>;
  scene_target_changed?: boolean; scene_source_is_current?: boolean; scene_handoff?: SceneHandoff | null;
};
export type ProjectSummary = Pick<Project, "id" | "title" | "updated_at">;
export const baseUrl = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";

export type ExcerptProgress = {completed_excerpts: number; total_excerpts: number};
export type ProgressEvent = Partial<ExcerptProgress> & {
  stage: string; status: "active" | "completed" | "failed";
};
export type PlanCheckpoint = {type: "checkpoint"; stage: "plan_checkpoint"; generation_id: string; project: Project};
export class ProjectLanguageSelectionRequired extends UiError {
  constructor(message: string) { super(message, {code: "response_language_required"}); }
}

export async function streamProjectOperation(
  project: Project, kind: "analyze" | "plan" | "review" | "scene-suggestions" | "scene-sketches" | "screenplay-sketches" | "screenplay-proposals" | "screenplay-reviews",
  onProgress: (event: ProgressEvent) => void, language: UiLanguage = "vi", input?: SceneWritingInput | SceneSuggestionInput | {request_id: string; scene_id: string; instructions: string},
  onCheckpoint?: (event: PlanCheckpoint) => void, proposalOnly = false, options: StreamOptions = {},
): Promise<Project> {
  const copy = progressCopy[language];
  let checkpoint: PlanCheckpoint | undefined;
  let counts: ExcerptProgress | undefined;
  const query = new URLSearchParams();
  if (kind === "plan" && onCheckpoint) query.set("checkpoints", "true");
  if (kind === "plan" && proposalOnly) query.set("proposal_only", "true");
  const assistant = kind === "screenplay-proposals" || kind === "screenplay-reviews";
  if (assistant && options.version === undefined && process.env.NEXT_PUBLIC_ASSISTANT_STREAM_V2 === "true") {
    options = {...options, version:2};
  }
  const scene_id = input && ("scene_id" in input ? input.scene_id : input.target_scene_id ?? undefined);
  const script_id = assistant || kind === "screenplay-sketches" ? project.screenplay?.id : undefined;
  const writing = kind === "screenplay-proposals" && input && "target_scene_id" in input && !("mode" in input) ? input : undefined;
  const scope = writing ? writing.scope ?? "scene" : undefined;
  if (options.version === 2) {
    const requestId = options.requestId ?? input?.request_id;
    if (!requestId?.trim() || (input && requestId !== input.request_id) || (assistant && (!scene_id || !script_id))
        || (kind === "screenplay-proposals" && !writing))
      throw new StreamProtocolError(copy.invalid);
    options = {...options, requestId};
    query.set("stream_version", "2");
    query.set("request_id", requestId);
    if (writing && options.onPreview) query.set("preview", "true");
  }
  const operation = kind === "analyze" ? "clarify" : kind;
  const url = `${baseUrl}/api/projects/${project.id}/${operation}/stream${query.size ? "?" + query : ""}`;
  const target = {operation, project_id:project.id, source_revision:project.revision, scene_id, script_id, scope,
    block_ids:writing?.block_ids};
  const finish = recoveryEnabled() && options.version===2 && options.requestId
    ? remember({...target, request_id:options.requestId}) : undefined;
  return readStream<Project>(signal => authenticatedFetch(url, {
    method:"POST", headers:{"Content-Type":"application/json"},
    body:JSON.stringify({revision:project.revision,...input}), signal,
  }), target, options, copy, sameJson, (event,v2) => {
    if (event.type === "checkpoint") {
      if (kind !== "plan" || !onCheckpoint || event.stage !== "plan_checkpoint" || typeof event.generation_id !== "string"
          || !isProject(event.project) || event.project.id !== project.id || event.project.revision !== project.revision + 1) throw new UiError(copy.invalid, {code:"invalid_provider_response"});
      const generation = event.project.plan_generations?.find(item => item.id === event.generation_id);
      const deferred = proposalOnly || v2;
      if (!generation || generation.source_revision !== project.revision || generation.critic_status !== "pending"
          || generation.feedback !== null || generation.feedback_source !== null
          || generation.applied_revision !== (project.draft || deferred ? null : event.project.revision)
          || !sameJson(event.project.draft, deferred ? project.draft : project.draft ?? generation.draft)
          || project.plan_generations?.some(item => item.id === generation.id)
          || !checkpointSourceMatches(generation, project)) throw new UiError(copy.invalid, {code:"invalid_provider_response"});
      const next = event as PlanCheckpoint;
      if (checkpoint) {
        if (!sameJson(checkpoint, next)) throw new UiError(copy.invalid, {code:"invalid_provider_response"});
      } else { checkpoint = next; onCheckpoint(next); }
    }
    if (event.type === "error") {
      if (event.code === "response_language_required" && typeof event.detail === "string") {
        throw new ProjectLanguageSelectionRequired(event.detail);
      }
      throw new UiError(typeof event.detail === "string" ? event.detail : copy.invalid, apiProblem(0, event));
    }
    if (event.type === "progress") {
      const progress: ProgressEvent = { stage: event.stage, status: event.status };
      const { completed_excerpts: doneCount, total_excerpts: total } = event;
      if (kind === "screenplay-reviews" && event.stage.startsWith("screenplay_review")
        && event.status !== "failed" && typeof total === "number" && Number.isSafeInteger(total) && total > 0
        && typeof doneCount === "number" && Number.isSafeInteger(doneCount) && doneCount >= 0 && doneCount <= total
        && (!counts || (total === counts.total_excerpts && doneCount >= counts.completed_excerpts))) {
        counts = {completed_excerpts: doneCount, total_excerpts: total};
        Object.assign(progress, counts);
      }
      onProgress(progress);
    }
    if (event.type === "result") {
      if (!isProject(event.project) || event.project.id !== project.id) throw new UiError(copy.invalid, {code:"invalid_provider_response"});
      if (v2) {
        if (event.project.revision < project.revision) throw new StreamProtocolError(copy.invalid);
        if (assistant) {
          const matches = (item: ScreenplayProposal | ScreenplayReview) => item.id === input?.request_id
            && item.target_scene_id === scene_id && item.source_screenplay.id === script_id && item.source_revision === project.revision;
          const found = writing ? event.project.screenplay_proposals?.some(item => matches(item)
            && (item.scope ?? "scene") === scope && sameJson(item.block_ids ?? [], writing.block_ids ?? []))
            : event.project.screenplay_reviews?.some(matches);
          if (!found) throw new StreamProtocolError(copy.invalid);
        }
      }
      const initial = checkpoint?.project.plan_generations?.find(item => item.id === checkpoint?.generation_id);
      if (checkpoint && (event.project.revision < checkpoint.project.revision
          || !event.project.plan_generations?.some(item => item.id === checkpoint!.generation_id
            && item.critic_status !== "pending"
            && item.target_language === initial?.target_language
            && item.source_content === initial?.source_content))) throw new UiError(copy.invalid, {code:"invalid_provider_response"});
      return event.project;
    }
  }).then(result=>{finish?.();return result},error=>{finish?.(options.signal?.reason==="settled"?undefined:error);throw error});
}

export function sameJson(a: unknown, b: unknown): boolean {
  const sorted = (_key: string, value: unknown) => isRecord(value) && !Array.isArray(value)
    ? Object.fromEntries(Object.entries(value).sort(([a], [b]) => a.localeCompare(b))) : value;
  return JSON.stringify(a, sorted) === JSON.stringify(b, sorted);
}

function checkpointSourceMatches(generation: PlanGeneration, project: Project): boolean {
  try {
    const source = JSON.parse(generation.source_content);
    if (!isRecord(source)) return false;
    if (project.writing_targets && generation.target_language !== project.writing_targets.project) return false;
    if (generation.target_language && project.response_language !== "auto" && generation.target_language !== project.response_language) return false;
    return source.idea === project.idea && (source.response_language ?? "auto") === project.response_language
      && sameJson(source.constraints, project.constraints) && sameJson(source.answers, project.answers)
      && sameJson(source.questions, project.analysis?.missing_information ?? [])
      && sameJson(source.draft, project.draft)
      && (!project.author_context || sameJson(generation.context, project.author_context));
  } catch { return false; }
}

export type WritingWarning = {
  confirmation: { revision: number; outline_id: string; outline_version: number;
    codes: ("scene_count_below_minimum" | "cut_point")[] };
  scene_count: number; minimum_scenes: number;
};

export function matchesOutline(project: Project, warning: WritingWarning) {
  const outline = project.scene_outline, c = warning.confirmation;
  return !!outline && !project.import_version_id && !outline.source.import_version_id && !project.scene_target_changed
    && project.revision === c.revision && outline.id === c.outline_id && outline.version === c.outline_version
    && outline.scenes.length === warning.scene_count;
}

function writingWarning(status: number, data: unknown): WritingWarning | undefined {
  if (status !== 422 || !isRecord(data) || data.code !== "manual_writing_warning" || !isRecord(data.params)) return;
  const {confirmation, scene_count, minimum_scenes} = data.params;
  if (!isRecord(confirmation) || !positive(scene_count) || !positive(minimum_scenes)) return;
  const {revision, outline_id, outline_version, codes} = confirmation;
  if (!Number.isSafeInteger(revision) || typeof revision !== "number" || revision < 0 ||
      !uuid(outline_id) || !positive(outline_version) || !Array.isArray(codes) ||
      !codes.length || codes.length !== new Set(codes).size ||
      !codes.every(code => code === "scene_count_below_minimum" || code === "cut_point") ||
      codes.includes("scene_count_below_minimum") !== (scene_count < minimum_scenes)) return;
  return {confirmation:{revision,outline_id,outline_version,codes},scene_count,minimum_scenes};
}

export class ProjectRequestError extends UiError {
  warning?: WritingWarning;
  constructor(message: string, public status: number, public detail?: unknown, problem: Problem = apiProblem(status, {detail})) {
    super(message, problem);
  }
}

export async function request(path: string, method = "GET", body?: unknown, signal?: AbortSignal): Promise<unknown> {
  let response: Response;
  try {
    const timeout = AbortSignal.timeout(45_000);
    response = await authenticatedFetch(`${baseUrl}/api/projects${path}`, {
      method, signal: signal ? AbortSignal.any([signal,timeout]) : timeout, headers: body === undefined ? undefined : { "Content-Type": "application/json" },
      body: body === undefined ? undefined : JSON.stringify(body), cache: "no-store",
    });
  } catch {
    throw new UiError("Không kết nối được backend. Bản đang sửa vẫn được giữ trên màn hình.", {code:"connection"});
  }
  const data: unknown = await response.json().catch(() => null);
  if (!response.ok) {
    const detail = isRecord(data) ? data.detail : undefined;
    const problem = apiProblem(response.status, data);
    if (problem.code === "conflict" && path.endsWith("/restore")) problem.code = "restore_conflict";
    const error = new ProjectRequestError(typeof detail === "string" ? detail
      : isRecord(detail) && typeof detail.message === "string" ? detail.message
      : response.status === 422 ? "Kiểm tra nội dung: tên và các phần không được trống hoặc vượt giới hạn."
        : "Không hoàn tất được thao tác. Bản đang sửa vẫn được giữ; hãy thử lại.", response.status, detail, problem);
    if (method === "POST" && path.endsWith("/screenplay")) error.warning = writingWarning(response.status, data);
    throw error;
  }
  return data;
}

export async function listProjects(): Promise<ProjectSummary[]> {
  const data = await request("");
  if (!Array.isArray(data) || !data.every(isSummary)) throw new Error("Danh sách dự án không hợp lệ.");
  return data;
}
export async function projectRequest(path: string, method = "GET", body?: unknown): Promise<Project> {
  const data = await request(path, method, body);
  if (!isProject(data)) throw new Error("Dự án trả về không hợp lệ. Nội dung đang sửa được giữ nguyên.");
  return data;
}
export async function screenplayIllustrations(projectId: string, sourceVersionId: string) {
  const query = new URLSearchParams({source_version_id: sourceVersionId});
  const data = await request(`/${encodeURIComponent(projectId)}/screenplay-illustrations?${query}`);
  if (!isRecord(data) || typeof data.revision !== 'number' || !Number.isInteger(data.revision) || data.revision < 0
    || data.source_version_id !== sourceVersionId || !isSketchIdMap(data.screenplay_sketch_ids)) {
    throw new Error('Danh sách ảnh của bản đọc không hợp lệ.');
  }
  return {revision: data.revision, ids: data.screenplay_sketch_ids};
}

export function sceneSketchUrl(projectId: string, sketchId: string, kind: "scene-sketches" | "screenplay-sketches" = "scene-sketches"): string {
  return `${baseUrl}/api/projects/${encodeURIComponent(projectId)}/${kind}/${encodeURIComponent(sketchId)}/image`;
}
export function editableProject(project: Project) {
  return { revision: project.revision, response_language: project.response_language,
    title: project.title, idea: project.idea,
    ...(project.pending_scene_proposal_id ? { scene_proposal_id: project.pending_scene_proposal_id } : {}),
    ...(project.pending_scene_previews && Object.keys(project.pending_scene_previews).length ? { scene_proposal_previews: project.pending_scene_previews } : {}),
    ...(project.pending_staging_use ? { staging_use: project.pending_staging_use } : {}),
    ...(project.pending_staging_edits && Object.keys(project.pending_staging_edits).length ? { staging_idea_edits: project.pending_staging_edits } : {}),
    ...(project.screenplay == null ? {} : {screenplay: {id:project.screenplay.id, version:project.screenplay.version, scenes:project.screenplay.scenes}}),
    ...(project.pending_screenplay_proposal_id?{screenplay_proposal_id:project.pending_screenplay_proposal_id}:{}),
    ...(project.pending_screenplay_previews&&Object.keys(project.pending_screenplay_previews).length?{screenplay_proposal_previews:project.pending_screenplay_previews}:{}),
    constraints: project.constraints, answers: project.answers, draft: project.draft,
    ...(project.scene_outline == null ? {} : { scene_outline: {
      id: project.scene_outline.id, version: project.scene_outline.version, scenes: project.scene_outline.scenes,
    } }) };
}

export function sameEditableContent(a: Project, b: Project): boolean {
  const { revision: _a, ...left } = editableProject(a);
  const { revision: _b, ...right } = editableProject(b);
  const previews = (project: Project) => (project.scene_proposals ?? [])
    .filter(p => p.preview_scenes != null).map(p => [p.id, p.preview_scenes]);
  const ideaEdits = (project: Project) => (project.staging_proposals ?? []).flatMap(p => (p.staging_ideas ?? [])
    .filter(i => i.preview_text !== null).map(i => [i.id, i.preview_text]));
  const ideaDecisions = (project: Project) => (project.staging_proposals ?? []).flatMap(p => (p.staging_ideas ?? [])
    .filter(i => i.status !== "available").map(i => [i.id, i.status, i.applied_text]));
  const imageDecisions = (p: Project) => [p.selected_scene_sketches ?? {},
    (p.scene_sketches ?? []).filter(s => s.status === "discarded").map(s => s.id),
    p.selected_screenplay_sketches ?? {}, (p.screenplay_sketches ?? []).filter(s => s.status === "discarded").map(s => s.id)];
  const scriptDecisions=(p:Project)=>(p.screenplay_proposals??[]).filter(x=>x.preview_scene!==null||['applied','discarded'].includes(x.status))
    .map(x=>[x.id,x.status==='applied'||x.status==='discarded'?x.status:null,x.preview_scene]);
  const reviewDecisions=(p:Project)=>(p.screenplay_reviews??[]).filter(r=>r.status==='discarded'||r.notes.some(n=>n.assessment!==null)).map(r=>[r.id,r.status==='discarded',r.notes.map(n=>[n.id,n.assessment])]);
  const selections=(p:Project)=>(p.screenplay_selections??[]).map(s=>s.id);
  const questions=(p:Project)=>p.analysis?.missing_information??[];
  return JSON.stringify([questions(a),selections(a),reviewDecisions(a),scriptDecisions(a),left, previews(a), ideaEdits(a), ideaDecisions(a), imageDecisions(a)])
    === JSON.stringify([questions(b),selections(b),reviewDecisions(b),scriptDecisions(b),right, previews(b), ideaEdits(b), ideaDecisions(b), imageDecisions(b)]);
}

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null;
}
function strings(value: unknown): value is string[] {
  return Array.isArray(value) && value.every((item) => typeof item === "string");
}
function isAuthorContext(value: unknown): value is AuthorContext {
  const index = (v: unknown) => typeof v === "number" && Number.isInteger(v) && v >= 0;
  return isRecord(value) && typeof value.idea === "string" && strings(value.constraints)
    && Array.isArray(value.clarifications) && value.clarifications.every(item => isRecord(item)
      && typeof item.question === "string" && typeof item.answer === "string"
      && (item.input_index === null || index(item.input_index)))
    && Array.isArray(value.pending_questions) && value.pending_questions.every(item => isRecord(item)
      && typeof item.question === "string" && index(item.input_index));
}
function isFeedbackSource(value: unknown): value is FeedbackSource | null | undefined {
  return value == null || (isRecord(value) && typeof value.project_id === "string"
    && typeof value.artifact_id === "string" && typeof value.content_key === "string"
    && typeof value.revision === "number" && Number.isInteger(value.revision) && value.revision >= 0
    && isAuthorContext(value.context) && isDraft(value.draft));
}
function isSummary(value: unknown): value is ProjectSummary & Record<string, unknown> {
  return isRecord(value) && typeof value.id === "string" && typeof value.title === "string"
    && typeof value.updated_at === "string";
}
export function isDraft(value: unknown): value is StoryDraft {
  return isRecord(value) && typeof value.title === "string" && typeof value.logline === "string"
    && Array.isArray(value.sections) && value.sections.every((section) => isRecord(section)
      && typeof section.title === "string" && typeof section.purpose === "string"
      && typeof section.content === "string");
}
export function isFeedback(value: unknown): value is Feedback {
  return isRecord(value) && validTarget(value.target_language) && (value.passed === null || typeof value.passed === "boolean")
    && (value.artifact_id === undefined || typeof value.artifact_id === "string")
    && isRecord(value.rubric_scores)
    && Object.values(value.rubric_scores).every((score) => typeof score === "number")
    && Array.isArray(value.findings) && value.findings.every((finding) => isRecord(finding)
      && typeof finding.criterion_id === "string" && typeof finding.message === "string"
      && typeof finding.severity === "string");
}
export function isProject(value: unknown): value is Project {
  if (!isSummary(value) || !isRecord(value)) return false;
  const analysis = value.analysis;
  if (value.import_version_id !== undefined && !uuid(value.import_version_id)) return false;
  const imported=value.import_version_id;
  const targets = value.writing_targets;
  return validChoice(value.response_language)
    && (targets === undefined || (isRecord(targets) && ["project", "outline", "screenplay"]
      .every(key => targets[key] === null || (isWritingLanguage(targets[key])
        && (value.response_language === "auto" || value.response_language === targets[key])))))
    && Number.isInteger(value.revision) && typeof value.idea === "string"
    && strings(value.constraints) && strings(value.answers)
    && (analysis === null || (isRecord(analysis) && validTarget(analysis.target_language) && typeof analysis.artifact_id === "string" && typeof analysis.summary === "string"
      && strings(analysis.missing_information) && (analysis.ai_suggestions === undefined || strings(analysis.ai_suggestions)) && Array.isArray(analysis.notes)))
    && (value.draft === null || isDraft(value.draft))
    && (value.feedback === null || isFeedback(value.feedback))
    && (value.author_context === undefined || isAuthorContext(value.author_context))
    && isFeedbackSource(value.feedback_source)
    && (value.plan_generations === undefined || (Array.isArray(value.plan_generations)
      && value.plan_generations.every(isPlanGeneration)))
    && (value.applicable_plan_ids === undefined || strings(value.applicable_plan_ids))
    && (value.scene_proposals === undefined || (Array.isArray(value.scene_proposals) && value.scene_proposals.every(isSceneProposal)))
    && (value.staging_proposals === undefined || (Array.isArray(value.staging_proposals) && value.staging_proposals.every(p => isSceneProposal(p) && p.mode === "staging")))
    && (value.scene_sketches === undefined || (Array.isArray(value.scene_sketches) && value.scene_sketches.length <= 20 && value.scene_sketches.every(isSketch)))
    && (value.selected_scene_sketches === undefined || (isRecord(value.selected_scene_sketches)
      && Object.entries(value.selected_scene_sketches).every(([k,v]) => uuid(k) && uuid(v))))
    && (value.applicable_sketch_ids === undefined || (Array.isArray(value.applicable_sketch_ids) && value.applicable_sketch_ids.every(uuid)))
    && (value.screenplay_sketches === undefined || (Array.isArray(value.screenplay_sketches)
      && value.screenplay_sketches.length <= 20 && value.screenplay_sketches.every(isScreenplaySketch)))
    && (value.selected_screenplay_sketches === undefined || isSketchIdMap(value.selected_screenplay_sketches))
    && (value.applicable_screenplay_sketch_ids === undefined || (Array.isArray(value.applicable_screenplay_sketch_ids)
      && value.applicable_screenplay_sketch_ids.every(uuid)))
    && (value.applicable_scene_proposal_ids === undefined || strings(value.applicable_scene_proposal_ids))
    && (value.screenplay_reviews===undefined||(Array.isArray(value.screenplay_reviews)&&value.screenplay_reviews.length<=100&&value.screenplay_reviews.every(isScreenplayReview)))
    && (value.current_screenplay_review_ids===undefined||(Array.isArray(value.current_screenplay_review_ids)&&value.current_screenplay_review_ids.every(uuid)))
    && (value.screenplay_proposals===undefined||(Array.isArray(value.screenplay_proposals)&&value.screenplay_proposals.length<=100&&value.screenplay_proposals.every(isScreenplayProposal)))
    && (value.applicable_screenplay_proposal_ids===undefined||(Array.isArray(value.applicable_screenplay_proposal_ids)&&value.applicable_screenplay_proposal_ids.every(uuid)))
    && (value.screenplay == null || isScreenplay(value.screenplay,imported))
    && (value.manual_warning_screenplay_ids === undefined ||
      (Array.isArray(value.manual_warning_screenplay_ids) && value.manual_warning_screenplay_ids.every(uuid)))
    && (value.screenplay_versions === undefined || (Array.isArray(value.screenplay_versions) && value.screenplay_versions.every(v=>isRecord(v)&&uuid(v.id)&&typeof v.created_at==="string"&&isScreenplay(v.screenplay,imported))))
    && (value.screenplay_source_is_current === undefined || typeof value.screenplay_source_is_current === "boolean")
    && (value.screenplay_selections===undefined||(Array.isArray(value.screenplay_selections)&&value.screenplay_selections.length<=100
      &&value.screenplay_selections.every(s=>isScreenplaySelection(s,imported))&&new Set(value.screenplay_selections.map(s=>s.id)).size===value.screenplay_selections.length))
    && (value.screenplay_handoff===undefined||((value.screenplay_handoff===null||isScreenplaySelection(value.screenplay_handoff,imported))
      &&JSON.stringify(value.screenplay_handoff)===JSON.stringify(Array.isArray(value.screenplay_selections)?value.screenplay_selections.at(-1)??null:null)))
    && (value.scene_outline == null || isSceneOutline(value.scene_outline,imported))
    && (value.scene_versions === undefined || (Array.isArray(value.scene_versions)
      && value.scene_versions.every(v => isRecord(v) && typeof v.id === "string"
        && typeof v.created_at === "string" && isSceneOutline(v.outline,imported))))
    && (value.scene_source_is_current === undefined || typeof value.scene_source_is_current === "boolean")
    && (value.scene_handoff == null || isSceneHandoff(value.scene_handoff,value.scene_outline))
    && typeof value.feedback_is_current === "boolean" && Array.isArray(value.versions)
    && value.versions.every((version) => isClarificationVersion(version) && isRecord(version)
      && isDraft(version.draft) && (version.feedback === null || isFeedback(version.feedback))
      && isFeedbackSource(version.feedback_source))
    && Array.isArray(value.clarification_history)
    && value.clarification_history.every(isClarificationVersion);
}
const uuid = (v: unknown): v is string => typeof v === "string"
  && /^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/.test(v);
const positive = (v: unknown): v is number => typeof v === "number" && Number.isInteger(v) && v >= 1;
function isScene(v: unknown): v is Scene {
  return isRecord(v) && uuid(v.id)
    && ["title", "action", "location", "time", "characters", "goal", "purpose", "viewer_intent", "keep_or_avoid"]
      .every(k => typeof v[k] === "string") && isRecord(v.staging_choices)
    && Object.entries(v.staging_choices).every(([key, text]) => Object.hasOwn(stagingLabels, key) && typeof text === "string");
}
function isScenes(v: unknown, limit=60): v is Scene[] {
  return Array.isArray(v) && v.length <= limit && v.every(isScene) && new Set(v.map(s => s.id)).size === v.length;
}
function isSceneOutline(v: unknown, imported?:unknown): v is SceneOutline {
  if (!isRecord(v) || !isRecord(v.source)) return false;
  const version=v.source.import_schema_version;
  if (version!==undefined && (version!==2 || !uuid(imported) || v.source.import_version_id!==imported)) return false;
  return uuid(v.id) && positive(v.version) && isScenes(v.scenes,version===2?300:60)
    && isProvenanceMap(v.provenance) && isProvenanceMap(v.source.draft_provenance)
    && (v.source.import_version_id === undefined || uuid(v.source.import_version_id))
    && uuid(v.source.id) && Number.isInteger(v.source.project_revision) && Number(v.source.project_revision) >= 0
    && typeof v.source.version_id === "string" && isDraft(v.source.draft) && isAuthorContext(v.source.context)
    && validChoice(v.source.response_language);
}
function isSceneProposal(v: unknown): v is SceneProposal {
  return isRecord(v) && validTarget(v.target_language) && uuid(v.id) && typeof v.created_at === "string"
    && Number.isInteger(v.source_revision) && Number(v.source_revision) >= 0 && typeof v.source_content === "string"
    && isSceneOutline(v.source_outline) && ["list", "append", "develop", "staging"].includes(String(v.mode))
    && (v.target_scene_id === null || uuid(v.target_scene_id)) && typeof v.instructions === "string"
    && ["pending", "ready", "failed", "applied", "discarded"].includes(String(v.status)) && isScenes(v.scenes)
    && (v.staging_ideas === undefined || (Array.isArray(v.staging_ideas) && v.staging_ideas.length <= 6 && v.staging_ideas.every(isStagingIdea)))
    && (v.staging_sources === undefined || (Array.isArray(v.staging_sources) && v.staging_sources.every(s => isRecord(s)
      && typeof s.id === "string" && typeof s.label === "string" && typeof s.text === "string")))
    && (v.staging_question === undefined || typeof v.staging_question === "string")
    && (v.preview_scenes == null || isScenes(v.preview_scenes))
    && isRecord(v.transitions) && Object.values(v.transitions).every(t => typeof t === "string")
    && (v.provider === null || typeof v.provider === "string") && (v.model === null || typeof v.model === "string")
    && isRecord(v.parameters) && typeof v.prompt_version === "string" && (v.error === null || typeof v.error === "string")
    && (v.applied_revision === null || positive(v.applied_revision));
}
function isStagingIdea(v: unknown): v is StagingIdea {
  return isRecord(v) && uuid(v.id) && typeof v.field === "string" && Object.hasOwn(stagingLabels, v.field)
    && Array.isArray(v.evidence) && v.evidence.length >= 1 && v.evidence.length <= 3
    && v.evidence.every(e => isRecord(e) && typeof e.source_id === "string" && typeof e.quote === "string" && !!e.quote.trim())
    && ["reason", "suggestion", "purpose"].every(k => typeof v[k] === "string" && !!v[k].trim())
    && ["available", "applied", "discarded"].includes(String(v.status))
    && (v.preview_text === null || typeof v.preview_text === "string")
    && (v.applied_text === null || typeof v.applied_text === "string")
    && (v.applied_revision === null || positive(v.applied_revision));
}
function isSceneHandoff(v: unknown, outline?:SceneOutline|null): v is SceneHandoff {
  const feature=outline?.source.import_schema_version===2;
  return isRecord(v) && uuid(v.outline_id) && uuid(v.source_id) && positive(v.version)
    && Number.isInteger(v.project_revision) && Number(v.project_revision) >= 0 && isScenes(v.scenes,feature?300:60)
    && (!feature || (v.outline_id===outline.id && v.source_id===outline.source.id
      && v.scenes.length===outline.scenes.length && v.scenes.every((scene,i)=>scene.id===outline.scenes[i].id)));
}
function isSketchAttempt(v: unknown): v is SketchAttempt & Record<string, unknown> {
  return isRecord(v) && uuid(v.id) && typeof v.created_at === "string"
    && ["instructions", "prompt", "prompt_version", "provider", "model"].every(k => typeof v[k] === "string")
    && isRecord(v.parameters) && ["pending", "ready", "failed", "discarded"].includes(String(v.status))
    && (v.asset_id === null || uuid(v.asset_id)) && (v.error === null || typeof v.error === "string")
    && (v.duration_seconds === null || (typeof v.duration_seconds === "number" && Number.isFinite(v.duration_seconds) && v.duration_seconds >= 0));
}
function isSketch(v: unknown): v is SceneSketch {
  return isSketchAttempt(v) && uuid(v.scene_id) && Number.isInteger(v.source_revision)
    && Number(v.source_revision) >= 0 && typeof v.source_content === "string" && isSceneOutline(v.source_outline);
}
function isScreenplaySketch(v: unknown): v is ScreenplaySketch {
  if (!isSketchAttempt(v) || !isRecord(v.source)) return false;
  const source = v.source;
  return Number.isInteger(source.source_revision) && Number(source.source_revision) >= 0
    && uuid(source.target_scene_id) && isScreenplay(source.source_screenplay)
    && source.source_screenplay.scenes.some(scene => scene.id === source.target_scene_id);
}
function isPlanGeneration(value: unknown): value is PlanGeneration {
  return isRecord(value) && validTarget(value.target_language) && typeof value.id === "string" && typeof value.created_at === "string"
    && typeof value.source_revision === "number" && Number.isInteger(value.source_revision) && value.source_revision >= 0
    && typeof value.source_content === "string" && isAuthorContext(value.context) && isDraft(value.draft)
    && (value.critic_status === "pending" || value.critic_status === "failed" || value.critic_status === "reviewed")
    && (value.critic_error_code === undefined || (value.critic_status === "failed"
      && criticErrors.some(code => code === value.critic_error_code)))
    && (value.applied_revision === null || (typeof value.applied_revision === "number"
      && Number.isInteger(value.applied_revision) && value.applied_revision >= 0))
    && (value.feedback === null || (isFeedback(value.feedback) && value.feedback.target_language === value.target_language)) && isFeedbackSource(value.feedback_source);
}
function isClarificationVersion(value: unknown): value is ClarificationVersion & Record<string, unknown> {
  return isRecord(value) && typeof value.id === "string" && typeof value.created_at === "string"
    && (value.response_language === undefined || validChoice(value.response_language))
    && typeof value.idea === "string" && strings(value.constraints) && strings(value.questions)
    && strings(value.answers);
}

function isScriptScene(v:unknown,limit=200):v is ScriptScene {
  if(!isRecord(v)||!uuid(v.id)||!uuid(v.source_scene_id)||typeof v.heading!=="string"||Array.from(v.heading).length>500
    ||!Array.isArray(v.blocks)||v.blocks.length>limit)return false;
  return v.blocks.every(b=>isRecord(b)&&uuid(b.id)&&['action','dialogue'].includes(String(b.kind))
    &&typeof b.text==='string'&&Array.from(b.text).length<=10000&&typeof b.speaker==='string'&&Array.from(b.speaker).length<=200)
    &&new Set([v.id,...v.blocks.map(b=>b.id)]).size===v.blocks.length+1
    &&Array.from(v.heading).length+v.blocks.reduce((n,b)=>n+Array.from(b.text).length+Array.from(b.speaker).length,0)<=200000;
}
function isScreenplay(v: unknown,imported?:unknown): v is Screenplay {
  if(!isRecord(v)||!validTarget(v.writing_language)||!isProvenanceMap(v.provenance)||!uuid(v.id)||!positive(v.version)||!Number.isInteger(v.source_revision)||Number(v.source_revision)<0
    ||!isSceneOutline(v.source_outline,imported)||!Array.isArray(v.scenes)||!v.scenes.length)return false;
  const feature=v.source_outline.source.import_schema_version===2;
  if(v.scenes.length>(feature?300:60)||!v.scenes.every((s):s is ScriptScene=>isScriptScene(s,feature?500:200)))return false;
  const scenes=v.scenes,outline=v.source_outline;
  const ids=scenes.flatMap(s=>[s.id,...s.blocks.map(b=>b.id)]);
  return scenes.length===outline.scenes.length&&scenes.every((s,i)=>s.source_scene_id===outline.scenes[i].id)
    &&new Set(ids).size===ids.length&&scenes.reduce((n,s)=>n+s.blocks.length,0)<=(feature?10000:1000)
    &&scenes.reduce((n,s)=>n+Array.from(s.heading).length+s.blocks.reduce((n,b)=>n+Array.from(b.text).length+Array.from(b.speaker).length,0),0)<=(feature?600000:200000);
}
function isScreenplayProposal(v:unknown):v is ScreenplayProposal {
  if(!isRecord(v)||!validTarget(v.target_language)||!uuid(v.id)||typeof v.created_at!=='string'||!Number.isInteger(v.source_revision)||Number(v.source_revision)<0
    ||typeof v.source_content!=='string'||!isScreenplay(v.source_screenplay)||(v.source_outline!==null&&!isSceneOutline(v.source_outline))
    ||!uuid(v.target_scene_id)||typeof v.instructions!=='string'||!['pending','ready','failed','applied','discarded'].includes(String(v.status))
    ||typeof v.prompt_version!=='string'||!isRecord(v.parameters)||(v.provider!==null&&typeof v.provider!=='string')
    ||(v.model!==null&&typeof v.model!=='string')||(v.error!==null&&typeof v.error!=='string')
    ||(v.applied_revision!==null&&(!Number.isInteger(v.applied_revision)||Number(v.applied_revision)<0)))return false;
  const target=v.source_screenplay.scenes.find(s=>s.id===v.target_scene_id);
  const scope=v.scope??'scene', ids=v.block_ids??[];
  if(!['scene','blocks'].includes(String(scope))||!Array.isArray(ids)||!ids.every(uuid)||new Set(ids).size!==ids.length
    ||(scope==='blocks'&&(!ids.length||!target||!ids.every(id=>target.blocks.some(b=>b.id===id))))||(scope==='scene'&&ids.length))return false;
  if(v.dialogue_only!==undefined&&typeof v.dialogue_only!=='boolean')return false;
  if(v.dialogue_only&&(scope!=='blocks'||!ids.every(id=>target?.blocks.some(b=>b.id===id&&b.kind==='dialogue'))))return false;
  if(v.undone_revision!==undefined&&v.undone_revision!==null&&!positive(v.undone_revision))return false;
  if(v.applied_scene!==undefined&&v.applied_scene!==null&&(!isScriptScene(v.applied_scene)||v.applied_scene.id!==target?.id||v.applied_scene.source_scene_id!==target?.source_scene_id))return false;
  if((v.review_id!=null&&!uuid(v.review_id))||(v.note_id!=null&&!uuid(v.note_id))||!!v.review_id!==!!v.note_id)return false;
  if(scope==='blocks'&&target&&![v.scene,v.preview_scene].every(value=>{
    if(value===null)return true;if(!isScriptScene(value))return false;
    return value.heading===target.heading&&JSON.stringify(value.blocks.map(b=>b.id))===JSON.stringify(target.blocks.map(b=>b.id))
      &&value.blocks.every((b,i)=>ids.includes(b.id)
        ? !v.dialogue_only||(b.kind===target.blocks[i].kind&&b.speaker===target.blocks[i].speaker)
        : JSON.stringify([b.id,b.kind,b.text,b.speaker])===JSON.stringify([target.blocks[i].id,target.blocks[i].kind,target.blocks[i].text,target.blocks[i].speaker]));
  }))return false;
  return !!target&&[v.scene,v.preview_scene].every(s=>s===null||(isScriptScene(s)&&s.id===target.id&&s.source_scene_id===target.source_scene_id))
    &&(!['ready','applied'].includes(String(v.status))||v.scene!==null);
}

function isSketchIdMap(value: unknown): value is Record<string,string> {
  return isRecord(value) && !Array.isArray(value) && Object.entries(value).every(([scene, id]) => uuid(scene) && uuid(id));
}

function isScreenplaySelection(v:unknown,imported?:unknown):v is ScreenplaySelection {
  if (!isRecord(v)||!validTarget(v.document_language)||!uuid(v.id)||typeof v.created_at!=='string'||!Number.isInteger(v.source_revision)||Number(v.source_revision)<0
    ||(v.source_version_id!=='current'&&!uuid(v.source_version_id))||!isScreenplay(v.screenplay,imported)||unfinishedScriptScenes(v.screenplay).length) return false;
  const {screenplay, screenplay_sketch_ids: ids}=v;
  return ids===undefined || (isSketchIdMap(ids) && Object.keys(ids).every(id=>screenplay.scenes.some(scene=>scene.id===id)));
}

function isScreenplayReview(v:unknown):v is ScreenplayReview {
  if(!isRecord(v)||!validTarget(v.target_language)||!uuid(v.id)||typeof v.created_at!=='string'||!Number.isInteger(v.source_revision)||Number(v.source_revision)<0
    ||typeof v.source_content!=='string'||!isScreenplay(v.source_screenplay)||(v.source_outline!==null&&!isSceneOutline(v.source_outline))
    ||!uuid(v.target_scene_id)||!v.source_screenplay.scenes.some(s=>s.id===v.target_scene_id)||typeof v.instructions!=='string'
    ||!['pending','ready','failed','discarded'].includes(String(v.status))||typeof v.question!=='string'||typeof v.prompt_version!=='string'
    ||!isRecord(v.parameters)||(v.provider!==null&&typeof v.provider!=='string')||(v.model!==null&&typeof v.model!=='string')
    ||(v.error!==null&&typeof v.error!=='string')||!Array.isArray(v.sources)||v.sources.length>1500||!Array.isArray(v.notes)||v.notes.length>6)return false;
  const script=v.source_screenplay;
  const legacy = v.prompt_version !== 'screenplay-review-v5-provenance'
    && v.sources.every(s=>isRecord(s)&&s.provenance==null);
  if(!v.sources.every(s=>isRecord(s)&&typeof s.id==='string'&&typeof s.label==='string'&&typeof s.text==='string'
    &&['screenplay','author_choice','context'].includes(String(s.category))&&['text','speaker','heading','choice','context'].includes(String(s.field))
    &&(s.scene_id===null||uuid(s.scene_id))&&(s.block_id===null||uuid(s.block_id))&&reviewSourceMatches(script,s as ReviewSource,legacy))
    ||new Set(v.sources.map(s=>s.id)).size!==v.sources.length)return false;
  return v.notes.every(n=>isRecord(n)&&uuid(n.id)&&['intent_mismatch','craft','uncertain'].includes(String(n.kind))
    &&typeof n.observation==='string'&&!!n.observation.trim()&&Array.from(n.observation).length<=2000
    &&typeof n.impact==='string'&&!!n.impact.trim()&&Array.from(n.impact).length<=2000
    &&typeof n.suggestion==='string'&&Array.from(n.suggestion).length<=2000
    &&(n.assessment===null||['helpful','misleading','uncertain','dismissed'].includes(String(n.assessment)))
    &&Array.isArray(n.evidence)&&n.evidence.length>=1&&n.evidence.length<=4&&n.evidence.every(e=>isRecord(e)&&typeof e.source_id==='string'
      &&typeof e.quote==='string'&&!!e.quote.trim()&&Array.from(e.quote).length<=1000)
    &&reviewNoteSupported(v as ScreenplayReview,n as ReviewNote,legacy))&&new Set(v.notes.map(n=>n.id)).size===v.notes.length;
}
