"use client";
import { planCopy } from "./planCopy";
import { useLabels, useUiLanguage } from "./UiLanguage";
import {isComposingKey} from './inputEvents';

import { useEffect, useId, useRef, useState, type KeyboardEvent, type ReactNode } from "react";
import {ReviewPanel} from "./ReviewPanel";
import type { StoryDraft } from "./projectsApi";
import { sectionNames } from "./storyLabels";

export type DraftField = "title" | "logline" | number;
const storyParts = ["Beginning", "Middle", "Ending"];
const narrativeTitles = new Set(storyParts);

export function blankStoryPlan(projectTitle: string): StoryDraft {
  return {
    title: projectTitle.trim() === "Dự án chưa đặt tên" ? "" : projectTitle,
    logline: "",
    sections: storyParts.map(title => ({ title, purpose: "", content: "" })),
  };
}

export function focusFirstStoryBeat() {
  const field = document.querySelector(".working-draft .story-draft-path .story-field");
  const input = field?.querySelector("textarea");
  if (input) input.focus();
  else field?.querySelector("button")?.click();
}

type Span = { start: number; end: number };

// Keep offsets into the shared section text; spaces and paragraph breaks remain untouched.
export function splitStorySection(content: string): Span[] {
  const spans: Span[] = [];
  function add(start: number, end: number) {
    while (start < end && /\s/u.test(content[start])) start++;
    while (end > start && /\s/u.test(content[end - 1])) end--;
    if (start === end) return;
    while (end - start > 200) {
      const gaps = [...content.slice(start, start + 200).matchAll(/\s+/gu)];
      const gap = gaps.at(-1);
      if (!gap || gap.index < 40) break;
      spans.push({ start, end: start + gap.index });
      start += gap.index + gap[0].length;
    }
    spans.push({ start, end });
  }
  let start = 0;
  for (const match of content.matchAll(/(?:[.!?…。！？]+[”"'’)\]]*(?=\s|$)|\r?\n+)/gu)) {
    const end = match.index + match[0].length;
    add(start, end); start = end;
  }
  add(start, content.length);
  return spans.length ? spans : [{ start: 0, end: content.length }];
}

export function replaceStoryBeat(content: string, spans: Span[], part: number, value: string) {
  const { start, end } = spans[part];
  const next = content.slice(0, start) + value + content.slice(end);
  if (next.length > 10000) return null;
  const delta = value.length - (end - start);
  return { content: next, spans: spans.map((span, i) => i < part ? span : i === part
    ? { start, end: start + value.length } : { start: span.start + delta, end: span.end + delta }) };
}

export function StoryPlanEditor({ draft, dirty, onChange, selectedCardId, onSelectCard, inspector, feedbackPreviews, disabled=false }: {
  disabled?: boolean;
  draft: StoryDraft;
  dirty: boolean;
  onChange: (field: DraftField, value: string) => void;
  selectedCardId?: string; onSelectCard?: (card: { id: string } | null) => void; inspector?: (label: string) => ReactNode;
  feedbackPreviews?: ReadonlyMap<string, string>;
}) {
  const planText = useLabels(planCopy);
  const language = useUiLanguage();
  const sectionLabels = sectionNames(language);
  const [layout, setLayout] = useState(() => draft.sections.map(section => splitStorySection(section.content)));
  const path = useRef<HTMLOListElement>(null);
  const sections = draft.sections.map((section, index) => ({ section, index }));
  const narrative = sections.filter(({ section }) => narrativeTitles.has(section.title));
  const cards = (narrative.length ? narrative : sections).flatMap(({ section, index }) =>
    layout[index].map((span, part) => ({ section, index, part, span })));
  const active = cards.findIndex(({index, part}) => selectedCardId === `section-${index}${part ? `-part-${part}` : ""}`);
  function cardLabel({section, index, part}: typeof cards[number]) {
    return `${sectionLabels[section.title] ?? section.title}${layout[index].length > 1 ? ` · ${part + 1}` : ""}`;
  }
  const context = narrative.length ? sections.filter(({ section }) => !narrativeTitles.has(section.title)) : [];

  function changePart(index: number, part: number, value: string) {
    const next = replaceStoryBeat(draft.sections[index].content, layout[index], part, value);
    if (!next) return "limit" as const;
    setLayout(layout.map((spans, i) => i === index ? next.spans : spans));
    onChange(index, next.content);
  }

  return <div className="story-draft-editor" aria-label={planText("Phác thảo đang viết")}>
    <div className="story-draft-intro">
      <p id="draft-editor-title" tabIndex={-1} className="storage-note">
        <strong>{planText("Bản đang viết")}</strong>{dirty && (" " + planText("· Có thay đổi chưa lưu"))}
      </p>
      <p className="storage-note">{planText("Sửa từng mốc. Thay đổi tự lưu khi bạn dừng gõ.")}</p>
    </div>
    <div className="story-draft-overview">
      <Field id="draft-title" label={planText("Tên phim tạm thời")} value={draft.title} maxLength={200}
        onChange={value => onChange("title", value)} />
      <Field id="draft-logline" label={planText("Tóm tắt câu chuyện trong một câu")} value={draft.logline} maxLength={2000}
        onChange={value => onChange("logline", value)} />
    </div>
    <div className="story-draft-caption"><span>{planText("Mạch truyện")}</span><span>{cards.length} {language === "en" && cards.length === 1 ? "beat" : planText("mốc")}</span></div>
    <div className="story-workbench"><div className="story-path-canvas">
    <StoryPath list={path} count={cards.length} />
    <ol ref={path} className="story-draft-path" aria-label={planText("Các phần câu chuyện theo số thứ tự")}>
      {cards.map(({ section, index, part, span }, position) => {
        const id = `section-${index}${part ? `-part-${part}` : ""}`;
        const label = cardLabel(cards[position]);
        const preview = feedbackPreviews?.get(id);
        return <li data-card-id={id} className={selectedCardId === id ? "is-selected" : undefined} key={`${index}:${part}`}>
          <span className="story-card-number" aria-hidden="true">{position + 1}</span>
          <Field id={`section-${index}${part ? `-part-${part}` : ""}`}
            label={label}
            value={section.content.slice(span.start, span.end)}
            maxLength={10000 - section.content.length + span.end - span.start}
            onChange={value => changePart(index, part, value)} />
          {preview && <p className="story-card-feedback-summary"><strong>{planText("Góp ý của Firstframe")}</strong> · {preview}</p>}
          {onSelectCard && <button type="button" className="secondary card-feedback-trigger"
            aria-pressed={selectedCardId === id} aria-label={(planText("Xem góp ý cho card {0}", position + 1))}
            onClick={() => onSelectCard({ id })}>{planText("Xem góp ý")}</button>}
        </li>;
      })}
    </ol>
    </div></div>
    {inspector && active >= 0 && <ReviewPanel disabled={disabled} open onClose={()=>onSelectCard?.(null)} label={planText("Góp ý cho card")}>
      {inspector(`Card ${active + 1} · ${cardLabel(cards[active])}`)}
    </ReviewPanel>}
    {!cards.length && <p className="storage-note">{planText("Chưa có nội dung phác thảo.")}</p>}
    {!!context.length && <details className="story-draft-context">
      <summary>{planText("Nhân vật, chủ đề và các chi tiết khác (")}{context.length})</summary>
      {context.map(({ section, index }) => <Field key={index} id={`section-${index}`}
        label={sectionLabels[section.title] ?? section.title} value={section.content}
        maxLength={10000} onChange={value => onChange(index, value)} />)}
    </details>}
  </div>;
}

export function StoryPath({ list, count, orderKey = "" }: {
  list: React.RefObject<HTMLOListElement | null>; count: number; orderKey?: string;
}) {
  const marker = useId();
  const [drawing, setDrawing] = useState({ width: 1, height: 1, paths: [] as string[] });
  useEffect(() => {
    const ol = list.current;
    const canvas = ol?.parentElement;
    if (!ol || !canvas) return;
    const cards = [...ol.children] as HTMLElement[];
    function measure() {
      const area = canvas!.getBoundingClientRect();
      // Follow the numbered markers, even when a scene has an undo notice above it.
      const markers = cards.map(card => card.querySelector(".story-card-number")!.getBoundingClientRect());
      const paths = markers.slice(0, -1).map((marker, i) => {
        const x = marker.left + marker.width / 2 - area.left;
        return `M ${x} ${marker.bottom - area.top + 6} V ${markers[i + 1].top - area.top - 7}`;
      });
      setDrawing(current => current.width === area.width && current.height === area.height
        && current.paths.join() === paths.join() ? current : { width: area.width, height: area.height, paths });
    }
    const observer = new ResizeObserver(measure);
    observer.observe(canvas); cards.forEach(card => observer.observe(card)); measure();
    return () => observer.disconnect();
  }, [list, count, orderKey]);
  return <svg className="story-path-lines" aria-hidden="true" viewBox={`0 0 ${drawing.width} ${drawing.height}`}>
    <defs><marker id={marker} markerWidth="7" markerHeight="7" refX="6" refY="3.5" orient="auto">
      <path d="M 1 1 L 5 3.5 L 1 6" fill="none" stroke="currentColor" strokeWidth="1.4" />
    </marker></defs>
    {drawing.paths.map((path, i) => <path key={i} d={path} markerEnd={`url(#${marker})`} />)}
  </svg>;
}

function Field({ id, label, value, maxLength, onChange }: {
  id: string; label: string; value: string; maxLength: number; onChange: (value: string) => void | "limit";
}) {
  const planText = useLabels(planCopy);
  const language = useUiLanguage();
  const [editing, setEditing] = useState(false);
  const [atLimit, setAtLimit] = useState(false);
  const previous = useRef(value);
  const editButton = useRef<HTMLButtonElement>(null);
  function change(value: string) {
    const rejected = onChange(value) === "limit";
    setAtLimit(rejected);
    return !rejected;
  }
  function close(cancel = false) {
    if (cancel && previous.current !== value && !change(previous.current)) return;
    setEditing(false);
    requestAnimationFrame(() => editButton.current?.focus());
  }
  function keyDown(event: KeyboardEvent<HTMLInputElement | HTMLTextAreaElement>) {
    if (event.key === "Escape" && !isComposingKey(event)) {
      event.preventDefault(); event.stopPropagation(); close(true);
    }
  }
  return <div data-revision-target={id} className={`story-field${id === "draft-title" ? " story-field-title" : ""}`}>
    <div className="story-field-heading">
      <h3 id={`${id}-label`}>{label}</h3>
      {!editing && <button ref={editButton} type="button" className="story-edit-button"
        data-draft-open={id === "draft-logline" ? "logline" : undefined}
        aria-label={planText("Sửa {0}", label.toLocaleLowerCase(language))} onClick={() => {
          previous.current = value; setAtLimit(false); setEditing(true);
        }}>{planText("Sửa")} <span aria-hidden="true">↗</span></button>}
    </div>
    {editing ? <>
      {id === "draft-title" ? <input id={id} autoFocus aria-labelledby={`${id}-label`}
        value={value} maxLength={maxLength} onChange={event => change(event.target.value)} onKeyDown={keyDown} />
        : <textarea id={id} autoFocus aria-labelledby={`${id}-label`} rows={id === "draft-logline" ? 3 : 6}
          value={value} maxLength={maxLength} onChange={event => change(event.target.value)} onKeyDown={keyDown} />}
      {atLimit && <p className="error" role="alert">{planText("Phần này đã đủ 10.000 ký tự. Rút ngắn một card rồi thử lại.")}</p>}
      <div className="story-field-actions"><button type="button" onClick={() => close()} title={planText("Đóng ô sửa; xem trạng thái tự lưu ở thanh lưu")}>{language === "en" ? "Done" : "Xong"}</button>
        <button type="button" className="secondary" onClick={() => close(true)}>{planText("Hủy")}</button></div>
    </> : <p className="story-field-value preserve-lines">{value || planText("Chưa có nội dung.")}</p>}
  </div>;
}
