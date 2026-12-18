"use client";

import { historyCopy } from "../historyCopy";
import { problemOf, problemText, UiError, type Problem } from "../uiProblems";
import { formatUiTime } from "../language";
import { useLabels, useUiLanguage } from "../UiLanguage";
import { useEffect, useState } from "react";
import { diffOutputs, getOutputHistory, type OutputDiff, type OutputHistory, type OutputVersion, type SampleDetail } from "../datasetApi";


export default function OutputHistoryPanel({sample, disabled, onRestore}: {
  sample: SampleDetail; disabled: boolean; onRestore: (version: number) => Promise<void>;
}) {
  const historyText = useLabels(historyCopy);
  const language = useUiLanguage();
  const versionName = (n: number | null) => n === 0 ? historyText("bản gốc") : historyText("bản {0}",n);
  const label = (v:OutputVersion) => v.version===0 ? historyText("Bản gốc · model")
    : historyText("Bản {0} · {1}", v.version, v.action === "restore" ? historyText("Khôi phục từ {0}", versionName(v.restored_from))
      : v.action === "imported" ? historyText("Bản sửa có trước lịch sử") : historyText("Biên tập"));
  const display = (exists:boolean, value:unknown) => exists ? JSON.stringify(value,null,2) : historyText("(không có trường này)");
  const [history, setHistory] = useState<OutputHistory | null>(null);
  const [from, setFrom] = useState(0);
  const [to, setTo] = useState(0);
  const [diff, setDiff] = useState<OutputDiff | null>(null);
  const [error, setError] = useState<Problem|null>(null);
  const [loading, setLoading] = useState(true);
  const [refresh, setRefresh] = useState(0);
  useEffect(() => {
    let cancelled = false;
    setHistory(null); setDiff(null); setError(null); setLoading(true);
    getOutputHistory(sample.run_id).then((next) => {
      if (cancelled) return;
      if (next.fingerprint !== sample.fingerprint) throw new UiError("Dataset changed", {code:"dataset_changed"});
      setHistory(next); setTo(next.current_version);
      setFrom(next.versions.length > 1 ? next.versions[next.versions.length - 2].version : 0);
    }).catch((error) => { if (!cancelled) setError(problemOf(error,"dataset_invalid")); })
      .finally(() => { if (!cancelled) setLoading(false); });
    return () => { cancelled = true; };
  }, [sample.run_id, sample.fingerprint, sample.review.revision, refresh]);
  useEffect(() => {
    if (!history) return;
    let cancelled = false;
    setDiff(null); setError(null);
    diffOutputs(sample.run_id, from, to).then((next) => {
      if (cancelled) return;
      if (next.fingerprint !== sample.fingerprint) throw new UiError("Dataset changed", {code:"dataset_changed"});
      setDiff(next);
    }).catch((error) => { if (!cancelled) setError(problemOf(error,"dataset_invalid")); });
    return () => { cancelled = true; };
  }, [history, sample.run_id, sample.fingerprint, from, to]);

  const comparison = diff && diff.from_version === from && diff.to_version === to ? diff : null;

  return <section className="panel form-stack" aria-label={historyText("Lịch sử output")}>
    <h2>{historyText("Lịch sử chỉnh sửa output")}</h2>
    <p>{historyText("Mỗi lần lưu thay đổi tạo một phiên bản. Bản gốc luôn có thể xem lại. Khôi phục tạo bản mới, bỏ duyệt và bỏ chọn demo/train; các phiên bản cũ vẫn được giữ.")}</p>
    {loading && <p role="status">{historyText("Đang đọc lịch sử…")}</p>}
    {error && <p className="error" role="alert">{problemText(error,language)}</p>}
    <button className="secondary" disabled={disabled || loading} onClick={() => setRefresh((n) => n + 1)}>{historyText("Tải lại lịch sử")}</button>
    {history && <>
      <p>{historyText("Đang sử dụng:")} {label(history.versions[history.versions.length - 1])}.</p>
      <ol className="output-version-list">{history.versions.map((version) => <li key={version.version}>
        <strong>{label(version)}</strong>{version.version === history.current_version && (" " + historyText("· Hiện tại"))}
        {version.created_at && <span> · {formatUiTime(version.created_at,language)}</span>}
      </li>)}</ol>
      <div className="output-compare-selectors">
        <label>{historyText("So sánh từ phiên bản")}<select value={from} onChange={(event) => setFrom(Number(event.target.value))}>
          {history.versions.map((version) => <option key={version.version} value={version.version}>{label(version)}</option>)}
        </select></label>
        <label>{historyText("Đến phiên bản")}<select value={to} onChange={(event) => setTo(Number(event.target.value))}>
          {history.versions.map((version) => <option key={version.version} value={version.version}>{label(version)}</option>)}
        </select></label>
      </div>
      {!comparison && !error && <p role="status">{historyText("Đang so sánh…")}</p>}
      {comparison && <>
        <p role="status">{comparison.changes.length ? historyText("{0} trường khác biệt.", comparison.changes.length) : historyText("Hai phiên bản có cùng output.")}</p>
        {comparison.changes.map((change) => <article className="output-change" key={change.path}>
          <h3>{change.path.replace(/^steps\[(\d+)\]\.output/, (_, index) => (historyText("Bước {0}", Number(index) + 1)))}</h3>
          <div className="output-compare-selectors">
            <div><strong>{historyText("Trước ·")} {from === 0 ? historyText("Bản gốc") : historyText("Bản {0}", from)}</strong><pre className="dataset-json">{display(change.before_exists, change.before)}</pre></div>
            <div><strong>{historyText("Sau ·")} {to === 0 ? historyText("Bản gốc") : historyText("Bản {0}", to)}</strong><pre className="dataset-json">{display(change.after_exists, change.after)}</pre></div>
          </div>
        </article>)}
      </>}
      <button disabled={disabled || !sample.eligible || !comparison || to === history.current_version}
        onClick={() => onRestore(to)}>{historyText("Khôi phục")} {versionName(to)} {historyText("thành phiên bản mới")}</button>
      {disabled && <p>{historyText("Lưu hoặc bỏ thay đổi đang sửa trước khi khôi phục.")}</p>}
    </>}
  </section>;
}
