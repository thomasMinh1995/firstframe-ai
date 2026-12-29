import type {Decision, ReviewedScene, ScreenplayImport, Segment} from "./contract";
import {parseText, type SourceLine} from "./text";

type Language = ScreenplayImport["language"];
type Details = Pick<Decision,"heading" | "speaker" | "outline_title" | "action" | "characters">;
type Row = Pick<Segment,"from"|"to"|"role"|"strip_marker"> & Details & {
  check: boolean;
  accepted?: boolean;
};
type Snapshot = {rows: Row[]; title: string; language: Language};
type Payload = Omit<ScreenplayImport,"request_id" | "confirmed">;
export type Review = Snapshot & {
  raw: string;
  format: ScreenplayImport["format"];
  lines: SourceLine[];
  history: Snapshot[];
  ready?: Payload;
};
export type Edit = Details & {
  title?: string;
  language?: Language;
  role?: Segment["role"];
  split?: number;
  merge?: boolean;
  accept?: boolean;
};

export function startReview(raw: string, format: Review["format"], title: string, language: Language): Review {
  const {lines, segments, issues} = parseText(raw, format);
  const alerts = new Set(issues.filter(i => !["missing_heading","empty_scene"].includes(i.code)).map(i=>i.line));
  const rows = segments.map(({from,to,role,strip_marker}) => {
    let check = false;
    for (let line=from; line<=to; line++) if (alerts.has(line)) check=true;
    return {from,to,role,strip_marker,check};
  });
  return {raw, lines, format, title, language, rows, history:[]};
}

export function undo(s: Review): Review {
  const prev = s.history.at(-1);
  return prev ? {...s,...prev,history:s.history.slice(0,-1),ready:undefined} : s;
}

export function change(s: Review, line: number, edit: Edit): Review {
  const {rows,title,language} = s;
  const next: Review = {...s,ready:undefined,history:[...s.history.slice(-29),{rows,title,language}]};
  if (edit.title !== undefined || edit.language) {
    return {...next,title:edit.title ?? title,language:edit.language ?? language};
  }
  const i = rows.findIndex(r=>r.from===line);
  if (i<0 || rows[i].role==="blank") return s;
  const row = rows[i];
  const after = rows[i+1];
  const updated = rows.slice();
  if (edit.split !== undefined) {
    if (!Number.isInteger(edit.split) || edit.split<=line || edit.split>row.to) return s;
    updated.splice(i,1,{...row,to:edit.split-1,accepted:false},
      {from:edit.split,to:row.to,role:"action",check:true});
  } else if (edit.merge) {
    if (!after || after.role==="blank" || !["action","dialogue"].includes(row.role)) return s;
    updated.splice(i,2,{...row,to:after.to,check:true,accepted:false});
  } else if (edit.role) {
    if (edit.role==="blank") return s;
    updated[i]={from:line,to:row.to,role:edit.role,check:true,accepted:edit.role!=="source"};
  } else {
    const {accept, ...fields}=edit;
    updated[i]={...row,...fields,accepted:accept ?? row.accepted};
  }
  return {...next,rows:updated};
}

export type Problem = {line:number; code:
  "title" | "confirm" | "heading" | "scene" | "speaker" | "inline" |
  "empty" | "length" | "blocks" | "characters" | "action" | "outline_title"};
const size = (text:string) => Array.from(text).length;

function rowValue(lines: SourceLine[], row: Row) {
  let text = lines.slice(row.from-1,row.to).map(l=>l.text).join("\n");
  if (row.from===1) text=text.replace(/^\uFEFF/,"");
  if (row.strip_marker) text=text.trimStart().slice(1);
  return text;
}

// Rebuild indices after every change. The original line range never comes from the editor.
export function assemble(s: Review) {
  const segments: Segment[] = [];
  const decisions: Decision[] = [];
  const scenes: ReviewedScene[] = [];
  const errors: Problem[] = [];
  const starts: number[] = [];
  const byLine=new Map(s.rows.map(row=>[row.from,row]));
  let pending: {name:string;line:number} | undefined;
  let count=0;
  let total=0;
  let current: ReviewedScene | undefined;

  function error(line:number,code:Problem["code"]) { errors.push({line,code}); }
  if (!s.title.trim() || size(s.title)>200) error(0,"title");
  for (const row of s.rows) {
    const {from,to,role}=row;
    if ((row.check || role==="source") && !row.accepted) error(from,"confirm");
    if (pending && (role!=="dialogue" || row.heading)) {
      error(pending.line,"speaker");
      pending=undefined;
    }
    if (role==="blank" || role==="source") {
      segments.push({from,to,role});
      if (role==="source") decisions.push({from,keep_source_only:true});
      continue;
    }
    const value=rowValue(s.lines,row);
    const segment: Segment={from,to,role};
    if (row.strip_marker) segment.strip_marker=row.strip_marker;
    segments.push(segment);
    if (role==="heading" || row.heading?.trim() || !current) {
      const heading=role==="heading" ? value : row.heading ?? "";
      if (!heading.trim() || size(heading)>500) error(from,"heading");
      if (scenes.length>=60) error(from,"scene");
      current={heading,outline_title:heading,characters:"",action:"",blocks:[]};
      total+=size(heading);
      starts.push(from);
      scenes.push(current);
    }
    segment.scene=scenes.length-1;
    if (role==="heading") continue;
    segment.block=current.blocks.length;
    if (role==="speaker") {
      if(size(value)>200) error(from,"speaker");
      pending={name:value,line:from};
      continue;
    }
    let speaker="";
    let text=value;
    if (role==="inline_dialogue") {
      const colon=value.indexOf(":");
      if (from!==to || colon<1 || !value.slice(0,colon).trim()) error(from,"inline");
      speaker=value.slice(0,colon).trim();
      text=value.slice(colon+1).trimStart();
    }
    if (role!=="action") {
      if (row.speaker !== undefined) {
        speaker=row.speaker;
        decisions.push({from,speaker});
      } else if (pending) speaker=pending.name;
      if (!speaker.trim() || size(speaker)>200) error(from,"speaker");
    }
    pending=undefined;
    if (!text.trim() || size(text)>10000) error(from,"length");
    total+=size(text)+size(speaker);
    current.blocks.push({kind:role==="action" ? "action":"dialogue",text,speaker});
    if (++count>1000 || current.blocks.length>200) error(from,"blocks");
  }
  if (pending) error(pending.line,"speaker");
  if (!scenes.length) error(1,"empty");
  if (total>200000) error(1,"length");
  scenes.forEach((scene,index)=>{
    const line=starts[index];
    const row=byLine.get(line)!;
    const decision:Decision={scene:index};
    if (row.role!=="heading") decision.heading=scene.heading;
    const first=scene.blocks.find(b=>b.kind==="action");
    if (!scene.blocks.length) error(line,"empty");
    if (row.action?.trim()) decision.action=row.action;
    else if (!first && scene.blocks.length) decision.action_from_dialogue=0;
    scene.action=decision.action ?? first?.text ?? scene.blocks[0]?.text ?? "";
    if (size(scene.action)>10000) error(line,"action");
    if (row.characters !== undefined) decision.characters=row.characters;
    scene.characters=row.characters ?? [...new Set(scene.blocks.map(b=>b.speaker).filter(Boolean))].join(", ");
    if (size(scene.characters)>2000) error(line,"characters");
    if (row.outline_title?.trim()) decision.outline_title=row.outline_title;
    scene.outline_title=decision.outline_title ?? scene.heading;
    if (size(scene.outline_title)>200) error(line,"outline_title");
    if (Object.keys(decision).length>1) decisions.push(decision);
  });
  const payload:Payload={
    schema_version:1,parser_version:"1.0",format:s.format,raw_text:s.raw,title:s.title,
    language:s.language,segments,decisions,reviewed:{title:s.title,language:s.language,scenes},
  };
  return {errors,starts,payload};
}

export function preview(s: Review): Review {
  const {errors,payload}=assemble(s);
  return {...s,ready:errors.length ? undefined : payload};
}

export function confirm(s: Review, request_id:string): ScreenplayImport | null {
  return s.ready ? {...s.ready,request_id,confirmed:true} : null;
}
