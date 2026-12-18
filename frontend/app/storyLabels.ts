import type {UiLanguage} from "./language";

export const sectionLabels: Record<string, string> = {
  "Core idea": "Ý tưởng chính", "Main character": "Nhân vật", "Main conflict": "Xung đột",
  Beginning: "Mở đầu", Middle: "Phần giữa", Ending: "Kết thúc", Theme: "Chủ đề",
  "Visual Style": "Phong cách hình ảnh", Tone: "Tông cảm xúc", "Production Notes": "Giới hạn thực hiện",
};

const englishSections = Object.fromEntries(Object.keys(sectionLabels).map(title => [title, title]));
export function sectionNames(language: UiLanguage): Record<string, string> {
  return language === "en" ? englishSections : sectionLabels;
}

export const rubricLabels: Record<string, string> = {
  story_clarity: "Độ rõ của câu chuyện", character: "Nhân vật", conflict: "Xung đột",
  emotional_impact: "Tác động cảm xúc", ending: "Kết thúc",
  production_feasibility: "Khả năng thực hiện",
};

export const feedbackGuidance = {
  vi: "Góp ý và điểm của Firstframe chỉ để tham khảo, có thể sai hoặc bỏ sót. Chúng không đánh giá năng lực viết của bạn hay chứng minh bản thảo đã tốt hơn. Hãy đối chiếu với ý đồ của bạn; bạn quyết định giữ hay tự sửa.",
  en: "Firstframe feedback and scores are references and may be wrong or miss things. They do not assess your writing ability or prove that your draft has improved. Compare them with your intent; you decide what to keep or revise yourself.",
};
