import { useUiLanguage } from "./UiLanguage";
import { evidenceLabel, evidenceMessage } from "./uiProblems";

export function WritingNotice({source, stage, scene}: {
  source: object; stage: Parameters<typeof evidenceLabel>[0]; scene?: number;
}) {
  const language = useUiLanguage();
  if (!("evidence_warning" in source) || source.evidence_warning !== "writing_evidence_uncertain") return null;
  return <p className="form-message" role="status" data-writing-warning="">
    {evidenceMessage([evidenceLabel(stage, language, scene)], language)}
  </p>;
}
