"use client";

import { LanguagePicker, useLabels, useUiLanguage } from "./UiLanguage";
import { landingCopy } from "./landingCopy";
import type { ReactNode } from "react";
import Image from "next/image";
import Link from "next/link";
import "./landing.css";

export default function LandingPage({ opening, example, screenplay }: {
  opening: ReactNode;
  example: ReactNode;
  screenplay: ReactNode;
}) {
  const t = useLabels(landingCopy);
  const language = useUiLanguage();
  return <main className="landing">
    <header className="landing-hero">
      <nav className="landing-inner" aria-label={t("Trang giới thiệu")}>
        <p className="landing-brand">
          <svg width="32" height="32" viewBox="0 0 36 36" aria-hidden="true">
            <path fill="currentColor" d="M1 3h23v6H7v21H1zM11 13h23v6H17v14h-6zM21 23h10v6H21z" />
          </svg>
          FirstFrame
        </p>
        <a href="#vai-dau-mua">{t("Vải đầu mùa")}</a>
        <a href="#kich-ban-mau">{t("Kịch bản mẫu")}</a>
        <LanguagePicker />
        <Link href="/workspace">
          {process.env.NEXT_PUBLIC_AUTH_MODE === "google" ? t("Đăng nhập") : t("Không gian viết")}
          <span aria-hidden="true">↗</span>
        </Link>
      </nav>
      <div className="landing-inner landing-split">
        <div>
          <h1>
            {language === "en"
              ? <>Turn an <span>everyday moment</span> into your first <em>short screenplay</em></>
              : <>Từ một <span>khoảnh khắc</span> <span>đời thường</span> đến <em><span>kịch bản</span> <span>phim ngắn</span></em> <span>đầu tiên</span></>}
          </h1>
          <p>{t("FirstFrame giúp người mới viết phim ngắn bắt đầu từ điều họ thấy, nghe hoặc nhớ.")}</p>
          <div className="landing-actions">
            <Link className="landing-primary" href="/workspace">{t("Bắt đầu viết")} <span aria-hidden="true">→</span></Link>
            <a className="landing-secondary" href="#vai-dau-mua">{t("Xem một ví dụ")}</a>
          </div>
        </div>
        <figure className="landing-still" id="tranh" tabIndex={-1}>
          <div className="landing-frame">
            <div className="landing-script" id="trich-doan" tabIndex={-1}>{opening}</div>
            <Image src="/vai-dau-mua.webp" width={1440} height={1040} loading="eager" unoptimized
              alt={t("Huy dắt xe đạp chở hai túi vải qua cánh đồng.")} />
          </div>
          <figcaption>
            <cite>{t("Vải đầu mùa")}</cite>
            <span>{t("Ngoại · Đường về nhà")}</span>
            <span>{t("Nội · Bếp nhà Huy")}</span>
            <a href="#trich-doan">{t("Đọc trích đoạn")} <span aria-hidden="true">↗</span></a>
            <a href="#tranh">{t("Xem tranh")} <span aria-hidden="true">↩</span></a>
          </figcaption>
        </figure>
      </div>
    </header>
    <section className="landing-inner landing-section" id="vai-dau-mua" tabIndex={-1}>
      <h2>{t("Vải đầu mùa")}</h2>
      {example}
      <a className="landing-read" href="#kich-ban-mau">{t("Đọc cảnh đã lưu")} <span aria-hidden="true">↓</span></a>
    </section>
    <section className="landing-inner landing-split landing-section" id="kich-ban-mau" tabIndex={-1}>
      <div>
        <h2>{t("Kịch bản mẫu")}</h2>
        <p>{t("FirstFrame đưa ra gợi ý. Bạn quyết định giữ gì, sửa gì và chọn bản nào để xuất PDF.")}</p>
      </div>
      <article className="landing-script" aria-label={t("Kịch bản Vải đầu mùa")}>
        {screenplay}
      </article>
      <Link className="landing-primary" href="/workspace">{t("Bắt đầu viết")}</Link>
    </section>
  </main>;
}
