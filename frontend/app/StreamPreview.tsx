"use client";

import {memo, type RefObject, useCallback, useId, useLayoutEffect, useRef, useState, useSyncExternalStore} from "react";
import {ScreenplayBlockText} from "./ScreenplayText";
import type {PreviewBlock} from "./streamReader";
import {useLabels} from "./UiLanguage";
import {writerCopy} from "./writerCopy";

// Owned by one request. Only the reader subscribes, never the editor or autosave.
export function createStreamPreview() {
  const readers = new Set<() => void>();
  let snapshot: readonly PreviewBlock[] = [];
  let pending: PreviewBlock[] = [];
  let frame: number | undefined;
  let closed = false;
  const reading = {top:0, follow:true};

  function cancel() {
    if (frame !== undefined) cancelAnimationFrame(frame);
    frame = undefined;
  }

  function schedule() {
    if (closed || frame !== undefined || !readers.size || !pending.length) return;
    const id = requestAnimationFrame(() => {
      if (frame !== id) return;
      frame = undefined;
      snapshot = snapshot.concat(pending);
      pending = [];
      readers.forEach(notify => notify());
    });
    frame = id;
  }

  function close() {
    if (closed) return;
    closed = true;
    document.removeEventListener("visibilitychange", visibility);
    cancel();
    pending = [];
    if (snapshot.length) {
      snapshot = [];
      readers.forEach(notify => notify());
    }
    readers.clear();
  }
  function visibility() {
    if (document.hidden) close();
  }
  document.addEventListener("visibilitychange", visibility);
  visibility();

  return {
    close, reading,
    remember(top:number, follow:boolean) {
      reading.top = top;
      reading.follow = follow;
    },
    getSnapshot: () => snapshot,
    subscribe(notify:() => void) {
      if (!closed) readers.add(notify);
      schedule();
      return () => {
        readers.delete(notify);
        // Folding the assistant detaches the view, not the current request.
        if (!readers.size) cancel();
      };
    },
    onPreview(item:PreviewBlock | null) {
      if (closed) return;
      if (!item || item.index !== snapshot.length + pending.length || item.index >= 200) return close();
      pending.push(item);
      schedule();
    },
  };
}

export type StreamPreviewSource = ReturnType<typeof createStreamPreview>;

const Block = memo(function Block({item}:{item:PreviewBlock}) {
  return <ScreenplayBlockText block={{...item.block,id:item.block_id ?? String(item.index)}}/>;
});

export function StreamPreview({source, heading}:{source:StreamPreviewSource; heading:RefObject<HTMLElement | null>}) {
  const t = useLabels(writerCopy);
  const id = useId();
  const items = useSyncExternalStore(source.subscribe, source.getSnapshot, source.getSnapshot);
  const viewport = useRef<HTMLDivElement>(null);
  const attached = useRef<HTMLDivElement>(null);
  const [following, setFollowing] = useState(source.reading.follow);
  useLayoutEffect(() => {
    const node = viewport.current;
    if (!node) return;
    const restore = () => {
      const {follow, top} = source.reading;
      // A wheel or keyboard scroll can reach the viewport before its scroll event.
      if (attached.current === node && (!follow || node.scrollTop < top - 2)) return;
      attached.current = node;
      node.scrollTop = follow ? node.scrollHeight : top;
      source.remember(node.scrollTop, follow);
    };
    if (node.clientHeight) return restore();
    // ReviewPanel opens its dialog after mount. Do not overwrite the saved position with zero.
    const observer = new ResizeObserver(() => {
      if (!node.clientHeight || node !== viewport.current) return;
      observer.disconnect();
      restore();
    });
    observer.observe(node);
    return () => observer.disconnect();
  }, [items, source]);
  const restoreFocus = useCallback((panel:HTMLDivElement | null) => {
    if (!panel) return;
    return () => {
      if (panel.contains(document.activeElement)) heading.current?.focus({preventScroll:true});
    };
  }, [heading]);
  if (!items.length) return null;
  return <div ref={restoreFocus} className="stream-preview">
    <div id={id} role="status">{t("Bản đang tạo · Chưa lưu")}</div>
    <div className="stream-preview-text" ref={viewport} role="region" aria-labelledby={id} tabIndex={0}
      onScroll={event => {
        const node = event.currentTarget;
        if (!node.clientHeight || attached.current !== node) return;
        const atEnd = node.scrollHeight - node.clientHeight - node.scrollTop <= 2;
        if (atEnd !== source.reading.follow) setFollowing(atEnd);
        source.remember(node.scrollTop, atEnd);
      }}>
      {items.map(item => <Block key={item.index} item={item}/>)}
    </div>
    {!following && <button type="button" className="secondary" onClick={() => {
      const node = viewport.current;
      if (!node) return;
      node.scrollTop = node.scrollHeight;
      source.remember(node.scrollTop, true);
      setFollowing(true);
      node.focus({preventScroll:true});
    }}>{t("Theo dõi tiếp")}</button>}
  </div>;
}
