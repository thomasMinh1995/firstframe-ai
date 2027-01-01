const assert=require('node:assert/strict'),{randomUUID:uuid}=require('node:crypto'),fs=require('node:fs');
const {projectRequest,editableProject,sameEditableContent}=require(process.argv[2]+'/projectsApi.js');
const {unfinishedScriptScenes}=require(process.argv[2]+'/screenplayTypes.js');
const {ScreenplayReading}=require(process.argv[2]+'/ScreenplayReading.js');
const {renderToStaticMarkup}=require('react-dom/server'),React=require('react');
const base=JSON.parse(fs.readFileSync('../docs/evaluations/m3-scene-review-qwen7b-2026-10-27/inputs.json','utf8'))[0].project;
const selection={id:uuid(),created_at:'2026-10-28T09:30:25Z',source_revision:base.revision,source_version_id:'current',screenplay:structuredClone(base.screenplay)};
const selected={...base,screenplay_selections:[selection],screenplay_handoff:selection};
(async()=>{
 const decode=async p=>{global.fetch=async()=>new Response(JSON.stringify(p));return projectRequest('/p')};
 assert.deepEqual(await decode(base),base);assert.deepEqual(await decode(selected),selected);
 assert.equal('screenplay_selections' in editableProject(selected),false);assert.equal('screenplay_handoff' in editableProject(selected),false);
 assert.equal(sameEditableContent(base,selected),false,'new author source choice cannot be silently rebased');
 assert.equal(unfinishedScriptScenes(selection.screenplay).length,0);
 for(const mutate of [
  p=>p.screenplay_selections[0].id='forged',p=>p.screenplay_selections[0].source_version_id='proposal',
  p=>p.screenplay_selections[0].screenplay.scenes[0].heading=' ',
  p=>p.screenplay_selections[0].screenplay.scenes[0].blocks=[],
  p=>p.screenplay_selections[0].screenplay.scenes[1].blocks[1].speaker=' ',
  p=>p.screenplay_selections[0].screenplay.scenes[0].source_scene_id=uuid(),
  p=>p.screenplay_selections.push(structuredClone(p.screenplay_selections[0])),
  p=>p.screenplay_handoff={...p.screenplay_handoff,id:uuid()},p=>p.screenplay_handoff=null,
 ]){const p=structuredClone(selected);mutate(p);await assert.rejects(()=>decode(p),/không hợp lệ/);}
 const {matchesSelection}=require(process.argv[2]+'/ScreenplayReading.js');
 const frozen=structuredClone(selected);
 const s=frozen.screenplay_selections[0];
 s.screenplay.writing_language=s.document_language="en";
 const script=structuredClone(s.screenplay);
 assert.deepEqual(await decode(frozen),frozen);
 const imageKey=script.scenes[0].id, picture=uuid();
 s.screenplay_sketch_ids={[imageKey]:picture};
 assert.ok(matchesSelection(s,"current",script,null));
 assert.ok(matchesSelection(s,"current",script,{[imageKey]:picture}));
 assert.ok(!matchesSelection(s,"current",script,{}));
 assert.ok(!matchesSelection(s,"current",script,{[imageKey]:uuid()}));
 assert.ok(!matchesSelection(s,uuid(),script,null));
 assert.ok(!matchesSelection(s,"current",{...script,id:uuid()},null));
 assert.ok(!matchesSelection(s,"current",{...script,version:script.version+1},null));
 assert.ok(!matchesSelection(s,"current",{...script,writing_language:"vi"},null));
 assert.ok(!matchesSelection({...s,document_language:"vi"},"current",script,null));
 assert.ok(!matchesSelection({...s,document_language:undefined},"current",script,null));
 assert.ok(matchesSelection(selection,"current",base.screenplay,null));
 for(const code of ["auto","fr",null,1,{},false]) {
  const invalid=structuredClone(frozen);
  invalid.screenplay_selections[0].document_language=code;
  await assert.rejects(()=>decode(invalid),/không hợp lệ/);
 }
 const altered=structuredClone(script);altered.scenes[0].blocks[0].text+="!";
 assert.ok(!matchesSelection(s,"current",altered,null));
 const props={saved:selected,dirty:true,onSelect:async()=>{},onInspect:async()=>true,onEdit:()=>{}};
 const html=renderToStaticMarkup(React.createElement(ScreenplayReading,props));
 assert.match(html,/Có sửa chưa lưu/);assert.match(html,/Chưa xuất bản|chưa xuất bản/);assert.match(html,/Kịch bản đã chọn để xuất/);
 assert.equal((html.match(/data-reading-scene=/g)||[]).length,selection.screenplay.scenes.length*2);
 assert.ok(!html.includes('<textarea'),'reader must never edit a source');
 const current=structuredClone(base.screenplay);
 current.source_outline.source.draft.title='Tên bản đang viết';
 const history={id:uuid(),created_at:'2026-10-28T09:00:00Z',screenplay:{...base.screenplay,version:7}};
 const repeated={...selection,id:uuid(),created_at:'2026-10-29T09:30:25Z'};
 const versions=renderToStaticMarkup(React.createElement(ScreenplayReading,{...props,saved:{
  ...selected,screenplay:current,screenplay_versions:[history],screenplay_selections:[selection,repeated],screenplay_handoff:repeated,
 }}));
 const [reading,pdf]=versions.split('id="workspace-export-pdf"');
 assert.match(reading,/Đang đọc · Bản hiện tại/);
 assert.match(reading,/>Lịch sử · Bản 7<\/option>/);
 assert.ok(reading.includes('<strong>Tên bản đang viết</strong>'));
 assert.ok(!pdf.includes('Tên bản đang viết'),'export details must describe the frozen PDF snapshot');
 assert.ok(pdf.includes(new Date(repeated.created_at).toLocaleString('vi-VN')));
 for(const i of [1,2])assert.ok(pdf.includes(`>Phiên bản ${selection.screenplay.version} · PDF ${i}</option>`));
 const historical=renderToStaticMarkup(React.createElement(ScreenplayReading,{
  ...props,saved:{...base,screenplay:undefined,screenplay_versions:[history]},
 }));
 assert.match(historical,/Đang đọc · Bản lịch sử/);
 assert.ok(historical.includes(new Date(history.created_at).toLocaleString('vi-VN')));
 const warned={...history,screenplay:{...history.screenplay,id:uuid(),scenes:history.screenplay.scenes.slice(0,1)}};
 const marked={...base,manual_warning_screenplay_ids:[warned.screenplay.id],screenplay_versions:[warned]};
 const reader=saved=>renderToStaticMarkup(React.createElement(ScreenplayReading,{...props,saved}));
 assert.doesNotMatch(reader(marked),/PDF chỉ gồm/);
 assert.match(reader({...marked,screenplay:undefined}),/PDF chỉ gồm 1 cảnh/);
 assert.ok(!('manual_warning_screenplay_ids' in editableProject(marked)));
 const dialogue=structuredClone(base);
 dialogue.screenplay.scenes[1].blocks[1].speaker=' ';
 assert.match(reader(dialogue),/thiếu người nói ở đoạn 2/);
 const draft=structuredClone(base);draft.screenplay.scenes[0].blocks=[];draft.screenplay.scenes[1].blocks[0].text='<script>alert(1)</script>';
 const preview=renderToStaticMarkup(React.createElement(ScreenplayReading,{...props,saved:draft}));
 assert.match(preview,/Cảnh chưa viết/);assert.match(preview,/Quay lại sửa cảnh 1/);assert.ok(!preview.includes('<script>'));assert.match(preview,/&lt;script&gt;/);
 console.log('PASS M3 selection: legacy, immutable payload, explicit author choice, source completeness/IDs/latest pointer, saved reader, missing scenes and escaped text');
})().catch(e=>{console.error(e);process.exit(1)});

const {UiLanguageProvider:LocaleProvider}=require(process.argv[2]+'/UiLanguage.js');
const {ScreenplayVersionInfo}=require(process.argv[2]+'/ScreenplayVersions.js');
const versionEN=renderToStaticMarkup(React.createElement(LocaleProvider,{enabled:true,initial:'en'},
 React.createElement(ScreenplayVersionInfo,{version:{...selection,id:'current',screenplay:base.screenplay}})));
assert.ok(versionEN.includes('Current version') && versionEN.includes('Project updated'));
assert.ok(versionEN.includes(new Date(selection.created_at).toLocaleString('en-US')));
assert.ok(versionEN.includes(base.screenplay.source_outline.source.draft.title));
