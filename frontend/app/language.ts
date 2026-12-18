export type UiLanguage = "en" | "vi";
export type ResponseLanguage = "auto" | "vi" | "en";
export type WritingLanguage = Exclude<ResponseLanguage, "auto">;
export type WritingTargets = Record<"project" | "outline" | "screenplay", WritingLanguage | null>;
export function isWritingLanguage(value: unknown): value is WritingLanguage {
  return value === "vi" || value === "en";
}
export const validTarget = (code: unknown) => code === undefined || isWritingLanguage(code);
export const validChoice = (code: unknown) => code === "auto" || isWritingLanguage(code);

export const responseLanguageLabels: Record<ResponseLanguage, string> = {
  auto: "Tự nhận diện (Việt / Anh)", vi: "Tiếng Việt", en: "Tiếng Anh",
};

export const uiCookie = "ff_ui_language";
export function readUiLanguage(value?: string): UiLanguage {
  return value === "en" ? "en" : "vi";
}
export const interfaceCopy = {
  vi: {
    label: "Ngôn ngữ giao diện",
    title: "Firstframe",
    description: "Phát triển và sửa câu chuyện đầu tiên của bạn cùng FirstFrame.",
    changed: "Giao diện đã chuyển sang tiếng Việt.",
    temporary: "Trình duyệt không lưu được lựa chọn. Tiếng Việt chỉ áp dụng trong thẻ này.",
  },
  en: {
    label: "Interface language",
    title: "Firstframe · Writing workspace",
    description: "Develop and revise your first story with FirstFrame.",
    changed: "The interface is now in English.",
    temporary: "Your browser could not save this setting. English applies to this tab only.",
  },
} satisfies Record<UiLanguage, Record<"label" | "title" | "description" | "changed" | "temporary", string>>;

export const writingLanguageNames: Record<ResponseLanguage, string> = {
  auto: "Detect automatically (Vietnamese / English)", vi: "Vietnamese", en: "English",
};

export function formatUiTime(value: string | Date, language: UiLanguage = "vi") {
  const date = typeof value === "string" ? new Date(value) : value;
  return Number.isFinite(date.getTime()) ? date.toLocaleString(language === "en" ? "en-US" : "vi-VN") : "—";
}
