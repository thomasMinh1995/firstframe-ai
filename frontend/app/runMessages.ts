import type {DraftRun} from "./draftRunsApi";
import type {UiLanguage} from "./language";
import {systemMessage} from "./systemMessage";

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

export function continueMessage(run: DraftRun | null, language: UiLanguage, original: string) {
  if (language === "vi") return systemMessage(original);
  const code = run?.continue_block_reason;
  return code && Object.hasOwn(reasons, code) ? reasons[code as keyof typeof reasons]
    : "Check progress before continuing. Your saved work is still available.";
}

export function runFailure(run: DraftRun, language: UiLanguage, review = false) {
  if (language === "vi") {
    const message = review ? run.review_error : run.error;
    return message == null ? message : systemMessage(message);
  }
  if (review) return run.review_error_code === "invalid_anchor"
    ? "Story plan feedback contains an invalid card link or revision step. Your draft and progress are saved. No automatic retry."
    : "The review is incomplete. You can still read the saved draft.";
  switch (run.error_code ?? run.provider_rejection ?? run.continue_block_reason) {
    case "outline_rejected": return "Outline check failed. Compare the scenes, action order and ending with your story plan.";
    case "source_conflict": return "The source changed. Check the saved draft before continuing.";
    case "rate_limited": return "Gemini request limit reached (429). Your saved work is still available.";
    case "unavailable": return "Gemini is temporarily unavailable (503). Your saved work is still available.";
    default: return "Drafting stopped. Check progress before continuing. Your saved work is still here.";
  }
}
