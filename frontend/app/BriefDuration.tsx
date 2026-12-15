"use client";

import { briefSeconds, durationLabel } from "./briefSeconds";

export function BriefDuration({ constraints, onChange }: {
  constraints: string[];
  onChange: (constraints: string[]) => void;
}) {
  const {value, problem} = briefSeconds(constraints);
  const preserved = constraints.filter(line => !durationLabel.test(line));
  const full = preserved.filter(line => line.trim()).length >= 20 && !value;
  return <div className="workspace-form-field">
    <label htmlFor="brief-duration">Thời lượng mục tiêu (giây)</label>
    <input id="brief-duration" type="text" disabled={full}
      value={value} placeholder="Theo brief" aria-describedby="brief-duration-help"
      aria-invalid={!!problem}
      onChange={event => {
        const next = event.currentTarget.value;
        onChange(next ? [`Thời lượng mục tiêu: ${next} giây.`, ...(preserved.length >= 20 ? preserved.filter(line => line.trim()) : preserved)] : preserved);
      }} />
    <p className={problem ? "error" : "storage-note"} id="brief-duration-help" aria-live="polite">
      {problem ?? (full ? "Đã đủ 20 giới hạn. Bỏ một dòng để thêm thời lượng."
        : "Nhập 120 đến 420 giây, ví dụ 240 hoặc 240-300. Để trống để dùng thời lượng trong brief.")}
    </p>
  </div>;
}
