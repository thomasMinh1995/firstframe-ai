import { guideCopy } from "./guideCopy";
import { outlineCopy } from "./outlineCopy";
import { labelsFor } from "./labels";
import type { TourContext } from "./onboardingState";
import type { Project } from "./projectsApi";
import type {UiLanguage} from "./language";
import { storyPlanActionLabel, stepsFor } from "./workspaceToolState";

// Only structural facts cross the provider boundary. Keep IDs and authored text in the workspace.
export function guideFacts(project: Project | null, tour: TourContext) {
  const questions = project?.analysis?.missing_information ?? [];
  const scenes = project?.scene_outline?.scenes ?? [];
  const incomplete = scenes.findIndex(s => !s.title.trim() || !s.action.trim());
  return {
    hasProject: !!project, hasIdea: !!project?.idea.trim(), analyzed: tour.hasAnalysis, changed: tour.briefChanged,
    questions: questions.length, unanswered: questions.findIndex((_, i) => !project?.answers[i]?.trim()),
    draft: tour.hasDraft, proposal: !!tour.hasPlanProposal, outline: !!tour.hasOutline, script: !!tour.hasScreenplay,
    scenes: scenes.length, incomplete,
    needsTitle: incomplete >= 0 && !scenes[incomplete].title.trim(),
    needsAction: incomplete >= 0 && !scenes[incomplete].action.trim(),
    handoff: !!project?.scene_handoff, hasPdf: !!project?.screenplay_handoff,
  };
}

export type GuideFacts = ReturnType<typeof guideFacts> & {
  runStatus: "loading" | "ready" | "error";
  blocked: boolean; dirty: boolean; saving: boolean; saveError: boolean; languageRequired: boolean;
};
export type GuideContext = Readonly<GuideFacts & {
  stage: string; busy: boolean; failed: boolean; pdf: "incomplete" | "blocked" | "ready";
}>;
export type GuideTarget = "create" | "idea" | "analyze" | "choices" | "answer" | "plan" | "draft" | "source"
  | "outline" | "add" | "scene" | "prepare" | "write" | "script" | "reader" | "incomplete" | "status" | "retry"
  | "language" | "error" | "run" | "history";
export type GuideReply = {
  title: string; message: string; question?: string; answer?: string; retryRuns?: boolean;
} & ({target: GuideTarget; label: string} | {target?: never; label?: never});
export type GuideProvider = (context: GuideContext, language?: UiLanguage) => GuideReply;

export function pdfHelp(c: GuideContext, language: UiLanguage = "vi") {
  const guideText = labelsFor(guideCopy, language);
  if (!c.script) return guideText("Cần có kịch bản đã lưu. Hoàn thành Dàn cảnh, viết cảnh trong Viết & sửa rồi mở Đọc & xuất.");
  if (c.saveError || c.dirty || c.saving) return guideText("Chờ Đã lưu trước khi chọn bản xuất mới. Các PDF đã giữ vẫn tải lại được.");
  if (c.pdf === "incomplete") return guideText("Bản đang đọc còn thiếu tên cảnh, nội dung hoặc người nói. Xem danh sách cảnh cần sửa trước khi xuất.");
  if (c.pdf === "blocked") return guideText("Kiểm tra thông báo cạnh nút chọn bản xuất và đối chiếu nguồn đã lưu trước khi thử lại.");
  return guideText("Trong Đọc & xuất, chọn phiên bản, đọc toàn văn rồi chọn “Chọn bản đã đọc & tải PDF”.");
}

function outlineGuide(c: GuideContext, language: UiLanguage): GuideReply {
  const workspaceStepLabels = stepsFor(language);
  const guideText = labelsFor(guideCopy, language);
  if (c.script && c.scenes && c.incomplete < 0) return { title: guideText("Đã có kịch bản"),
    message: guideText("Dàn cảnh thay đổi không tự sửa kịch bản. Mở Viết & sửa để đối chiếu và tiếp tục viết."), target: "script", label: guideText("Sang Viết & sửa") };
  const why = { question: guideText("Vì sao chưa viết được?"), answer: guideText("Cần ít nhất một cảnh. Mỗi cảnh phải có tên và diễn tiến để bắt đầu viết.") };
  if (!c.outline) return { title: guideText("Bắt đầu dàn cảnh"), message: guideText("Chọn Story plan nguồn rồi chọn “{0}”.",
    labelsFor(outlineCopy,language)(c.dirty ? "Lưu thay đổi và bắt đầu dàn cảnh" : "Bắt đầu dàn cảnh từ bản đã chọn")),
    target: "source", label: guideText("Chỉ chỗ chọn nguồn"), ...why };
  if (!c.scenes) return { title: guideText("Thêm cảnh đầu tiên"), message: guideText("Chọn Tự thêm cảnh. Đặt tên và kể một hành động người xem có thể nhìn thấy."),
    target: "add", label: guideText("Chỉ chỗ thêm cảnh"), ...why };
  if (c.incomplete >= 0) {
    const message = c.needsTitle && c.needsAction
      ? guideText("Điền Tên cảnh và diễn tiến trong phần Nội dung rồi lưu thay đổi.")
      : c.needsTitle ? guideText("Điền Tên cảnh rồi lưu thay đổi.")
      : guideText("Bổ sung diễn tiến trong phần Nội dung rồi lưu thay đổi.");
    return { title: guideText("Hoàn thiện cảnh") + " " + (c.incomplete + 1), message,
      target: "scene", label: guideText("Chỉ cảnh còn thiếu"), ...why };
  }
  if (c.stage === "workspace-outline" && (c.dirty || !c.handoff)) return { title: guideText("Giữ nguồn dàn cảnh"), message: guideText("Đọc lại các cảnh rồi chọn Lưu bản dàn cảnh để viết tiếp."),
    target: "prepare", label: guideText("Chỉ chỗ lưu dàn cảnh") };
  return { title: workspaceStepLabels.script, message: guideText("Mở “Bắt đầu từ dàn cảnh nào?” để đối chiếu nguồn. Khi sẵn sàng, chọn Bắt đầu viết từ bản dàn cảnh này."),
    target: "write", label: guideText("Chỉ chỗ bắt đầu viết") };
}

export function runLookupHelp(status: GuideFacts["runStatus"], language: UiLanguage): GuideReply | undefined {
  const text = labelsFor(guideCopy, language);
  if (status === "loading") return { title: text("Đang kiểm tra lượt tạo nháp…"),
    message: text("Trợ lý sẽ gợi ý bước tiếp theo khi tải xong.") };
  if (status === "error") return { title: text("Chưa tải được danh sách lượt nháp."), retryRuns: true,
    message: text("Thử tải lại để kiểm tra xem dự án có lượt nháp đang dở không.") };
}

export const suggestNext: GuideProvider = (c, language = "vi") => {
  const workspaceStepLabels = stepsFor(language);
  const guideText = labelsFor(guideCopy, language);
  if (c.busy) return { title: guideText("Đang xử lý…"), message: guideText("Chờ kết quả trước khi thực hiện bước tiếp theo.") };
  if (c.saveError) return { title: guideText("Chưa lưu được"), message: guideText("Giữ phần đang soạn. Đọc thông báo bên thanh lưu rồi chọn Thử lưu lại khi sẵn sàng."),
    target: "retry", label: guideText("Xem lỗi lưu") };
  if (c.languageRequired) return { title: guideText("Chọn ngôn ngữ đầu ra"), message: guideText("Chọn ngôn ngữ rồi thử làm rõ lại."), target: "language", label: guideText("Chỉ chỗ chọn ngôn ngữ") };
  if (!c.hasProject) return { title: guideText("Bắt đầu câu chuyện"), message: guideText("Chọn Dự án mới rồi ghi lại một khoảnh khắc bạn nhớ."),
    target: "create", label: guideText("Chỉ chỗ tạo dự án") };
  if (c.failed) return { title: guideText("Kiểm tra thao tác vừa rồi"), message: guideText("Đọc thông báo và kiểm tra phần đã lưu trước khi thử lại."),
    target: "error", label: guideText("Xem thông báo") };
  if (c.saving && ["workspace-draft","workspace-outline","workspace-script"].includes(c.stage)) {
    return { title: guideText("Chờ lưu bản sửa"), message: guideText("Chờ Đã lưu trước khi tiếp tục."),
      target: "status", label: guideText("Xem trạng thái lưu") };
  }
  if (c.stage === "workspace-idea" || c.stage === "draft-run") {
    const lookup = runLookupHelp(c.runStatus, language);
    if (lookup) return lookup;
  }
  if (c.stage === "draft-run" || (c.blocked && c.stage === "workspace-idea"))
    return { title: guideText("Tạo nháp tự động"), message: guideText("Xem tiến độ và phần cần bạn quyết định trước khi tiếp tục."), target: "run", label: guideText("Xem lượt tạo nháp") };
  if (c.stage === "workspace-history") return { title: guideText("Các phiên bản đã giữ"), message: guideText("Đọc lại bản cũ trước khi quyết định khôi phục."), target: "history", label: guideText("Xem phiên bản") };
  if (c.stage === "workspace-export" && c.script) {
    if (c.saving || c.dirty) return { title: guideText("Chờ lưu bản sửa"), message: pdfHelp(c, language), target: "status", label: guideText("Xem trạng thái lưu") };
    return { title: workspaceStepLabels.export, message: pdfHelp(c, language), target: c.pdf === "incomplete" ? "incomplete" : "reader",
      label: c.pdf === "incomplete" ? guideText("Chỉ cảnh cần sửa") : guideText("Mở bản đọc") };
  }
  if (c.stage === "workspace-script" && c.script) return { title: workspaceStepLabels.script,
    message: guideText("Chọn cảnh, viết và chọn Lưu kịch bản. Chờ Đã lưu, mở Đọc & xuất PDF rồi chọn “Chọn bản đã đọc & tải PDF”."), target: "script", label: guideText("Chỉ chỗ viết") };
  if (["workspace-outline", "workspace-script"].includes(c.stage) && (c.draft || c.outline)) return outlineGuide(c, language);
  if (c.stage === "workspace-draft" && c.outline) return { title: workspaceStepLabels.draft,
    message: guideText("Bạn đã có dàn cảnh. Kiểm tra nguồn đang dùng trước khi sửa các cảnh."), target: "outline", label: guideText("Xem Dàn cảnh") };
  if (c.stage === "workspace-draft" && c.draft) return { title: workspaceStepLabels.draft,
    message: guideText("Đọc tóm tắt và các mốc truyện. Khi đã ưng ý, chọn Story plan nguồn ở Dàn cảnh."), target: "source", label: guideText("Sang Dàn cảnh") };
  if (c.stage === "workspace-idea" && !c.changed && c.draft) return { title: guideText("Bạn đã có Story plan"),
    message: guideText("Đọc lại khung truyện để viết tiếp. Nếu muốn đổi ý tưởng, bạn có thể sửa Chất liệu rồi làm rõ lại."),
    target: "draft", label: guideText("Mở Story plan") };
  if (!c.draft && c.proposal && !c.changed) return { title: guideText("Đọc đề xuất Story plan"),
    message: c.dirty ? guideText("Đợi lưu xong rồi kiểm tra lại nguồn đề xuất.") : guideText("Đọc đề xuất rồi chọn Dùng khung này nếu muốn lấy làm bản đang viết."),
    target: "draft", label: guideText("Xem đề xuất") };
  if (!c.hasIdea) return { title: workspaceStepLabels.idea, message: guideText("Viết một cử chỉ hoặc câu nói bạn nhớ. Chưa cần nghĩ ra kết thúc."),
    target: "idea", label: guideText("Chỉ ô nhập ý tưởng"), question: guideText("Xem ví dụ từ Vải đầu mùa"), answer: guideText("Mẹ nhắc muốn ăn vải đầu mùa. Huy đạp xe đi mua, nhưng mua nhiều quá.") };
  if (!c.analyzed || c.changed) return { title: c.changed ? guideText("Chất liệu vừa thay đổi") : workspaceStepLabels.idea,
    message: guideText("Chọn Cùng làm rõ ý tưởng khi bạn muốn FirstFrame đọc chất liệu và gợi mở câu hỏi."), target: "analyze", label: guideText("Chỉ chỗ làm rõ") };
  if (c.stage !== "workspace-choices") return { title: workspaceStepLabels.choices, message: guideText("Xem điều FirstFrame đã hiểu và các lựa chọn trước khi tạo khung truyện."),
    target: "choices", label: guideText("Sang Làm rõ") };
  const action = storyPlanActionLabel(c.draft, language);
  if (c.unanswered >= 0) return { title: workspaceStepLabels.choices, message: (guideText("Trả lời phần bạn muốn quyết định. Bỏ trống để Firstframe đề xuất rồi chọn") + " ") + action + ".",
    target: "answer", label: guideText("Chỉ câu còn mở"), question: guideText("Có cần trả lời hết?"), answer: guideText("Bạn có thể để mở cả những câu chưa chắc chắn.") };
  return { title: c.questions ? guideText("Bạn đã trả lời hết") : guideText("Đã đủ thông tin"), message: (guideText("Khi sẵn sàng, chọn") + " ") + action + (c.draft ? (" " + guideText("để đọc riêng trước khi chọn nhận.")) : "."),
    target: "plan", label: guideText("Chỉ chỗ tạo khung") };
};
