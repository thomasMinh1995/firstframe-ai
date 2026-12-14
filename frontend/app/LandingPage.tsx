import type { ReactNode } from "react";
import Link from "next/link";
import "./landing.css";

export default function LandingPage({ opening, example, screenplay }: {
  opening: ReactNode;
  example: ReactNode;
  screenplay: ReactNode;
}) {
  return <main className="landing">
    <header className="landing-hero">
      <div className="landing-inner landing-split">
        <div>
          <p className="landing-brand">FirstFrame</p>
          <h1>
            Từ một <span>khoảnh khắc</span> <span>đời thường</span> đến <span>kịch bản</span> <span>phim ngắn</span> đầu tiên
          </h1>
          <p>FirstFrame giúp người mới viết phim ngắn bắt đầu từ điều họ thấy, nghe hoặc nhớ.</p>
          <div className="landing-actions">
            <Link className="landing-primary" href="/workspace">Bắt đầu viết</Link>
            <a className="landing-secondary" href="#vai-dau-mua">Xem một ví dụ</a>
          </div>
        </div>
        <figure className="landing-script">
          <figcaption>Trích đoạn Vải đầu mùa</figcaption>
          {opening}
        </figure>
      </div>
    </header>
    <section className="landing-inner landing-section" id="vai-dau-mua" tabIndex={-1}>
      <h2>Vải đầu mùa</h2>
      {example}
    </section>
    <section className="landing-inner landing-split landing-section">
      <div>
        <h2>Kịch bản mẫu</h2>
        <p>FirstFrame đưa ra gợi ý. Bạn quyết định giữ gì, sửa gì và chọn bản nào để xuất PDF.</p>
      </div>
      <article className="landing-script" aria-label="Kịch bản Vải đầu mùa">
        {screenplay}
      </article>
    </section>
    <footer className="landing-inner landing-section">
      <Link className="landing-primary" href="/workspace">Bắt đầu viết</Link>
    </footer>
  </main>;
}
