import type { TourContext } from "./onboardingState";
import type { Project } from "./projectsApi";
import { storyPlanActionLabel, workspaceStepLabels } from "./workspaceToolState";

// Only structural facts cross the provider boundary. Keep IDs and authored text in the workspace.
export function guideFacts(project: Project | null, tour: TourContext) {
  const questions = project?.analysis?.missing_information ?? [];
  const scenes = project?.scene_outline?.scenes ?? [];
  return {
    hasProject: !!project, hasIdea: !!project?.idea.trim(), analyzed: tour.hasAnalysis, changed: tour.briefChanged,
    questions: questions.length, unanswered: questions.findIndex((_, i) => !project?.answers[i]?.trim()),
    draft: tour.hasDraft, proposal: !!tour.hasPlanProposal, outline: !!tour.hasOutline, script: !!tour.hasScreenplay,
    scenes: scenes.length, incomplete: scenes.findIndex(s => !s.title.trim() || !s.action.trim()),
    handoff: !!project?.scene_handoff, hasPdf: !!project?.screenplay_handoff,
  };
}

export type GuideFacts = ReturnType<typeof guideFacts> & {
  blocked: boolean; dirty: boolean; saving: boolean; saveError: boolean; languageRequired: boolean;
};
export type GuideContext = Readonly<GuideFacts & {
  stage: string; busy: boolean; failed: boolean; pdf: "incomplete" | "blocked" | "ready";
}>;
export type GuideTarget = "create" | "idea" | "analyze" | "choices" | "answer" | "plan" | "draft" | "source"
  | "outline" | "add" | "scene" | "prepare" | "write" | "script" | "reader" | "incomplete" | "status" | "retry"
  | "language" | "error" | "run" | "history";
export type GuideReply = {
  title: string; message: string; question?: string; answer?: string;
} & ({target: GuideTarget; label: string} | {target?: never; label?: never});
export type GuideProvider = (context: GuideContext) => GuideReply;

export function pdfHelp(c: GuideContext) {
  if (!c.script) return "Cần có kịch bản đã lưu. Hoàn thành Dàn cảnh, viết cảnh trong Viết & sửa rồi mở Đọc & xuất.";
  if (c.saveError || c.dirty || c.saving) return "Chờ Đã lưu trước khi chọn bản xuất mới. Các PDF đã giữ vẫn tải lại được.";
  if (c.pdf === "incomplete") return "Bản đang đọc còn thiếu tên cảnh, nội dung hoặc người nói. Xem danh sách cảnh cần sửa trước khi xuất.";
  if (c.pdf === "blocked") return "Kiểm tra thông báo cạnh nút chọn bản xuất và đối chiếu nguồn đã lưu trước khi thử lại.";
  return "Trong Đọc & xuất, chọn phiên bản, đọc toàn văn rồi chọn “Chọn bản đã đọc & tải PDF”.";
}

function outlineGuide(c: GuideContext): GuideReply {
  if (c.script && c.scenes && c.incomplete < 0) return { title: "Đã có kịch bản",
    message: "Dàn cảnh thay đổi không tự sửa kịch bản. Mở Viết & sửa để đối chiếu và tiếp tục viết.", target: "script", label: "Về cảnh đang viết" };
  const why = { question: "Vì sao chưa viết được?", answer: "Cần ít nhất một cảnh. Mỗi cảnh phải có tên và diễn tiến để bắt đầu viết." };
  if (!c.outline) return { title: "Bắt đầu dàn cảnh", message: "Chọn Story plan nguồn rồi bắt đầu dàn cảnh từ bản bạn muốn dùng.",
    target: "source", label: "Chỉ chỗ chọn nguồn", ...why };
  if (!c.scenes) return { title: "Thêm cảnh đầu tiên", message: "Chọn Tự thêm cảnh. Đặt tên và kể một hành động người xem có thể nhìn thấy.",
    target: "add", label: "Chỉ chỗ thêm cảnh", ...why };
  if (c.incomplete >= 0) return { title: "Hoàn thiện cảnh " + (c.incomplete + 1), message: "Mở cảnh, điền tên và diễn tiến trong phần Nội dung rồi lưu thay đổi.",
    target: "scene", label: "Chỉ cảnh còn thiếu", ...why };
  if (c.dirty || (!c.handoff && c.stage === "workspace-outline")) return { title: "Giữ nguồn dàn cảnh", message: "Đọc lại các cảnh rồi chọn Lưu bản dàn cảnh để viết tiếp.",
    target: "prepare", label: "Chỉ chỗ lưu dàn cảnh" };
  return { title: workspaceStepLabels.script, message: "Mở “Bắt đầu từ dàn cảnh nào?” để đối chiếu nguồn. Khi sẵn sàng, chọn Bắt đầu viết từ bản dàn cảnh này.",
    target: "write", label: "Chỉ chỗ bắt đầu viết" };
}

export const suggestNext: GuideProvider = c => {
  if (c.busy) return { title: "Đang xử lý…", message: "Chờ kết quả trước khi thực hiện bước tiếp theo." };
  if (c.saveError) return { title: "Chưa lưu được", message: "Giữ phần đang soạn. Đọc thông báo bên thanh lưu rồi chọn Thử lưu lại khi sẵn sàng.",
    target: "retry", label: "Xem lỗi lưu" };
  if (c.languageRequired) return { title: "Chọn ngôn ngữ đầu ra", message: "Chọn ngôn ngữ rồi thử làm rõ lại.", target: "language", label: "Chỉ chỗ chọn ngôn ngữ" };
  if (!c.hasProject) return { title: "Bắt đầu câu chuyện", message: "Chọn Dự án mới rồi ghi lại một khoảnh khắc bạn nhớ.",
    target: "create", label: "Chỉ chỗ tạo dự án" };
  if (c.failed) return { title: "Kiểm tra thao tác vừa rồi", message: "Đọc thông báo và kiểm tra phần đã lưu trước khi thử lại.",
    target: "error", label: "Xem thông báo" };
  if (c.stage === "draft-run" || (c.blocked && c.stage === "workspace-idea"))
    return { title: "Tạo nháp tự động", message: "Xem tiến độ và phần cần bạn quyết định trước khi tiếp tục.", target: "run", label: "Xem lượt tạo nháp" };
  if (c.stage === "workspace-history") return { title: "Các phiên bản đã giữ", message: "Đọc lại bản cũ trước khi quyết định khôi phục.", target: "history", label: "Xem phiên bản" };
  if (c.stage === "workspace-export" && c.script) {
    if (c.saving || c.dirty) return { title: "Chờ lưu bản sửa", message: pdfHelp(c), target: "status", label: "Xem trạng thái lưu" };
    return { title: workspaceStepLabels.export, message: pdfHelp(c), target: c.pdf === "incomplete" ? "incomplete" : "reader",
      label: c.pdf === "incomplete" ? "Chỉ cảnh cần sửa" : "Mở bản đọc" };
  }
  if (c.stage === "workspace-script" && c.script) return { title: workspaceStepLabels.script,
    message: "Chọn cảnh để viết. Chờ Đã lưu rồi sang Đọc & xuất để xem toàn văn.", target: "script", label: "Về cảnh đang viết" };
  if (["workspace-outline", "workspace-script"].includes(c.stage) && (c.draft || c.outline)) return outlineGuide(c);
  if (c.stage === "workspace-draft" && c.outline) return { title: workspaceStepLabels.draft,
    message: "Bạn đã có dàn cảnh. Kiểm tra nguồn đang dùng trước khi sửa các cảnh.", target: "outline", label: "Xem Dàn cảnh" };
  if (c.stage === "workspace-draft" && c.draft) return { title: workspaceStepLabels.draft,
    message: "Đọc tóm tắt và các mốc truyện. Khi đã ưng ý, chọn Story plan nguồn ở Dàn cảnh.", target: "source", label: "Sang Dàn cảnh" };
  if (c.stage === "workspace-idea" && !c.changed && c.draft) return { title: "Bạn đã có Story plan",
    message: "Đọc lại khung truyện để viết tiếp. Nếu muốn đổi ý tưởng, bạn có thể sửa Chất liệu rồi làm rõ lại.",
    target: "draft", label: "Mở Story plan" };
  if (!c.draft && c.proposal && !c.changed) return { title: "Đọc đề xuất Story plan",
    message: c.dirty ? "Đợi lưu xong rồi kiểm tra lại nguồn đề xuất." : "Đọc đề xuất rồi chọn Dùng khung này nếu muốn lấy làm bản đang viết.",
    target: "draft", label: "Xem đề xuất" };
  if (!c.hasIdea) return { title: workspaceStepLabels.idea, message: "Viết một cử chỉ hoặc câu nói bạn nhớ. Chưa cần nghĩ ra kết thúc.",
    target: "idea", label: "Chỉ ô nhập ý tưởng", question: "Xem ví dụ từ Vải đầu mùa", answer: "Mẹ nhắc muốn ăn vải đầu mùa. Huy đạp xe đi mua, nhưng mua nhiều quá." };
  if (!c.analyzed || c.changed) return { title: c.changed ? "Chất liệu vừa thay đổi" : workspaceStepLabels.idea,
    message: "Chọn Cùng làm rõ ý tưởng khi bạn muốn FirstFrame đọc chất liệu và gợi mở câu hỏi.", target: "analyze", label: "Chỉ chỗ làm rõ" };
  if (c.stage !== "workspace-choices") return { title: workspaceStepLabels.choices, message: "Xem điều FirstFrame đã hiểu và các lựa chọn trước khi tạo khung truyện.",
    target: "choices", label: "Sang Làm rõ" };
  const action = storyPlanActionLabel(c.draft);
  if (c.unanswered >= 0) return { title: workspaceStepLabels.choices, message: "Trả lời phần bạn muốn quyết định. Bỏ trống để AI đề xuất rồi chọn " + action + ".",
    target: "answer", label: "Chỉ câu còn mở", question: "Có cần trả lời hết?", answer: "Bạn có thể để mở cả những câu chưa chắc chắn." };
  return { title: c.questions ? "Bạn đã trả lời hết" : "Đã đủ thông tin", message: "Khi sẵn sàng, chọn " + action + (c.draft ? " để đọc riêng trước khi chọn nhận." : "."),
    target: "plan", label: "Chỉ chỗ tạo khung" };
};
