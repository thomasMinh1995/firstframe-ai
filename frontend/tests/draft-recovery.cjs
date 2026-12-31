const assert = require('node:assert/strict');
const {createElement:h} = require('react');
const {renderToStaticMarkup} = require('react-dom/server');
require.extensions['.css']=()=>{};
const {UiLanguageProvider} = require(process.argv[2]+'/UiLanguage.js');
const {DraftRetryNotice} = require(process.argv[2]+'/DraftRunPanel.js');
const {retryTime} = require(process.argv[2]+'/runMessages.js');
const paused = {status:'partial',step:'write',completed_scenes:1,can_continue:true,
  provider_rejection:'unavailable',auto_continue_at:'2026-12-31T00:01:05+00:00'};
assert.equal(retryTime(paused), Date.UTC(2026,11,31,0,1,5));
for(const change of [{auto_continue_at:undefined},{auto_continue_at:'?'},{provider_rejection:'rate_limited'},
  {can_continue:false},{status:'ready',review_error:'incomplete'},{cancel_requested:true},{sending:true}])
  assert.equal(retryTime({...paused,...change}),null);
const render = (seconds,initial='vi')=>renderToStaticMarkup(h(UiLanguageProvider,{enabled:true,initial},
  h(DraftRetryNotice,{run:paused,seconds,skip(){},stop(){}})));
const vi = render(65);
assert.match(vi,/cảnh 2/);
assert.match(vi,/65 giây/);
assert.match(vi,/Bỏ qua lần thử lại/);
assert.match(vi,/Dừng tạo kịch bản/);
assert.equal(vi.match(/role="status".*?<\/p>/)[0],render(64).match(/role="status".*?<\/p>/)[0]);
assert.match(render(1,'en'),/scene 2/);
assert.match(render(1,'en'),/1 second\b/);
