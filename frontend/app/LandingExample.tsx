import { ScreenplayBlockText } from "./ScreenplayText";
import { landingExample } from "./sampleProject";

export function LandingExample() {
  return <ol className="landing-process">
    <li>
      <h3>Khoảnh khắc ban đầu</h3>
      <p>{landingExample.idea}</p>
    </li>
    <li>
      <h3>Câu hỏi gợi mở minh họa</h3>
      <p>{landingExample.question}</p>
      <p>Trong demo, ý tưởng đã đủ rõ để viết tiếp. Đây là một câu hỏi có thể dùng khi muốn làm rõ thêm.</p>
    </li>
    <li>
      <h3>Sửa lời thoại của mẹ</h3>
      <dl className="landing-comparison">
        <div><dt>Trước khi sửa</dt><dd>{landingExample.before}</dd></div>
        <div><dt>Sau khi sửa</dt><dd>{landingExample.after}</dd></div>
      </dl>
    </li>
  </ol>;
}

export function LandingScreenplay({ excerpt = false }: { excerpt?: boolean }) {
  const blocks = excerpt ? landingExample.sceneBlocks.slice(0, 1) : landingExample.sceneBlocks;
  return <>
    <h3 className="script-heading">{landingExample.sceneHeading}</h3>
    {blocks.map(block => <ScreenplayBlockText key={block.id} block={block} />)}
  </>;
}
