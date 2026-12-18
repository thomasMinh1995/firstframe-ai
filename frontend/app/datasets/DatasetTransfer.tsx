"use client";

import { datasetCopy } from "../datasetCopy";
import { problemOf, problemText, type Problem } from "../uiProblems";
import { useLabels, useUiLanguage } from "../UiLanguage";
import { useRef, useState } from "react";
import { compareBundle, downloadBundle, importBundle, previewBundle, type BundleReport, type ConflictChoices, type StateComparison } from "../datasetApi";

import JsonChanges from "./JsonChanges";


export default function DatasetTransfer({disabled, onBusy, onImported}: {
  disabled: boolean; onBusy: (busy: boolean) => void; onImported: () => void;
}) {
  const language = useUiLanguage();
  const datasetText = useLabels(datasetCopy);
  const fileInput = useRef<HTMLInputElement>(null);
  const [busy, setBusy] = useState(false);
  const [content, setContent] = useState("");
  const [filename, setFilename] = useState("");
  const [preview, setPreview] = useState<BundleReport | null>(null);
  const [choices, setChoices] = useState<ConflictChoices>({});
  const [comparisons, setComparisons] = useState<Record<string, StateComparison>>({});
  const [error, setError] = useState<Problem | null>(null);
  const [notice, setNotice] = useState<"exported" | [number,number,number,number] | null>(null);
  const lock = (next: boolean) => { setBusy(next); onBusy(next); };
  async function exportFile() {
    lock(true); setError(null); setNotice(null);
    try { await downloadBundle(); setNotice("exported"); }
    catch (error) { setError(problemOf(error,"dataset_invalid")); }
    finally { lock(false); }
  }
  async function selectFile(file: File | undefined) {
    setChoices({}); setComparisons({});
    setPreview(null); setContent(""); setFilename(file?.name ?? ""); setError(null); setNotice(null);
    if (!file) return;
    if (file.size > 25 * 1024 * 1024) { setError({code:"bundle_limit"}); return; }
    lock(true);
    try {
      const text = await file.text();
      const report = await previewBundle(text);
      setContent(text); setPreview(report);
    } catch (error) { setError(problemOf(error,"dataset_invalid")); }
    finally { lock(false); }
  }
  async function importFile() {
    if (!preview || !content || preview.conflicts.some((item) => !choices[item.run_id])) return;
    lock(true); setError(null); setNotice(null);
    try {
      const result = await importBundle(content, choices);
      setContent(""); setPreview(null);
      if (fileInput.current) fileInput.current.value = "";
      setNotice([result.new_count, result.kept_local_count ?? 0, result.used_incoming_count ?? 0, result.unchanged_count]);
      onImported();
    } catch (error) {
      setError(problemOf(error,"dataset_invalid"));
      try { setPreview(await previewBundle(content)); setChoices({}); setComparisons({}); } catch { /* Keep the import error visible. */ }
    }
    finally { lock(false); }
  }
  async function compare(id: string) {
    lock(true); setError(null);
    try {
      const diff = await compareBundle(content, id);
      if (diff.local_token !== preview?.conflicts.find((item) => item.run_id === id)?.local_token) {
        setPreview(await previewBundle(content)); setChoices({}); setComparisons({});
        setError({code:"dataset_changed"});
      } else setComparisons((items) => ({...items, [id]: diff}));
    } catch (error) { setError(problemOf(error,"dataset_invalid")); }
    finally { lock(false); }
  }
  const unresolved = preview?.conflicts.some((item) => !choices[item.run_id]);
  return <section className="panel form-stack" aria-label={datasetText("Chuyển dataset sang máy khác")}>
    <h2>{datasetText("Xuất / nhập dataset đã duyệt")}</h2>
    <p>{datasetText("Gói gồm bản ghi gốc, provider/model, góp ý, bản sửa, toàn bộ lịch sử và lựa chọn demo/train. Máy nhận nhập file rồi chạy demo local, không gọi OpenAI hay Ollama.")}</p>
    <button className="secondary" disabled={disabled || busy} onClick={exportFile}>{datasetText("Xuất gói dataset đã duyệt")}</button>
    <p>{datasetText("Chỉ xuất mẫu tốt đã duyệt. Để phát lại demo đủ ngữ cảnh, duyệt và chọn cả mẫu phân tích, tạo bản phát triển và các lượt sửa muốn dùng.")}</p>
    <label htmlFor="dataset-bundle-file">{datasetText("Nhập gói từ máy khác (.json, tối đa 25 MiB)")}</label>
    <input ref={fileInput} id="dataset-bundle-file" type="file" accept=".json,application/json" disabled={disabled || busy}
      onChange={(event) => selectFile(event.target.files?.[0])} />
    {busy && <p role="status">{datasetText("Đang xử lý gói dataset…")}</p>}
    {error && <p className="error" role="alert">{problemText(error,language)}</p>}
    {notice && <p className="operation-status" role="status">{notice==="exported"
      ? datasetText("Đã tải gói dataset đã duyệt. Chép file này sang máy khác rồi nhập tại trang Dataset.")
      : datasetText("Đã nhập {0} mẫu mới; giữ local {1}, dùng bản nhập {2}, bỏ qua {3} mẫu trùng. Hai phía xung đột đã được lưu thành nhánh riêng.", ...notice)}</p>}
    {preview && <div className="form-stack">
      <h3>{datasetText("Xem trước:")} {filename}</h3>
      <p>{preview.sample_count} {datasetText("mẫu đã duyệt ·")} {preview.correction_count} {datasetText("mẫu có bản sửa ·")} {preview.history_count} {datasetText("phiên bản lịch sử.")}</p>
      <p>{preview.new_count} {datasetText("mẫu cần nhập ·")} {preview.unchanged_count} {datasetText("mẫu trùng hoàn toàn ·")} {preview.conflicts.length} {datasetText("xung đột.")}</p>
      <p>{preview.demo_count} {datasetText("kịch bản đã chọn đủ chuỗi để demo.")}</p>
      {preview.demo_count === 0 && <p>{datasetText("Gói chưa có kịch bản được chọn đủ chuỗi. Sau khi nhập, kiểm tra lựa chọn demo ở các mẫu liên quan.")}</p>}
      {preview.branch_add_count > 0 && <p>{preview.branch_add_count} {datasetText("nhánh lưu trữ được chuyển kèm theo gói.")}</p>}
      {!!preview.conflicts.length && <>
        <p>{datasetText("Chọn rõ từng mẫu trước khi nhập. Cả local và bản nhập được giữ thành nhánh riêng, gồm bản gốc và toàn bộ lịch sử.")}</p>
        <p>{datasetText("Số kịch bản ở trên tính theo gói nhập. Khi giữ local ở một phần chuỗi, hãy kiểm tra lại demo sau khi nhập.")}</p>
        {preview.conflicts.map((item) => <article className="form-stack output-change" key={item.run_id}>
          <h3>{datasetText("Mẫu")} {item.run_id}</h3><p>{item.reason}</p>
          {item.originals_differ && <p>{datasetText("Hai bản gốc khác nhau. Dùng bản nhập sẽ đổi nhánh đang xem; bản gốc local vẫn được lưu nguyên.")}</p>}
          <button className="secondary" disabled={disabled || busy} onClick={() => compare(item.run_id)}>{datasetText("So sánh mẫu")} {item.run_id.slice(0, 8)}</button>
          {comparisons[item.run_id] && <JsonChanges changes={comparisons[item.run_id].changes} />}
          <fieldset disabled={disabled || busy} className="form-stack"><legend>{datasetText("Chọn bản đang dùng cho mẫu này")}</legend>
            <label className="review-choice"><input type="radio" name={`conflict-${item.run_id}`} checked={choices[item.run_id]?.choice === "local"}
              onChange={() => setChoices({...choices, [item.run_id]: {choice: "local", local_token: item.local_token}})} />{datasetText("Giữ bản local · lưu bản nhập vào nhánh")}</label>
            <label className="review-choice"><input type="radio" name={`conflict-${item.run_id}`} disabled={!item.incoming_allowed}
              checked={choices[item.run_id]?.choice === "incoming"}
              onChange={() => setChoices({...choices, [item.run_id]: {choice: "incoming", local_token: item.local_token}})} />{datasetText("Dùng bản nhập · lưu bản local vào nhánh")}</label>
          </fieldset>
          {!item.incoming_allowed && <p>{datasetText("Local đang thiếu hoặc hỏng dữ liệu cần thiết để bảo toàn nhánh; hãy giữ local và kiểm tra dữ liệu.")}</p>}
        </article>)}
      </>}
      <button disabled={disabled || busy || unresolved || (preview.new_count === 0 && !preview.conflicts.length && !preview.branch_add_count)} onClick={importFile}>
        {datasetText("Áp dụng nhập gói ·")} {preview.new_count} {datasetText("mẫu mới ·")} {preview.conflicts.length} {datasetText("xung đột")}
      </button>
      {preview.unchanged_count === preview.sample_count && !preview.branch_add_count && <p>{datasetText("Máy này đã có đầy đủ gói này; không cần nhập lại.")}</p>}
    </div>}
  </section>;
}
