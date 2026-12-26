// Never persist project text, tokens, prompts or a provisional preview.
import {problemOf} from "./uiProblems";

export const automaticRecovery = () => process.env.NEXT_PUBLIC_STREAM_RECOVERY === "true";
export const recoveryEnabled = () => automaticRecovery() || process.env.NEXT_PUBLIC_STREAM_RECOVERY === "manual";
export const changed = "firstframe:recovery";
export type Ticket = {project_id:string; request_id:string; operation:string; source_revision:number;
  scene_id?:string; script_id?:string; scope?:"scene"|"blocks"; block_ids?:string[]};
const key = "firstframe:recovery:v1";
const pending = new Set<string>();
const token = (t:Ticket) => JSON.stringify([t.project_id,t.request_id]);
const valid = (s:unknown) => typeof s==="string" && !!s && !/[/?#]|^\.{1,2}$/.test(s);
let owner = process.env.NEXT_PUBLIC_AUTH_MODE==="google" ? "" : "local";
let fallback:Ticket[] = [], memoryOnly=false;
function read():Ticket[] {
  if(memoryOnly)return fallback;
  try {
    const data = JSON.parse(sessionStorage.getItem(key)??"null");
    if (data?.owner===owner && Array.isArray(data.items)) return data.items.filter((t:Ticket)=>
      valid(t?.project_id)&&valid(t.request_id)&&valid(t.operation)&&Number.isSafeInteger(t.source_revision));
  } catch { return fallback; }
  return [];
}
export function tickets(project:string) {
  return read().filter(t=>t.project_id===project&&!pending.has(token(t)));
}
function publish() {
  if (typeof window!=="undefined" && window.dispatchEvent) window.dispatchEvent(new Event(changed));
}
export function recoveryAccount(uid:string|null) {
  if (uid===owner) return;
  fallback=[];pending.clear();owner=uid??"";
  if (!uid || !read().length) try { sessionStorage.removeItem(key); } catch {}
  publish();
}
function store(t:Ticket,add:boolean) {
  const items = read().filter(x=>token(x)!==token(t));
  if (add) items.push(t);
  fallback=items;
  try {
    if (fallback.length) sessionStorage.setItem(key,JSON.stringify({owner,items:fallback}));
    else sessionStorage.removeItem(key);
  } catch {memoryOnly=true}
  if (!add) publish();
}
export const forget=(t:Ticket)=>store(t,false);
export function remember(t:Ticket) {
  const account=owner;
  pending.add(token(t));store(t,true);
  return (error?:unknown)=>{
    if (account!==owner) return;
    pending.delete(token(t));
    if (error && (problemOf(error).code==="connection" || (error as Error).name==="AbortError"
        || (error as Error).name==="StreamProtocolError")) publish();
    else forget(t);
  };
}
