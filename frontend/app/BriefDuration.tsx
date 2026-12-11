"use client";

import { useEffect, useState } from "react";

const durationLabel = /^\s*(?:thời lượng mục tiêu|target duration)\s*:/i;

export function BriefDuration({ constraints, onChange }: {
  constraints: string[];
  onChange: (constraints: string[]) => void;
}) {
  const saved = constraints.find(line => durationLabel.test(line))?.match(/:\s*([0-9]+)\s*(?:giây|seconds?)\b/i)?.[1] ?? "";
  const [seconds, setSeconds] = useState(saved);
  useEffect(() => { setSeconds(saved); }, [saved]);
  const value = Number(seconds);
  const invalid = seconds !== "" && (!Number.isInteger(value) || value < 120 || value > 180);
  const count = constraints.filter(line => line.trim() && !durationLabel.test(line)).length;
  return <div className="workspace-form-field">
    <label htmlFor="brief-duration">Thời lượng mục tiêu (giây)</label>
    <input id="brief-duration" type="number" min={120} max={180} step={1}
      value={seconds} placeholder="Theo brief" aria-describedby="brief-duration-help"
      aria-invalid={invalid || (seconds !== saved && count >= 20)}
      onChange={event => {
        const input = event.currentTarget;
        const next = input.value;
        setSeconds(next);
        if (!input.validity.valid) return;
        const preserved = constraints.filter(line => !durationLabel.test(line));
        if (next && count >= 20) return;
        onChange(next ? [`Thời lượng mục tiêu: ${Number(next)} giây.`, ...preserved] : preserved);
      }} />
    <p className="storage-note" id="brief-duration-help">{count >= 20
      ? "Đã đủ 20 giới hạn. Bỏ một dòng để thêm thời lượng."
      : "Chọn từ 120 đến 180 giây. Để trống để dùng thời lượng ghi trong brief."}</p>
  </div>;
}
