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
