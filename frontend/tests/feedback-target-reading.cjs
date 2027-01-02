const assert=require('node:assert/strict'),React=require('react'),{renderToStaticMarkup}=require('react-dom/server');
const {CardFeedback}=require(process.argv[2]+'/CardFeedback.js');
const draft={title:'Bữa cơm',logline:'Một khoảng dừng',sections:[{title:'Beginning',content:'Mẹ đặt bát cơm.'},{title:'Ending',content:'Con nhìn bát cơm.'}]};
const context={idea:'Một bữa cơm',constraints:[],clarifications:[]};
const note={note_id:'n',artifact_id:'f',comparison:'mismatch',observation:'Một nhận xét',suggestion:'Giữ khoảng dừng',decision_id:'idea',decision_quote:context.idea,decision_question:null,targets:[{target_id:'section-1',quote:'Con nhìn bát cơm.'},{target_id:'section-0',quote:'Mẹ đặt bát cơm.'}]};
const source={artifact_id:'f',draft,context};
const noAction=()=>assert.fail('Viewing must not edit, save or call AI');
const props={draft,label:'Mở đầu',evaluation:{artifact_id:'f',findings:[],revision_notes:[note]},source,current:true,onClose:noAction,onReview:noAction};
const render=changes=>renderToStaticMarkup(React.createElement(CardFeedback,{...props,...changes}));
const before=structuredClone(props.evaluation);
const html=render({cardId:'section-0'});
assert.ok(html.includes('Đoạn được nhận xét:'));
assert.ok(html.includes('Card đang mở là ngữ cảnh đối chiếu'));
assert.ok(html.includes('data-review-target="section-1"'));
assert.ok(html.indexOf('Con nhìn bát cơm.')<html.indexOf('Xem nhận xét của Firstframe'),'target quote is visible without expanding the AI note');
assert.ok(html.includes('Gợi ý tùy chọn:')&&html.includes(note.suggestion));
assert.ok(!render({cardId:'section-1'}).includes('Card đang mở là ngữ cảnh đối chiếu'));
const neutral={...props.evaluation,revision_notes:[{...note,comparison:'uncertain',suggestion:''}]};
assert.ok(render({cardId:'section-1',evaluation:neutral}).includes('Chưa xác định đây là lỗi'));
for(const changes of [{current:false},{source:null},{source:{...source,artifact_id:'other'}},
 {evaluation:{...props.evaluation,revision_notes:[{...note,targets:[{target_id:'section-1',quote:'Quote bịa'}]}]}}]){
 const readonly=render({cardId:'section-0',...changes});
 assert.ok(!readonly.includes('Đoạn được nhận xét:'));
 assert.ok(!readonly.includes('data-review-target='));
}
assert.deepEqual(props.evaluation,before);

const openEnding = 'Kết cảnh khi chưa rõ Diệp sẽ đồng ý đổi sang ca tối hay giữ lịch cũ.';
for (const [decision, quote, comparison, observation] of [
 [openEnding, 'Diệp mở nắp bút, đôi mắt dừng ở ô Đồng ý đổi sang ca tối.', 'uncertain',
  'Quyết định vẫn chưa được xác nhận rõ ràng.'],
 [openEnding, 'Diệp ký vào ô Đồng ý đổi sang ca tối và đẩy phiếu sang phía chị tổ trưởng.', 'mismatch',
  'Diệp đã chốt đổi ca trước điểm cắt.'],
 ['Tại điểm cắt, nhãn xanh trên gáy sổ phải quay ra lối đi.',
  'Thư đặt cuốn sổ vào ô kệ, chồng hồ sơ phía trước che khuất cả gáy.', 'mismatch',
  'Nhãn bị che là một vi phạm.'],
]) {
 const reviewSource = {
  ...source, context: { ...context, constraints: [decision] },
  draft: { ...draft, sections: [{ title: 'Ending', content: quote }] },
 };
 const reviewNote = { ...note, decision_id: 'constraint-0', decision_quote: decision, comparison, observation,
  targets: [{ target_id: 'section-0', quote }] };
 const evaluation = { ...props.evaluation, revision_notes: [reviewNote] };
 const rendered = render({ cardId: 'section-0', source: reviewSource, evaluation });
 const [visible, disclosure] = rendered.split('<details>');
 assert.ok(visible.includes('Đối chiếu với quyết định của bạn'));
 assert.ok(visible.includes('Quyết định đã lưu') && visible.includes(decision));
 assert.ok(visible.includes('data-review-target="section-0"') && visible.includes(quote));
 assert.ok(visible.includes('Câu hỏi đối chiếu') && visible.includes('Đoạn này cho thấy điều gì về quyết định đã lưu?'));
 assert.ok(!visible.includes(observation) && !visible.includes(note.suggestion));
 assert.ok(disclosure.includes('Xem nhận xét của Firstframe') && disclosure.includes(observation));
 const stale = render({ cardId: 'section-0', source: reviewSource, evaluation, current: false });
 assert.ok(!stale.includes(decision) && !stale.includes('Câu hỏi đối chiếu'));
}
console.log('PASS feedback target reading: primary/neighbor roles, visible exact quote, optional revision, uncertainty, stale/invalid sources, no mutation/actions');
