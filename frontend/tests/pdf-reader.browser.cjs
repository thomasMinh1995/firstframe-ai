const {chromium}=require("playwright");
const fs=require("node:fs"),assert=require("node:assert/strict"),ts=require("typescript");
const path=require("node:path");
const root=process.env.PDF_CASES;
const origin="http://127.0.0.1:3034";
(async()=>{
  const browser=await chromium.launch({channel:"chrome"});
  try {
    const page=await browser.newPage();
    const unexpected=[];
    await page.route("**/*",route=>{
      const url=route.request().url();
      if(url===origin+"/")return route.fulfill({contentType:"text/html",body:
        '<script type="importmap">{"imports":{"pdfjs-dist":"/pdf.mjs"}}</script><input type=file>'});
      if(url===origin+"/pdf.mjs")return route.fulfill({path:"node_modules/pdfjs-dist/build/pdf.mjs",contentType:"text/javascript"});
      if(url===origin+"/reader.js" || url===origin+"/vni.js" || url===origin+"/layout.js" || url===origin+"/dialogue.js")return route.fulfill({contentType:"text/javascript",body:
        ts.transpileModule(fs.readFileSync(url.endsWith("dialogue.js")?"app/screenplayImport/pdfDialogue.ts":url.endsWith("layout.js")?"app/screenplayImport/pdfLayout.ts":url.endsWith("vni.js")?"app/screenplayImport/pdfVni.ts":"app/screenplayImport/pdfReader.ts","utf8"),
          {compilerOptions:{module:ts.ModuleKind.ESNext,target:ts.ScriptTarget.ES2022}}).outputText});
      if(url===origin+"/pdf-worker" && route.request().method()==="GET")return route.continue();
      unexpected.push(url);
      return route.abort();
    });
    await page.goto(origin);
    const files=fs.readdirSync(root).filter(f=>f.endsWith(".pdf"));
    assert.equal(files.length,24);
    assert.ok(fs.existsSync("app/screenplayImport/pdfReader.ts"),"Missing PDF reader");
    async function read(filePath, bilingual=false){
      await page.locator("input").setInputFiles(filePath);
      return page.evaluate(async bilingual=>{
        const {readPdf}=await import("/reader.js");
        const file=document.querySelector("input").files[0];
        const controller=new AbortController();
        const pages=await readPdf(file,controller.signal);
        controller.abort();
        const code=await readPdf(file,controller.signal).catch(e=>e.name);
        const {readRegions}=await import("/vni.js");
        const {layoutPdf,hasRotatedText}=await import("/layout.js");
        const {analyzePdf}=await import("/dialogue.js");
        const layout=layoutPdf(pages,readRegions(pages));
        if(layout.some(hasRotatedText))throw Error("Upright PDF blocked as rotated: "+file.name);
        const parsed=analyzePdf(layout);
        const roles=parsed.lines.filter(l=>l.source.text).map(l=>l.role);
        const at=i=>{
          const src=parsed.lines[i].source;
          if(bilingual)return [src.page,Math.round(src.x),Math.round(layout[src.page-1].height-src.y)];
          return [src.page,layout[src.page-1].lines.filter(l=>l.text).indexOf(src)+1];
        };
        if(bilingual){
          return {
            pages:pages.map(p=>p.number),
            lines:parsed.lines.flatMap((l,i)=>l.source.text?[[at(i),l.source.text,l.role,l.review]]:[]),
            turns:parsed.turns.map(t=>[
              at(t.lines[0]),at(t.lines.at(-1)),t.speaker,t.review,
            ]),
          };
        }
        const turns=parsed.turns.map(t=>[t.speaker,at(t.lines[0]),at(t.lines.at(-1))]);
        const lines=layout.flatMap(p=>p.lines.filter(l=>l.text).map(l=>l.text));
        const decoded=lines.join("");
        const flags=parsed.turns.map(t=>t.review);
        return {code,roles,turns,flags,lines,decoded,count:pages.length,text:pages.flatMap(p=>p.runs.map(r=>r.text)).join("")};
      },bilingual);
    }
    for(const f of files){
      const result=await read(path.join(root,f));
      const gold=JSON.parse(fs.readFileSync(path.join(root,f.replace(/\.pdf$/,".json")),"utf8"));
      assert.deepEqual(result.roles,gold.lines.map(l=>l.role),f);
      assert.deepEqual(result.turns,gold.turns.map(t=>[t.speaker,t.start,t.end]),f);
      assert.deepEqual(result.flags,gold.turns.map(t=>t.start[0]!==t.end[0]),f);
      assert.deepEqual(result.lines,gold.lines.map(l=>l.text),f);
      assert.equal(result.decoded,gold.lines.map(l=>l.text).join(""),f);
      assert.equal(result.code,"AbortError");
      assert.equal(result.count,f.includes("split1")?2:1);
      assert.ok(result.text.includes(f.startsWith("unicode")?"MẸ":"MEÏ"));
      assert.ok(result.text.includes(f.startsWith("vni")?"ÑEØN":"ĐÈN"));
      assert.ok(result.text.includes("Con xem ngay."));
    }
    await page.locator("input").setInputFiles(path.join(root,files.find(f=>f.includes("split1"))));
    const errors=await page.evaluate(async()=>{
      const {readPdf}=await import("/reader.js");
      const controller=new AbortController();
      const abort=await readPdf(document.querySelector("input").files[0],controller.signal,
        ()=>controller.abort()).catch(e=>e.name);
      const signal=new AbortController().signal;
      const bad=await readPdf(new File(["%PDF-1.7 garbage"],"bad.pdf"),signal).catch(e=>e.message);
      const large=await readPdf(new File([new Uint8Array(25*1024*1024+1)],"big.pdf"),signal).catch(e=>e.message);
      return [abort,bad,large];
    });
    assert.deepEqual(errors,["AbortError","pdf_invalid","pdf_size"]);
    for(const mode of ["rotated","blank","locked","249","250","251"]){
      const buffer=require("node:child_process").execFileSync(process.env.PYTHON||"python",["-c",`
import sys
from io import BytesIO
from pypdf import PdfReader, PdfWriter
mode, path = sys.argv[1:]
writer = PdfWriter()
if mode == "rotated":
    writer.add_page(PdfReader(path).pages[0].rotate(90))
else:
    for _ in range(int(mode) if mode.isdigit() else 1):
        writer.add_blank_page(width=300, height=400)
    if mode == "locked":
        writer.encrypt("fixture")
out = BytesIO()
writer.write(out)
sys.stdout.buffer.write(out.getvalue())
`,mode,path.join(root,files[0])]);
      await page.locator("input").setInputFiles({name:"edge.pdf",mimeType:"application/pdf",buffer});
      const result=await page.evaluate(async()=>{
        const {readPdf}=await import("/reader.js");
        try {
          const pages=await readPdf(document.querySelector("input").files[0],new AbortController().signal);
          if(pages.length>1)return String(pages.length);
          const [p]=pages;
          if(p.needsInspection)return "blank";
          const {readRegions}=await import("/vni.js"),{layoutPdf,hasRotatedText}=await import("/layout.js");
          const [layout]=layoutPdf(pages,readRegions(pages));
          const tilted=layout.lines.some(l=>l.issues.includes("orientation"));
          return p.width>p.height && p.runs[0].transform[1]!==0 && tilted && hasRotatedText(layout)?"rotated":"unexpected";
        }catch(e){return e.message;}
      });
      assert.equal(result,({251:"pdf_pages",locked:"pdf_locked"})[mode]||mode);
    }
    const layers={};
    for(const mode of ["image","mixed","hidden","clip","alpha","visible","large"]){
      await page.locator("input").setInputFiles(path.join(root,"layers",mode+".pdf"));
      layers[mode]=await page.evaluate(async()=>{
        const {readPdf}=await import("/reader.js");
        try{
          const pages=await readPdf(document.querySelector("input").files[0],new AbortController().signal);
          return pages.map(p=>[!!p.hasImage,p.runs.some(r=>r.text.trim())]);
        }catch(e){return [e.message,e.page];}
      });
    }
    assert.deepEqual(layers,{image:["pdf_image",2],mixed:[[false,true],[true,true]],
      hidden:["pdf_hidden",2],clip:["pdf_hidden",2],alpha:["pdf_hidden",2],
      visible:[[false,true],[false,true]],large:["pdf_layers",2]});
    const observed={};
    for(const folder of ["bilingual","long"]){
      const extra=path.join(root,folder);
      for(const file of fs.readdirSync(extra).filter(f=>f.endsWith(".pdf"))){
        observed[path.basename(file,".pdf")]=await read(path.join(extra,file),true);
      }
    }
    assert.deepEqual(observed["VI-2"].turns.map(t=>t[3]),[true,false],"Keep the ambiguous address");
    assert.deepEqual(observed["EN-1"].turns.map(t=>t[3]),[false]);
    // Only observations leave the page. The scorer keeps the reference labels outside Chrome.
    require("node:child_process").execFileSync(process.env.PYTHON||"python",
      ["-m","scripts.pdf_bilingual_cases"],{
        cwd:path.resolve("../backend"),input:JSON.stringify(observed),stdio:["pipe","inherit","inherit"],
      });
    assert.deepEqual(unexpected,[]);
    console.log("PASS 24 PDF inputs, local worker, cancellation");
  }finally{await browser.close();}
})().catch(error=>{console.error(error);process.exitCode=1;});
