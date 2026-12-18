"use client";

import { briefCopy } from "./briefCopy";
import { useLabels } from "./UiLanguage";
export function ClarificationConversation({ summary, questions, answers, onChange, onAskMore, onConfirm, confirmLabel, onEditBrief, idea, constraints = [], retained = [], aiSuggestions = [], hasDraft = false, thinking = false, creatingScreenplay = false, idPrefix = "" }: {
  idPrefix?:string;creatingScreenplay?: boolean; thinking?: boolean; summary: string; questions: string[]; answers: string[]; onChange: (index: number, value: string) => void;
  onAskMore?: () => void; onConfirm?: () => void; confirmLabel?:string; onEditBrief?: () => void; confirmationKey?: string;
  idea?: string; constraints?: string[]; retained?: { question: string; answer: string }[]; aiSuggestions?: string[]; hasDraft?: boolean;
}) {
  const briefText = useLabels(briefCopy);
  const pending = questions.filter((_, i) => !answers[i]?.trim()).length;
  return <div className="clarification-conversation" aria-busy={thinking}>
    <fieldset className="conversation-content" disabled={thinking}>
      <section className="clarification-summary" aria-labelledby={`${idPrefix}understanding-title`}>
        <h3 id={`${idPrefix}understanding-title`} tabIndex={-1}>{briefText("Điều FirstFrame đã hiểu")}</h3>
        <p className="preserve-lines">{summary}</p>
        <p className="storage-note">{briefText("Đây là cách Firstframe hiểu ý tưởng, bạn có thể sửa nguồn bên dưới nếu chưa đúng.")}</p>
        {onEditBrief && <button type="button" className="secondary" onClick={onEditBrief}>{briefText("Chỉnh ý tưởng và điều muốn giữ")}</button>}
      </section>
      <details><summary>{briefText("Thông tin bạn đã nêu")}</summary>
        <p className="preserve-lines">{idea}</p>
        {!!constraints.filter(Boolean).length && <ul>{constraints.filter(Boolean).map((c,i)=><li key={i}>{c}</li>)}</ul>}
        {retained.map((c,i)=><p key={i}><strong>{c.question}</strong><br />{c.answer}</p>)}
      </details>
      {!!aiSuggestions.length && <aside className="revision-note" aria-label={briefText("Gợi ý của Firstframe chưa xác nhận")}>
        <h3>{briefText("Firstframe có thể đề xuất")}</h3>
        <ul>{aiSuggestions.map((s,i)=><li key={i}>{s}</li>)}</ul>
        <p>{briefText("Đây chưa phải lựa chọn của bạn. Chỉ nhập vào câu trả lời nếu bạn muốn chọn hướng đó.")}</p>
      </aside>}
      {!!questions.length && <>
        <h3>{briefText("Lựa chọn của bạn")}</h3>
        <p>{briefText("Trả lời phần bạn muốn quyết định. Bỏ trống để Firstframe đề xuất.")}</p>
        <ol className="clarification-thread" aria-label={briefText("Các câu hỏi làm rõ")}>
          {questions.map((question, i) => {
            const decided = !!answers[i]?.trim();
            const answerId = `${idPrefix}answer-${i}`;
            return <li key={i} className="clarification-current">
              <label htmlFor={answerId}>{question}</label>
              <p id={`${answerId}-state`} className="clarification-decision-state" data-decided={decided}>
                {decided ? briefText("Bạn đã quyết") : briefText("Còn mở cho Firstframe đề xuất")}
              </p>
              <textarea className="short-textarea" id={answerId} aria-describedby={`${answerId}-state`}
                rows={3} maxLength={2000} value={answers[i] ?? ""}
                onChange={e => onChange(i, e.target.value)} placeholder={briefText("Có thể để mở…")} />
            </li>;
          })}
        </ol>
      </>}
      {thinking && <p role="status">{briefText("FirstFrame đang đọc ý tưởng…")}</p>}
      <div id={`${idPrefix}clarification-complete`} tabIndex={-1} className="clarification-complete">
        <p role="status">{pending > 0 && !thinking && <strong>{briefText("Chờ bạn trả lời ·")} </strong>}{questions.length
          ? briefText("{0} đã quyết · {1} còn mở cho Firstframe đề xuất", questions.length - pending, pending)
          : briefText("Đã đủ thông tin để tiếp tục.")}</p>
        <div className="clarification-actions">
          {onConfirm && <button type="button" data-tour-action="plan" onClick={onConfirm}>
            {confirmLabel ?? (creatingScreenplay ? briefText("Tiếp tục tạo bản nháp") : pending ? briefText("Tạo story plan với phần còn để mở") : hasDraft ? briefText("Tạo đề xuất story plan mới") : briefText("Tạo story plan"))}
          </button>}
          {onAskMore && questions.length < 20 && <button type="button" className="secondary" onClick={onAskMore}>{briefText("Làm rõ thêm nếu cần")}</button>}
        </div>
        {creatingScreenplay && <p className="storage-note">{briefText("Bước tiếp theo tạo dàn cảnh và nội dung kịch bản.")}</p>}
        {hasDraft && !creatingScreenplay && <p className="storage-note">{briefText("Bản đề xuất mới được giữ riêng để bạn đọc và chọn nhận.")}</p>}
      </div>
    </fieldset>
  </div>;
}
