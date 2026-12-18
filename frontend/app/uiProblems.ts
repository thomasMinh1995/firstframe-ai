import type {UiLanguage} from "./language";

const issues = {
  scene_source_required: ["Chọn nguồn story plan trước khi nhận gợi ý cảnh.", "Choose a source story plan before requesting scenes."],
  scene_list_not_empty: ["Chỉ gợi ý danh sách ban đầu khi dàn cảnh chưa có cảnh.", "An initial list is only available for an empty outline."],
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
  provider_not_configured: ["Chưa cấu hình AI. Bạn vẫn có thể viết tay.", "AI is not configured. You can still write manually."],
  provider_timeout: ["AI phản hồi quá lâu. Hãy kiểm tra tiến trình trước khi thử lại.",
    "AI timed out. Check progress before trying again."],
  invalid_provider_response: ["Chưa nhận được phản hồi hợp lệ từ AI.", "AI did not return a valid response."],
  connection: ["Kết nối bị gián đoạn. Bản đang sửa vẫn được giữ. Hãy kiểm tra trạng thái trước khi thử lại.",
    "Connection interrupted. Your edits are preserved. Check the status before retrying."],
  request_failed: ["Chưa hoàn tất thao tác. Bản đang sửa vẫn được giữ.",
    "The operation did not finish. Your edits are preserved."],
} as const;
export type Problem = {code: keyof typeof issues; seconds?: number};
const byStatus: Partial<Record<number, Problem["code"]>> = {
  401:"sign_in_required",403:"access_denied",404:"not_found",409:"conflict",413:"request_too_large",
  422:"invalid_request",429:"rate_limited",502:"invalid_provider_response",503:"temporarily_unavailable",504:"provider_timeout",
};

export function apiProblem(status: number, data: unknown): Problem {
  const body = data as {code?:unknown; detail?:{code?:unknown}; params?:{retry_after?:unknown}} | null;
  const id = body?.code ?? body?.detail?.code;
  const code = typeof id === "string" && Object.hasOwn(issues, id) && !id.startsWith("duration_")
    ? id as Problem["code"] : byStatus[status] ?? "request_failed";
  const seconds = body?.params?.retry_after;
  return typeof seconds === "number" && Number.isInteger(seconds) && seconds > 0 && seconds <= 999999
    ? {code, seconds} : {code};
}

export class UiError extends Error {
  constructor(message: string, readonly problem: Problem) { super(message); }
}

export function problemText(problem: Problem, language: UiLanguage) {
  const {code, seconds} = problem;
  const message = issues[code][language === "en" ? 1 : 0];
  if (!seconds) return message;
  return message + (language === "vi" ? ` Thử lại sau ${seconds} giây.`
    : ` Try again in ${seconds} ${seconds === 1 ? "second" : "seconds"}.`);
}
