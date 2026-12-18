import { LanguagePicker } from "./UiLanguage";
import type { ReactNode } from "react";
import Image from "next/image";
import Link from "next/link";
import "./landing.css";

export default function LandingPage({ opening, example, screenplay }: {
  opening: ReactNode;
  example: ReactNode;
  screenplay: ReactNode;
}) {
  return <main className="landing">
    <header className="landing-hero">
      <nav className="landing-inner" aria-label="Trang giới thiệu">
        <p className="landing-brand">
          <svg width="32" height="32" viewBox="0 0 36 36" aria-hidden="true">
            <path fill="currentColor" d="M1 3h23v6H7v21H1zM11 13h23v6H17v14h-6zM21 23h10v6H21z" />
          </svg>
          FirstFrame
        </p>
        <a href="#vai-dau-mua">Vải đầu mùa</a>
        <a href="#kich-ban-mau">Kịch bản mẫu</a>
        <LanguagePicker />
        <Link href="/workspace">
          {process.env.NEXT_PUBLIC_AUTH_MODE === "google" ? "Đăng nhập" : "Không gian viết"}
          <span aria-hidden="true">↗</span>
        </Link>
      </nav>
      <div className="landing-inner landing-split">
        <div>
          <h1>
            Từ một <span>khoảnh khắc</span> <span>đời thường</span> đến <em><span>kịch bản</span> <span>phim ngắn</span></em> <span>đầu tiên</span>
          </h1>
          <p>FirstFrame giúp người mới viết phim ngắn bắt đầu từ điều họ thấy, nghe hoặc nhớ.</p>
          <div className="landing-actions">
            <Link className="landing-primary" href="/workspace">Bắt đầu viết <span aria-hidden="true">→</span></Link>
            <a className="landing-secondary" href="#vai-dau-mua">Xem một ví dụ</a>
          </div>
        </div>
        <figure className="landing-still" id="tranh" tabIndex={-1}>
          <div className="landing-frame">
            <div className="landing-script" id="trich-doan" tabIndex={-1}>{opening}</div>
            <Image src="/vai-dau-mua.webp" width={1440} height={1040} loading="eager" unoptimized
              alt="Huy dắt xe đạp chở hai túi vải qua cánh đồng." />
          </div>
          <figcaption>
            <cite>Vải đầu mùa</cite>
            <span>Ngoại · Đường về nhà</span>
            <span>Nội · Bếp nhà Huy</span>
            <a href="#trich-doan">Đọc trích đoạn <span aria-hidden="true">↗</span></a>
            <a href="#tranh">Xem tranh <span aria-hidden="true">↩</span></a>
          </figcaption>
        </figure>
      </div>
    </header>
    <section className="landing-inner landing-section" id="vai-dau-mua" tabIndex={-1}>
      <h2>Vải đầu mùa</h2>
      {example}
      <a className="landing-read" href="#kich-ban-mau">Đọc cảnh đã lưu <span aria-hidden="true">↓</span></a>
    </section>
    <section className="landing-inner landing-split landing-section" id="kich-ban-mau" tabIndex={-1}>
      <div>
        <h2>Kịch bản mẫu</h2>
        <p>FirstFrame đưa ra gợi ý. Bạn quyết định giữ gì, sửa gì và chọn bản nào để xuất PDF.</p>
      </div>
      <article className="landing-script" aria-label="Kịch bản Vải đầu mùa">
        {screenplay}
      </article>
      <Link className="landing-primary" href="/workspace">Bắt đầu viết</Link>
    </section>
  </main>;
}
