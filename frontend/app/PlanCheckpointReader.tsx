"use client";
import {WritingNotice} from "./WritingNotice";

import { planCopy } from "./planCopy";
import { useLabels, useUiLanguage } from "./UiLanguage";
import type {AuthorContext, PlanGeneration} from "./projectsApi";
import {StoryFeedback} from "./StoryResultCards";
import {sectionNames} from "./storyLabels";
import {problemText} from "./uiProblems";

export type PlanReading = {
  projectId: string;
  generation: PlanGeneration;
  status: "pending" | "reviewed" | "failed" | "unknown" | "cancelled";
};

export function PlanSourceChoices({context}: {context: AuthorContext}) {
  const planText = useLabels(planCopy);
  return <section className="feedback-context" aria-label={planText("Ý đồ của bạn")}>
    <h3>{planText("Ý đồ của bạn")}</h3>
    <p className="preserve-lines">{context.idea}</p>
    {!!context.constraints.length && <ul>{context.constraints.map((value, index) => <li key={index}>{value}</li>)}</ul>}
    <h4>{planText("Bạn đã quyết")}</h4>
    {context.clarifications.length ? <ul>{context.clarifications.map((item, index) => <li key={index} className="preserve-lines">
      <strong>{item.question}</strong><br /><span>{item.answer}</span>
    </li>)}</ul> : <p>{planText("Chưa chốt câu trả lời nào.")}</p>}
    <h4>{planText("Để Firstframe đề xuất")}</h4>
    {context.pending_questions.length ? <ul>{context.pending_questions.map(item => <li key={item.input_index}>{item.question}</li>)}</ul>
      : <p>{planText("Không có câu hỏi để mở.")}</p>}
  </section>;
}

export function PlanCheckpointReader({reading, isolated, onClose, stopping = false, firstProposal = false, onUse, onEditIntent}: {
  reading: PlanReading; isolated?:boolean; stopping?:boolean; onClose: () => void; firstProposal?: boolean; onUse?: () => void; onEditIntent?: () => void;
}) {
  const planText = useLabels(planCopy);
  const language = useUiLanguage();
  const sectionLabels = sectionNames(language);
  const {generation, status} = reading;
  const label = stopping ? (language === "vi" ? "Đang dừng góp ý…" : "Stopping feedback…") : status === "pending" ? planText("Đang góp ý") : status === "reviewed" ? planText("Góp ý đã lưu")
    : status === "cancelled" ? (language === "vi" ? "Đã dừng góp ý. Khung truyện vẫn được giữ." : "Feedback stopped. Your story plan is saved.")
    : status === "failed" && (generation.critic_error_code === "unsafe_suggestion" || generation.critic_error_code === "generated_language_mismatch") ? problemText({code: generation.critic_error_code, planReview:true}, language)
    : status === "failed" ? planText("Chưa có góp ý hợp lệ") : planText("Chưa rõ kết quả góp ý");
  return <section className="panel form-stack plan-checkpoint-reader" aria-labelledby={isolated?undefined:"workspace-draft"}>
    <h2 id={isolated?undefined:"workspace-draft"} data-tour={firstProposal ? "draft" : undefined} tabIndex={-1}>{generation.applied_revision === null && !firstProposal ? planText("Đề xuất Story plan đã lưu") : planText("Story plan đã lưu")}</h2>
    <p role="status" aria-live="polite">{label}</p>
    <button type="button" className="secondary" onClick={onClose}>{planText("Đóng bản đọc sớm · Xem bản đang viết và đề xuất đã lưu")}</button>
    <p className="storage-note">{planText("Bản đọc theo nguồn lúc tạo. Đọc không nhận đề xuất, lưu sửa hoặc chọn bản xuất PDF.")}</p>
    {firstProposal && <><p className="storage-note">{planText("Đề xuất của Firstframe · Chờ bạn chọn")}</p>
      <PlanSourceChoices context={generation.context} />
    </>}
    <WritingNotice source={generation} stage="planning" />
    <h3>{generation.draft.title}</h3>
    <p id={isolated?undefined:"plan-checkpoint-logline"} tabIndex={-1} className="preserve-lines">{generation.draft.logline}</p>
    {generation.draft.sections.map((section, i) => <div key={i}>
      <h3>{sectionLabels[section.title] ?? section.title}</h3>
      <p className="preserve-lines">{section.content}</p>
    </div>)}
    {status === "reviewed" && generation.feedback && generation.feedback_source &&
      <StoryFeedback evaluation={generation.feedback} uiLanguage={language} source={generation.feedback_source} />}
    {firstProposal && <div className="intent-actions">
      <button type="button" disabled={!onUse} onClick={onUse}>{planText("Dùng khung này")}</button>
      <button type="button" className="secondary" disabled={status === "pending"} onClick={onEditIntent}>{planText("Chỉnh ý đồ")}</button>
    </div>}
    {!firstProposal && !isolated && generation.applied_revision === null && (status === "failed" || status === "reviewed") &&
      <div className="intent-actions">
        <button type="button" className="secondary" onClick={onClose}>{language === "en" ? "Keep my plan" : "Giữ khung đang viết"}</button>
        {onUse && <button type="button" onClick={onUse}>{planText("Dùng bản đề xuất này")}</button>}
      </div>}
    {(status === "failed" || status === "unknown") && <p className="form-message">
      {planText("Phần đã lưu vẫn đọc được. Giữ hoặc tải bản sao sửa đang có trước khi mở lại dự án để kiểm tra; không cần tạo lại Story plan.")}
    </p>}
  </section>;
}
