import type {UiLanguage} from "./language";

const issues = {
  dataset_ineligible: ["Chỉ duyệt mẫu hợp lệ đã hoàn tất. Bạn vẫn có thể góp ý.", "Only complete, valid examples can be approved. You can still add feedback."],
  dataset_approval_required: ["Chỉ chọn mẫu đã duyệt cho demo hoặc train.", "Only approved examples can be selected for demo or training."],
  branch_rollback: ["Không khôi phục được nhánh. Đã hoàn tác giao dịch.", "Branch restore failed. The transaction was rolled back."],
  dataset_invalid: ["Dữ liệu chưa hợp lệ. Kiểm tra gói hoặc tải lại mẫu.", "Invalid dataset. Check the bundle or reload the example."],
  dataset_changed: ["Dữ liệu đã đổi. Hãy so sánh và chọn lại.", "Data changed. Compare the versions and choose again."],
  bundle_limit: ["Gói vượt giới hạn 25 MiB.", "Bundle exceeds 25 MiB."],
  import_rollback: ["Nhập thất bại. Đã hoàn tác giao dịch.", "Import failed. The transaction was rolled back."],
  demo_unavailable: ["Không đọc được dữ liệu demo. Hãy tải lại danh sách.", "Unable to read the demo. Reload the list."],
  export_changed: ["Bản xuất đã đổi. Đọc lại và đối chiếu ảnh trước khi chọn.", "The export source changed. Reread it and check images before selecting."],
  pdf_download: ["Chưa tải được PDF. Bản đã chọn vẫn giữ, bạn có thể thử lại.", "PDF download failed. Your selection is saved. Try again."],
  invalid_pdf: ["Chưa nhận được tệp PDF hợp lệ. Bản đã chọn vẫn giữ.", "The PDF is invalid. Your selected version is still available."],
  incomplete_screenplay: ["Cần tên cảnh, nội dung và người nói cho lời thoại. Bạn vẫn lưu nháp được.", "Add scene headings, text and speakers for dialogue. You can still save a draft."],
  selection_limit: ["Đã đủ 100 lần chọn nguồn. Bạn vẫn có thể sửa và lưu.", "You’ve reached 100 selections. You can still edit and save."],
  pending_scene_edit: ["Hãy kiểm tra và lưu phần sửa trong cảnh chờ trước khi tiếp tục.", "Check and save your pending scene edits before continuing."],
  candidate_changed: ["Bản nháp đã đổi. Hãy kiểm tra và đọc lại bản đã lưu.", "The draft changed. Check and reread the saved version."],
  candidate_unconfirmed: ["Chưa xác nhận nhận bản nháp. Phần đang sửa vẫn được giữ.", "Acceptance is unconfirmed. Your edits are still available."],
  candidate_save: ["Chưa xác nhận được lần lưu bản nháp. Hãy giữ bản sao trước khi mở lại.", "Draft save unconfirmed. Keep a backup before reopening."],
  composing: ["Hãy hoàn tất ký tự đang nhập.", "Finish entering the current character first."],
  sketch_source: ["Hãy chọn cảnh và lưu diễn tiến trước khi phác hình.", "Select a scene and save its action before sketching."],
  sketch_limit: ["Đã đủ 20 lượt phác. Bạn vẫn có thể viết và lưu.", "Sketch limit reached (20). You can still write and save."],
  sketch_pending: ["Hãy kiểm tra hoặc bỏ lượt ảnh đang chờ trước.", "Check or dismiss the pending image request first."],
  sketch_runtime_unavailable: ["Chưa sẵn sàng dịch vụ phác hình. Hãy kiểm tra ảnh đã lưu.", "The sketch service is unavailable. Check saved images."],
  sketch_timeout: ["Phác hình vượt 180 giây. Hãy kiểm tra ảnh đã lưu.", "Sketching exceeded 180 seconds. Check saved images."],
  sketch_generation_failed: ["Chưa tạo được ảnh. Chữ và ảnh đã giữ không đổi.", "Could not create an image. Text and saved images are unchanged."],
  sketch_stale: ["Ảnh chưa sẵn sàng hoặc nguồn đã đổi. Hãy kiểm tra lại.", "The image is unavailable or its source changed. Check again."],
  sketch_missing: ["Tệp ảnh thiếu hoặc lỗi. Nội dung cảnh vẫn được giữ.", "Image missing or damaged. Your scene is unchanged."],
  revision_target: ["Hãy kiểm tra lại cảnh đích trước khi gửi.", "Check the target scene before submitting."],
  revision_dialogue: ["Hãy chọn các khối thoại trong cảnh đích.", "Choose dialogue blocks from the selected scene."],
  revision_blocks: ["Phạm vi khối không khớp cảnh đã chọn.", "The blocks do not match the selected scene."],
  revision_stale: ["Góp ý không còn khớp nguồn hoặc chưa đủ bằng chứng để nối thành phương án sửa.", "The feedback no longer matches its source or lacks enough evidence to create a proposal."],
  revision_pending: ["Có lượt viết chưa rõ kết quả. Kiểm tra hoặc bỏ lượt đó trước; không tự chạy lại.", "Check or dismiss the pending request before drafting again."],
  revision_limit: ["Đã đủ 100 lượt viết thử; vẫn tự viết và lưu kịch bản được.", "You have reached 100 attempts. You can still write and save."],
  revision_undo: ["Cảnh hoặc nguồn đã sửa sau khi nhận; không ghi đè để hoàn tác.", "The scene or source changed. Undo would overwrite your edits."],
  scene_source_required: ["Chọn nguồn story plan trước khi nhận gợi ý cảnh.", "Choose a source story plan before requesting scenes."],
  scene_list_not_empty: ["Chỉ gợi ý danh sách ban đầu khi dàn cảnh chưa có cảnh.", "An initial list is only available for an empty outline."],
  feature_ai_unavailable: ["AI chưa hỗ trợ cảnh nhập từ PDF.", "AI is unavailable for scenes imported from PDF."],
  scene_limit: ["Dàn cảnh đã có tối đa 60 cảnh.", "The outline already has 60 scenes."],
  scene_missing: ["Không tìm thấy cảnh đích trong bản nguồn.", "The scene is missing from the source version."],
  scene_pending: ["Đang có yêu cầu chưa rõ kết quả; mở lại đề xuất, không tự chạy thêm.", "A request is still pending. Check the saved proposals before requesting another."],
  duration_range: ["Thời lượng · Nhập số giây hoặc khoảng tăng dần từ 120 đến 420.",
    "Duration · Enter a number of seconds or an increasing range from 120 to 420."],
  duration_units: ["Thời lượng · Ghi đơn vị giây hoặc phút trong dòng giới hạn.",
    "Duration · Include seconds or minutes in the constraint."],
  duration_conflict: ["Thời lượng · Các mục tiêu khác nhau. Nhập lại một thời lượng chung.",
    "Duration · The targets conflict. Enter a single duration."],
  response_language_required: ["Chưa xác định chắc chắn ngôn ngữ. Hãy chọn ngôn ngữ sáng tác rồi thử lại.",
    "Choose a writing language, then try again. Your draft is unchanged."],
  sign_in_required: ["Hãy đăng nhập lại để tiếp tục.", "Sign in again to continue."],
  access_denied: ["Bạn không có quyền thực hiện thao tác này.", "You do not have access to this action."],
  not_found: ["Không tìm thấy nội dung đã chọn.", "The selected item could not be found."],
  invalid_request: ["Kiểm tra nội dung và giới hạn trước khi thử lại.", "Check the required fields and limits, then try again."],
  request_too_large: ["Nội dung yêu cầu vượt giới hạn kích thước.", "The request exceeds the size limit."],
  restore_conflict: ["Bản đã thay đổi; chưa khôi phục.", "The version has changed. Nothing was restored."],
  conflict: ["Bản lưu đã thay đổi ở cửa sổ khác. Hãy tải bản sao trước khi mở lại dự án.",
    "The saved version has changed. Download a backup before reopening the project."],
  active_draft_run: ["Đang có lượt tạo nháp. Hãy mở lại lượt đó.", "A draft is already in progress. Open the existing run."],
  rate_limited: ["Đã đạt giới hạn yêu cầu. Vui lòng chờ.", "Request limit reached. Please wait."],
  temporarily_unavailable: ["Dịch vụ tạm thời chưa sẵn sàng.", "The service is temporarily unavailable."],
  provider_not_configured: ["Chưa cấu hình Firstframe. Bạn vẫn có thể viết tay.", "Firstframe is not configured. You can still write manually."],
  provider_timeout: ["Firstframe phản hồi quá lâu. Hãy kiểm tra tiến trình trước khi thử lại.",
    "Firstframe timed out. Check progress before trying again."],
  author_intent_conflict: ["Phần mới trái với lựa chọn của bạn nên chưa được dùng. Hãy đối chiếu nguồn trước khi tự sửa hoặc gửi yêu cầu mới.",
    "New text conflicts with your choices and was not used. Compare the source before editing or sending a new request."],
  generated_language_mismatch: ["Phần mới viết khác ngôn ngữ sáng tác đã chọn. Bản trước vẫn được giữ.",
    "New text was written in another language. Your previous work is preserved."],
  unsafe_suggestion: ["Firstframe chưa thể xác nhận cách sửa này phù hợp với mọi lựa chọn của bạn. Khung truyện đã lưu vẫn giữ nguyên.",
    "Firstframe couldn’t verify that the suggested edit fits all your choices. Your saved story plan is unchanged."],
  invalid_provider_response: ["Chưa nhận được phản hồi hợp lệ từ Firstframe.", "Firstframe did not return a valid response."],
  connection: ["Kết nối bị gián đoạn. Bản đang sửa vẫn được giữ. Hãy kiểm tra trạng thái trước khi thử lại.",
    "Connection interrupted. Your edits are preserved. Check the status before retrying."],
  request_failed: ["Chưa hoàn tất thao tác. Bản đang sửa vẫn được giữ.",
    "The operation did not finish. Your edits are preserved."],
} as const;
const stages = {
  reasoning:["Làm rõ","Clarify"], planning:["Story plan","Story plan"],
  scene_generation:["Dàn cảnh","Outline"], screenplay_generation:["Viết & sửa","Write & edit"],
} as const;
const fields = {
  summary:["Tóm tắt","Summary"], notes:["Ghi chú","Notes"], ai_suggestions:["Gợi ý","Suggestions"],
  missing_information:["Câu hỏi","Questions"], logline:["Tóm tắt một câu","Logline"], sections:["Mạch truyện","Story beats"],
  action:["Hành động","Action"], dialogue:["Lời thoại","Dialogue"], transition:["Chuyển cảnh","Transition"],
  goal:["Mục tiêu","Goal"], purpose:["Mục đích","Purpose"],
} as const;
type Stage = keyof typeof stages;
export type Problem = {code: keyof typeof issues; seconds?: number; scene?: number; stage?: Stage; field?: keyof typeof fields; planReview?: true};

export function evidenceMessage(parts: string[], language: UiLanguage) {
  return parts.join(" · ") + (language === "vi"
    ? " · Chưa đủ căn cứ để kiểm tra. Hãy đối chiếu với nguồn trước khi dùng hoặc viết tiếp."
    : " · Some details could not be verified. Compare with the source before using this or writing more.");
}

export function evidenceLabel(stage: Stage, language: UiLanguage, scene?: number) {
  const label = stages[stage][language === "vi" ? 0 : 1];
  return scene ? label + (language === "vi" ? " · Cảnh " : " · Scene ") + scene : label;
}

export function proposalProblem(value: {error: string|null; error_params?: unknown}): Problem | undefined {
  if (value.error === "author_intent_conflict") return apiProblem(502, {code:value.error, params:value.error_params});
  if (value.error === "GeneratedLanguageMismatch" || value.error === "generated_language_mismatch")
    return {code:"generated_language_mismatch"};
}
const byStatus: Partial<Record<number, Problem["code"]>> = {
  401:"sign_in_required",403:"access_denied",404:"not_found",409:"conflict",413:"request_too_large",
  422:"invalid_request",429:"rate_limited",502:"invalid_provider_response",503:"temporarily_unavailable",504:"provider_timeout",
};

export function apiProblem(status: number, data: unknown): Problem {
  const body = data as {code?:unknown; detail?:{code?:unknown}; params?:{retry_after?:unknown; scene?:unknown; stage?:unknown; field?:unknown}} | null;
  const id = body?.code ?? body?.detail?.code;
  const code = typeof id === "string" && Object.hasOwn(issues, id) && !id.startsWith("duration_")
    ? id as Problem["code"] : byStatus[status] ?? "request_failed";
  if (code === "author_intent_conflict") {
    const {stage, field, scene} = body?.params ?? {};
    const result: Problem = {code};
    if (typeof stage === "string" && Object.hasOwn(stages,stage)) result.stage = stage as Stage;
    if (typeof field === "string" && Object.hasOwn(fields,field)) result.field = field as keyof typeof fields;
    if ((stage === "scene_generation" || stage === "screenplay_generation") &&
        typeof scene === "number" && Number.isInteger(scene) && scene > 0 && scene <= 60) result.scene = scene;
    return result;
  }
  if (code === "generated_language_mismatch") {
    const scene = body?.params?.scene;
    return typeof scene === "number" && Number.isInteger(scene) && scene > 0 && scene <= 60
      ? {code, scene} : {code};
  }
  const seconds = body?.params?.retry_after;
  return typeof seconds === "number" && Number.isInteger(seconds) && seconds > 0 && seconds <= 999999
    ? {code, seconds} : {code};
}

export class UiError extends Error {
  constructor(message: string, readonly problem: Problem) { super(message); }
}

// Only show the writing shortcut after an AI request. Save and access errors have their own recovery.
export function aiInterruption(error: unknown) {
  if (!(error instanceof UiError)) return;
  switch (error.problem.code) {
    case "connection": return "lost";
    case "provider_not_configured": case "provider_timeout": case "rate_limited":
    case "temporarily_unavailable": case "invalid_provider_response": case "request_failed":
    case "author_intent_conflict": case "generated_language_mismatch": case "unsafe_suggestion":
    case "sketch_timeout": case "sketch_runtime_unavailable": case "sketch_generation_failed": return "failed";
  }
}

export function problemText(problem: Problem, language: UiLanguage) {
  const {code, seconds} = problem;
  const message = issues[code][language === "en" ? 1 : 0];
  if (code === "author_intent_conflict") {
    return [problem.stage && evidenceLabel(problem.stage, language, problem.scene),
      problem.field && fields[problem.field][language === "vi" ? 0 : 1], message].filter(Boolean).join(" · ");
  }
  if (code === "generated_language_mismatch" && problem.planReview) return language === "vi"
    ? "Góp ý sai ngôn ngữ sáng tác. Bạn vẫn có thể đọc khung truyện đã lưu."
    : "Feedback used a different writing language. You can still read the saved story plan.";
  if (code === "generated_language_mismatch" && problem.scene) {
    return (language === "vi" ? "Cảnh " : "Scene ") + problem.scene + " · " + message;
  }
  if (!seconds) return message;
  return message + (language === "vi" ? ` Thử lại sau ${seconds} giây.`
    : ` Try again in ${seconds} ${seconds === 1 ? "second" : "seconds"}.`);
}

export function sketchFailure(diagnostic: string | undefined, language: UiLanguage) {
  const code = diagnostic === "timeout" ? "sketch_timeout" :
    diagnostic === "runtime_unavailable" ? "sketch_runtime_unavailable" : "sketch_generation_failed";
  return problemText({code}, language);
}

export function problemOf(error: unknown, fallback: Problem["code"] = "request_failed"): Problem {
  return error instanceof UiError ? error.problem : {code: fallback};
}
