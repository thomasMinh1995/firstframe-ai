"use client";

import { useUiLanguage, useLabels } from "./UiLanguage";
import { ScreenplayBlockText } from "./ScreenplayText";
import { examples, landingCopy } from "./landingCopy";

export function LandingExample() {
  const { landingExample } = examples[useUiLanguage()];
  const t = useLabels(landingCopy);
  return <ol className="landing-process">
    <li>
      <h3>{t("Khoảnh khắc ban đầu")}</h3>
      <p>{landingExample.idea}</p>
    </li>
    <li>
      <h3>{t("Câu hỏi gợi mở minh họa")}</h3>
      <p>{landingExample.question}</p>
      <p>{t("Trong demo, ý tưởng đã đủ rõ để viết tiếp. Đây là một câu hỏi có thể dùng khi muốn làm rõ thêm.")}</p>
    </li>
    <li>
      <h3>{t("Sửa lời thoại của mẹ")}</h3>
      <dl className="landing-comparison">
        <div><dt>{t("Trước khi sửa")}</dt><dd>{landingExample.before}</dd></div>
        <div><dt>{t("Sau khi sửa")}</dt><dd>{landingExample.after}</dd></div>
      </dl>
    </li>
  </ol>;
}

export function LandingScreenplay({ excerpt = false }: { excerpt?: boolean }) {
  const { landingExample } = examples[useUiLanguage()];
  const blocks = excerpt ? landingExample.sceneBlocks.slice(0, 1) : landingExample.sceneBlocks;
  return <>
    <h3 className="script-heading">{landingExample.sceneHeading}</h3>
    {blocks.map(block => <ScreenplayBlockText key={block.id} block={block} />)}
  </>;
}
