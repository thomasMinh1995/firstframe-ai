import type {WritingLanguage} from "../language";

export type Segment = {
  from: number;
  to: number;
  role: "blank" | "heading" | "action" | "speaker" | "dialogue" | "source" | "inline_dialogue";
  scene?: number;
  block?: number;
  strip_marker?: "." | "!" | "@";
};

export type Decision = {
  from?: number;
  scene?: number;
  action_from_dialogue?: number;
  heading?: string;
  speaker?: string;
  outline_title?: string;
  action?: string;
  characters?: string;
  keep_source_only?: true;
};

export type ReviewedScene = {
  heading: string;
  outline_title: string;
  action: string;
  characters: string;
  blocks: {kind: "action" | "dialogue"; text: string; speaker: string}[];
};

export type ScreenplayImport = {
  request_id: string;
  schema_version: 1;
  parser_version: "1.0";
  format: "text" | "fountain";
  raw_text: string;
  title: string;
  language: WritingLanguage;
  segments: Segment[];
  decisions: Decision[];
  reviewed: {title: string; language: WritingLanguage; scenes: ReviewedScene[]};
  confirmed: true;
};

export type PdfImport = Omit<ScreenplayImport, "format"|"schema_version"|"parser_version"|"segments"> & {
  schema_version: 2;
  parser_version: "2.0";
  decoder_version: "vni-win-1";
  format: "pdf";
  page_ends: number[];
  edits: {line:number; text:string}[];
  segments: Omit<Segment, "strip_marker">[];
};

// Conservative preflight for a typed, reviewed request. The server independently
// validates shape and replays all decisions before writing anything.
export function pdfFits(data:PdfImport, byteLimit=8*1024*1024) {
  const {raw_text,page_ends,reviewed,segments,edits,decisions}=data;
  if (raw_text.length>1200000 || Array.from(raw_text).length>600000 ||
      raw_text.split("\n",40001).length>40000 ||
      Array.from(raw_text).some(c=>{
        const n=c.charCodeAt(0);
        return (n<32 && n!==9 && n!==10) || (n>=127 && n<=159);
      })) return false;
  if (!page_ends.length || page_ends.length>250 || !segments.length || segments.length>40000 ||
      decisions.length>40300 || edits.length>40000 ||
      !reviewed.scenes.length || reviewed.scenes.length>300) return false;
  let blocks=0;
  for (const scene of reviewed.scenes) {
    blocks+=scene.blocks.length;
    if (!scene.blocks.length || scene.blocks.length>500 || blocks>10000) return false;
  }
  return new TextEncoder().encode(JSON.stringify(data)).length<=Math.min(byteLimit,8*1024*1024);
}
