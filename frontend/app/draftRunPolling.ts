import type {Candidate,DraftRun} from './draftRunsApi';
import {problemOf} from './uiProblems';

export type Notice=Pick<DraftRun,'status'|'candidate_revision'|'progress_revision'>;
type Ports={
 readRun:(signal:AbortSignal)=>Promise<DraftRun>;readCandidate:(signal:AbortSignal)=>Promise<Candidate>;
 current:()=>DraftRun|null;receive:(run:DraftRun)=>void;
 candidateRevision:()=>number;accept:(candidate:Candidate)=>void;
 onError:(error:string|null)=>void;
 listen?:(run:DraftRun,signal:AbortSignal,notify:(state:Notice)=>void)=>Promise<unknown>;
 denied?:(error:unknown)=>void;
 exhausted?:()=>void;
};
type Schedule=(task:()=>void,delay:number)=>()=>void;
const schedule:Schedule=(task,delay)=>{const timer=setTimeout(task,delay);return()=>clearTimeout(timer)};

function ahead(next:Notice,prev:Notice){
 const progress=(next.progress_revision??0)-(prev.progress_revision??0);
 const revision=next.candidate_revision-prev.candidate_revision;
 return progress>=0&&revision>=0&&(progress>0||revision>0||next.status!=='running'&&prev.status==='running');
}

// Retries are reads only. A lost response must never resend model work.
export class DraftRunPoller {
 private lifetime=new AbortController();
 private stream?:AbortController;
 private fallback=false;
 private target?:Notice;
 private busy=false;
 private again=false;
 private cancel:(()=>void)|undefined;
 private delay=1500;
 private failures=0;
 constructor(private ports:Ports,private later:Schedule=schedule){}

 private detach(){
  this.fallback=true;
  this.stream?.abort();
  this.stream=undefined;
 }
 stop=()=>{this.lifetime.abort();this.detach();this.cancel?.()};
 private retry(){this.cancel=this.later(()=>void this.start(),this.delay)}
 private denied(error:unknown,events=false){
  const {code}=problemOf(error);
  if(code!=='access_denied'&&code!=='sign_in_required'&&(events||code!=='not_found'))return false;
  this.stop();
  this.ports.onError(null);
  this.ports.denied?.(error);
  return true;
 }
 private async follow(run:DraftRun,stream:AbortController){
  try{
   await this.ports.listen!(run,stream.signal,hint=>{
    if(stream.signal.aborted||!ahead(hint,this.target??run))return;
    this.target=hint;
    if(ahead(hint,this.ports.current()!))void this.start();
   });
  }catch(error){
   // An older server may lack /events. Only a missing run itself is final.
   if(stream.signal.aborted||this.denied(error,true))return;
  }
  if(stream.signal.aborted)return;
  this.detach();
  if(!this.busy)this.retry();
 }
 start=async():Promise<void>=>{
  const {signal}=this.lifetime;
  if(signal.aborted)return;
  if(this.busy){this.again=true;return}
  this.cancel?.();
  this.busy=true;
  const p=this.ports,previous=p.current()?.progress_revision;
  let retry=false;
  try{
   const received=await p.readRun(signal);if(signal.aborted)return;
   p.receive(received);
   const run=p.current()!;
   if(run.status!=='running')this.detach();
   else if(p.listen&&!this.stream&&!this.fallback){
    this.stream=new AbortController();
    void this.follow(run,this.stream);
   }
   if(p.candidateRevision()<run.candidate_revision){
    const candidate=await p.readCandidate(signal);if(signal.aborted)return;
    if(candidate.revision>=run.candidate_revision)p.accept(candidate);
   }
   this.failures=0;
   p.onError(null);
   // A terminal hint can overtake either GET. Keep reconciling until both catch up.
   const missing=p.candidateRevision()<run.candidate_revision||!!this.target&&ahead(this.target,run);
   if(missing&&!this.again)this.detach();
   retry=missing||run.status==='running'&&!this.stream;
   this.delay=previous!==run.progress_revision||this.stream?1500:Math.min(8000,this.delay*1.5);
  }catch(error){
   if(signal.aborted||this.denied(error))return;
   this.detach();
   p.onError(error instanceof Error?error.message:'Chưa cập nhật được tiến độ.');
   if(p.exhausted&&this.failures>=3){p.exhausted();return}
   retry=true;this.delay=p.exhausted?1000*2**this.failures++:Math.min(8000,this.delay*1.5);
  }finally{this.busy=false}
  if(signal.aborted)return;
  if(this.again){this.again=false;return this.start()}
  if(retry)this.retry();
 };
}
