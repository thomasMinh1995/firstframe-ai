import type {PDFOperatorList,TextContent} from "pdfjs-dist/types/src/display/api";

type Run = {
  text: string; font: string; transform: number[];
  width: number; height: number; endOfLine: boolean;
};
export type PdfPage = {
  number: number; width: number; height: number;
  runs: Run[]; needsInspection: boolean; hasImage: boolean;
};

export class PdfReadError extends Error {
  constructor(code: string, readonly page?: number) { super(code); }
}

export async function readPdf(file: File, signal: AbortSignal,
  progress?: (done: number, total: number) => void): Promise<PdfPage[]> {
  signal.throwIfAborted();
  if (file.size > 25 * 1024 * 1024) throw new PdfReadError("pdf_size");
  const bytes = new Uint8Array(await file.arrayBuffer());
  signal.throwIfAborted();
  if (!new TextDecoder().decode(bytes.subarray(0,5)).startsWith("%PDF-"))
    throw new PdfReadError("pdf_invalid");
  const pdf = await import("pdfjs-dist");
  const {OPS}=pdf;
  const images=new Set([OPS.paintImageXObject,OPS.paintImageXObjectRepeat,
    OPS.paintInlineImageXObject,OPS.paintInlineImageXObjectGroup,OPS.paintImageMaskXObject,
    OPS.paintImageMaskXObjectGroup,OPS.paintImageMaskXObjectRepeat,OPS.paintSolidColorImageMask]);
  signal.throwIfAborted();
  const port = new Worker("/pdf-worker", {type:"module"});
  const timeout = AbortSignal.timeout(60000);
  const stop = AbortSignal.any([signal, timeout]);
  let worker: InstanceType<typeof pdf.PDFWorker> | undefined;
  let pageNumber: number | undefined;
  const interrupt = new Promise<never>((_, reject) => {
    stop.onabort = () => reject(stop.reason);
    port.onerror = () => reject(new PdfReadError("pdf_worker"));
  });

  // The text stream alone also returns glyphs that the PDF never paints.
  function inspect({fnArray,argsArray}:PDFOperatorList, page:number, hasText:boolean) {
    let state={mode:0,fill:true,stroke:true},hasImage=false,sawText=false;
    const stack:typeof state[]=[];
    for(let i=0;i<fnArray.length;i++){
      const op=fnArray[i],args=argsArray[i];
      if(images.has(op)) hasImage=true;
      else if(op===OPS.save || op===OPS.paintFormXObjectBegin) stack.push({...state});
      else if(op===OPS.restore || op===OPS.paintFormXObjectEnd) state=stack.pop()??state;
      else if(op===OPS.setTextRenderingMode) state.mode=args[0]%4; // Modes 4–7 also clip.
      else if(op===OPS.setGState){
        for(const [key,value] of args[0]){
          if(key==="ca") state.fill=value!==0;
          if(key==="CA") state.stroke=value!==0;
        }
      } else if(op===OPS.showText){
        sawText=true;
        const {mode,fill,stroke}=state;
        // Tr 0 fills, 1 strokes, 2 does both and 3 paints nothing.
        const visible=(fill && (mode===0 || mode===2)) || (stroke && (mode===1 || mode===2));
        if(!visible){
          // Ignore numeric spacing adjustments and whitespace, as in the text stream.
          for(const glyph of args[0]) if(glyph.unicode?.trim()) throw new PdfReadError("pdf_hidden",page);
        }
      }
    }
    if(hasText && !sawText) throw new PdfReadError("pdf_layers",page);
    if(hasImage && !hasText) throw new PdfReadError("pdf_image",page);
    return hasImage;
  }

  async function extract() {
    worker = pdf.PDFWorker.create({port});
    const task = pdf.getDocument({data:bytes, worker, stopAtErrors:true,
      maxImageSize:4096*4096, // Bound image decoding during operator inspection.
      useWorkerFetch:false, useWasm:false, disableFontFace:true, verbosity:0});
    const doc = await task.promise;
    if (doc.numPages > 250) throw new PdfReadError("pdf_pages");
    const pages: PdfPage[] = [];
    let count = 0, chars = 0;
    for (let i=1; i<=doc.numPages; i++) {
      stop.throwIfAborted();
      pageNumber = i;
      const page = await doc.getPage(i);
      const view = page.getViewport({scale:1});
      const runs: Run[] = [];
      const reader = page.streamTextContent({disableNormalization:true}).getReader();
      let hasText = false;
      for (;;) {
        stop.throwIfAborted();
        const {value, done} = await reader.read();
        if (done) break;
        for (const item of (value as TextContent).items) {
          if (!("str" in item)) continue;
          chars += Array.from(item.str).length;
          if (++count > 100000 || chars > 600000) throw new PdfReadError("pdf_text_limit",i);
          const transform = pdf.Util.transform(view.transform, item.transform);
          if (![...transform,item.width,item.height,view.width,view.height].every(Number.isFinite))
            throw new PdfReadError("pdf_geometry",i);
          if (item.str.trim()) hasText = true;
          runs.push({text:item.str, font:item.fontName, transform,
            width:item.width, height:item.height, endOfLine:item.hasEOL});
        }
      }
      const operators=await page.getOperatorList({annotationMode:pdf.AnnotationMode.DISABLE});
      const hasImage=inspect(operators,i,hasText);
      pages.push({number:i, width:view.width, height:view.height, runs, needsInspection:!hasText, hasImage});
      page.cleanup();
      progress?.(i,doc.numPages);
    }
    stop.throwIfAborted();
    return pages;
  }

  try {
    return await Promise.race([extract(), interrupt]);
  } catch (error) {
    signal.throwIfAborted();
    if (timeout.aborted) throw new PdfReadError("pdf_timeout",pageNumber);
    if (error instanceof PdfReadError) throw error;
    throw new PdfReadError(error instanceof pdf.PasswordException ? "pdf_locked" : "pdf_invalid",pageNumber);
  } finally {
    stop.onabort = null;
    port.onerror = null;
    port.terminate();
    worker?.destroy();
  }
}
