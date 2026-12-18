"use client";

import { toolsCopy } from "../toolsCopy";
import { problemOf, problemText, type Problem } from "../uiProblems";
import { useLabels, useUiLanguage } from "../UiLanguage";
import { useEffect, useState } from "react";
import Link from "next/link";
import { StoryFeedback } from "../StoryResultCards";
import { getDemoScenario, listDemoScenarios, type DemoScenario, type DemoStep, type DemoSummary } from "../demoApi";
import { sectionNames } from "../storyLabels";
import { systemMessage } from "../systemMessage";

const reviewLabels = {
  approved: "Đã duyệt chất lượng", unreviewed: "Chưa duyệt chất lượng",
  needs_revision: "Cần chỉnh sửa", rejected: "Bản ghi bị loại",
} as const;

export default function DemoPage() {
  const toolsText = useLabels(toolsCopy);
  const language = useUiLanguage();
  const [curated, setCurated] = useState(false);
  useEffect(() => { setCurated(new URLSearchParams(window.location.search).get("curated") === "true"); }, []);
  const [items, setItems] = useState<DemoSummary[]>([]);
  const [selected, setSelected] = useState("");
  const [scenario, setScenario] = useState<DemoScenario | null>(null);
  const [index, setIndex] = useState(0);
  const [refresh, setRefresh] = useState(0);
  const [listing, setListing] = useState(true);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<Problem | null>(null);

  useEffect(() => {
    let cancelled = false;
    setListing(true); setError(null);
    listDemoScenarios(curated).then((next) => {
      if (cancelled) return;
      setItems(next);
      setSelected((current) => next.some((item) => item.id === current) ? current : next[0]?.id ?? "");
    }).catch((caught) => {
      if (!cancelled) { setError(problemOf(caught,"demo_unavailable")); setItems([]); setSelected(""); }
    }).finally(() => { if (!cancelled) setListing(false); });
    return () => { cancelled = true; };
  }, [refresh, curated]);

  useEffect(() => {
    let cancelled = false;
    setScenario(null); setIndex(0);
    if (!selected) { setLoading(false); return; }
    setLoading(true); setError(null);
    getDemoScenario(selected, curated).then((next) => {
      if (!cancelled) setScenario(next);
    }).catch((caught) => {
      if (!cancelled) setError(problemOf(caught,"demo_unavailable"));
    }).finally(() => { if (!cancelled) setLoading(false); });
    return () => { cancelled = true; };
  }, [selected, refresh, curated]);

  const step = scenario?.steps[index];
  const busy = listing || loading;

  return <main className="page-shell"><div className="workspace demo-workspace">
    <header className="intro">
      <p className="eyebrow">{toolsText("FirstFrame · Demo local")}</p>
      <h1>{toolsText("Một ý tưởng, từng bước thành câu chuyện.")}</h1>
      <p className="summary">{toolsText("Chọn một kịch bản có sẵn rồi đi qua những lựa chọn và bản sửa đã ghi. Demo phát lại dữ liệu trên máy, không gọi OpenAI hay Ollama.")}</p>
      <Link className="demo-entry secondary" href="/workspace">{toolsText("Về không gian viết")}</Link>
    </header>

    <section className="panel form-stack" aria-label={toolsText("Chọn kịch bản demo")}>
      <a href="/datasets">{toolsText("Đánh giá và chọn mẫu dataset")}</a>
      <label className="review-choice"><input type="checkbox" checked={curated}
        onChange={(event) => setCurated(event.target.checked)} />{toolsText("Chỉ dùng mẫu tốt đã chọn cho demo")}</label>
      <label htmlFor="demo-picker">{toolsText("Kịch bản có sẵn")}</label>
      <div className="demo-picker-row">
        <select id="demo-picker" value={selected} disabled={listing || !items.length}
          onChange={(event) => setSelected(event.target.value)}>
          {!items.length && <option value="">{toolsText("Chưa có kịch bản")}</option>}
          {items.map((item) => <option key={item.id} value={item.id}>
            {item.title} · {item.step_count} {toolsText("bước")}
          </option>)}
        </select>
        <button className="secondary" disabled={busy} onClick={() => setRefresh((value) => value + 1)}>
          {toolsText("Tải lại danh sách")}
        </button>
      </div>
      <p>{toolsText("Đây là bản phát lại. Câu trả lời và nội dung sửa đã được ghi sẵn; demo không tạo phản hồi mới cho ý tưởng hoặc chỉnh sửa tùy ý.")}</p>
    </section>

    {busy && <p className="operation-status" role="status">{toolsText("Đang đọc kịch bản local…")}</p>}
    {error && <p className="error" role="alert">{problemText(error,language)}</p>}
    {!busy && !error && !items.length && <section className="panel empty-project">
      <h2>{toolsText("Chưa có workflow hoàn chỉnh để phát lại")}</h2>
      <p>{toolsText("Hãy xuất một lượt tạo bản phát triển thành công rồi tải lại danh sách. Các bản ghi lỗi hoặc chưa hoàn tất không xuất hiện ở đây. Khi lọc demo đã duyệt, hãy chọn các mẫu phân tích và tạo bản phát triển liên quan trong trang đánh giá dataset.")}</p>
    </section>}

    {!busy && scenario && step && <>
      <section className="panel demo-overview">
        <div className="demo-badges">
          <span className="result-pill">{toolsText("Đang phát lại · không gọi Firstframe")}</span>
          <span>{toolsText(reviewLabels[scenario.review_status as keyof typeof reviewLabels] ?? "Chưa duyệt chất lượng")}</span>
        </div>
        <h2>{scenario.title}</h2>
        <p>{scenario.description}</p>
        <p className="demo-source">{toolsText("Nguồn bản ghi:")} {scenario.models_used.map((model) =>
          `${providerLabel(model.provider)} · ${model.model}`).join("; ") || toolsText("Chưa có thông tin model")}.</p>
        <progress value={index + 1} max={scenario.steps.length}
          aria-label={(toolsText("Đang xem bước {0} trên {1}", index + 1, scenario.steps.length))} />
      </section>

      <nav className="demo-steps" aria-label={toolsText("Các bước của kịch bản")}>
        <ol>{scenario.steps.map((item, position) => <li key={position}>
          <button className={position === index ? "demo-step is-current" : "demo-step secondary"}
            aria-current={position === index ? "step" : undefined} onClick={() => setIndex(position)}>
            <span>{position + 1}</span>{item.title}
          </button>
        </li>)}</ol>
      </nav>

      <div className="demo-controls">
        <button className="secondary" disabled={index === 0} onClick={() => setIndex(index - 1)}>{toolsText("Bước trước")}</button>
        <p role="status">{toolsText("Bước")} {index + 1} / {scenario.steps.length}</p>
        {index < scenario.steps.length - 1
          ? <button onClick={() => setIndex(index + 1)}>{toolsText("Tiếp:")} {scenario.steps[index + 1].title}</button>
          : <button onClick={() => setIndex(0)}>{toolsText("Xem lại từ đầu")}</button>}
      </div>

      <section className="panel form-stack demo-content" aria-labelledby="demo-step-title">
        <h2 id="demo-step-title">{step.title}</h2>
        {step.description && <p>{systemMessage(step.description)}</p>}
        {!!step.models_used.length && <p className="demo-source">{toolsText("Kết quả đã ghi từ")} {step.models_used.map((model) =>
          `${providerLabel(model.provider)} · ${model.model}`).join("; ")}.</p>}
        <StepContent step={step} />
      </section>
      {step.feedback && <div className="feedback-section">
        <StoryFeedback evaluation={step.feedback} uiLanguage={language} />
      </div>}
      {index === scenario.steps.length - 1 && <p className="operation-status" role="status">
        {toolsText("Đã xem hết kịch bản. Bạn có thể xem lại hoặc chọn một câu chuyện khác.")}
      </p>}
    </>}
  </div></main>;
}

function StepContent({ step }: { step: DemoStep }) {
  const sectionLabels = sectionNames(useUiLanguage());
  const toolsText = useLabels(toolsCopy);
  return <>
    {step.idea && <p className="preserve-lines">{step.idea}</p>}
    {!!step.constraints.length && <div><h3>{toolsText("Điều tác giả muốn giữ")}</h3>
      <ul>{step.constraints.map((constraint, i) => <li key={i}>{constraint}</li>)}</ul>
    </div>}
    {step.analysis && <>
      <p className="preserve-lines">{step.analysis.summary}</p>
      {!!step.analysis.notes.length && <details><summary>{toolsText("Những ghi nhận đã có")}</summary>
        {step.analysis.notes.map((note, i) => <p className="preserve-lines" key={i}>
          <strong>{note.label}: </strong>{note.content}
        </p>)}
      </details>}
      {!!step.analysis.missing_information.length ? <div><h3>{toolsText("Câu hỏi cần làm rõ")}</h3>
        <ol>{step.analysis.missing_information.map((question, i) => <li key={i}>{question}</li>)}</ol>
      </div> : <p>{toolsText("Brief đã đủ rõ trong lượt phân tích này; không có câu hỏi bổ sung.")}</p>}
    </>}
    {!!step.answers.length && <div className="demo-answers">
      {step.answers.map((answer, i) => <article className="question-block" key={i}>
        <h3>{answer.question}</h3><p className="preserve-lines">{answer.answer}</p>
      </article>)}
    </div>}
    {step.draft && <>
      <h3 className="story-title">{step.draft.title}</h3>
      <p className="logline preserve-lines">{step.draft.logline}</p>
      {step.draft.sections.map((section, i) => <article className="story-section" key={i}>
        <h3>{sectionLabels[section.title] ?? section.title}</h3>
        <p className="preserve-lines">{section.content}</p>
      </article>)}
    </>}
  </>;
}

function providerLabel(provider: string) {
  return ({ openai: "OpenAI", ollama: "Ollama" } as Record<string, string>)[provider] ?? provider;
}
