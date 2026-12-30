import {pdfFits,type PdfImport,type ReviewedScene} from "./contract";
import {analyzePdf} from "./pdfDialogue";
import type {LayoutPage} from "./pdfLayout";
import {vniVersion} from "./pdfVni";

type Role="heading"|"action"|"speaker"|"dialogue"|"source";
export type Row={raw:string;text:string;page:number;role:Role;review:boolean;
  numbered?:boolean;join?:boolean;speaker?:string;turn?:number;aside?:boolean;hint?:string};

export function pdfRows(pages:LayoutPage[]):Row[] {
  const {lines,turns}=analyzePdf(pages);
  const rows:Row[]=[];
  let index=0;
  for(const page of pages) {
    if(!page.lines.length) rows.push({page:page.number,raw:"",text:"",role:"source",review:true});
    for(const source of page.lines) {
      const line=lines[index];
      const turn=line.turn===undefined?null:turns[line.turn];
      const role=line.role==="aside" || line.role==="transition"?"action":
        line.role==="continuation"?"source":line.role;
      const join=role==="dialogue" && lines[index-1]?.role==="dialogue" && lines[index-1]?.turn===line.turn;
      rows.push({raw:source.text,text:source.headingText??source.text,page:page.number,role,join,
        turn:line.turn,aside:line.role==="aside",hint:source.hint,numbered:source.numbered,
        review:line.review || page.needsInspection || (role==="source" && source.hint!=="blank") ||
          (role==="speaker" && !!turn?.review) || source.text.includes("\ufffd")});
      index++;
    }
  }
  return rows;
}

export function previewPdf(rows:Row[],title:string,language:PdfImport["language"],request_id:string) {
  const segments:PdfImport["segments"]=[], decisions:PdfImport["decisions"]=[];
  const scenes:ReviewedScene[]=[], edits:PdfImport["edits"]=[], page_ends:number[]=[];
  const issues=new Set<number>();
  const starts:number[]=[];
  const links=new Map<number,{scene:number;block:number}>();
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
    if(row.review || /[\r\n\ufffd]/u.test(text) || size(text)>10000 ||
       (!text.trim() && (role!=="source" || text!==row.raw))) issues.add(i);
    if(role==="source"){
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
    const scene=scenes.length-1;
    if(scene<0){issues.add(i);continue;}
    const blocks=scenes[scene].blocks;
    if(role==="speaker"){
      if(cue>=0 && !spoken) issues.add(cue);
      cue=i;spoken=false;
      speaker=text.replace(/\s*\(CONT[’']?D\)\s*$/iu,"").trim();
      if(!speaker || size(speaker)>200) issues.add(i);
      adjacent=rows[i+1]?.role==="dialogue";
      if(adjacent) segments.push({from,to:from,role,scene,block:blocks.length});
      else {
        segments.push({from,to:from,role:"source"});
        decisions.push({from,keep_source_only:true});
      }
      continue;
    }
    const name=role==="dialogue"?row.speaker??speaker:"";
    const last=blocks.at(-1);
    if(role==="dialogue"){
      if(!name.trim() || size(name)>200) issues.add(i);
      spoken=true;
    } else if(spoken && !(row.aside && row.turn!==undefined && rows[cue]?.turn===row.turn)){
      speaker="";cue=-1;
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
    const block=blocks.length;
    links.set(i,{scene,block});
    if(role==="dialogue" && cue>=0 && !links.has(cue)) links.set(cue,{scene,block});
    segments.push({from,to:from,role,scene,block});
    blockSize=size(text);
    blocks.push({kind:role,text,speaker:name});
  }
  finish();
  const data:PdfImport={schema_version:2,format:"pdf",parser_version:"2.0",decoder_version:vniVersion,
    request_id,confirmed:true,raw_text:rows.map(r=>r.raw).join("\n"),title,language,
    page_ends,edits,segments,decisions,reviewed:{title,language,scenes}};
  const total=scenes.reduce((n,s)=>n+size(s.heading)+s.blocks.reduce((v,b)=>v+size(b.text)+size(b.speaker),0),0);
  const request=!issues.size && title.trim() && size(title)<=200 && total<=600000 && pdfFits(data)?data:null;
  return {request,scenes,starts,links,issues:[...issues].sort((a,b)=>a-b)};
}
