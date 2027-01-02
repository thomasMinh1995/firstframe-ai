"use client";

import { feedbackCopy } from "./feedbackCopy";
import { useLabels, useUiLanguage } from "./UiLanguage";
import type { EvaluationFinding } from "./apiClient";
import type { Feedback, FeedbackSource, StoryDraft } from "./projectsApi";
import { splitStorySection } from "./StoryPlanEditor";
import { readRevisionNotes, validatedTargets } from "./revisionNotes";
import { feedbackGuidance } from "./storyLabels";

// Interpret only the server's exact quoted anchors; legacy prose remains general feedback.
export function anchoredReview(finding: EvaluationFinding, source: FeedbackSource | null | undefined) {
  if (!source) return null;
  const narrative = source.draft.sections.some(s => ["Beginning", "Middle", "Ending"].includes(s.title));
  let position = 0;
  const cards = source.draft.sections.flatMap((section, index) => {
    const onPath = !narrative || ["Beginning", "Middle", "Ending"].includes(section.title);
    const spans = onPath ? splitStorySection(section.content) : [{ start: 0, end: section.content.length }];
    return spans.flatMap((span, part) => {
      const prefix = onPath ? `Card ${++position} · ` : "";
      if (!section.content.slice(span.start, span.end).trim()) return [];
      const vi = ({ Beginning: "Mở đầu", Middle: "Phần giữa", Ending: "Kết thúc" } as Record<string, string>)[section.title] ?? section.title;
      return [...new Set([vi, section.title])].map(title => ({
        id: `section-${index}${part ? `-part-${part}` : ""}`,
        quote: `${prefix}${title}${spans.length > 1 ? ` · ${part + 1}` : ""}: “${section.content.slice(span.start, span.end)}”`,
      }));
    });
  });
  for (const key of ["title", "logline"] as const) if (source.draft[key].trim()) cards.push({ id: `draft-${key}`, quote: `${key}: “${source.draft[key]}”` });
  const primary = cards.find(card => finding.message.startsWith(card.quote));
  if (!primary) return null;
  let remaining = finding.message.slice(primary.quote.length);
  const ids = [primary.id];
  while (remaining.startsWith(" ↔ ") && ids.length < 3) {
    const related = cards.find(card => remaining.startsWith(` ↔ ${card.quote}`));
    if (!related || ids.includes(related.id)) return null;
    ids.push(related.id); remaining = remaining.slice(3 + related.quote.length);
  }
  const decisions = [
    { vi: "Ý tưởng", en: "Idea", text: source.context.idea },
    ...source.context.constraints.map((text, i) => ({ vi: `Giới hạn ${i + 1}`, en: `Constraint ${i + 1}`, text })),
    ...source.context.clarifications.map(item => ({ en: item.input_index === null ? "Saved decision" : `Clarification ${item.input_index + 1}`,
      vi: item.input_index === null ? "Lựa chọn đã lưu" : `Làm rõ ${item.input_index + 1}`, text: item.answer })),
  ];
  const allDecisions = decisions.filter(item => item.text.trim()).flatMap(item => [item.vi, item.en].map(label => ({ ...item, label })));
  const decision = allDecisions.find(item => remaining.startsWith(`\n${item.label}: “${item.text}”\n`));
  if (!decision) return null;
  return { cardIds: ids, decision, observation: remaining.slice(`\n${decision.label}: “${decision.text}”\n`.length), original: finding.message };
}

export function storyFeedbackPreviews(evaluation: Feedback, source: FeedbackSource) {
  const previews = new Map<string, string>();
  function add(id: string | undefined, observation: string) {
    if (id && observation.trim() && !previews.has(id)) previews.set(id, observation);
  }
  const notes = readRevisionNotes(evaluation);
  if (notes) {
    for (const note of notes) {
      const [target] = validatedTargets(note, source, evaluation.artifact_id) ?? [];
      add(target?.target_id, note.observation);
    }
  } else {
    for (const finding of evaluation.findings ?? []) {
      const review = anchoredReview(finding, source);
      if (review) add(review.cardIds[0], review.observation);
    }
  }
  return previews;
}

export function ReviewPlanButton({draft, manual, onReview}: {
  draft: StoryDraft | null; manual: boolean; onReview: () => void;
}) {
  const text = useLabels(feedbackCopy);
  return draft?.sections.some(section => section.content.trim())
    ? <button type="button" data-tour-review style={{minHeight:44}} onClick={onReview}>
      {manual ? text("Góp ý khung đã lưu") : text("Nhận phản hồi trên bản hiện tại")}
    </button>
    : <p className="storage-note" role="status">{text("Viết ít nhất một phần của khung để nhận góp ý.")}</p>;
}

export function CardFeedback({ cardId, label, evaluation, source, current, selected, onClose, draft, manual, onReview }: {
  draft: StoryDraft | null; manual: boolean; cardId: string; label: string; evaluation: Feedback | null; source: FeedbackSource | null | undefined;
  current: boolean; selected?: Pick<EvaluationFinding, "message"> | null; onClose: () => void; onReview: () => void;
}) {
  const language = useUiLanguage();
  const feedbackText = useLabels(feedbackCopy);
  const notes = evaluation ? readRevisionNotes(evaluation) : null;
  const cardNotes = current ? notes?.flatMap(note => {
    const targets = validatedTargets(note, source, evaluation?.artifact_id, language);
    return targets?.some(target => target.target_id === cardId) ? [{ note, targets }] : [];
  }) ?? [] : [];
  const entries = current && notes === null ? (evaluation?.findings ?? []).flatMap(finding => {
    const review = anchoredReview(finding, source);
    return review?.cardIds.includes(cardId) ? [{ finding, review }] : [];
  }) : [];
  return <aside className="card-feedback" aria-label={feedbackText("Góp ý cạnh {0}", label)}>
    <header><div><span className="eyebrow">{feedbackText("FirstFrame góp ý · tham khảo")}</span><h4>{label}</h4></div>
      <button type="button" className="secondary" aria-label={feedbackText("Đóng góp ý cạnh card")} onClick={onClose}>{feedbackText("Đóng")}</button></header>
    {!current && <p className="form-message" role="status">{evaluation ? feedbackText("Nội dung đã thay đổi. Góp ý cũ thuộc bản trước.") : feedbackText("Chưa có góp ý cho bản này.")}</p>}
    {cardNotes.map(({ note, targets }) => <div key={note.note_id} className="card-feedback-item">
      <h5>{feedbackText("Đối chiếu với quyết định của bạn")}</h5>
      <div className="card-feedback-sources">
        <div>
          <p><strong>{note.decision_id === "idea" ? feedbackText("Ý tưởng đã lưu") : feedbackText("Quyết định đã lưu")}</strong></p>
          {note.decision_question && <p className="preserve-lines">{note.decision_question}</p>}
          <blockquote lang="" className="preserve-lines">{note.decision_quote}</blockquote>
        </div>
        <div>
          <p><strong>{feedbackText("Bản thảo đang đối chiếu")}</strong></p>
          <div data-review-target={targets[0].target_id}>
            <p><strong>{feedbackText("Đoạn được nhận xét:")} </strong>{targets[0].label}</p>
            <blockquote lang="" className="preserve-lines">{targets[0].quote}</blockquote>
          </div>
          {targets[0].target_id !== cardId && <p className="storage-note">{feedbackText("Card đang mở là ngữ cảnh đối chiếu; nhận xét chính thuộc")} {targets[0].label}.</p>}
          {targets.slice(1).map(target => <div key={target.target_id}>
            <p><strong>{feedbackText("Ngữ cảnh đối chiếu:")} </strong>{target.label}</p>
            <blockquote lang="" className="preserve-lines">{target.quote}</blockquote>
          </div>)}
        </div>
      </div>
      <p><strong>{feedbackText("Câu hỏi đối chiếu:")} </strong>{note.decision_id === "idea"
        ? feedbackText("Đoạn này thể hiện ý tưởng đã lưu như thế nào?")
        : feedbackText("Đoạn này cho thấy điều gì về quyết định đã lưu?")}</p>
      <details>
        <summary>{feedbackText("Xem nhận xét của Firstframe")}</summary>
        <p>{note.comparison === "uncertain" ? feedbackText("Chưa đủ căn cứ — cần làm rõ") : feedbackText("Điều có thể trái lựa chọn của bạn")}</p>
        <p className="preserve-lines">{note.observation}</p>
        {note.comparison === "uncertain" && <p>{feedbackText("Chưa xác định đây là lỗi. Bạn có thể giữ nguyên hoặc làm rõ ý định.")}</p>}
        {note.suggestion.trim() && <p className="preserve-lines"><strong>{feedbackText("Gợi ý tùy chọn:")} </strong>{note.suggestion}</p>}
      </details>
    </div>)}
    {entries.map(({ finding, review }) => {
      return <div key={finding.criterion_id} className="card-feedback-item">
        <p className="feedback-source-label">{feedbackText("Dựa trên")} {review.decision[language]}</p>
        <p className="preserve-lines">{review.observation}</p>
        <details><summary>{feedbackText("Xem nguồn đối chiếu")}</summary><p className="preserve-lines">{review.decision.text}</p>
          <p className="preserve-lines">{review.original}</p></details>
      </div>;
    })}
    {current && !entries.length && !cardNotes.length && <p>{feedbackText("Chưa có nhận xét riêng cho card này. Góp ý chung nằm trong phần “Toàn bộ góp ý”.")}</p>}
    {!current && selected && <details><summary>{feedbackText("Góp ý trước đó đang tham khảo")}</summary><p className="preserve-lines">{selected.message}</p></details>}
    <p>{feedbackGuidance[language]}</p>
    <ReviewPlanButton draft={draft} manual={manual} onReview={onReview} />
    <p className="storage-note">{feedbackText("Bạn quyết định sửa hay giữ. Thao tác này lưu nội dung hiện tại trước khi gửi đến Firstframe.")}</p>
  </aside>;
}
