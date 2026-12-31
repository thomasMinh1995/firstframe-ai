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

  return regions.map(region=>{
    const id=region.page+":"+region.first;
    const choice=choices[id];
    const original=region.raw.normalize("NFC");
    const evidence=fonts.get(region.font)!;
    const trusted=!evidence.unicode && (evidence.hits>=2 || (original.match(words)??[]).some(strong));
    const mixed=evidence.hits>0 && evidence.unicode;
    let ambiguous=false;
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
      if (legacy.test(word) || /[ñî]|[aeouyôö][âáàãêéèúùõ]/iu.test(word) || evidence.hits>0) ambiguous=true;
      return word;
    });
    const text=choice==="unicode"?original:choice==="vni"?candidate:suggested;
    return {...region,id,choice,candidate,text,review:broken.test(text)||(!choice && legacy.test(text))||(!choice && ambiguous)};
  });
}
