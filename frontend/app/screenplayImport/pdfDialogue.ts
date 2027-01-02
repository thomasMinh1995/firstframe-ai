import type {LayoutPage,PdfLine} from "./pdfLayout";

type Role="heading"|"speaker"|"dialogue"|"inline_dialogue"|"aside"|"action"|"transition"|"continuation"|"source";
export type Reading = {source:PdfLine;role:Role;review:boolean;scene?:number;turn?:number;partner?:number};
export type Turn = {speaker:string;cue:number;lines:number[];review:boolean};
type Scene = {heading:number;turns:number[]};
export const continued=/\s*\((?:CONT[’']?D|TIẾP)\)\s*$/iu;
const more=/^\(MORE\)$/iu;
const aside=/^\(.+\)$/u;
const transition=/^(?:FADE\s+(?:IN|OUT)|(?:SMASH\s+)?CUT\s+TO|DISSOLVE\s+TO|CẮT\s+(?:ĐẾN|SANG)|CHUYỂN\s+CẢNH)\b/iu;
const marker=/^(?:(?:END\s+(?:OF\s+)?)?(?:MONTAGE|FLASHBACK|HỒI\s+TƯỞNG)|OMITTED)\b/iu;
const name=/^\p{L}[\p{L}\p{M}\d .’'\-]*(?:#\d+)?(?:\s*\(LỚN\))?$/iu;
const compound=/^\p{Lu}[\p{Lu}\p{M} .’'\-]*(?: \(ON SCREEN\)|\s*[/&]\s*\p{Lu}[\p{Lu}\p{M} .’'\-]*| \d+\/\d+)$/u;
const channel=/\s*\((?:O\.?S\.?|V\.?O\.?|TEXT(?:\s*\/\s*V\.?O\.?|\s+CHO\s+[\p{L}\p{M} ]+)?)\)$/iu;
function validName(text:string) {
  return text.length<=200 && name.test(text.replace(channel,""));
}

// "CUT TO BLACK" and "CUT TO: Hall" are directions. "Cut to the chase." can be speech.
function direction(text:string,spoken=false) {
  const cut=text.match(transition);
  const label=cut??text.match(marker);
  if (!label) return;
  const rest=text.slice(label[0].length).trimStart();
  if (spoken && rest && !/^[:.(–—-]/u.test(rest) &&
      (text!==text.toUpperCase() || /[!?]$/u.test(rest))) return;
  return cut?"transition":"action";
}

// PDF v2 splits on the first colon. The remainder can include a time or more colons.
export function inlineParts(text:string) {
  const colon=text.indexOf(":");
  if (colon<1) return;
  const speaker=text.slice(0,colon).trim(),reply=text.slice(colon+1).trimStart();
  if (speaker && reply) return {speaker,reply};
}

function column(line:PdfLine,{width,shift=0}:{width:number;shift?:number}) {
  return Math.round(100*(line.x-shift)/width);
}

// Use the predominant heading margin. Fall back to the left-most body line.
function margin(pages:LayoutPage[]) {
  const counts=new Map<number,number>();
  let min=1, best=0, hits=0;
  for (const page of pages) for (const line of page.lines) {
    if (line.hint!=="body") continue;
    min=Math.min(min,line.x/page.width);
    if (!line.heading) continue;
    const x=column(line,page);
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
  const dominant=margin(pages);
  let left=dominant;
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

  const sheets=pages.map(({width})=>({width,shift:0}));
  function inset(line:PdfLine) {
    const {width,shift}=sheets[line.page-1];
    return (line.x-shift)/width-left;
  }
  const inSpeech=(line:PdfLine,cue:PdfLine)=>
    !line.numbered && inset(line)>0.035 && inset(line)<inset(cue)-0.025;
  function clearColumns(cue:PdfLine,reply:PdfLine){
    const speech=inset(reply), gap=inset(cue)-speech;
    return cue.height===reply.height && speech>=0.08 && speech<0.16 && gap>=0.08 && gap<=0.18 &&
      !reply.heading && !inlineParts(reply.text) && /\p{Ll}/u.test(reply.text);
  }
  function clearOpening(index:number,nextIndex:number) {
    const cue=lines[index].source, reply=lines[nextIndex].source;
    const a=pages[cue.page-1], b=pages[reply.page-1];
    // Only a direct first reply in the speech column, across matching sheets.
    return !a.needsInspection && !b.needsInspection && a.width===b.width && a.height===b.height &&
      cue.y>=0.85*a.height && cue.y<=a.height && reply.y>=reply.height && reply.y<=0.15*b.height &&
      clearColumns(cue,reply) &&
      lines.slice(index+1,nextIndex).every(l=>!l.review &&
        (l.source.hint==="blank" || l.source.hint==="running" || l.source.hint==="pageNumber"));
  }
  let active:Turn|undefined, previous:PdfLine|undefined;
  let opening:Reading|undefined;
  const evidence=new Map<string,number>();
  const known=new Set<string>();
  const openingPages=new Map<string,Set<number>>();
  const cueKey=(speaker:string,line:PdfLine)=>Math.round(100*inset(line))+":"+speaker;
  const openingKey=(name:string,cue:PdfLine,reply:PdfLine)=>
    cueKey(name,cue)+":"+Math.round(100*inset(reply));
  // A cue inferred from earlier pages cannot establish another cue.
  let inferred:Turn|undefined;
  const supportsName=(t:Turn)=>t!==inferred && !t.review && lines[t.cue].source.page===lines[t.lines[0]]?.source.page;
  // A parenthetical wraps inside the dialogue column, then speech resumes.
  let asideEnd=-1;
  function wrappedAside(pos:number,cue:PdfLine) {
    const before=lines[content[pos-1]], start=lines[content[pos]].source;
    if(before?.role!=="dialogue" || before.review || start.x-before.source.x<2*start.height) return -1;
    let prior=before.source;
    for(let j=pos;j<=pos+3;j++){
      const part=lines[content[j]]?.source;
      if(!part || part.page!==prior.page || part.heading || part.issues.length || !inSpeech(part,cue) ||
        part.y-prior.y>1.8*start.height || direction(part.text,true) ||
        lines.slice(content[j-1]+1,content[j]).some(l=>l.review || l.source.hint!=="blank" || l.source.y!==part.y))
        return -1;
      if(prior!==before.source && prior.text.endsWith(")"))
        return Math.abs(part.x-before.source.x)<=1 && !part.text.startsWith("(")?j-1:-1;
      if(Math.abs(part.x-start.x)>start.height || /[()]/u.test(part.text.slice(j===pos?1:0).replace(/\)$/u,"")))
        return -1;
      prior=part;
    }
    return -1;
  }
  let pendingMore=false;
  function close() {
    if (active && (!active.lines.length || pendingMore)) {
      active.review=true;
      lines[active.cue].review=true;
    }
    // Restore both warnings if another issue surfaces later in this turn.
    if (active?.review && opening) lines[active.cue].review=opening.review=true;
    if (active && supportsName(active) && active.speaker===active.speaker.toUpperCase()) {
      known.add(active.speaker);
      const key=cueKey(active.speaker,lines[active.cue].source);
      evidence.set(key,(evidence.get(key)??0)+1);
      const cue=lines[active.cue].source, reply=lines[active.lines[0]].source;
      if(!continued.test(cue.text) && !pages[cue.page-1].needsInspection && clearColumns(cue,reply)){
        const pair=openingKey(active.speaker,cue,reply);
        if(!openingPages.has(pair)) openingPages.set(pair,new Set());
        openingPages.get(pair)!.add(cue.page);
      }
    }
    pendingMore=false;
    opening=undefined;
    active=undefined;
  }

  for (let pos=0;pos<content.length;pos++) {
    const index=content[pos], row=lines[index], line=row.source;
    const nextRow=lines[content[pos+1]], next=nextRow?.source;
    const replyRow=next && aside.test(next.text)?lines[content[pos+2]]:nextRow, reply=replyRow?.source;
    const prior=previous;
    previous=line;
    const newPage=prior && line.page!==prior.page;
    if (prior && line.page>prior.page+1) close();
    // A wider sheet can put the repeated cue inside the previous speech column.
    // Use the two printed columns as anchors only on the new sheet.
    const resized=newPage && sheets[line.page-1].width!==sheets[prior.page-1].width;
    if (resized && (pendingMore || continued.test(line.text) || line.text===active?.speaker)) {
      const cue=active && lines[active.cue].source, first=active && lines[active.lines[0]]?.source;
      const matches=pendingMore && cue && first && !line.numbered && !line.heading && continued.test(line.text) &&
        line.text.replace(continued,"").trim()===active?.speaker && !uncertain(line) &&
        next && next.page===line.page && !next.heading && !next.numbered && !uncertain(next) &&
        !aside.test(next.text) && !direction(next.text,true);
      if (matches && first.page===cue.page) {
        const {width,shift}=sheets[cue.page-1], offset=line.x-cue.x;
        // An unchanged gap (within one PDF point) also covers a centred text area.
        // A proportionally scaled sheet already has the correct relative columns.
        if (Math.abs(next.x-first.x-offset)<=1) sheets[line.page-1]={width,shift:shift+offset};
      }
      if (!matches || inset(line)<0.16 || !inSpeech(next,line) ||
          Math.abs(inset(line)-inset(cue))>0.035 || Math.abs(inset(next)-inset(first))>0.035) {
        close();
        row.review=true;
        if (next?.page===line.page) nextRow.review=true;
        if (reply?.page===line.page) replyRow.review=true;
      }
    } else if (resized && active && !line.heading && !line.numbered && Math.abs(line.x-prior.x)<=1) {
      // Without markers, the previous speech column is only grounds for review.
      row.review=true;
    }
    // Apply the same test to the first reply and later lines of the turn.
    const spoken=active && inSpeech(line,lines[active.cue].source);
    if (line.heading && !spoken) {
      close();
      // Repeated calls in a dialogue column can outnumber the actual headings.
      // A fused code starts at the gutter, so its x is not the body margin.
      left=line.headingText?dominant:Math.min(dominant,column(line,sheets[line.page-1])/100);
      row.role="heading";
      row.scene=scenes.length;
      scenes.push({heading:index,turns:[]});
      continue;
    }
    if (scenes.length) row.scene=scenes.length-1;
    else row.review=true;
    if (line.heading) row.review=true;
    row.role="action";
    if (line.numbered || uncertain(line)) {
      close();
      row.review=true;
      continue;
    }
    const text=line.text;
    // Keep these less common spellings literal in speech and in captions.
    const rightCut=!spoken && !row.review && next?.heading && next.page===line.page &&
      !next.issues.length && line.x>pages[line.page-1].width/2 && /^(?:FADE INTO|SMASHCUT TO):$/u.test(text);
    const label=rightCut?"transition":direction(text,spoken);
    if (label) {
      close();
      row.role=label;
      continue;
    }
    if (more.test(text) || (text==="(TIẾP)" && (!next || next.page>line.page))) {
      row.role="continuation";
      if (active) {
        pendingMore=true;
        row.turn=turns.length-1;
      } else row.review=true;
      continue;
    }
    const dx=inset(line);
    if(active && spoken && /^\([^()]+$/u.test(text))
      asideEnd=wrappedAside(pos,lines[active.cue].source);
    if (pos<=asideEnd || aside.test(text)) {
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

    // A colon alone can introduce a direction. Propose a split only for a known
    // speaker or a cue in the name column. Never split a line inside a speech.
    const inline=!spoken && inlineParts(text);
    if (inline && validName(inline.speaker)) {
      close();
      const seen=known.has(inline.speaker.toUpperCase());
      // Flag a new title-case name for review without turning prose into a speaker.
      const titled=!/(?:^|\s)\p{Ll}/u.test(inline.speaker);
      row.review ||= seen || titled || dx>0.035;
      if (seen || (titled && dx>=0.16)) {
        row.role="inline_dialogue";
        row.turn=turns.length;
        if (row.scene!==undefined) scenes[row.scene].turns.push(row.turn);
        turns.push({speaker:inline.speaker,cue:index,lines:[index],review:true});
      }
      continue;
    }

    const speaker=text.replace(continued,"").trim();
    const ordinary=validName(speaker);
    const cueColumn=!line.heading && dx>=0.16;
    const clearPair=cueColumn && !ordinary && !spoken && speaker.length<=200 && next?.page===line.page &&
      !next.issues.length && next.gap<=1.8*line.height && clearColumns(line,next);
    const compoundName=clearPair && compound.test(speaker);
    // A printed qualifier can also be a direction. Keep the whole cue for review.
    const labelMatch=clearPair && !compoundName && row.scene!==undefined &&
      !row.review && next===reply && speaker===text && speaker===speaker.toUpperCase() &&
      speaker.match(/^([^()]+) \(\p{Lu}[\p{Lu}\p{M} -]*\)$/u);
    const qualified=!!labelMatch && name.test(labelMatch[1]);
    const isName=(cueColumn && ordinary) || compoundName || qualified;
    const hasReply=next && reply && !uncertain(next) && !uncertain(reply)
      && reply.page-line.page<=1 && inSpeech(reply,line)
      && !aside.test(reply.text) && !direction(reply.text,true);
    if (isName && hasReply) {
      const continuation=continued.test(text);
      if (continuation && newPage && active?.speaker===speaker && active.lines.length) {
        const marker=content[pos-1], cue=lines[active.cue].source, first=lines[active.lines[0]].source;
        const a=pages[prior.page-1], b=pages[line.page-1];
        const sameMarker=(prior.text==="(TIẾP)")===/\(TIẾP\)$/iu.test(text);
        if(pendingMore && sameMarker && lines[marker].role==="continuation" && !row.review && !lines[marker].review &&
          row.scene===lines[marker].scene &&
          !a.needsInspection && !b.needsInspection && a.width===b.width && a.height===b.height &&
          cue.page===prior.page && line.page===prior.page+1 && prior.y>=0.8*a.height && line.y<=0.15*b.height &&
          Math.abs(prior.x-cue.x)<=1 && Math.abs(line.x-cue.x)<=1 && next===reply && next.page===line.page &&
          !next.heading && !next.issues.length && Math.abs(next.x-first.x)<=1 && next.gap<=1.8*line.height &&
          lines.slice(marker+1,index).every(l=>!l.review)){
          lines[marker].partner=index;
          row.partner=marker;
        }
        pendingMore=false;
        row.role="continuation";
        row.turn=turns.length-1;
        if (row.review) active.review=true;
        continue;
      }
      // After an intervening action, a repeated cue starts a distinct speech.
      // A continuation on another scene or with a different name stays uncertain.
      const lastTurn=row.scene===undefined?undefined:scenes[row.scene].turns.at(-1);
      const priorTurn=lastTurn===undefined?undefined:turns[lastTurn];
      const priorRole=lines[content[pos-1]]?.role;
      const same=priorTurn?.speaker===speaker;
      const resumed=same && !active && prior?.page===line.page && supportsName(priorTurn);
      const earlier=continuation && same && openingPages.get(openingKey(speaker.toUpperCase(),line,reply));
      const supported=earlier && earlier.size-Number(earlier.has(line.page))>=2 &&
        (priorRole==="action" || priorRole==="aside") && prior && line.page-prior.page<=1 &&
        next===reply && reply.page===line.page && reply.gap<=1.8*line.height &&
        !prior.issues.length && !reply.issues.length && clearColumns(line,reply);
      close();
      row.role="speaker";
      // Repeated, unambiguous uppercase cues in this column support the role,
      // without renaming the character or conflating distinct aliases.
      const upper=speaker.toUpperCase();
      const uncertainCase=speaker!==upper && (evidence.get(cueKey(upper,line))??0)<2;
      row.review ||= qualified || (continuation && !resumed && !supported) || uncertainCase;
      if (reply.page!==line.page) {
        if (!row.review && !continuation && speaker===upper && next===reply && clearOpening(index,content[pos+1]))
          opening=replyRow;
        else row.review=true;
      }
      row.turn=turns.length;
      if (row.scene!==undefined) scenes[row.scene].turns.push(row.turn);
      active={speaker,cue:index,lines:[],review:row.review};
      if(supported && !resumed) inferred=active;
      turns.push(active);
      continue;
    }

    if (active && spoken) {
      const first=lines[active.lines[0]]?.source;
      if (first && Math.abs(inset(first)-dx)>0.035) row.review=true;
      if (newPage && !pendingMore && row!==opening) row.review=true;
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
