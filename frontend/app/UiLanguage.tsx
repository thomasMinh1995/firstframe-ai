"use client";

import { createContext, useContext, useState, type ReactNode } from "react";
import { interfaceCopy, readUiLanguage, uiCookie, type UiLanguage } from "./language";

type Preference = {
  language: UiLanguage;
  select?: (language: UiLanguage) => void;
};
const UiContext = createContext<Preference>({ language: "vi" });
export function useUiLanguage() {
  return useContext(UiContext).language;
}

// The source label is a typed key. Call only for interface copy, never for project text.
export function useLabels<T extends Record<string, string>>(catalog: T) {
  const language = useUiLanguage();
  return (key: keyof T & string) => language === "en" ? catalog[key] ?? key : key;
}

export function UiLanguageProvider({ initial, enabled, children }: {
  initial: UiLanguage; enabled: boolean; children: ReactNode;
}) {
  const [language, setLanguage] = useState(initial);
  const [announcement, announce] = useState("");
  function select(next: UiLanguage) {
    const copy = interfaceCopy[next];
    setLanguage(next);
    document.documentElement.lang = next;
    document.title = copy.title;
    document.querySelector('meta[name="description"]')?.setAttribute("content", copy.description);
    let saved = false;
    try {
      const value = `${uiCookie}=${next}`;
      const secure = location.protocol === "https:" ? "; Secure" : "";
      document.cookie = `${value}; Path=/; Max-Age=31536000; SameSite=Lax${secure}`;
      saved = document.cookie.split(";").some(entry => entry.trim() === value);
    } catch { /* Some private contexts disable cookie access. */ }
    announce(saved ? copy.changed : copy.temporary);
  }
  return <UiContext.Provider value={{ language, select: enabled ? select : undefined }}>
    {children}
    {enabled && <span className={announcement === interfaceCopy[language].temporary
      ? "language-warning" : "language-announcement"} role="status">{announcement}</span>}
  </UiContext.Provider>;
}

export function LanguagePicker() {
  const { language, select } = useContext(UiContext);
  if (!select) return null;
  return <select id="ui-language" aria-label={interfaceCopy[language].label}
    value={language} onChange={event => select(readUiLanguage(event.target.value))}>
    <option lang="vi" value="vi">Tiếng Việt</option>
    <option lang="en" value="en">English</option>
  </select>;
}
