const assert=require('node:assert/strict');
const {projectRequest,editableProject}=require(process.argv[2]+'/projectsApi.js');
const {randomUUID}=require('node:crypto');
const base={id:'p',title:'Tên',updated_at:'now',revision:2,response_language:'vi',idea:'Ý tưởng',constraints:[],answers:[],analysis:null,draft:null,feedback:null,feedback_is_current:false,versions:[],clarification_history:[]};
const draft={title:'Nguồn',logline:'Kết mở.',sections:[]},context={idea:'Ý tưởng',constraints:[],clarifications:[],pending_questions:[]};
const s={id:randomUUID(),title:'Cảnh',action:'  Giữ khoảng trắng.  ',location:'',time:'',characters:'',goal:'',purpose:'',viewer_intent:'',keep_or_avoid:'',staging_choices:{blocking:'Chừa lối ra.'}};
const outline={id:randomUUID(),version:1,scenes:[s],source:{id:randomUUID(),project_revision:1,version_id:'current',draft,context,response_language:'vi'}};
require.extensions['.css']=()=>{};
const {SceneOutlineEditor}=require(process.argv[2]+'/SceneOutlineEditor.js');
const React=require('react'),{renderToStaticMarkup}=require('react-dom/server');
const savedPlan={...base,draft,updated_at:'2026-12-04T09:30:25Z',versions:[{
 id:randomUUID(),created_at:'2026-12-03T07:15:08Z',draft:{...draft,title:'Bản trước'},
}]};
const {UiLanguageProvider}=require(process.argv[2]+'/UiLanguage.js');
{
 const frozen={...outline,scenes:[s]};
 const next={...outline,version:2,scenes:[s,{...s,id:randomUUID()}]};
 const current={id:randomUUID(),version:2,source_outline:frozen,scenes:[
   {id:randomUUID(),source_scene_id:s.id,heading:'Bếp sau mưa',blocks:[]}]};
 const project={...savedPlan,scene_outline:next,screenplay:current,
   scene_handoff:{outline_id:next.id,version:2,scenes:next.scenes,project_revision:savedPlan.revision}};
 const html=renderToStaticMarkup(React.createElement(SceneOutlineEditor,{project,saved:project}));
 assert.ok(html.includes('Viết tiếp, giữ các cảnh đã viết'),'Missing continuation for a saved prefix');
 assert.ok(html.includes('Bắt đầu bản trắng khác'));
}
const first=JSON.stringify(savedPlan);
const pickerEn=renderToStaticMarkup(React.createElement(UiLanguageProvider,{initial:'en',enabled:true},
 React.createElement(SceneOutlineEditor,{project:savedPlan,saved:savedPlan})));
assert.ok(pickerEn.includes('Source story plan') && pickerEn.includes('History version 1'));
assert.ok(pickerEn.includes(draft.title) && !pickerEn.includes('Bản đang lưu'));
assert.equal(JSON.stringify(savedPlan),first);
const picker=renderToStaticMarkup(React.createElement(SceneOutlineEditor,{project:savedPlan,saved:savedPlan}));
assert.match(picker,/selected="">Bản đang lưu<\/option>/);
assert.match(picker,/>Bản lịch sử 1<\/option>/);
assert.ok(picker.includes(`<strong>${draft.title}</strong>`));
assert.ok(picker.includes(`<time dateTime="${savedPlan.updated_at}">${new Date(savedPlan.updated_at).toLocaleString('vi-VN')}</time>`));
(async()=>{
 const project={...base,scene_outline:outline,scene_versions:[],scene_handoff:null};
 const edit=editableProject(project);assert.deepEqual(Object.keys(edit.scene_outline).sort(),['id','scenes','version']);assert.equal('source' in edit.scene_outline,false);assert.equal('scene_versions' in edit,false);assert.equal(edit.scene_outline.scenes[0].action,s.action);
 const decode=async value=>{global.fetch=async()=>new Response(JSON.stringify(value));return projectRequest('/p')};
 assert.deepEqual(await decode(base),base);assert.deepEqual(await decode(project),project);
 await assert.rejects(()=>decode({...project,scene_outline:{...outline,scenes:[s,s]}}),/không hợp lệ/);
 await assert.rejects(()=>decode({...project,scene_outline:{...outline,source:{...outline.source,context:{}}}}),/không hợp lệ/);
 await assert.rejects(()=>decode({...project,scene_outline:{...outline,scenes:[{...s,staging_choices:{toString:'invalid'}}]}}),/không hợp lệ/);
 assert.equal('scene_outline' in editableProject({...base,scene_outline:null}),false);
 const proposal={id:randomUUID(),created_at:'now',source_revision:1,source_content:'frozen',source_outline:outline,
   mode:'list',target_scene_id:null,instructions:'Keep open',status:'ready',scenes:[s],transitions:{[s.id]:'Cut.'},
   provider:'fake',model:'fake',parameters:{},prompt_version:'scene-suggestions-v1',error:null,applied_revision:null};
 const withProposal={...project,scene_proposals:[proposal],applicable_scene_proposal_ids:[proposal.id]};
 assert.deepEqual(await decode(withProposal),withProposal);
 const adopting=editableProject({...withProposal,pending_scene_proposal_id:proposal.id});
 assert.equal(adopting.scene_proposal_id,proposal.id);
 assert.deepEqual(editableProject({...withProposal,pending_scene_previews:{[proposal.id]:[s]}}).scene_proposal_previews,{[proposal.id]:[s]});
 assert.equal('scene_proposals' in adopting,false);assert.equal('applicable_scene_proposal_ids' in adopting,false);
 await assert.rejects(()=>decode({...project,scene_proposals:[{...proposal,status:'invented'}]}),/không hợp lệ/);
 await assert.rejects(()=>decode({...project,scene_proposals:[{...proposal,source_outline:{}}]}),/không hợp lệ/);
 const {sameEditableContent}=require(process.argv[2]+'/projectsApi.js');
 assert.equal(sameEditableContent(project,{...withProposal,revision:project.revision+2}),true);
 assert.equal(sameEditableContent(project,{...withProposal,title:'Other window edit'}),false);
 assert.equal(sameEditableContent(project,{...withProposal,scene_outline:{...outline,version:2}}),false);
 const savedPreview={...withProposal,scene_proposals:[{...proposal,preview_scenes:[s]}]};
 const otherWindowPreview={...savedPreview,revision:3,scene_proposals:[{...proposal,preview_scenes:[{...s,action:'Other author edit'}]}]};
 assert.equal(sameEditableContent(savedPreview,otherWindowPreview),false,'do not advance revision over another window preview edit');
 assert.equal(sameEditableContent(savedPreview,{...savedPreview,revision:3,scene_proposals:[{...savedPreview.scene_proposals[0],status:'discarded'}]}),true,'status changes alone preserve content');

 const input={request_id:randomUUID(),mode:'append',target_scene_id:s.id,instructions:'Keep open'};
 const {streamProjectOperation}=require(process.argv[2]+'/projectsApi.js');
 let calls=0;
 global.fetch=async(url,options)=>{calls++;assert.match(url,/scene-suggestions\/stream$/);
   assert.deepEqual(JSON.parse(options.body),{revision:project.revision,...input});
   return new Response(JSON.stringify({type:'result',project:withProposal})+'\n');};
 assert.deepEqual(await streamProjectOperation(project,'scene-suggestions',()=>{},'vi',input),withProposal);
 assert.equal(calls,1);

 const idea={id:randomUUID(),field:'blocking',evidence:[{source_id:'anchor',quote:s.action}],reason:'Khoảng cách',suggestion:'Lùi tay',purpose:'Giữ lựa chọn',status:'available',preview_text:null,applied_text:null,applied_revision:null};
 const staging={...proposal,mode:'staging',staging_ideas:[idea],staging_sources:[{id:'anchor',label:'Diễn tiến',text:s.action}],staging_question:''};
 const withStaging={...project,staging_proposals:[staging]};
 assert.deepEqual(await decode(withStaging),withStaging);
 const use={proposal_id:staging.id,idea_id:idea.id,value:'Tự chỉnh'};
 const stageEdit=editableProject({...withStaging,pending_staging_use:use,pending_staging_edits:{[idea.id]:'Tự chỉnh'}});
 assert.deepEqual(stageEdit.staging_use,use);assert.deepEqual(stageEdit.staging_idea_edits,{[idea.id]:'Tự chỉnh'});
 assert.equal('staging_sources' in stageEdit,false);
 await assert.rejects(()=>decode({...withStaging,staging_proposals:[{...staging,staging_ideas:[{...idea,field:'action'}]}]}),/không hợp lệ/);
 assert.equal(sameEditableContent(withStaging,{...withStaging,staging_proposals:[{...staging,staging_ideas:[{...idea,preview_text:'Cửa sổ B'}]}]}),false);
 assert.equal(sameEditableContent(withStaging,{...withStaging,staging_proposals:[{...staging,staging_ideas:[{...idea,status:'discarded'}]}]}),false,'another author decision is not AI metadata');
 const sketch={id:randomUUID(),scene_id:s.id,created_at:'2026-10-27T00:00:00Z',source_revision:1,source_content:'source',source_outline:outline,instructions:'',prompt:'Pencil sketch',prompt_version:'scene-sketch-v1',provider:'mflux',model:'local',parameters:{},status:'ready',asset_id:randomUUID(),error:null,duration_seconds:25};
 const withImage={...project,scene_sketches:[sketch],selected_scene_sketches:{[s.id]:sketch.id},applicable_sketch_ids:[sketch.id]};
 assert.deepEqual(await decode(withImage),withImage);
 assert.equal('scene_sketches' in editableProject(withImage),false);assert.equal('selected_scene_sketches' in editableProject(withImage),false);
 await assert.rejects(()=>decode({...withImage,scene_sketches:[{...sketch,asset_id:'../../path'}]}),/không hợp lệ/);
 await assert.rejects(()=>decode({...withImage,selected_scene_sketches:{[s.id]:'https://example.com/evil'}}),/không hợp lệ/);
 assert.equal(sameEditableContent(withImage,{...withImage,selected_scene_sketches:{}}),false,'another author image selection must not be rebased silently');
 assert.equal(sameEditableContent(project,{...project,scene_sketches:[sketch]}),true,'new unselected image is metadata');
 console.log('PASS M2 transport: legacy compatibility, read-only source/history/images excluded, text preserved, invalid sources/IDs/fields/images rejected');
})().catch(e=>{console.error(e);process.exit(1)});

const {stagingSourceLabel}=require(process.argv[2]+'/sceneSourceLabels.js');
const cite=(id,label)=>stagingSourceLabel({id,label},s.id,'en',outline);
assert.equal(cite('scene:'+s.id+':action','Diễn tiến'),'Action');
assert.equal(cite('intent:answer:0','Diễn tiến'),'Diễn tiến');
assert.equal(cite('intent:constraint:1','Giới hạn 2'),'Constraint 2');
