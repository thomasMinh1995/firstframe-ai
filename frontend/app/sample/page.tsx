import Link from "next/link";
import { ScreenplayBlockText } from "../ScreenplayText";
import { sampleIdea, sampleOutline, sampleSceneBlocks, sampleSceneHeading } from "../sampleProject";
import "../storyWorkspace.css";
import "../screenplay.css";

export default function SamplePage() {
  return <main className="page-shell story-workspace sample-project">
    <article className="workspace utility-content">
      <Link href="/workspace">Về không gian viết</Link>
      <h1>Vải đầu mùa</h1>
      <p>Một dự án mẫu từ ý tưởng đến kịch bản.</p>
      <section>
        <h2>Ý tưởng</h2>
        <p>{sampleIdea}</p>
      </section>
      <section>
        <h2>Dàn cảnh</h2>
        <ol>{sampleOutline.map(scene => <li key={scene.id}>{scene.text}</li>)}</ol>
      </section>
      <section>
        <h2>Kịch bản mẫu</h2>
        <h3 className="script-heading">{sampleSceneHeading}</h3>
        {sampleSceneBlocks.map(block => <ScreenplayBlockText key={block.id} block={block} />)}
      </section>
    </article>
  </main>;
}
