import {streamDiagnostic} from "./streamMetrics";
import {UiError, apiProblem} from "./uiProblems";
import type {progressCopy} from "./progressState";
import type {ScriptBlock} from "./screenplayTypes";

export type PreviewBlock = {index:number; block_id?:string; block:Omit<ScriptBlock,"id">};
type Target = {project_id: string; operation: string; source_revision: number;
  scene_id?: string; script_id?: string; scope?: "scene" | "blocks"};
type Meta = Target & {type:"meta"; version:2; sequence:0; request_id:string; capabilities:string[]};
export type StreamOptions = {signal?:AbortSignal} & (
  {version?:1} | {version:2; recovery?:boolean; requestId?:string; onMeta?:(meta: Meta)=>void;
    onPreview?:(item:PreviewBlock | null)=>void}
);
type Frame = Record<string,unknown>;
type Payload = Frame & ({type:"operation_state"} | {type:"draft_state"} | {type:"result"} | {type:"checkpoint"} | {type:"error"} |
  {type:"progress"; stage:string; status:"active" | "completed" | "failed"});
export class StreamCancelled extends Error { name = "StreamCancelled"; }
export class StreamProtocolError extends UiError {
  name = "StreamProtocolError";
  constructor(message:string) { super(message, {code:"invalid_provider_response"}); }
}

const projectLimit = 32 * 1024 * 1024, controlLimit = 64 * 1024;

// LF cannot split a UTF-8 code point. Decode only complete lines, including the final unterminated line.
function frames(invalid: () => never) {
  let buffer = new Uint8Array(8192), used = 0;
  const decoder = new TextDecoder("utf-8", {fatal:true});
  return function* (bytes: Uint8Array): Generator<Frame> {
    for (let start = 0; start < bytes.length;) {
      const lf = bytes.indexOf(10,start);
      const end = lf < 0 ? bytes.length : lf;
      const size = used + end - start;
      if (size > projectLimit) invalid();
      if (size > buffer.length) {
        const larger = new Uint8Array(Math.min(projectLimit, Math.max(size, 2*buffer.length)));
        larger.set(buffer);
        buffer = larger;
      }
      buffer.set(bytes.subarray(start,end),used);
      used = size;
      if (lf < 0) return;
      start = end+1;
      used = 0;
      let event: Frame;
      try {
        const line = decoder.decode(buffer.subarray(0,size));
        if (!line.trim()) continue;
        event = JSON.parse(line);
      } catch { return invalid(); }
      if (!event || typeof event !== "object" || Array.isArray(event)) invalid();
      if (size > controlLimit && event.type !== "result" && event.type !== "checkpoint") invalid();
      yield event;
    }
  };
}

function validText(value:unknown, max:number): value is string {
  return typeof value === "string" && !!value.trim() && !/[\uD800-\uDFFF]/u.test(value) && [...value].length <= max;
}

type Source = Target & {block_ids?:string[]};
function protocol({block_ids, ...target}: Source, options: StreamOptions, invalid: () => never, same: (a:unknown,b:unknown)=>boolean) {
  const remaining = new Set(block_ids);
  let index = 0, size = 0, revoked = false;
  let version: 1 | 2 | undefined, next = 0;
  const capabilities = new Set<string>();
  const recent = new Map<number,Frame>();
  return (event: Frame): Payload | undefined => {
    version ??= event.type === "meta" ? 2 : 1;
    if (version === 1) {
      if ((options.version===2 && options.recovery) || target.operation === "draft-runs" || "sequence" in event || "request_id" in event || "version" in event) invalid();
    } else {
      const seq = event.sequence;
      if (options.version !== 2 || !options.requestId || event.request_id !== options.requestId ||
          typeof seq !== "number" || !Number.isSafeInteger(seq) || seq > next) return invalid();
      if (seq < next) {
        if (!same(recent.get(seq),event)) invalid();
        return;
      }
      for (const [key,value] of Object.entries(target)) {
        if ((key in event || (seq === 0 && key !== "scope")) && (event[key] ?? undefined) !== value) invalid();
      }
      if ("version" in event && event.version !== 2) invalid();
      recent.set(seq,event);
      recent.delete(seq-64); // Older replays require reconciliation instead of retaining an unbounded log.
      next++;
      if (seq === 0) {
        if (event.type !== "meta" || event.version !== 2 || !Array.isArray(event.capabilities) ||
            !event.capabilities.every(c => typeof c === "string" && c.length)) return invalid();
        for (const capability of event.capabilities) capabilities.add(capability);
        if (options.onPreview && capabilities.has("preview") && event.scope !== target.scope) invalid();
        streamDiagnostic("meta");
        options.onMeta?.(structuredClone(event) as Meta);
        return;
      }
      if (options.recovery) {
        if (!capabilities.has("operation_state") || event.type!=="operation_state") return invalid();
        if (seq === 1) streamDiagnostic("recovery-state");
        return event as Payload;
      }
      if (target.operation === "draft-runs") {
        if (!capabilities.has("draft_state") || event.type !== "draft_state" || event.run_id !== event.request_id)
          return invalid();
        if (seq === 1) streamDiagnostic("draft-state");
        return event as Payload;
      }
      if (event.type === "block_completed" || event.type === "preview_invalidated") {
        if (!options.onPreview || !capabilities.has("preview") || revoked || target.operation !== "screenplay-proposals"
            || !target.scope || event.scope !== target.scope || event.scene_id !== target.scene_id
            || event.source_revision !== target.source_revision) return invalid();
        if (event.type === "preview_invalidated") {
          streamDiagnostic("revoked");
          revoked = true;
          options.onPreview(null);
          return;
        }
        const b = event.block as Frame;
        if (event.index !== index || index >= 200 || !b || Object.keys(b).length !== 3) return invalid();
        const {kind, text, speaker} = b;
        if (!validText(text,10000) || typeof speaker !== "string" || (kind !== "action" && kind !== "dialogue")
            || (kind === "action" ? speaker !== "" : !validText(speaker,200))) return invalid();
        size += [...text].length + [...speaker].length;
        if (size > 200000) return invalid();
        const item: PreviewBlock = {index:index++, block:{kind,text,speaker}};
        if (target.scope === "blocks") {
          if (typeof event.block_id !== "string" || !remaining.delete(event.block_id)) return invalid();
          item.block_id = event.block_id;
        } else if ("block_id" in event) return invalid();
        if (item.index === 0) streamDiagnostic("first-block");
        options.onPreview(item);
        return;
      }
      if (event.type === "cancelled" && capabilities.has("cancel")) {
        streamDiagnostic("cancelled");
        throw new StreamCancelled();
      }
      if (event.type === "checkpoint" && !capabilities.has("checkpoint")) invalid();
    }
    if (event.type === "progress") {
      if (typeof event.stage !== "string" || !event.stage || !["active","completed","failed"].some(s=>s===event.status)) invalid();
    } else if (event.type !== "result" && event.type !== "error" && event.type !== "checkpoint") invalid();
    return event as Payload;
  };
}

export async function readStream<T>(
  open: (signal: AbortSignal) => Promise<Response>, target: Source, options: StreamOptions,
  copy: (typeof progressCopy)[keyof typeof progressCopy], same: (a:unknown,b:unknown)=>boolean,
  accept: (event:Payload, v2:boolean) => T | undefined,
): Promise<T> {
  const invalid = (): never => { throw new StreamProtocolError(copy.invalid); };
  const disconnected = () => new UiError(copy.connectionError,{code:"connection"});
  let provisional = false;
  const notify = options.version === 2 && options.onPreview;
  if (notify) options = {...options, version:2, onPreview:item => {
    provisional = item !== null;
    notify(item);
  }};
  const parse = frames(invalid), validate = protocol(target,options,invalid,same);
  const controller = new AbortController();
  const leave = () => controller.abort();
  const left = () => new DOMException("Stream closed", "AbortError");
  if (options.signal?.aborted) throw left();
  options.signal?.addEventListener("abort",leave);
  const deadline = () => setTimeout(() => controller.abort(),45_000);
  let timer = deadline(), reader: ReadableStreamDefaultReader<Uint8Array> | undefined;
  const stopped = new Promise<never>((_,reject) => {
    controller.signal.onabort = () => { void reader?.cancel().catch(()=>{}); reject(disconnected()); };
  });
  try {
    const response = await Promise.race([open(controller.signal), stopped]).catch(() => { throw disconnected(); });
    if (controller.signal.aborted) throw disconnected();
    if (!response.ok) {
      const data = await Promise.race([response.json().catch(()=>null), stopped]);
      throw new UiError(copy.startError,apiProblem(response.status,data));
    }
    if (!response.body) throw new UiError(copy.startError,{code:"request_failed"});
    reader = response.body.getReader();
    while (!controller.signal.aborted) {
      const {value,done} = await reader.read().catch(() => { throw disconnected(); });
      clearTimeout(timer);
      timer = deadline();
      for (const frame of parse(done ? Uint8Array.of(10) : value)) {
        if (controller.signal.aborted) throw disconnected();
        const event = validate(frame);
        if (!event) continue;
        const result = accept(event,"sequence" in event);
        if (result !== undefined) return result;
      }
      if (done) break;
    }
    throw disconnected();
  } catch (error) {
    if (provisional && notify) notify(null);
    if (options.signal?.aborted) throw left();
    throw error;
  } finally {
    clearTimeout(timer);
    options.signal?.removeEventListener("abort",leave);
    controller.abort();
    reader?.releaseLock();
  }
}
