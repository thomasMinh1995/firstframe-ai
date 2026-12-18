import type { UiLanguage } from "./language";

type Slots<K extends string> = K extends `${string}{${number}}${infer Tail}`
  ? [unknown, ...Slots<Tail>] : [];

export function labelsFor<T extends Record<string, string>>(catalog: T, language: UiLanguage) {
  return <K extends keyof T & string>(key: K, ...args: Slots<K>): string => {
    const text = language === "en" ? catalog[key] ?? key : key;
    // Substitute exactly once. Author text can contain braces or dollar signs.
    return text.replace(/\{(\d+)\}/g, (_, index) => String(args[Number(index)]));
  };
}
