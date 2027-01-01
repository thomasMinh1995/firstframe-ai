import type {PdfPage} from "./pdfReader";
import type {DecodedRegion} from "./pdfVni";

export const scenePrefix=/^(?:INT\.?\s*\/\s*EXT|EXT\.?\s*\/\s*INT|I\s*\/\s*E|NỘI\.?\s*\/\s*NGOẠI|NGOẠI\.?\s*\/\s*NỘI|INT|EXT|NỘI|NGOẠI)\s*\.\s*[^/.\s]/iu;
function isHeading(text:string) { return scenePrefix.test(text.normalize("NFC")); }
type Hint="body"|"cover"|"blank"|"pageNumber"|"sceneCode"|"running";
type Issue="margin"|"encoding"|"overlap"|"orientation"|"columns";
type Box={x:number;y:number;right:number;height:number};
type Cell=Box & {region:DecodedRegion; tilted:boolean};
export type PdfLine=Box & {
  // A prefix is only a candidate. Dialogue context determines the final role.
  heading?:boolean; headingText?:string; numbered?:boolean; headingOffset?:number;
  page:number; gap:number; text:string; ids:string[]; hint:Hint; issues:Issue[];
};
export type LayoutPage=Pick<PdfPage,"width"|"height"|"number"|"needsInspection"> & {lines:PdfLine[]};

export function hasRotatedText(page:LayoutPage) {
  return page.lines.some(line=>line.hint!=="blank" && line.hint!=="pageNumber" && line.issues.includes("orientation"));
}

// Page-local source indices only. Do not change reading order or infer speakers.
export function columnContext(page:LayoutPage,active:number) {
  const {lines}=page;
  if(page.needsInspection) return;
  const marked=(i:number)=>lines[i]?.issues.includes("columns");
  const close=(i:number)=>lines[i].y-lines[i-1].y<=1.6*lines[i-1].height;
  // The selected line may be the unpaired wrap immediately after a pair.
  let start=marked(active)?active:active-1;
  if(!marked(start)) return;
  while(marked(start-1) && close(start)) start--;
  let end=start+1;
  while(marked(end) && close(end)) end++;
  // Keep the navigator bounded for long tables, including any wrap.
  if((end-start)%2 || end-start>40) return;

  const left:number[]=[],right:number[]=[];
  let leftEdge=0,rightEdge=page.width;
  for(let i=start;i<end;i+=2){
    const a=lines[i],b=lines[i+1];
    if([a,b].some(l=>l.hint!=="body" || l.heading || l.issues.length!==1) ||
       Math.abs(a.y-b.y)>0.32*a.height || (i>start && a.y-lines[i-1].y<=0.32*a.height)) return;
    leftEdge=Math.max(leftEdge,a.right);
    rightEdge=Math.min(rightEdge,b.x);
    if(leftEdge>=rightEdge) return;
    left.push(i);
    right.push(i+1);
  }

  const tail=lines[end];
  if(tail && close(end) && tail.hint==="body" && !tail.heading && !tail.issues.length &&
     tail.y>lines[end-1].y+0.32*tail.height){
    if(Math.abs(tail.x-lines[end-1].x)<=1 && tail.x>leftEdge) right.push(end);
    else if(Math.abs(tail.x-lines[end-2].x)<=1 && tail.right<rightEdge) left.push(end);
  }
  if(left.length+right.length<=40 && (left.includes(active) || right.includes(active))) return [left,right];
}

function cells(page:PdfPage,regions:DecodedRegion[]) {
  let next=0;
  const result:Cell[]=[];
  for (const region of regions) {
    const {first,last}=region;
    if (first!==next || last<first || last>=page.runs.length ||
        region.id!==page.number+":"+first) throw Error("pdf_coverage");
    next=last+1;
    const run=page.runs[first], end=page.runs[last];
    // PDF.js has applied the page rotation. The baseline follows (a,b), even for slanted glyphs.
    const [a,b,,d,x,y]=run.transform;
    result.push({x,y,region,right:end.transform[4]+end.width,
      height:run.height || Math.abs(d) || 1,tilted:a<=0 || Math.abs(b)>0.01});
  }
  if (next!==page.runs.length) throw Error("pdf_coverage");
  return result.sort((a,b)=>a.y-b.y || a.x-b.x);
}

const marginCode=/^[A-Z]?\d{1,3}[A-Z]?\.?$/iu;
function headingTitle(text:string,numbered:boolean) {
  // A stray degree mark can precede a numbered slug. Keep it in the source.
  if (numbered && text.startsWith("°") && isHeading(text.slice(1).trimStart())) return text;
  const pair=text.match(/^([A-Z]?\d{1,3}[A-Z]?\.?)\s*(\S.{0,199}?)\s{2,}\1$/iu);
  if (pair && isHeading(pair[2])) return pair[2];
  if (isHeading(text)) return text;
  // Try the digits alone first. In "12INT." the I belongs to INT.
  const code=text.match(/^[A-Z]?\d{1,3}/iu);
  if (!code) return;
  const rest=text.slice(code[0].length);
  for (const title of [rest.replace(/^\.?\s*/u,""),rest.replace(/^[A-Z]\.?\s*/iu,"")])
    if (isHeading(title)) return title;
}

function margins(row:Cell[],width:number) {
  row.sort((a,b)=>a.x-b.x);
  const visible=row.filter(c=>c.region.text.trim());
  const first=visible[0], last=visible.at(-1);
  const left=first && marginCode.test(first.region.text.trim()) ? first : undefined;
  const right=last && last!==first && marginCode.test(last.region.text.trim()) ? last : undefined;
  // Accented letters can use a separate font and occupy their own region.
  const body=visible.slice(left?1:0,right?-1:undefined);
  const heading=headingTitle(body.map(c=>c.region.text).join("").trim(),!!(left || right));
  const pair=left && right && left.region.text.trim()===right.region.text.trim();
  const gap=right && body.length ? right.x-body[body.length-1].right : 0;
  const outerLeft=left && body.length && left.x<width*0.14 && body[0].x-left.right>=left.height ? left : undefined;
  const outerRight=right && right.right>width*0.86 && gap>=right.height*2.5 ? right : undefined;
  const omitted=!!outerLeft && !right && body.length===1 && body[0].region.text.trim()==="OMITTED";
  return {row,left,right,heading,pair,gap,outerLeft,outerRight,omitted};
}
function column(page:PdfPage,x:number) { return Math.round(x/page.width*100); }

const digits=/^\d{1,4}\.?$/u;
const counter=/^(?:(?:page|trang)\s+)?\d{1,4}\s+of\s+\d{1,4}\.?$/iu;
const pageLabel=/^(?:page|trang)\s+\d{1,4}(?:\s*\/\s*\d{1,4})?\.?$/iu;
function centered(line:PdfLine,width:number) {
  return Math.abs((line.x+line.right)/(2*width)-0.5)<0.04;
}
export function masthead(line:PdfLine,page:LayoutPage) {
  return line.y<page.height*0.04 && centered(line,page.width);
}
function nearSide(x:number) { return x<0.14 || x>0.7; }
function atEdge(y:number,height:number) {
  return y<height*0.09 || y>height*0.91;
}

function rowLines(page:PdfPage,info:ReturnType<typeof margins>,gap:number,rails:Map<number,number>):PdfLine[] {
  const {row,left,heading,pair}=info;
  const lines:PdfLine[]=[];
  let previous:PdfLine|undefined;
  const paired=pair && !!info.outerLeft && !!info.outerRight;
  for (const cell of row) {
    const {x,y,height,right,region}=cell;
    const text=region.text.trim();
    const repeated=(rails.get(column(page,x))??0)>=3;
    const outerCell=cell===info.outerLeft || cell===info.outerRight;
    let hint:Hint="body";
    const issues:Issue[]=[];
    // Keep the spacer's source ID without inserting a blank screenplay line.
    if (!text && region.raw && lines.length && !region.review && !cell.tilted) {
      lines[lines.length-1].ids.push(region.id);
      continue;
    }
    if (!text) hint="blank";
    else if ((heading || (info.omitted && repeated)) && (cell===left || cell===info.right)) {
      const outer=right>page.width*0.86;
      const separated=info.gap>=height && (pair || outer || repeated);
      if (cell===left || separated || (pair && outer && repeated)) hint="sceneCode";
      else issues.push("margin");
    } else if (outerCell && !paired && atEdge(y,page.height) && digits.test(text)) hint="pageNumber";
    else if ((paired || repeated) && outerCell) {
      hint="sceneCode";
      issues.push("margin");
    }
    if (region.review) issues.push("encoding");
    if (cell.tilted) issues.push("orientation");
    if (previous && hint==="body") {
      const distance=x-previous.right;
      const em=Math.min(height,previous.height);
      if (distance>=-em*0.15 && distance<em*2.5) {
        const space=distance>em*0.2 || /^\s/u.test(region.text);
        previous.text+=(space?" ":"")+text;
        previous.right=Math.max(previous.right,right);
        previous.ids.push(region.id);
        for (const issue of issues) if (!previous.issues.includes(issue)) previous.issues.push(issue);
        continue;
      }
      const issue=distance<0?"overlap":"columns";
      if (!previous.issues.includes(issue)) previous.issues.push(issue);
      issues.push(issue);
    }
    const line={page:page.number,x,y,height,right,text,ids:[region.id],hint,issues,gap};
    lines.push(line);
    if (hint==="body") previous=line;
  }
  return lines;
}

function rows(sorted:Cell[]) {
  const groups:Cell[][]=[];
  for (const cell of sorted) {
    const row=groups.at(-1);
    if (row && cell.y-row[0].y<=row[0].height*0.32) row.push(cell);
    else groups.push([cell]);
  }
  return groups;
}

function arrange(page:PdfPage,groups:ReturnType<typeof margins>[],rails:Map<number,number>):LayoutPage {
  const lines:PdfLine[]=[];
  let lastY:number|undefined;
  for (const info of groups) {
    const anchor=info.row[0];
    const batch=rowLines(page,info,lastY===undefined?0:anchor.y-lastY,rails);
    const numbered=batch.some(l=>l.hint==="sceneCode");
    for (const line of batch) {
      // A counter can be split across fonts. Check it after merging adjacent text.
      if (line.hint==="body" && !numbered && atEdge(line.y,page.height)) {
        const aligned=nearSide(line.x/page.width) || centered(line,page.width);
        if (counter.test(line.text) || (aligned && (digits.test(line.text) || pageLabel.test(line.text))))
          line.hint="pageNumber";
      }
      const title=line.hint==="body" && headingTitle(line.text,numbered);
      if (title) {
        line.heading=true;
        // An inseparable code has one source ID. Propose an edit and keep the original.
        if (title!==line.text) {
          line.numbered=true;
          line.headingText=title;
          line.issues.push("margin");
        }
      }
      lines.push(line);
    }
    const target=batch.find(l=>l.heading) ?? batch.find(l=>l.hint==="body");
    if (target) {
      if (numbered) target.numbered=true;
      // Link only to the printed heading or omission on this row.
      if (numbered && (target.heading || info.omitted) && (!info.left || info.outerLeft) && (!info.right || info.outerRight)
          && (!info.left || !info.right || info.pair)
          && batch.every(l=>!l.issues.length && (l===target || l.hint!=="body"))) {
        const title=batch.indexOf(target);
        batch.forEach((line,i)=>{if(line.hint==="sceneCode") line.headingOffset=title-i;});
      }
      lastY=anchor.y;
    }
  }
  const {number,width,height,needsInspection}=page;
  return {number,width,height,needsInspection,lines};
}

// Hints never discard source. Repeated edge text may be dialogue, so keep it reviewable.
export function layoutPdf(pages:PdfPage[],regions:DecodedRegion[]):LayoutPage[] {
  const byPage=pages.map(()=>[] as DecodedRegion[]);
  for (const region of regions) {
    const list=byPage[region.page-1];
    if (!list) throw Error("pdf_coverage");
    list.push(region);
  }
  const rails=new Map<number,number>();
  const sorted=pages.map((page,i)=>{
    if (page.number!==i+1) throw Error("pdf_coverage");
    const ordered=rows(cells(page,byPage[i])).map(row=>margins(row,page.width));
    for (const {left,right,heading,outerLeft,outerRight} of ordered) {
      const columns=heading?[left,right]:[outerLeft,outerRight];
      for (const c of columns) if (c) {
        const key=column(page,c.x);
        rails.set(key,1+(rails.get(key)??0));
      }
    }
    return ordered;
  });
  const result=pages.map((page,i)=>arrange(page,sorted[i],rails));
  const repeated=new Map<string,Set<number>>();
  const edges:{key:string;line:PdfLine}[]=[];
  for (const page of result) {
    for (const line of page.lines) {
      if (line.hint!=="body" || line.heading || line.numbered) continue;
      const y=line.y/page.height;
      if (y>=0.08 && y<=0.92) continue;
      const x=line.x/page.width;
      const text=line.text.replace(/\s+/gu," ");
      const revision=/^(?:revision|rev\.|draft|bản sửa|bản thảo)(?: |$)/iu.test(text);
      // In script columns, repetition alone is weak evidence, especially for page-end cues.
      if (!revision && !masthead(line,page) && !nearSide(x)) continue;
      const label=text.replace(/ (\d{1,4})\.?$/u,(suffix,n)=>revision || Number(n)===page.number?"":suffix);
      const key=[Math.round(y*50),Math.round(x*30),label].join("|");
      if (!repeated.has(key)) repeated.set(key,new Set());
      repeated.get(key)!.add(page.number);
      edges.push({key,line});
    }
  }
  for (const {key,line} of edges)
    if (repeated.get(key)!.size>=2) line.hint="running";
  const first=result[0];
  // A recovered heading on page one must not turn its top margin into action.
  const hasHeading=first?.lines.some(l=>l.heading);
  if (first && (hasHeading || result[1]?.lines.some(l=>l.heading))) {
    for (const line of first.lines) {
      if (line.heading) break;
      if (line.hint==="body" && (!hasHeading || line.y<first.height*0.08)) line.hint="cover";
    }
  }
  return result;
}
