import type {LayoutPage,PdfLine} from "./pdfLayout";

type Role="heading"|"speaker"|"dialogue"|"aside"|"action"|"transition"|"continuation"|"source";
export type Reading = {source:PdfLine;role:Role;review:boolean;scene?:number;turn?:number};
export type Turn = {speaker:string;cue:number;lines:number[];review:boolean};
type Scene = {heading:number;turns:number[]};
const continued=/\s*\(CONT[’']?D\)\s*$/iu;
const more=/^\(MORE\)$/iu;
const aside=/^\(.+\)$/u;
const transition=/^(?:FADE (?:IN|OUT)|(?:SMASH )?CUT TO|DISSOLVE TO|CẮT ĐẾN|CHUYỂN CẢNH)\b/iu;
const name=/^\p{L}[\p{L}\p{M}\d .’'\-]*(?:\s*\((?:O\.?S\.?|V\.?O\.?)\))?$/iu;

// Use the predominant heading margin. Fall back to the left-most body line.
function margin(pages:LayoutPage[]) {
  const counts=new Map<number,number>();
  let min=1, best=0, hits=0;
  for (const page of pages) for (const line of page.lines) {
    if (line.hint!=="body") continue;
    min=Math.min(min,line.x/page.width);
    if (!line.heading) continue;
    const x=Math.round(100*line.x/page.width);
    const n=(counts.get(x)??0)+1;
    counts.set(x,n);
    if (n>hits) { best=x/100; hits=n; }
  }
  return hits?best:min;
}

function uncertain(line:PdfLine) {
  return line.issues.some(v=>v==="columns" || v==="overlap" || v==="orientation");
}

export function analyzePdf(pages:LayoutPage[]) {
  const left=margin(pages);
  const lines:Reading[]=[], turns:Turn[]=[], scenes:Scene[]=[];
  const content:number[]=[];
  const blocked:number[]=[];
  for (const page of pages) {
    if (page.needsInspection) blocked.push(page.number);
    for (const source of page.lines) {
      if (source.hint==="body") content.push(lines.length);
      lines.push({source,role:"source",review:!!source.issues.length});
    }
  }

  const inset=(l:PdfLine)=>l.x/pages[l.page-1].width-left;
  let active:Turn|undefined, previous:PdfLine|undefined;
  const evidence=new Map<string,number>();
  const cueKey=(speaker:string,line:PdfLine)=>Math.round(100*inset(line))+":"+speaker;
  let pendingMore=false;
  function close() {
    if (active && (!active.lines.length || pendingMore)) {
      active.review=true;
      lines[active.cue].review=true;
    }
    if (active && !active.review && active.speaker===active.speaker.toUpperCase()) {
      const key=cueKey(active.speaker,lines[active.cue].source);
      evidence.set(key,(evidence.get(key)??0)+1);
    }
    pendingMore=false;
    active=undefined;
  }

  for (let pos=0;pos<content.length;pos++) {
    const index=content[pos], row=lines[index], line=row.source;
    const next=lines[content[pos+1]]?.source;
    const prior=previous;
    previous=line;
    const newPage=prior && line.page!==prior.page;
    if (prior && line.page>prior.page+1) close();
    if (line.heading) {
      close();
      row.role="heading";
      row.scene=scenes.length;
      scenes.push({heading:index,turns:[]});
      continue;
    }
    if (scenes.length) row.scene=scenes.length-1;
    else row.review=true;
    const before=lines[index-1]?.source;
    if (before?.hint==="sceneCode" && before.page===line.page) row.review=true;
    row.role="action";
    if (uncertain(line)) {
      close();
      row.review=true;
      continue;
    }
    const text=line.text;
    if (transition.test(text)) {
      close();
      row.role="transition";
      continue;
    }
    if (more.test(text)) {
      row.role="continuation";
      if (active) {
        pendingMore=true;
        row.turn=turns.length-1;
      } else row.review=true;
      continue;
    }
    const dx=inset(line);
    if (aside.test(text)) {
      row.role="aside";
      if (active && dx>0.04) {
        row.turn=turns.length-1;
        if (newPage || row.review) active.review=row.review=true;
      } else {
        close();
        row.review=true;
      }
      continue;
    }

    const speaker=text.replace(continued,"").trim();
    const isName=dx>=0.16 && name.test(speaker) && speaker.length<=200;
    const reply=next && aside.test(next.text)?lines[content[pos+2]]?.source:next;
    const hasReply=next && reply && !uncertain(next) && !reply.heading && !uncertain(reply)
      && reply.page-line.page<=1 && inset(reply)>0.035 && inset(reply)<dx-0.025
      && !aside.test(reply.text) && !transition.test(reply.text);
    if (isName && hasReply) {
      const continuation=continued.test(text);
      if (continuation && newPage && active?.speaker===speaker && active.lines.length) {
        pendingMore=false;
        row.role="continuation";
        row.turn=turns.length-1;
        if (row.review) active.review=true;
        continue;
      }
      // After an intervening action, a repeated cue starts a distinct speech.
      // A continuation on another scene or with a different name stays uncertain.
      const lastTurn=row.scene===undefined?undefined:scenes[row.scene].turns.at(-1);
      const resumed=!active && lastTurn!==undefined && turns[lastTurn].speaker===speaker
        && !turns[lastTurn].review && prior?.page===line.page;
      close();
      row.role="speaker";
      // Repeated, unambiguous uppercase cues in this column support the role,
      // without renaming the character or conflating distinct aliases.
      const upper=speaker.toUpperCase();
      const uncertainCase=speaker!==upper && (evidence.get(cueKey(upper,line))??0)<2;
      row.review ||= (continuation && !resumed) || uncertainCase || reply.page!==line.page;
      row.turn=turns.length;
      if (row.scene!==undefined) scenes[row.scene].turns.push(row.turn);
      active={speaker,cue:index,lines:[],review:row.review};
      turns.push(active);
      continue;
    }

    if (active && dx>0.035 && dx<inset(lines[active.cue].source)-0.025) {
      const first=lines[active.lines[0]]?.source;
      if (first && Math.abs(inset(first)-dx)>0.035) row.review=true;
      if (newPage && !pendingMore) row.review=true;
      if (!newPage && (pendingMore || line.gap>2.2*line.height)) row.review=true;
      pendingMore=false;
      row.role="dialogue";
      row.turn=turns.length-1;
      active.lines.push(index);
      active.review ||= row.review;
      continue;
    }
    close();
    if (isName || dx>0.035 || continued.test(text)) row.review=true;
  }
  close();
  return {lines,scenes,turns,blocked};
}
