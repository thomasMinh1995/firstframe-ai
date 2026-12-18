"use client";

import { toolsCopy } from "../toolsCopy";
import { useLabels } from "../UiLanguage";
import Link from "next/link";
import "../storyWorkspace.css";

export default function ToolsPage() {
  const toolsText = useLabels(toolsCopy);
  return <main className="page-shell story-workspace tools-index">
    <div className="workspace utility-content">
      <Link href="/workspace">{toolsText("Về không gian viết")}</Link>
      <h1>{toolsText("Công cụ")}</h1>
      <nav aria-label={toolsText("Công cụ FirstFrame")}>
        <Link href="/demo">{toolsText("Demo nội bộ")}</Link>
        <Link href="/datasets">{toolsText("Đánh giá chất lượng dataset")}</Link>
        <Link href="/prototype">{toolsText("Prototype tương tác")}</Link>
      </nav>
    </div>
  </main>;
}
