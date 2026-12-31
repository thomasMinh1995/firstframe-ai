import type {PdfPage} from "./pdfReader";

export const vniVersion = "vni-win-1";
type Run = PdfPage["runs"][number];
type Choice = "unicode" | "vni";
type Region = {page:number; first:number; last:number; font:string; raw:string};
export type DecodedRegion = Region & {
  id:string; text:string; candidate:string; review:boolean; choice?:Choice;
};

// Windows VNI code pairs, independently expressed as Vietnamese tone series.
// https://vietunicode.sourceforge.net/charset/
const table = new Map<string,string>();
function series(base:string, suffixes:string, letters:string) {
  Array.from(suffixes).forEach((suffix,i)=>{
    const key = base+suffix;
    table.set(key,letters[i]);
    table.set(key.toUpperCase(),letters[i].toUpperCase());
    // Some title-case words retain a lower-case accent marker after a capital.
    if (base) table.set(base.toUpperCase()+suffix,letters[i].toUpperCase());
  });
}
for (const [i,letter] of Array.from("aeo").entries())
  series(letter,"âáàåãä",["âấầẩẫậ","êếềểễệ","ôốồổỗộ"][i]);
series("a","êéèúüë","ăắằẳẵặ");
for (const [i,letter] of Array.from("aeouôö").entries())
  series(letter,"øùûõï",["àáảãạ","èéẻẽẹ","òóỏõọ","ùúủũụ","ờớởỡợ","ừứửữự"][i]);
series("y","øùûõ","ỳýỷỹ");
series("","æóòôöîñ","ỉĩịơưỵđ");

// Match a two-character combination before reinterpreting a lone ô or ö.
const encoded = new RegExp(Array.from(table.keys()).sort((a,b)=>b.length-a.length).join("|"),"gu");
export function decodeVni(raw:string) {
  return raw.replace(encoded, key=>table.get(key)!).normalize("NFC");
}

// PDF.js can fill a whole gutter with one zero-height space.
function gutter(run:Run) {
  return !run.text.trim() && run.width>(run.height || Math.abs(run.transform[3]));
}

function adjacent(a:Run,b:Run) {
  if (a.font!==b.font || a.endOfLine || !a.text || !b.text) return false;
  if (gutter(a) || gutter(b)) return false;
  const [sx,sy,,dy,x,y]=a.transform;
  const [bx,by,,bd,u,v]=b.transform;
  if (sx<=0 || bx!==sx || dy!==bd || sy!==0 || by!==0) return false;
  return Math.abs(v-y)<0.5 && Math.abs(u-x-a.width)<Math.max(0.5,a.height*0.1);
}

function group(pages:PdfPage[]) {
  const result:Region[]=[];
  for (const page of pages) {
    const runs=page.runs;
    for (let first=0;first<runs.length;first++) {
      let last=first;
      while (last+1<runs.length && adjacent(runs[last],runs[last+1])) last++;
      const raw=runs.slice(first,last+1).map(r=>r.text).join("");
      result.push({page:page.number,first,last,raw,font:runs[first].font});
      first=last;
    }
  }
  return result;
}

const vietnamese=/[ĐđĂăƠơƯư\u1EA0-\u1EF9]/u;
const legacy=/[øûïåäëüöæ]/iu;
const paired=/[aeouyôö][øûïåäëü]/iu;
const weakPair=/[aeouyôö][âáàãêéèúùõ]/iu;
const broken=/[\u0000\uFFFD\uE000-\uF8FF]/u;
const words=/[\p{L}\p{M}]+/gu;

// Distinctive marks provide evidence. An opaque PDF.js font ID alone does not.
function strong(word:string) {
  return !vietnamese.test(word) && paired.test(word) && decodeVni(word)!==word;
}

// A single painted letter can extract as a VNI pair. Require both neighbours
// to agree on the cell width before trusting a shorter uppercase word.
function fitsDecodedWord(page:PdfPage,{first,last,raw}:Region,decoded:string) {
  if (first!==last || !/^[A-Z]+\p{Lu}$/u.test(raw) || !vietnamese.test(decoded)) return false;
  const run=page.runs[first];
  return run.width>0 && [page.runs[first-1],page.runs[first+1]].every(r=>
    r && r.font===run.font && r.height===run.height && r.text.trim().length>=2 &&
    Math.abs(r.width/r.text.length*decoded.length-run.width)<0.5);
}

// Compare only horizontal text with the same font, size and horizontal scale.
const fontSize=(r:Run)=>r.font+"/"+r.height+"/"+r.transform[0];
function measurable(r:Run) {
  const [a,b,c]=r.transform;
  return a>0 && b===0 && c===0 && r.width>0 && r.height>0 &&
    /^[\p{L}\p{N}\p{P}\p{Z}]+$/u.test(r.text) && r.text===r.text.normalize("NFC") &&
    !legacy.test(r.text) && !/[ñî]/iu.test(r.text);
}

function cellWidths(pages:PdfPage[]) {
  const samples=new Map<string,Run[]>();
  for (const page of pages) for (const run of page.runs) {
    if (run.text.trim().length<3 || !/\p{L}/u.test(run.text) || weakPair.test(run.text) || !measurable(run)) continue;
    const key=fontSize(run);
    if (!samples.has(key)) samples.set(key,[]);
    samples.get(key)!.push(run);
  }
  const widths=new Map<string,number>();
  for (const [key,runs] of samples) {
    if (runs.length<10) continue;
    const cells=runs.map(r=>r.width/r.text.length).sort((a,b)=>a-b);
    const median=cells[Math.floor(cells.length/2)];
    // Reject proportional fonts and a single repeated header.
    const stable=runs.filter(r=>Math.abs(r.width/r.text.length-median)<0.05);
    if (stable.length>=0.95*runs.length && stable.some(r=>r.text.length!==stable[0].text.length))
      widths.set(key,median);
  }
  return widths;
}

function fitsUnicode(page:PdfPage,{first,last}:Region,widths:Map<string,number>) {
  // PDF.js may separate whole words with a spacer. Never combine widths across
  // a split word or let one word's extra width hide another's missing cell.
  for (let i=first;i<=last;i++) {
    const run=page.runs[i];
    if (!run.text.trim()) continue;
    if (i>first && !/\s$/u.test(page.runs[i-1].text) && !/^\s/u.test(run.text)) return false;
    const cell=widths.get(fontSize(run));
    if (!cell || !measurable(run)) return false;
    const full=cell*run.text.length;
    // The full reading must fit within half a point and one cell less must not.
    if (Math.abs(full-run.width)>=0.5 || run.width-(full-cell)<=0.5) return false;
  }
  return true;
}

export function readRegions(pages:PdfPage[], choices:Readonly<Record<string,Choice>>={}):DecodedRegion[] {
  const regions=group(pages);
  const fonts=new Map<string,{hits:number;unicode:boolean}>();
  for (const region of regions) {
    const evidence=fonts.get(region.font)??{hits:0,unicode:false};
    for (const word of region.raw.normalize("NFC").match(words)??[]) {
      if (strong(word)) evidence.hits++;
      if (vietnamese.test(word)) evidence.unicode=true;
    }
    fonts.set(region.font,evidence);
  }

  let widths:Map<string,number>|undefined;
  return regions.map(region=>{
    const id=region.page+":"+region.first;
    const choice=choices[id];
    const original=region.raw.normalize("NFC");
    const evidence=fonts.get(region.font)!;
    const trusted=!evidence.unicode && (evidence.hits>=2 || (original.match(words)??[]).some(strong));
    const mixed=evidence.hits>0 && evidence.unicode;
    let ambiguous=false, checkPair=false;
    const candidate=original.replace(words,word=>vietnamese.test(word)?word:decodeVni(word));
    const suggested=original.replace(words,word=>{
      if (vietnamese.test(word)) return word;
      const decoded=decodeVni(word);
      if (decoded===word) return word;
      if (strong(word)) {
        if (mixed && !fitsDecodedWord(pages[region.page-1],region,decoded)) ambiguous=true;
        return decoded;
      }
      if (trusted || (/^ñ/iu.test(word) && evidence.hits>=2)) {
        if (mixed) ambiguous=true;
        return decoded;
      }
      // Ordinary Unicode words also contain ô, ò and ó. Avoid flagging every one.
      if (legacy.test(word) || /[ñî]/iu.test(word) || evidence.hits>0) ambiguous=true;
      else if (weakPair.test(word)) {
        // Only oà/oá/oã. An unrelated ambiguity in this word or region still wins.
        if (decoded.length<word.length && !weakPair.test(word.replace(/o[áàã]/giu," "))) checkPair=true;
        else ambiguous=true;
      }
      return word;
    });
    const text=choice==="unicode"?original:choice==="vni"?candidate:suggested;
    if (!choice && checkPair && !ambiguous)
      ambiguous=!fitsUnicode(pages[region.page-1],region,widths??=cellWidths(pages));
    return {...region,id,choice,candidate,text,review:broken.test(text)||(!choice && legacy.test(text))||(!choice && ambiguous)};
  });
}
