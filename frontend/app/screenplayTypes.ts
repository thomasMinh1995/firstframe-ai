import type { WritingLanguage } from "./language";
import type {SceneOutline} from "./sceneTypes";
export type ScriptBlock = {id: string; kind: "action" | "dialogue"; text: string; speaker: string};
export type ScriptScene = {id: string; source_scene_id: string; heading: string; blocks: ScriptBlock[]};
export type Screenplay = {
  writing_language?: WritingLanguage;
  id: string; version: number; scenes: ScriptScene[]; source_revision: number; source_outline: SceneOutline; provenance?: Record<string, import('./provenance').TextProvenance>};
export type ScreenplayVersion = {id: string; created_at: string; screenplay: Screenplay};
export type ScreenplaySelection = {document_language?:WritingLanguage;id:string;created_at:string;source_revision:number;source_version_id:string;screenplay:Screenplay;screenplay_sketch_ids?:Record<string,string>};
export type ScreenplaySelectionInput = {request_id:string;source_version_id:string};
export function unfinishedScriptScenes(script:Screenplay):ScriptScene[] {
  return script.scenes.filter(s=>!s.heading.trim()||!s.blocks.length||s.blocks.some(b=>!b.text.trim()||(b.kind==='dialogue'&&!b.speaker.trim())));
}
export type SceneWritingInput = {request_id:string;target_scene_id:string;instructions:string;scope?:"scene"|"blocks";block_ids?:string[];dialogue_only?:boolean;review_id?:string;note_id?:string};
export type ScreenplayProposal = {
  target_language?: WritingLanguage;
  scope?:"scene"|"blocks";block_ids?:string[];dialogue_only?:boolean;review_id?:string|null;note_id?:string|null;applied_scene?:ScriptScene|null;undone_revision?:number|null;
  id:string;created_at:string;source_revision:number;source_content:string;source_screenplay:Screenplay;source_outline:SceneOutline|null;
  target_scene_id:string;instructions:string;status:'pending'|'ready'|'failed'|'applied'|'discarded';
  scene:ScriptScene|null;preview_scene:ScriptScene|null;provider:string|null;model:string|null;parameters:Record<string,unknown>;
  prompt_version:string;error:string|null;applied_revision:number|null;
};
