import Link from "next/link";
import "../storyWorkspace.css";

export default function ToolsPage() {
  return <main className="page-shell story-workspace tools-index">
    <div className="workspace utility-content">
      <Link href="/workspace">Về không gian viết</Link>
      <h1>Công cụ</h1>
      <nav aria-label="Công cụ FirstFrame">
        <Link href="/demo">Demo nội bộ</Link>
        <Link href="/datasets">Đánh giá chất lượng dataset</Link>
        <Link href="/prototype">Prototype tương tác</Link>
      </nav>
    </div>
  </main>;
}
