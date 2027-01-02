import { useEffect, useState } from "react";
import type { useOnboarding } from "./OnboardingTour";
import type { TourRecord, TourRequest } from "./onboardingState";
import type { Project } from "./projectsApi";
import type { ScriptScene } from "./screenplayTypes";

type Proof =
  | { kind:"result"; record:TourRecord; revision:number }
  | { kind:"draft"; record:TourRecord; draft:Project["draft"] }
  | { kind:"edit"; record:TourRecord; session:number; script:string; source:string; version:number;
      before:ScriptScene; scene:ScriptScene; previousSave:Project["last_save_id"] };

function validSource(p: Project) {
  const source = p.scene_handoff, outline = p.scene_outline;
  return source && outline && source.outline_id === outline.id && source.source_id === outline.source.id
    && source.version === outline.version && source.scenes.length > 0
    && source.scenes.every(s => s.title.trim() && s.action.trim())
    && JSON.stringify(source.scenes) === JSON.stringify(outline.scenes);
}

function changed(before: ScriptScene, scene: ScriptScene) {
  return (scene.heading.trim() && scene.heading.trim() !== before.heading.trim())
    || scene.blocks.some(b => b.text.trim() && before.blocks.find(old => old.id === b.id)?.text.trim() !== b.text.trim());
}

// Keep evidence only in memory. Neither a click nor the presence of a saved artifact is a receipt.
export function useMucAdvance(tour: ReturnType<typeof useOnboarding>, project: Project | null,
  saved: Project | null, busy: boolean, dirty: boolean, saving: boolean, failed: boolean) {
  const { state:{record,session}, advance, retryEdit } = tour;
  const enabled = !!tour.muc.enabled && record?.status === "waiting";
  const [proof, setProof] = useState<Proof | null>(null);
  const [composing, setComposing] = useState(false);

  useEffect(() => {
    if (!proof) return;
    const awaitingSave = proof.kind === "edit" && session === proof.session && record?.stepId === "save";
    if (!enabled || !project || (proof.record !== record && !awaitingSave)
      || record.projectId !== project.id || saved?.id !== project.id) {
      setProof(null);
      return;
    }
    // A failed autosave can still be confirmed by an explicit retry of the same edit.
    if (busy || composing || failed) return;
    if (proof.kind === "edit") {
      const script = project.screenplay;
      const scene = script?.scenes.find(s=>s.id === proof.scene.id);
      if (!scene || script?.id !== proof.script || script.source_outline.id !== proof.source
        || script.source_outline.version !== proof.version || !changed(proof.before,scene)
        || JSON.stringify(scene) !== JSON.stringify(proof.scene)) {
        if (awaitingSave) retryEdit(record);
        setProof(null);
        return;
      }
      if (!awaitingSave) { advance(record); return; }
      if (saved.last_save_id === proof.previousSave) return;
    }
    if (dirty || saving || saved.revision !== project.revision) return;
    if (proof.kind === "result") {
      if (proof.revision !== project.revision) { setProof(null); return; }
    } else {
      if (!saved.last_save_id || saved.last_save_revision !== saved.revision) return;
      if (proof.kind === "draft" && (JSON.stringify(saved.draft) !== JSON.stringify(proof.draft)
        || document.activeElement?.closest(".story-field")?.querySelector("textarea,input"))) {
        setProof(null);
        return;
      }
    }
    if (document.querySelector("dialog:modal")) return;
    advance(record);
    setProof(null);
  }, [proof,enabled,record,session,advance,retryEdit,busy,composing,dirty,saving,failed,project,saved]);

  function confirm(attempt: TourRecord | null, result: Project) {
    if (enabled && attempt && result.id === attempt.projectId)
      setProof({kind:"result",record:attempt,revision:result.revision});
  }
  return {
    setComposing: (value: boolean) => { if (enabled || !value) setComposing(value); },
    success(ticket: TourRequest | null, result: Project) {
      const attempt = tour.succeeded(ticket,result.id);
      if (ticket?.kind === "plan") {
        const generation = result.plan_generations?.at(-1);
        if (generation?.applied_revision === null && !result.applicable_plan_ids?.includes(generation.id)) return;
      }
      confirm(attempt,result);
    },
    accepted(result: Project) {
      if (enabled && record.stepId === "draft" && result.draft) confirm(record,result);
    },
    done() {
      if (enabled && record.stepId === "draft" && project?.draft)
        setProof({kind:"draft",record,draft:project.draft});
    },
    prepared(result: Project) {
      if (enabled && record.stepId === "outline" && validSource(result)) confirm(record,result);
    },
    selected() {
      const source = project?.screenplay?.source_outline;
      if (enabled && record.stepId === "outline" && project && source && validSource(project)
        && source.id === project.scene_handoff?.outline_id && source.version === project.scene_handoff.version)
        confirm(record,project);
    },
    edit(scene: ScriptScene) {
      const script = project?.screenplay;
      if (!enabled || !script || (record.stepId !== "script" && record.stepId !== "save")) return;
      const same = proof?.kind === "edit" && proof.session === session && proof.script === script.id && proof.scene.id === scene.id;
      const before = same ? proof.before : script.scenes.find(s=>s.id === scene.id);
      if (!before) return;
      setProof({kind:"edit",record,session,script:script.id,source:script.source_outline.id,
        version:script.source_outline.version,before,scene,previousSave:saved?.last_save_id});
    },
  };
}
