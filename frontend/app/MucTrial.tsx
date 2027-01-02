"use client";

import { useEffect, useRef, useState, type PointerEvent } from "react";
import { useLabels } from "./UiLanguage";
import { guideCopy } from "./guideCopy";
import "./muc.css";

type Point = { x: number; y: number };
type Settings = { hidden: boolean; point: Point | null };
const key = "firstframe:muc:v1";
const defaults: Settings = { hidden: false, point: null };

function read(): Settings {
  try {
    const data = JSON.parse(localStorage.getItem(key) ?? "null");
    const point = data?.point;
    return { hidden: data?.hidden === true, point: Number.isFinite(point?.x) && Number.isFinite(point?.y)
      ? { x: point.x, y: point.y } : null };
  } catch { return defaults; }
}

export function useMucTrial() {
  const text = useLabels(guideCopy);
  const [settings, setSettings] = useState<Settings | null>(null);
  useEffect(() => {
    if (process.env.NEXT_PUBLIC_MUC_TRIAL === "true") setSettings(read());
  }, []);
  function save(value: Settings) {
    setSettings(value);
    try { localStorage.setItem(key, JSON.stringify(value)); } catch { /* Keep in memory. */ }
  }
  return {
    enabled: settings && !settings.hidden,
    point: settings?.point ?? null,
    move: (point: Point) => save({ hidden:false, point }),
    controls: settings && <>
      <button type="button" className="secondary" onClick={() => save({...settings, hidden:!settings.hidden})}>
        {settings.hidden ? text("Hiện Mực") : text("Ẩn Mực")}
      </button>
      {!settings.hidden && <button type="button" className="secondary" disabled={!settings.point}
        onClick={() => save(defaults)}>{text("Đặt lại vị trí Mực")}</button>}
    </>
  };
}

function within(x: number, y: number, el: HTMLButtonElement) {
  return {
    x: Math.max(8, Math.min(x, document.documentElement.clientWidth - el.offsetWidth - 8)),
    y: Math.max(8, Math.min(y, innerHeight - el.offsetHeight - 8))
  };
}

export function MucPet({point, move, open, hidden}: {
  point: Point | null; move: (point: Point) => void;
  open: (button: HTMLButtonElement) => void; hidden: boolean;
}) {
  const text = useLabels(guideCopy);
  const drag = useRef<{id:number; x:number; y:number; left:number; top:number} | null>(null);
  const moved = useRef(false);
  const [preview, setPreview] = useState<Point | null>(null);
  const position = preview ?? point;

  function positionAt(e: PointerEvent<HTMLButtonElement>) {
    const start = drag.current;
    if (!start || start.id !== e.pointerId) return null;
    const dx = e.clientX - start.x, dy = e.clientY - start.y;
    if (!moved.current && Math.hypot(dx,dy) < 6) return null;
    moved.current = true;
    return within(start.left + dx, start.top + dy, e.currentTarget);
  }
  function cancel() {
    drag.current = null;
    setPreview(null);
  }
  const label = text("Mực · Hướng dẫn sử dụng");
  return <button type="button" className="muc-pet" hidden={hidden} aria-label={label}
    title={text("Bấm để mở hướng dẫn. Kéo hoặc dùng phím mũi tên để di chuyển.")}
    aria-keyshortcuts="ArrowLeft ArrowRight ArrowUp ArrowDown"
    style={position ? {left:`min(${position.x}px, 100% - 68px)`,
      top:`min(${position.y}px, 100dvh - 68px - env(safe-area-inset-bottom))`} : undefined}
    onPointerDown={e => {
      if (!e.isPrimary || e.button !== 0) return;
      e.preventDefault();
      const {left,top} = e.currentTarget.getBoundingClientRect();
      e.currentTarget.setPointerCapture(e.pointerId);
      drag.current = {id:e.pointerId, x:e.clientX, y:e.clientY, left, top};
      moved.current = false;
    }}
    onPointerMove={e => {
      const next = positionAt(e);
      if (next) setPreview(next);
    }}
    onPointerUp={e => {
      if (drag.current?.id !== e.pointerId) return;
      const next = positionAt(e);
      if (next) move(next);
      cancel();
    }}
    onLostPointerCapture={e => { if (drag.current?.id === e.pointerId) cancel(); }}
    onKeyDown={e => {
      const dx = Number(e.key === "ArrowRight") - Number(e.key === "ArrowLeft");
      const dy = Number(e.key === "ArrowDown") - Number(e.key === "ArrowUp");
      if (!dx && !dy) return;
      e.preventDefault();
      const {left,top} = e.currentTarget.getBoundingClientRect();
      move(within(left + 16*dx, top + 16*dy, e.currentTarget));
    }}
    onClick={e => {
      if (!e.detail || !moved.current) open(e.currentTarget);
    }}>
    <MucIcon />
  </button>;
}

export function MucIcon() {
  return <svg viewBox="0 0 64 64" aria-hidden="true">
      <path fill="var(--indigo)" stroke="var(--panel)" strokeWidth="2.5" strokeLinejoin="round"
        d="M12 39C6 28 18 7 30 4Q33 3 36 5C48 11 57 29 51 39Q55 41 57 36C61 33 64 42 58 48Q54 52 48 50C51 59 42 62 37 55Q32 65 26 55C19 62 13 57 15 50Q5 53 3 44C2 39 7 38 9 42Q13 45 12 39Z"/>
      <path d="M16 25Q22 12 32 9Q42 13 47 25Q32 17 16 25" fill="var(--accent)"/>
      <path d="M19 21Q22 16 26 14" fill="none" stroke="var(--peach)" strokeWidth="3" strokeLinecap="round"/>
      {[24,40].map(x => <g key={x}>
        <ellipse cx={x} cy="32" rx="6" ry="7.5" fill="var(--panel)"/>
        <ellipse cx={x+1} cy="33" rx="3.3" ry="4.7" fill="var(--indigo)"/>
        <circle cx={x+2} cy="31" r="1.3" fill="white"/>
      </g>)}
      <path d="M29 41Q32 45 35 41M17 39h2m26 0h2" fill="none" stroke="var(--peach)" strokeLinecap="round" strokeWidth="2.5"/>
      <path fill="var(--peach)" d="M18 46Q32 51 46 46L43 51Q34 54 22 51L15 57Z"/>
  </svg>;
}
