const assert = require('node:assert/strict');
const {randomUUID} = require('node:crypto');
const {ProjectAutosave, acknowledgeSave} = require(process.argv[2] + '/projectAutosave.js');
const sleep = ms => new Promise(resolve => setTimeout(resolve, ms));
const deferred = () => {let resolve, reject; const promise = new Promise((a,b) => {resolve=a;reject=b;});return {promise,resolve,reject};};
const project = () => ({id:randomUUID(),revision:1,title:'Tên phim',idea:'Một chiếc túi.',response_language:'vi',
 constraints:[],answers:[],analysis:null,draft:null,feedback:null,feedback_is_current:false,versions:[],clarification_history:[],updated_at:'now'});
const acknowledge = (sent,body) => ({...structuredClone(sent),revision:sent.revision+1,last_save_id:body.save_id,last_save_revision:sent.revision+1});

(async()=>{
 const duration = new ProjectAutosave(async (sent,body)=>acknowledge(sent,body),async()=>project(),5,randomUUID);
 duration.accept(project());
 duration.setProject(p=>({...p,constraints:['Thời lượng mục tiêu: 421 giây.']}));
 await assert.rejects(duration.flush(),/120/);
 assert.equal(duration.getSnapshot().saved.revision,1);
 assert.equal(duration.getSnapshot().problem?.code,'duration_range');
 const {problemText}=require(process.argv[2] + '/uiProblems.js');
 assert.match(problemText(duration.getSnapshot().problem,'en'), /120.*420/);
 assert.match(problemText(duration.getSnapshot().problem,'vi'), /Thời lượng/);
 assert.equal(duration.getSnapshot().saved.revision,1);
 duration.setProject(p=>({...p,constraints:['Thời lượng mục tiêu: 120–420 giây.']}));
 await duration.flush();
 assert.equal(duration.getSnapshot().saved.revision,2);
 assert.equal(duration.getSnapshot().error,null);
 assert.equal(duration.getSnapshot().problem,null);
 const prefix = new ProjectAutosave(async()=>{throw Object.assign(new Error('Thời lượng · server'), {status:422})},async()=>project(),5,randomUUID);
 prefix.accept(project());
 prefix.setProject(p=>({...p,title:'A'}));
 await assert.rejects(prefix.flush());
 prefix.setProject(p=>({...p,title:'B'}));
 assert.equal(prefix.getSnapshot().error,'Thời lượng · server','A message prefix cannot control autosave');

 // One in-flight write, with new text queued while its acknowledgement is delayed.
 const first=deferred(),writes=[];let remote=project(),active=0,maxActive=0;
 const saver=new ProjectAutosave(async(sent,body)=>{
   active++;maxActive=Math.max(active,maxActive);writes.push({sent:structuredClone(sent),body});
   if(writes.length===1)await first.promise;
   remote=acknowledge(sent,body);active--;return remote;
 },async()=>remote,5,randomUUID);
 saver.accept(remote);saver.setProject(p=>({...p,title:'Lần một'}));
 const flushing=saver.flush();saver.setProject(p=>({...p,title:'Lần hai'}));
 const alsoFlushing=saver.flush();first.resolve();await Promise.all([flushing,alsoFlushing]);
 assert.equal(writes.length,2);assert.equal(maxActive,1);assert.equal(writes[1].sent.revision,2);
 assert.equal(saver.getSnapshot().project.title,'Lần hai');assert.equal(saver.getSnapshot().saved.title,'Lần hai');assert.equal(saver.dirty,false);
 assert.equal(writes[0].body.edit_session_id,writes[1].body.edit_session_id);

 // The first story edit can arrive while the idea-only save is still in flight.
 const {blankStoryPlan}=require(process.argv[2] + '/StoryPlanEditor.js');
 const started=deferred(), complete=deferred(), edits=[];
 const manual=new ProjectAutosave(async(sent,body)=>{
   edits.push(body);
   if(edits.length===1){started.resolve();await complete.promise;}
   return acknowledge(sent,body);
 },async()=>project(),5,randomUUID);
 manual.accept(project());
 manual.setProject(p=>({...p,idea:'Hương trở lại bến xe.'}));
 const savingIdea=manual.flush();
 await started.promise;
 const plan=blankStoryPlan('Bến xe');
 plan.sections[1].content='Đèn xe bật sáng.';
 manual.setProject(p=>({...p,draft:plan}));
 complete.resolve();
 await savingIdea;
 assert.deepEqual(edits.map(b=>[b.revision,b.draft]),[[1,null],[2,plan]]);
 assert.deepEqual(manual.getSnapshot().saved.draft,plan);
 assert.equal(manual.dirty,false);

 // A lost acknowledgement is recovered by reading the exact save ID, without replay.
 let lost=project(),calls=0;
 const recovered=new ProjectAutosave(async(sent,body)=>{calls++;lost=acknowledge(sent,body);throw Error('Mất phản hồi');},async()=>lost,5,randomUUID);
 recovered.accept(lost);recovered.setProject(p=>({...p,idea:'Đã lưu nhưng mất phản hồi'}));await recovered.flush();
 assert.equal(calls,1);assert.equal(recovered.dirty,false);assert.equal(recovered.getSnapshot().error,null);

 // Failed writes stop. Retry checks the server first and retains the same save ID.
 let retryRemote=project(),fail=true;const attempts=[];
 const retrying=new ProjectAutosave(async(sent,body)=>{attempts.push(body.save_id);if(fail)throw Error('Ngoại tuyến');return retryRemote=acknowledge(sent,body);},async()=>retryRemote,5,randomUUID);
 retrying.accept(retryRemote);retrying.setProject(p=>({...p,title:'Chưa gửi được'}));retrying.setEnabled(true);
 await sleep(20);assert.equal(attempts.length,1);assert.ok(retrying.getSnapshot().error);
 retrying.setProject(p=>({...p,title:'Tiếp tục gõ khi lỗi'}));await sleep(20);assert.equal(attempts.length,1);
 fail=false;await retrying.flush('autosave',true);
 assert.equal(attempts.length,3);assert.equal(attempts[0],attempts[1]);assert.notEqual(attempts[1],attempts[2]);
 assert.equal(retrying.getSnapshot().saved.title,'Tiếp tục gõ khi lỗi');retrying.setEnabled(false);

 // Another tab's changes cannot be rebased by silently increasing the revision.
 let conflictRemote=project(),conflictCalls=0;
 const conflict=new ProjectAutosave(async()=>{conflictCalls++;conflictRemote={...conflictRemote,revision:10,title:'Cửa sổ khác'};throw Error('409');},async()=>conflictRemote,5,randomUUID);
 conflict.accept(conflictRemote);conflict.setProject(p=>({...p,title:'Buffer của tôi'}));await assert.rejects(conflict.flush(),/409/);
 await assert.rejects(conflict.flush('autosave',true),/cửa sổ khác/);assert.equal(conflictCalls,1);assert.equal(conflict.getSnapshot().project.title,'Buffer của tôi');

 // A later server mutation after our save is not a safe lost-response recovery.
 let laterRemote=project();const later=new ProjectAutosave(async(sent,body)=>{
   laterRemote={...acknowledge(sent,body),revision:sent.revision+2,title:'Nguồn đã thay'};throw Error('Mất phản hồi');
 },async()=>laterRemote,5,randomUUID);
 later.accept(laterRemote);later.setProject(p=>({...p,title:'Chữ mới'}));await assert.rejects(later.flush());
 assert.equal(later.getSnapshot().project.title,'Chữ mới');await assert.rejects(later.flush('autosave',true),/cửa sổ khác/);

 // A rejected validation request is not replayed after the user fixes the input.
 let validRemote=project();const valid=new ProjectAutosave(async(sent,body)=>{
   if(!sent.title)throw Object.assign(Error('Tên trống'),{status:422});return validRemote=acknowledge(sent,body);
 },async()=>validRemote,5,randomUUID);
 valid.accept(validRemote);valid.setProject(p=>({...p,title:''}));await assert.rejects(valid.flush(),/Tên trống/);
 valid.setProject(p=>({...p,title:'Tên đã sửa'}));await valid.flush('autosave',true);assert.equal(valid.getSnapshot().saved.title,'Tên đã sửa');

 // An offline invalid request can be rejected on retry; then save the corrected current input.
 let invalidRemote=project(),offline=true;const retryValidationCalls=[];
 const retryValidation=new ProjectAutosave(async(sent,body)=>{
   retryValidationCalls.push(sent.title);if(offline)throw Error('Ngoại tuyến');
   if(!sent.title)throw Object.assign(Error('Tên trống'),{status:422});
   return invalidRemote=acknowledge(sent,body);
 },async()=>invalidRemote,5,randomUUID);
 retryValidation.accept(invalidRemote);retryValidation.setProject(p=>({...p,title:''}));await assert.rejects(retryValidation.flush());
 retryValidation.setProject(p=>({...p,title:'Đã sửa khi ngoại tuyến'}));offline=false;
 await retryValidation.flush('autosave',true);
 assert.equal(retryValidation.getSnapshot().saved.title,'Đã sửa khi ngoại tuyến');
 assert.equal(retryValidation.dirty,false);assert.deepEqual(retryValidationCalls,['','','Đã sửa khi ngoại tuyến']);

 // An idempotent replay may return a later server state; never adopt those foreign edits.
 let replayRemote=project(),replayCalls=0;
 const replay=new ProjectAutosave(async(sent,body)=>{
   if(++replayCalls===1)throw Error('Mất kết nối');
   return {...acknowledge(sent,body),revision:sent.revision+2,title:'Thay đổi từ cửa sổ khác'};
 },async()=>replayRemote,5,randomUUID);
 replay.accept(replayRemote);replay.setProject(p=>({...p,title:'Buffer của tôi'}));await assert.rejects(replay.flush());
 await assert.rejects(replay.flush('autosave',true));
 assert.equal(replay.getSnapshot().project.title,'Buffer của tôi');assert.equal(replay.dirty,true);

 // Inspecting while a save is finishing uses its acknowledged baseline, not the old render.
 const inspectGate=deferred();let inspectRemote=project();
 const inspecting=new ProjectAutosave(async(sent,body)=>{await inspectGate.promise;return inspectRemote=acknowledge(sent,body);},async()=>({...inspectRemote,revision:inspectRemote.revision+1}),5,randomUUID);
 inspecting.accept(inspectRemote);inspecting.setProject(p=>({...p,title:'Đang tự lưu'}));
 const inspectSave=inspecting.flush(),inspection=inspecting.inspect();inspectGate.resolve();await Promise.all([inspectSave,inspection]);
 assert.equal(inspecting.getSnapshot().project.title,'Đang tự lưu');assert.equal(inspecting.dirty,false);

 // Equal answer strings are not interchangeable when their questions changed remotely.
 let questionRemote={...project(),analysis:{artifact_id:'old',missing_information:['Kết thúc ở đâu?']},answers:['']};
 const questionSaver=new ProjectAutosave(async(sent,body)=>acknowledge(sent,body),async()=>questionRemote,5,randomUUID);
 questionSaver.accept(questionRemote);questionSaver.setProject(p=>({...p,answers:['Dừng khi khâu xong.']}));
 questionRemote={...questionRemote,revision:2,analysis:{artifact_id:'new',missing_information:['Ai xuất hiện?']}};
 await assert.rejects(questionSaver.inspect(),/cửa sổ khác/);
 assert.equal(questionSaver.getSnapshot().project.analysis.missing_information[0],'Kết thúc ở đâu?');
 assert.equal(questionSaver.getSnapshot().project.answers[0],'Dừng khi khâu xong.');

 // Vietnamese IME composition delays autosave, then resumes after compositionend.
 let imeCalls=0,imeRemote=project();const ime=new ProjectAutosave(async(sent,body)=>{imeCalls++;return imeRemote=acknowledge(sent,body);},async()=>imeRemote,5,randomUUID);
 ime.accept(imeRemote);ime.setEnabled(true);ime.setComposing(true);ime.setProject(p=>({...p,idea:'Con ga\u0301i'}));
 await sleep(20);assert.equal(imeCalls,0);await assert.rejects(ime.flush(),/ký tự/);
 ime.setComposing(false);await sleep(20);assert.equal(imeCalls,1);assert.equal(ime.getSnapshot().saved.idea,'Con ga\u0301i');ime.setEnabled(false);

 // Scene acknowledgements refresh server versions without resetting newer local fields.
 const sent={...project(),screenplay:{id:'script',version:1,scenes:[{id:'s',blocks:[{id:'b',text:'Cũ'}]}]}};
 const current=structuredClone(sent);current.screenplay.scenes[0].blocks[0].text='Mới';
 const next=structuredClone(sent);next.revision=2;next.screenplay.version=2;next.screenplay.provenance={'block:b:text':{origin:'author_input',author_confirmed:false}};
 const merged=acknowledgeSave(current,sent,next);assert.equal(merged.screenplay.version,2);assert.equal(merged.screenplay.scenes[0].blocks[0].text,'Mới');assert.deepEqual(merged.screenplay.provenance,next.screenplay.provenance);
 // Accepting a proposal starts its own write before later typing; it is not applied twice.
 const acceptGate=deferred(),proposalBase=project(),proposalWrites=[];let proposalRemote=proposalBase;
 const adopting=new ProjectAutosave(async(sent,body)=>{
   proposalWrites.push(body);if(proposalWrites.length===1)await acceptGate.promise;
   proposalRemote=acknowledge(sent,body);delete proposalRemote.pending_screenplay_proposal_id;return proposalRemote;
 },async()=>proposalRemote,5,randomUUID);
 adopting.accept(proposalBase);adopting.setEnabled(true);
 adopting.setProject(p=>({...p,pending_screenplay_proposal_id:'proposal'}));
 assert.equal(proposalWrites.length,1,'explicit adoption is saved immediately');
 adopting.setProject(p=>({...p,title:'Gõ tiếp sau khi nhận'}));acceptGate.resolve();await adopting.idle();
 assert.equal(proposalWrites.length,2);assert.equal(proposalWrites[1].screenplay_proposal_id,undefined);
 assert.equal(adopting.getSnapshot().saved.title,'Gõ tiếp sau khi nhận');adopting.setEnabled(false);
 // A response for an old project must never replace the newly opened project.
 const gate=deferred(),old=project(),other=project();const switched=new ProjectAutosave(async(sent,body)=>{await gate.promise;return acknowledge(sent,body);},async()=>old,5,randomUUID);
 switched.accept(old);switched.setProject(p=>({...p,title:'Đang lưu'}));const pending=switched.flush();switched.accept(other);gate.resolve();await assert.rejects(pending,/không khớp/);assert.equal(switched.getSnapshot().project.id,other.id);
 // A rejected text PUT may rebase once over a sketch revision, with the latest buffer.
 for (const scenario of ['sketch','other-tab','lost-response','second-conflict','selection','cancelled','discarded','other-id']) {
   const base=project(),requests=[],id=randomUUID();
   const image=['cancelled','discarded','other-id'].includes(scenario)
     ? {id,status:'discarded',asset_id:scenario==='discarded'?randomUUID():null} : {id,status:'ready'};
   let server={...base,revision:2,screenplay_sketches:[image]};
   if(scenario==='other-tab')server.title='Chữ từ tab khác';
   if(scenario==='selection')server.selected_screenplay_sketches={[randomUUID()]:id};
   const autosave=new ProjectAutosave(async(sent,body)=>{
     requests.push(body);
     if(requests.length===1 && scenario==='lost-response')throw Error('Mất phản hồi');
     if(requests.length===1 || scenario==='second-conflict')throw Object.assign(Error('Revision 409'),{status:409});
     return server=acknowledge(sent,body);
   },async()=>{
     autosave.setProject(current=>({...current,title:'Chữ gõ thêm trong GET'}));
     return server;
   },5,randomUUID);
   autosave.accept(base);
   autosave.sketchRequest.current=scenario==='other-id'?randomUUID():id;
   autosave.setProject(current=>({...current,title:'Chữ lúc gửi'}));
   const rebase=scenario==='sketch'||scenario==='cancelled';
   if(rebase){
     await autosave.flush();
     assert.equal(autosave.getSnapshot().saved.title,'Chữ gõ thêm trong GET');
     assert.equal(autosave.dirty,false);
   }else{
     await assert.rejects(autosave.flush(),/409|Mất phản hồi/);
     assert.equal(autosave.getSnapshot().project.title,'Chữ gõ thêm trong GET');
     assert.ok(autosave.dirty);
   }
   const retried=rebase||scenario==='second-conflict';
   assert.equal(requests.length,retried?2:1);
   if(retried){assert.equal(requests[1].revision,2);assert.notEqual(requests[1].save_id,requests[0].save_id);}
 }
 console.log('PASS autosave: serialization, exact acknowledgement, guarded image revision recovery, conflicts, IME and project isolation');
})().catch(error=>{console.error(error);process.exit(1);});
