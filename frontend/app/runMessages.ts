import type {DraftRun} from "./draftRunsApi";
import type {UiLanguage} from "./language";
import {systemMessage} from "./systemMessage";
import {apiProblem, evidenceLabel, evidenceMessage, problemText} from "./uiProblems";
import type {Candidate} from "./draftRunsApi";

export function runEvidence(run: DraftRun|null, saved: Candidate|null, language: UiLanguage) {
  if (!run || !saved || saved.project.id !== run.project_id || saved.revision !== run.candidate_revision) return "";
  const labels: string[] = [];
  for (const item of run.workflow_items ?? []) {
    const result = item.result;
    if (item.status !== "completed" || !result || result.kind !== item.kind || result.candidate_revision > saved.revision
        || item.evidence_warning !== "writing_evidence_uncertain") continue;
    if (item.kind === "write") {
      const index = saved.project.screenplay?.scenes.findIndex(s=>s.id===item.scene_id) ?? -1;
      if (index >= 0 && result.id === item.scene_id) labels.push(evidenceLabel("screenplay_generation",language,index+1));
    } else if (item.kind === "plan" && result.id === null && saved.project.draft) labels.push(evidenceLabel("planning",language));
    else if (item.kind === "analysis" && result.id === saved.project.analysis?.artifact_id) labels.push(evidenceLabel("reasoning",language));
    else if (item.kind === "outline" && result.id === saved.project.scene_outline?.id) labels.push(evidenceLabel("scene_generation",language));
  }
  return labels.length ? evidenceMessage([...new Set(labels)],language) : "";
}

const reasons = {
  pending_turn: "Read and approve the saved middle section before outlining.",
  outline_rejected: "The saved story plan is available. To try again, end this run and start another.",
  call_limit: "This run has reached the limit for requests to Firstframe. Your saved work is still available.",
  adopted: "This draft has already been accepted into the workspace.",
  cancelled: "A stop was requested for this run.",
  not_resumable: "This run cannot resume in its current state.",
  provider_unavailable: "Firstframe settings are unavailable. Your saved work is still here.",
  configuration_changed: "The model or prompt configuration changed. Start a new run. Earlier results are still available.",
  unknown_result: "The outcome of the request to Firstframe is unknown. It will not be sent again. Keep the draft, or cancel and start a new run.",
  candidate_edited: "You edited the draft. Read or accept it, or start a new run to write from another source.",
};

export function repairStopped(run: DraftRun) {
  return ["repair_unchanged", "repair_rejected", "repair_refused"].includes(run.continue_block_reason ?? "");
}

const turnReasons = {
  missing: ["Phần thân chưa có chuyển biến.", "The turning point is missing."],
  repeated: ["Chuyển biến lặp lại lựa chọn trước đó.", "The turning point repeats the previous choice."],
  closing_quote: ["Chuyển biến chứa lời thoại cuối.", "The turning point includes the closing line."],
  reserved_cut: ["Chuyển biến trùng với điểm cắt đã chọn.", "The turning point overlaps the chosen cut."],
  outside_source: ["Phần thân chưa khớp với nguồn.", "The middle does not match the source."],
  unverified: ["Chưa xác minh được chuyển biến.", "We could not verify the turning point."],
  too_long: ["Phần thân quá dài.", "The middle is too long."],
} satisfies Record<NonNullable<DraftRun["pending_turn_reason"]>, [string, string]>;

export function continueMessage(run: DraftRun | null, language: UiLanguage, original: string) {
  const reason = run?.pending_turn_reason;
  if (run?.continue_block_reason === "pending_turn" && typeof reason === "string" && Object.hasOwn(turnReasons, reason)) {
    return language === "vi"
      ? turnReasons[reason][0] + " Đọc và duyệt phần thân trước khi lập dàn cảnh."
      : turnReasons[reason][1] + " " + reasons.pending_turn;
  }
  if (run && repairStopped(run)) {
    const refused = run.continue_block_reason === "repair_refused";
    const repeated = run.continue_block_reason === "repair_unchanged";
    const saved = run.completed_scenes;
    const count = saved + "/" + run.total_scenes;
    if (language === "vi") {
      const why = refused ? "Dịch vụ từ chối lượt sửa duy nhất của cảnh này."
        : repeated ? "Bản sửa lặp lại nội dung cũ." : "Cảnh đã sửa vẫn chưa đạt yêu cầu.";
      const next = saved ? "Bạn có thể đọc và nhận bản nháp để tự viết tiếp." : "Hãy kiểm tra dàn cảnh trước khi tạo lượt mới.";
      return "Đã lưu " + count + " cảnh. " + why + " " + next;
    }
    const why = refused ? "The service declined the only revision allowed for this scene."
      : repeated ? "The revision repeated the same content." : "The revised scene still needs work.";
    const next = saved ? "Read and accept the draft to finish writing it yourself." : "Check the outline before starting a new run.";
    return "Saved " + count + " scenes. " + why + " " + next;
  }
  if (run?.continue_block_reason === "author_intent_conflict") {
    return language === "vi" ? "Đọc phần đã lưu. Muốn tạo lượt mới, hãy kết thúc lượt này trước."
      : "Read the saved work. End this run before starting a new one.";
  }
  if (run?.continue_block_reason === "generated_language_mismatch") {
    return language === "vi"
      ? "Để thử lại, hãy kết thúc lượt này, kiểm tra ngôn ngữ sáng tác rồi bắt đầu lượt mới."
      : "To try again, end this run, check the writing language and start a new run.";
  }
  if (language === "vi") return systemMessage(original);
  const code = run?.continue_block_reason;
  return code && Object.hasOwn(reasons, code) ? reasons[code as keyof typeof reasons]
    : "Check progress before continuing. Your saved work is still available.";
}

export function runFailure(run: DraftRun, language: UiLanguage, review = false) {
  const message = failureText(run, language, review);
  const code = run.workflow_items?.find(item => item.kind === "plan_review" && item.status === "warning")?.error_code;
  if (!review || (code !== "unsafe_suggestion" && code !== "generated_language_mismatch")) return message;
  const plan = problemText({code, planReview:true}, language);
  const scenes = run.workflow_items?.find(item => item.kind === "review" && item.status === "warning");
  if (!scenes || !message) return plan;
  const index = scenes.children?.findIndex(item => item.status === "warning") ?? -1;
  const label = language === "vi" ? "Góp ý cảnh" : "Scene feedback";
  return plan + "\n" + label + (index < 0 ? "" : " " + (index + 1)) + " · " + message;
}

function failureText(run: DraftRun, language: UiLanguage, review: boolean) {
  if (!review && run.error_code === "author_intent_conflict") {
    return problemText(apiProblem(502,{code:run.error_code,params:run.error_params}),language);
  }
  if ((review ? run.review_error_code : run.error_code) === "generated_language_mismatch") {
    if (review) return language === "vi"
      ? "Góp ý sai ngôn ngữ sáng tác. Bạn vẫn đọc được bản đã lưu."
      : "The review used the wrong writing language. You can still read the saved draft.";
    const failed = run.workflow_items?.filter(i => i.kind === "write")
      .findIndex(i => i.error_code === "generated_language_mismatch") ?? -1;
    const label = failed >= 0 ? (language === "vi" ? "Cảnh " : "Scene ") + (failed + 1) + " · " : "";
    return label + (language === "vi"
      ? "Phần mới viết sai ngôn ngữ sáng tác. Phần đã lưu vẫn được giữ."
      : "The new text used the wrong writing language. Your saved work is unchanged.");
  }
  if (language === "vi") {
    const message = review ? run.review_error : run.error;
    return message == null ? message : systemMessage(message);
  }
  if (review) return run.review_error_code === "invalid_anchor"
    ? "Story plan feedback contains an invalid card link or revision step. Your draft and progress are saved. No automatic retry."
    : "The review is incomplete. You can still read the saved draft.";
  switch (run.error_code ?? run.provider_rejection ?? run.continue_block_reason) {
    case "outline_rejected": {
      const issue = run.outline_speaker_issue;
      if (issue && Number.isInteger(issue.scene) && issue.scene >= 1 && issue.scene <= 6) {
        const scene = `Scene ${issue.scene}: `;
        switch (issue.code) {
          case "speaker_cast":
            switch (issue.reason) {
              case "empty_cast": return scene + "The final scene has no cast list.";
              case "empty_speaker": return scene + "The final speaker’s name is missing.";
              case "cast_format": return scene + "Check the format of the speaker’s name and the cast list.";
              case "not_listed": return scene + "The final speaker is not listed in the scene’s cast.";
              default: return scene + "Check that the final speaker is in the scene’s cast.";
            }
          case "speaker_cue": return scene + "Check the dialogue cue and who speaks the final line.";
          case "speaker_length": return scene + "Shorten the action so it fits within 10,000 characters including the final line.";
        }
      }
      return "Outline check failed. Compare the scenes, action order and ending with your story plan.";
    }
    case "source_conflict": return "The source changed. Check the saved draft before continuing.";
    case "rate_limited": return "Gemini request limit reached (429). Your saved work is still available.";
    case "unavailable": return "Gemini is temporarily unavailable (503). Your saved work is still available.";
    default: return "Drafting stopped. Check progress before continuing. Your saved work is still here.";
  }
}

// The server owns eligibility. A timestamp alone never enables a manual-only rejection.
export function retryTime(run: DraftRun): number | null {
  if (!run.can_continue || run.cancel_requested || run.sending || run.provider_rejection !== "unavailable"
      || !["partial", "failed", "interrupted"].includes(run.status)
      || typeof run.auto_continue_at !== "string") return null;
  const due = Date.parse(run.auto_continue_at);
  return Number.isFinite(due) ? due : null;
}
