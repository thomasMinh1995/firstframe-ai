"use client";

import { useLabels } from "./UiLanguage";
import { sampleCopy } from "./sampleCopy";

export function SampleTourLink({newTab = true}: {newTab?:boolean}) {
  const t = useLabels(sampleCopy);
  const text = t("Thử Vải đầu mùa · Từ ý tưởng đến PDF");
  return <a className="sample-tour-link" href="/sample/tour" target={newTab ? "_blank" : undefined}
    rel={newTab ? "noopener" : undefined} aria-label={newTab ? text + " (" + t("Mở trong thẻ mới") + ")" : text}>
    {text}{newTab && <small aria-hidden="true"> ↗ {t("Mở trong thẻ mới")}</small>}
  </a>;
}
