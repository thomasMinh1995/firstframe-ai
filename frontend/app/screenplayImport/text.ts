import type {Segment} from "./contract";

export const fileLimit = 1024 * 1024;
export type SourceLine = {text: string; end: string};
export type Issue = {
  line: number;
  code: "missing_heading" | "empty_scene" | "check_role" | "check_speaker" | "check_inline" | "unsupported";
};
export type Parsed = {lines: SourceLine[]; segments: Segment[]; issues: Issue[]};

export function decodeFile(bytes: Uint8Array): string {
  if (bytes.byteLength > fileLimit) throw new Error("file_limit");
  // Include the original BOM in the stored source.
  return new TextDecoder("utf-8", {fatal:true, ignoreBOM:true}).decode(bytes);
}

export function readText(raw: string): SourceLine[] {
  if (raw.length > 400000 || Array.from(raw).length > 200000) throw new Error("text_limit");
  if (!raw.trim() || /[\0\uD800-\uDFFF]/u.test(raw)) throw new Error("invalid_text");
  const lines: SourceLine[] = [];
  let start = 0;
  for (const match of raw.matchAll(/\r\n?|\n/g)) {
    const index = match.index!;
    lines.push({text:raw.slice(start,index), end:match[0]});
    if (lines.length >= 20000) throw new Error("line_limit");
    start = index + match[0].length;
  }
  lines.push({text:raw.slice(start), end:""});
  return lines;
}

const heading = /^(?:INT\.?\/EXT|I\/E|INT|EXT|NỘI\/NGOẠI|NỘI|NGOẠI)\.\s+\S/iu;
const name = /^[\p{L}][\p{L}\p{M}\d .’'-]*(?:\s*\([^()]+\))?$/u;
const ambiguous = /^(?:#|>|[*~]|={2}|-{3}|[(\[]|CẢNH\s+\d|SCENE\s+\d|FADE (?:IN|OUT)|CUT TO|CẮT ĐẾN|CHUYỂN CẢNH)/iu;

function uppercase(text: string): boolean {
  return text === text.toUpperCase() && text !== text.toLowerCase();
}

function inline(text: string) {
  const colon = text.indexOf(":");
  return colon > 0 && colon <= 200 && name.test(text.slice(0,colon))
    && !!text.slice(colon+1).trim();
}

// Segment coordinates are one-based, inclusive. Keep source lines intact even
// where the editor groups several adjacent lines into a single block.
export function parseText(raw: string, format: "text" | "fountain" = "text"): Parsed {
  const fountain = format === "fountain";
  const lines = readText(raw);
  const values = lines.map(l => l.text.trim().normalize("NFC"));
  const segments: Segment[] = [];
  const issues: Issue[] = [];
  // Keep notes and boneyards out of the screenplay unless explicitly reclassified.
  let endNote = "";
  const note = values.map(value => {
    if (!fountain) return false;
    if (!endNote) {
      if (value.startsWith("/*")) endNote = "*/";
      else if (value.startsWith("[[")) endNote = "]]";
      else return false;
    }
    if (value.includes(endNote)) endNote = "";
    return true;
  });
  const marker = values.map(v => {
    if (!fountain) return;
    if (/^\.[\p{L}\p{N}]/u.test(v)) return "." as const;
    if (v.startsWith("!") && v.slice(1).trim()) return "!" as const;
    if (v.startsWith("@") && v.slice(1).trim()) return "@" as const;
  });
  let scene = -1;
  let block = 0;
  let opened = 0;
  let dialogue = false;

  function checkEmpty() {
    if (opened && !block) issues.push({line: opened, code:"empty_scene"});
  }

  for (let i = 0; i < lines.length; i++) {
    const line = i+1;
    const at = {from:line, to:line};
    const value = values[i];
    const next = values[i+1];
    const last = segments[segments.length-1];
    if (!value) {
      segments.push({...at, role:"blank"});
      dialogue = false;
      continue;
    }
    const force = marker[i];
    if (note[i]) {
      segments.push({...at,role:"source"});
      issues.push({line,code:"unsupported"});
      dialogue = false;
      continue;
    }
    const special = fountain && (/[~^*<>]|\[\[|\]\]|\/\*|#.+#$/u.test(value)
      || /^(?:title|author|authors|credit|source|draft date|contact|copyright):/iu.test(value));
    if (heading.test(value) || force === ".") {
      if (special) issues.push({line,code:"unsupported"});
      checkEmpty();
      opened = line;
      scene++;
      block = 0;
      dialogue = false;
      segments.push({...at, role:"heading", scene, ...(force && {strip_marker:force})});
      continue;
    }
    if (scene < 0) {
      scene = 0;
      issues.push({line,code:"missing_heading"});
    }
    if (force === "!") {
      segments.push({...at,role:"action",scene,block:block++,strip_marker:force});
      if (special) issues.push({line,code:"unsupported"});
      dialogue = false;
      continue;
    }
    const isolated = !last || last.role === "blank" || last.role === "heading";
    const possibleName = value.length <= 200 && uppercase(value) && name.test(value);
    const suspect = special || ambiguous.test(value) || value.endsWith(":");
    const speaker = force === "@" || (isolated && possibleName && !suspect);
    if (speaker && next && !heading.test(next) && !inline(next) && !marker[i+1] && !note[i+1]) {
      segments.push({...at, role:"speaker", scene, block, ...(force && {strip_marker:force})});
      dialogue = true;
      if (special || (!force && (value.split(/\s+/).length > 1 || uppercase(next)))) {
        issues.push({line,code:"check_speaker"});
      }
      continue;
    }
    if (force === "@") {
      issues.push({line,code:"check_speaker"});
      segments.push({...at,role:"action",scene,block:block++});
      dialogue = false;
      continue;
    }
    if (!suspect && inline(value)) {
      segments.push({...at,role:"inline_dialogue",scene,block:block++});
      issues.push({line,code:"check_inline"});
      dialogue = false;
      continue;
    }
    const role = dialogue ? "dialogue" : "action";
    if (suspect || uppercase(value)) {
      issues.push({line,code:special ? "unsupported" : "check_role"});
    }
    if (last?.role === role && !last.strip_marker && (dialogue || (!suspect && !uppercase(value) &&
        (issues[issues.length-1]?.line !== i || issues[issues.length-1]?.code === "missing_heading")))) {
      last.to = line;
    } else {
      segments.push({...at,role,scene,block:block++});
    }
  }
  checkEmpty();
  return {lines,segments,issues};
}
