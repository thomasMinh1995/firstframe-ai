import {pdfFits,type PdfImport,type ReviewedScene} from "./contract";
import {analyzePdf,continued,inlineParts} from "./pdfDialogue";
import {masthead,type LayoutPage,type PdfLine} from "./pdfLayout";
import {vniVersion} from "./pdfVni";

type Role="heading"|"action"|"speaker"|"dialogue"|"inline_dialogue"|"source";
export type Row={raw:string;text:string;page:number;role:Role;review:boolean;
  warning?:PdfLine["issues"][number] | "missing";anchor?:number;grouped?:boolean;blankPage?:boolean;
  match?:"verified"|"changed";partner?:number;
  pairReviewed?:boolean;
  orderChecked?:boolean; // Only set on a line with competing columns.
  opening?:number; // Original heading index chosen for this direction.
  manualRole?:boolean;numbered?:boolean;join?:boolean;speaker?:string;turn?:number;aside?:boolean;hint?:string};

function pageOffset(line:PdfLine,total:number,cover:boolean) {
  const [n,end]=line.text.match(/\d+/g)?.map(Number)??[];
  const offset=cover && n===line.page-1?1:0;
  if(n>0 && n===line.page-offset && (end===undefined || end===total-offset)) return offset;
}

export function pdfRows(pages:LayoutPage[]):Row[] {
  const {lines,turns}=analyzePdf(pages);
  const rows:Row[]=[];
  const tracks=new Map<string,number[]>(), offsets=new Set<number>();
  const cover=pages[0]?.lines.some(l=>l.hint==="cover") && !pages[0].lines.some(l=>l.heading);
  let index=0;
  for(const page of pages) {
    const start=rows.length;
    const top=page.lines.find(l=>l.hint!=="blank" && l.hint!=="pageNumber");
    const body=page.lines.filter(l=>l.hint==="body" || l.hint==="sceneCode" || l.hint==="cover");
    if(!page.lines.length) rows.push({page:page.number,raw:"",text:"",role:"source",review:true,warning:"missing"});
    for(const source of page.lines) {
      const line=lines[index];
      const turn=line.turn===undefined?null:turns[line.turn];
      const role=line.role==="aside" || line.role==="transition"?"action":
        line.role==="continuation"?"source":line.role;
      const prev=lines[index-1];
      const join=prev?.role===line.role && prev.turn===line.turn &&
        (role==="dialogue" || (line.role==="aside" && !prev.source.text.endsWith(")")));
      const warning=page.needsInspection?"missing":source.issues.find(w=>w!=="columns")??source.issues[0];
      const offset=source.hint==="pageNumber"?pageOffset(source,pages.length,cover):undefined;
      const header=source===top && source.hint==="running" && masthead(source,page);
      const anchor=offset!==undefined || header?rows.length:
        source.headingOffset!==undefined?rows.length+source.headingOffset:undefined;
      rows.push({raw:source.text,text:source.headingText??source.text,page:page.number,role,join,warning,anchor,
        partner:line.partner===undefined?undefined:rows.length+line.partner-index,
        orderChecked:source.issues.includes("columns")?false:undefined,
        turn:turn?.cue,aside:line.role==="aside",hint:source.hint,numbered:source.numbered,
        review:line.review || page.needsInspection || (role==="source" && source.hint!=="blank") ||
          (role==="speaker" && !!turn?.review) || source.text.includes("\ufffd")});
      index++;
      if(anchor===undefined || warning) continue;
      const {x,y,right,text}=source;
      // Follow the aligned edge, so a wider number stays in the same column.
      const edge=x>page.width*0.7?right:x;
      const column=Math.round(100*edge/page.width);
      let key="code:"+column;
      if(header){
        if(!body.length || body[0].y-y<2*source.height) continue;
        key=["header",page.width,page.height,x,y,right,source.height,text].join(":");
      } else if(offset!==undefined){
        if(!body.length) continue;
        const gap=y<page.height/2?body[0].y-y:y-body[body.length-1].y;
        if(gap<source.height) continue;
        offsets.add(offset);
        key=[column,Math.round(100*y/page.height),text.replace(/\d+/g,"#")].join(":");
      } else key+=":"+Math.round(100*page.lines[anchor-start].x/page.width);
      if(!tracks.has(key)) tracks.set(key,[]);
      tracks.get(key)!.push(rows.length-1);
    }
  }
  // Require consecutive counters or a stable rail across three clean headings.
  for(const track of tracks.values()){
    if(track.length<3) continue;
    if(rows[track[0]].hint==="pageNumber"){
      if(offsets.size!==1 || track.some((i,j)=>j>0 && rows[i].page!==rows[track[j-1]].page+1)) continue;
    } else if(rows[track[0]].hint==="sceneCode"){
      const headings=new Set(track.map(i=>rows[rows[i].anchor!]));
      if([...headings].filter(r=>r.role==="heading" && !r.review && !r.warning).length<3) continue;
      // Only a clean code and matching heading margin corroborate this action.
      for(const r of headings) if(r.role==="action" && r.text==="OMITTED" && !r.warning) r.review=false;
    }
    for(const i of track) rows[i].match="verified";
  }
  return rows;
}

export function selectSourceGroup(rows:Row[],indices:number[],grouped:boolean) {
  const next=rows.slice();
  for(const i of indices) next[i]={...rows[i],grouped};
  return next;
}

export function editPdfRow(rows:Row[],i:number,fields:Partial<Row>){
  const next=rows.slice(),row=rows[i];
  next[i]={...row,grouped:false,blankPage:false,...fields};
  if(fields.review && row.orderChecked) next[i].orderChecked=false;
  if(fields.text===undefined && !fields.role && fields.speaker===undefined && fields.join===undefined) return next;
  next[i].opening=undefined;
  if(row.role==="heading" || fields.role==="heading") rows.forEach((r,j)=>{
    if(r.opening!==undefined && i<=r.opening) next[j]={...next[j],opening:undefined,review:true};
  });
  if(row.turn!==undefined) rows.forEach((r,j)=>{
    if(r.pairReviewed && r.turn===row.turn) next[j]={...next[j],review:true,pairReviewed:undefined};
    if(r.partner!==undefined && r.turn===row.turn) next[j]={...next[j],review:true,grouped:false};
  });
  // Editing any member breaks the original match, including prior manual decisions.
  const heading=row.hint==="sceneCode"?row.anchor:i;
  if(heading!==undefined && rows[heading].numbered){
    rows.forEach((r,j)=>{
      if(r.hint==="sceneCode" && r.anchor===heading)
        next[j]={...next[j],match:"changed",grouped:false,review:true};
    });
    next[heading]={...next[heading],review:true};
  }
  return next;
}

// A missed header can look like the speaker of the first reply on the next page.
function strandedCue(rows:Row[],i:number){
  const row=rows[i];
  if(row.hint!=="body") return;
  let cue=i-1;
  while(rows[cue]?.role==="source" || rows[cue]?.aside) cue--;
  const prior=rows[cue];
  if(!prior || prior.page+1!==row.page || prior.role!=="action" || prior.manualRole ||
     prior.text!==prior.raw) return;
  return cue;
}

// Reuse the layout reader and apply only the turn connected to the stranded cue.
export function changePdfRole(pages:LayoutPage[],rows:Row[],i:number,role:Role) {
  const row=rows[i];
  const next=editPdfRow(rows,i,{role,manualRole:true,review:true,join:false,aside:false,turn:undefined});
  const cue=role==="source"?strandedCue(rows,i):undefined;
  if(cue===undefined) return next;

  const page=pages[row.page-1],start=rows.findIndex(r=>r.page===row.page);
  const corrected=pages.slice();
  corrected[row.page-1]={...page,lines:page.lines.map((l,j)=>
    next[start+j].role==="source" && l.hint==="body"?{...l,hint:"running"}:l)};
  const parsed=pdfRows(corrected);
  if(parsed[cue].role!=="speaker") return next;
  for(let j=cue;j<rows.length && rows[j].page<=row.page;j++){
    const current=next[j],read=parsed[j];
    if(current.role==="source") continue;
    if(current.manualRole || read.turn!==parsed[cue].turn) break;
    next[j]={...read,text:current.text,speaker:current.speaker,review:true};
  }
  return next;
}

export function openingTarget(rows:Row[],i:number,first=rows.findIndex(r=>r.role==="heading")){
  const row=rows[i],heading=rows[first];
  if(i<first && row.role==="action" && !row.aside && !row.warning && row.text.trim() &&
     !heading.warning && !heading.review && heading.text===heading.raw && heading.text.trim() &&
     Array.from(heading.text).length<=200 && !/\(OMITTED\)$/iu.test(heading.text)) return first;
}

export function canKeepOpeningSource(rows:Row[],i:number,original:Row[]){
  const row=rows[i];
  // Edits replace the row even if the user retypes the original text. Undo restores it.
  return row===original[i] && row.review && row.hint==="body" && !row.numbered &&
    row.turn===undefined && row.orderChecked===undefined && openingTarget(rows,i)!==undefined &&
    strandedCue(rows,i)===undefined;
}

export function omittedGroup(rows:Row[],i:number,data:ReturnType<typeof previewPdf>):number[]{
  const row=rows[i];
  if(row.role!=="heading" || !row.numbered || row.manualRole || row.review || row.warning ||
     row.text!==row.raw || !/\(OMITTED\)$/iu.test(row.text)) return [];
  const scene=data.starts.indexOf(i);
  if(scene<0 || data.scenes[scene].blocks.length) return [];
  const codes=data.automatic.sceneCode.filter(j=>rows[j].anchor===i);
  if(codes.length!==2 || codes[0]!==i-1 || codes[1]!==i+1 || rows[i-1].raw!==rows[i+1].raw) return [];
  // A cue without speech or body text kept only in source still counts as content.
  for(let j=i+2;j<(data.starts[scene+1]??rows.length);j++){
    const r=rows[j];
    if(r.role!=="source" || r.manualRole || r.text!==r.raw || r.warning ||
       !["pageNumber","running","blank","sceneCode"].includes(r.hint??"")) return [];
  }
  return [i-1,i,i+1];
}

export function keepOmitted(rows:Row[],indices:number[]){
  const next=editPdfRow(rows,indices[1],{role:"source",manualRole:true});
  for(const i of indices) next[i]={...next[i],review:false};
  return next;
}

// The cue links to the first block only. Check the entire original turn,
// including rows that may have lost their turn after a manual role change.
export function reviewablePair(rows:Row[],original:Row[],i:number,data:ReturnType<typeof previewPdf>){
  const cue=rows[i].turn;
  if(cue===undefined || data.blockers.length || !data.issues.includes(i)) return;
  const end=original.findLastIndex(r=>r.turn===cue);
  const link=data.links.get(cue);
  if(!link || end<=cue || (i!==cue && i!==end) || rows[end].page!==rows[cue].page+1 ||
     !data.issues.includes(cue) || !data.issues.includes(end) || rows.findLastIndex(r=>r.turn===cue)!==end) return;
  const block=data.scenes[link.scene].blocks[link.block];
  if(block.kind!=="dialogue" || block.speaker!==rows[cue].text) return;
  const reply:string[]=[];
  for(let j=cue;j<=end;j++){
    const r=rows[j];
    if(r!==original[j] || r.manualRole || r.text!==r.raw || r.warning || r.orderChecked!==undefined || r.aside) return;
    if(j!==cue && j!==end && data.automatic.pageNumber.includes(j)) continue;
    const at=data.links.get(j);
    if(r.turn!==cue || r.role!==(j===cue?"speaker":"dialogue") ||
       at?.scene!==link.scene || at.block!==link.block || (j!==cue && j!==end && data.issues.includes(j))) return;
    if(j!==cue) reply.push(r.text);
  }
  if(reply.join("\n")===block.text) return [cue,end] as const;
}

export function approvePair(rows:Row[],original:Row[],i:number,data:ReturnType<typeof previewPdf>){
  const pair=reviewablePair(rows,original,i,data);
  if(!pair) return;
  const next=rows.slice();
  for(const j of pair) next[j]={...rows[j],review:false,pairReviewed:true};
  return next;
}

export function previewPdf(rows:Row[],title:string,language:PdfImport["language"],request_id:string) {
  const segments:PdfImport["segments"]=[], decisions:PdfImport["decisions"]=[];
  const scenes:ReviewedScene[]=[], edits:PdfImport["edits"]=[], page_ends:number[]=[];
  const issues=new Set<number>();
  const groups={pageNumber:[] as number[],sceneCode:[] as number[]};
  const automatic:typeof groups & {continuation?:number[];running?:number[]}={pageNumber:[],sceneCode:[]};
  const pending:number[]=[],unassigned:number[]=[],exceptions:number[]=[];
  const starts:number[]=[];
  const first=rows.findIndex(r=>r.role==="heading");
  const links=new Map<number,{scene:number;block:number}>();
  let editedSize=rows.length-1; // newline separators also count towards the PDF v2 limit
  let blockSize=0;
  let speaker="",cue=-1,spoken=false,adjacent=false;
  const size=(s:string)=>Array.from(s).length;
  function finish(){
    if(cue>=0 && !spoken) issues.add(cue);
    const scene=scenes.at(-1);
    if(!scene) return;
    const blocks=scene.blocks;
    const first=blocks.find(b=>b.kind==="action");
    if(!blocks.length) issues.add(starts[scenes.length-1]);
    else if(!first) decisions.push({scene:scenes.length-1,action_from_dialogue:0});
    scene.action=first?.text??blocks[0]?.text??"";
    scene.characters=Array.from(new Set(blocks.map(b=>b.speaker).filter(Boolean))).join(", ");
    if(size(scene.characters)>2000 || blocks.length>500 ||
      blocks.reduce((n,b)=>n+size(b.text)+size(b.speaker),size(scene.heading))>200000)
      issues.add(starts[scenes.length-1]);
  }
  for(let i=0;i<rows.length;i++){
    const row=rows[i], from=i+1;
    page_ends[row.page-1]=from;
    const {text,role}=row;
    if(text!==row.raw) edits.push({line:from,text});
    const {hint}=row;
    let covered=false;
    if(role==="source" && row.review && (hint==="pageNumber" || hint==="sceneCode")){
      const anchor=row.anchor===undefined?null:rows[row.anchor];
      const label=anchor?.role==="heading" ||
        (anchor?.role==="action" && anchor.text==="OMITTED" && row.match==="verified");
      if(anchor && row.match!=="changed" && !row.warning && !row.manualRole && text===row.raw &&
        (hint==="pageNumber" || (label && !anchor.manualRole && anchor.text===anchor.raw))){
        const verified=row.match==="verified" && row.grouped===undefined &&
          (hint==="pageNumber" || (!anchor.warning && !anchor.review));
        (verified?automatic:groups)[hint].push(i);
        covered=!!verified || !!row.grouped;
      } else exceptions.push(i);
    }
    if(hint==="running" && role==="source" && row.review && row.match==="verified" &&
      row.grouped===undefined && !row.manualRole && text===row.raw){
      (automatic.running??=[]).push(i);
      covered=true;
    }
    if(row.partner!==undefined && [row,rows[row.partner]].every(r=>
      r.role==="source" && r.review && !r.warning && r.text===r.raw && r.grouped===undefined)){
      (automatic.continuation??=[]).push(i);
      covered=true;
    }
    if(row.review && !covered) pending.push(i);
    const length=size(text);
    editedSize+=length;
    if(row.orderChecked===false || (row.warning==="missing" && !text.trim() && !row.blankPage) ||
       /[\p{Cc}\ufffd]/u.test(text.replaceAll("\t","")) || length>10000 ||
       (!text.trim() && (role!=="source" || text!==row.raw))) issues.add(i);
    if(role==="source" || (i===first && scenes.length)){
      const blank=!text.trim();
      segments.push({from,to:from,role:blank?"blank":"source"});
      if(!blank) decisions.push({from,keep_source_only:true});
      continue;
    }
    if(role==="heading"){
      finish();
      cue=-1;speaker="";spoken=false;
      if(size(text)>200) issues.add(i);
      segments.push({from,to:from,role,scene:scenes.length});
      starts.push(i);
      scenes.push({heading:text,outline_title:text,characters:"",action:"",blocks:[]});
      continue;
    }
    if(i<first && row.opening===first && openingTarget(rows,i,first)!==undefined){
      if(!scenes.length){
        // PDF v2 starts scene 0 on its first action. Its printed heading stays in source.
        const heading=rows[first].text;
        decisions.push({scene:0,heading});
        starts.push(i);
        scenes.push({heading,outline_title:heading,characters:"",action:"",blocks:[]});
      }
    } else if(i<first){
      unassigned.push(i);issues.add(i);continue;
    }
    const scene=scenes.length-1;
    if(scene<0){unassigned.push(i);issues.add(i);continue;}
    const blocks=scenes[scene].blocks;
    if(role==="speaker"){
      if(cue>=0 && !spoken) issues.add(cue);
      cue=i;spoken=false;
      speaker=text.replace(continued,"").trim();
      if(!speaker || size(text)>200) issues.add(i);
      adjacent=rows[i+1]?.role==="dialogue";
      if(adjacent) segments.push({from,to:from,role,scene,block:blocks.length});
      else {
        segments.push({from,to:from,role:"source"});
        decisions.push({from,keep_source_only:true});
      }
      continue;
    }
    const inTurn=row.aside && row.turn!==undefined && rows[cue]?.turn===row.turn;
    const direction=(inTurn && text===row.raw) || (/^\(.+\)$/u.test(text) && (!spoken || inTurn));
    const otherTurn=row.turn!==undefined && rows[cue]?.turn!==undefined && row.turn!==rows[cue].turn;
    if(role==="inline_dialogue" || (role==="action" && !direction) || otherTurn){
      if(cue>=0 && !spoken) issues.add(cue);
      speaker="";cue=-1;spoken=false;
    }
    const block=blocks.length;
    if(role==="inline_dialogue"){
      const parts=inlineParts(text);
      const name=row.speaker??parts?.speaker??"";
      if(!parts || !name.trim() || size(name)>200) issues.add(i);
      if(row.speaker!==undefined) decisions.push({from,speaker:name});
      segments.push({from,to:from,role,scene,block});
      links.set(i,{scene,block});
      blocks.push({kind:"dialogue",speaker:name,text:parts?.reply??text});
      continue;
    }
    const name=role==="dialogue"?row.speaker??speaker:"";
    const last=blocks.at(-1);
    if(role==="dialogue"){
      if(!name.trim() || size(name)>200) issues.add(i);
      if(cue>=0) speaker=name;
      spoken=true;
    }
    if(row.join && last && rows[i-1]?.role===role && last.kind===role && last.speaker===name){
      segments[segments.length-1].to=from;
      last.text+="\n"+text;
      blockSize+=1+size(text);
      if(blockSize>10000) issues.add(i);
      links.set(i,{scene,block:blocks.length-1});
      continue;
    }
    if(role==="dialogue" && (cue!==i-1 || !adjacent || rows[cue]?.text!==name))
      decisions.push({from,speaker:name});
    links.set(i,{scene,block});
    if(role==="dialogue" && cue>=0 && !links.has(cue)) links.set(cue,{scene,block});
    segments.push({from,to:from,role,scene,block});
    blockSize=size(text);
    blocks.push({kind:role,text,speaker:name});
  }
  finish();
  const blockers=[...issues].sort((a,b)=>a-b);
  for(const i of pending) issues.add(i);
  const data:PdfImport={schema_version:2,format:"pdf",parser_version:"2.0",decoder_version:vniVersion,
    request_id,confirmed:true,raw_text:rows.map(r=>r.raw).join("\n"),title,language,
    page_ends,edits,segments,decisions,reviewed:{title,language,scenes}};
  const total=scenes.reduce((n,s)=>n+size(s.heading)+s.blocks.reduce((v,b)=>v+size(b.text)+size(b.speaker),0),0);
  const request=!issues.size && title.trim() && size(title)<=200 && editedSize<=600000 && total<=600000 && pdfFits(data)?data:null;
  return {request,scenes,starts,links,groups,automatic,exceptions,unassigned,blockers,issues:[...issues].sort((a,b)=>a-b)};
}
