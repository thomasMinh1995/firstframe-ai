import { useId } from "react";
import type { SourceChange } from "./sourceChanges";
import type { ScreenplaySourceTarget } from "./screenplaySourceNavigation";

export function SourceComparison({ summary, changes, onOpen }: {
  summary: string;
  changes: SourceChange[];
  onOpen: (target: ScreenplaySourceTarget, sourceSceneId?: string) => void;
}) {
  const id = useId();
  return <details className="source-comparison">
    <summary className="form-message">{summary}</summary>
    <p>Bản đang làm vẫn giữ nguồn đã dùng.</p>
    {changes.length ? <ul>{changes.map(({ key, label, target, sourceSceneId }, i) => <li key={key}>
      <span id={`${id}-${i}`}>{label}</span>
      {target && <button type="button" className="secondary" aria-describedby={`${id}-${i}`}
        onClick={() => onOpen(target, sourceSceneId)}>{target.label}</button>}
    </li>)}</ul> : <p>Nguồn phiên bản đã khác. Mở bản nguồn đã giữ để đối chiếu.</p>}
  </details>;
}
