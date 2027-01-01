"use client";

import { useUiLanguage, useLabels } from "../UiLanguage";
import Link from "next/link";
import { SampleTourLink } from "../SampleTourLink";
import { ScreenplayBlockText } from "../ScreenplayText";
import { examples, landingCopy } from "../landingCopy";
import "../storyWorkspace.css";
import "../screenplay.css";

export default function SamplePage() {
  const { sampleIdea, sampleOutline, sampleSceneBlocks, sampleSceneHeading } = examples[useUiLanguage()];
  const t = useLabels(landingCopy);
  return <main className="page-shell story-workspace sample-project">
    <article className="workspace utility-content">
      <Link href="/workspace">{t("Về không gian viết")}</Link>
      <h1>{t("Vải đầu mùa")}</h1>
      <p>{t("Một dự án mẫu từ ý tưởng đến kịch bản.")}</p>
      <SampleTourLink newTab={false}/>
      <section>
        <h2>{t("Ý tưởng")}</h2>
        <p>{sampleIdea}</p>
      </section>
      <section>
        <h2>{t("Dàn cảnh")}</h2>
        <ol>{sampleOutline.map(scene => <li key={scene.id}>{scene.text}</li>)}</ol>
      </section>
      <section>
        <h2>{t("Kịch bản mẫu")}</h2>
        <h3 className="script-heading">{sampleSceneHeading}</h3>
        {sampleSceneBlocks.map(block => <ScreenplayBlockText key={block.id} block={block} />)}
      </section>
    </article>
  </main>;
}
