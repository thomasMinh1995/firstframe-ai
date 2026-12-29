import type {PdfPage} from "./pdfReader";
import type {DecodedRegion} from "./pdfVni";

export const scenePrefix=/^(?:INT\.?\/EXT|I\/E|INT|EXT|NỘI\/NGOẠI|NỘI|NGOẠI)\.\s+\S/iu;
type Hint="body"|"cover"|"blank"|"pageNumber"|"sceneCode"|"running";
type Issue="margin"|"encoding"|"overlap"|"orientation"|"columns";
type Box={x:number;y:number;right:number;height:number};
type Cell=Box & {region:DecodedRegion; tilted:boolean};
export type PdfLine=Box & {
  heading?:boolean; page:number; gap:number; text:string; ids:string[]; hint:Hint; issues:Issue[];
};
export type LayoutPage=Pick<PdfPage,"width"|"height"|"number"|"needsInspection"> & {lines:PdfLine[]};

function cells(page:PdfPage,regions:DecodedRegion[]) {
  let next=0;
  const result:Cell[]=[];
  for (const region of regions) {
    const {first,last}=region;
    if (first!==next || last<first || last>=page.runs.length ||
        region.id!==page.number+":"+first) throw Error("pdf_coverage");
    next=last+1;
    const run=page.runs[first], end=page.runs[last];
    const [a,b,c,d,x,y]=run.transform;
    result.push({x,y,region,right:end.transform[4]+end.width,
      height:run.height || Math.abs(d) || 1,tilted:a<=0 || Math.abs(b)+Math.abs(c)>0.01});
  }
  if (next!==page.runs.length) throw Error("pdf_coverage");
  return result.sort((a,b)=>a.y-b.y || a.x-b.x);
}

const marginCode=/^[A-Z]?\d{1,4}[A-Z]?\.?$/iu;
function column(page:PdfPage,x:number) { return Math.round(x/page.width*100); }

function rowLines(page:PdfPage,row:Cell[],gap:number,rails:Map<number,number>):PdfLine[] {
  row.sort((a,b)=>a.x-b.x);
  const heading=row.some(c=>scenePrefix.test(c.region.text.trim()));
  const lines:PdfLine[]=[];
  let previous:PdfLine|undefined;
  const hasBody=row.some(c=>c.x>=page.width*0.14 && c.x<page.width*0.86 && c.region.text.trim());
  for (const cell of row) {
    const {x,y,height,right,region}=cell;
    const text=region.text.trim();
    const side=x<page.width*0.14 || right>page.width*0.86;
    const edge=y<page.height*0.09 || y>page.height*0.91;
    let hint:Hint="body";
    if (!text) hint="blank";
    else if (side && heading && marginCode.test(text)) hint="sceneCode";
    else if (edge && /^\d{1,4}\.?$/u.test(text)) hint="pageNumber";
    const issues:Issue[]=[];
    if (hint==="body" && hasBody && x<page.width*0.14 && marginCode.test(text)
        && (rails.get(column(page,x))??0)>=3) {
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

function arrange(page:PdfPage,groups:Cell[][],rails:Map<number,number>):LayoutPage {
  const lines:PdfLine[]=[];
  let lastY:number|undefined;
  for (const row of groups) {
    const anchor=row[0];
    const batch=rowLines(page,row,lastY===undefined?0:anchor.y-lastY,rails);
    for (const line of batch) {
      if (line.hint==="body" && scenePrefix.test(line.text)) line.heading=true;
      lines.push(line);
    }
    if (batch.some(l=>l.hint==="body")) lastY=anchor.y;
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
    const ordered=rows(cells(page,byPage[i]));
    for (const row of ordered) {
      if (!row.some(c=>scenePrefix.test(c.region.text.trim()))) continue;
      for (const c of row) if (c.x<page.width*0.14 && marginCode.test(c.region.text.trim())) {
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
      if (line.hint!=="body" || scenePrefix.test(line.text)) continue;
      const y=line.y/page.height;
      if (y>=0.08 && y<=0.92) continue;
      const key=[Math.round(y*50),Math.round(line.x/page.width*30),line.text].join("|");
      if (!repeated.has(key)) repeated.set(key,new Set());
      repeated.get(key)!.add(page.number);
      edges.push({key,line});
    }
  }
  for (const {key,line} of edges)
    if (repeated.get(key)!.size>=2) line.hint="running";
  const first=result[0];
  if (first && result[1]?.lines.some(l=>scenePrefix.test(l.text))
      && !first.lines.some(l=>scenePrefix.test(l.text))) {
    for (const line of first.lines) if (line.hint==="body") line.hint="cover";
  }
  return result;
}
