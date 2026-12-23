const assert = require("node:assert/strict");
const React = require("react");
const {renderToStaticMarkup} = require("react-dom/server");
const {SceneProgress} = require(process.argv[2] + "/SceneProgress.js");
const item = index => ({index, block:{kind:"dialogue",speaker:"MẸ",text:"Ngồi xuống ăn với mẹ đi."}});
const task = {tool:"writing",input:{request_id:"r"},stage:"screenplay_generation",status:"running"};
const render = (preview, props) => renderToStaticMarkup(React.createElement(SceneProgress,
  {task, preview, number:1, folded:false, ...props}));
const fixture = {getSnapshot:()=>[item(0)], subscribe:()=>()=>{}, reading:{follow:true,top:0}};
const html = render(fixture);
assert.match(html, /Ngồi xuống ăn với mẹ đi\./, "A completed block must be readable before result");
assert.match(html, /Bản đang tạo · Chưa lưu/);
assert.match(html, /class="script-speaker"[^>]*>MẸ</);
assert.doesNotMatch(html, /Dùng phương án|Xem trước khi áp dụng|<textarea/);
for (const props of [{folded:true},{task:{...task,tool:"feedback"}},
    ...["stopping","cancelled","checking","failed","lost","ready"].map(status=>({task:{...task,status}}))]) {
  assert.doesNotMatch(render(fixture, props), /Ngồi xuống/);
}

const {createStreamPreview} = require(process.argv[2] + "/StreamPreview.js");
global.document = Object.assign(new EventTarget(), {hidden:false});
const scheduled = new Map();
let ticket = 0;
global.requestAnimationFrame = fn => { scheduled.set(ticket, fn); return ticket++; };
global.cancelAnimationFrame = id => scheduled.delete(id);
function tick() {
  const batch = [...scheduled.values()];
  scheduled.clear();
  for (const callback of batch) callback();
}
const stream = createStreamPreview();
let renders = 0;
const off = stream.subscribe(()=>renders++);
for (let i=0; i<200; ++i) stream.onPreview(item(i));
assert.equal(scheduled.size, 1);
assert.equal(renders, 0);
assert.deepEqual(stream.getSnapshot(), []);
tick();
assert.equal(renders, 1);
assert.deepEqual(stream.getSnapshot(), Array.from({length:200}, (_,i)=>item(i)));
const published = stream.getSnapshot();
stream.onPreview(null);
assert.deepEqual(stream.getSnapshot(), []);
assert.equal(published.length, 200);
assert.equal(renders, 2);
stream.onPreview(item(0));
stream.close();
off();
assert.equal(scheduled.size, 0);
assert.equal(renders, 2);

for (const end of ["result","invalidate","hidden","unmount"]) {
  const next = createStreamPreview();
  const unsubscribe = next.subscribe(()=>assert.fail("stale frame after " + end));
  next.onPreview(item(0));
  const stale = [...scheduled.values()][0];
  if (end === "hidden") {
    document.hidden = true;
    document.dispatchEvent(new Event("visibilitychange"));
    document.hidden = false;
  } else if (end === "invalidate") next.onPreview(null);
  else if (end === "unmount") unsubscribe();
  else next.close();
  assert.equal(scheduled.size, 0);
  stale();
  if (end !== "unmount") {
    next.onPreview(item(1));
    assert.deepEqual(next.getSnapshot(), []);
  }
  next.close();
  unsubscribe();
}
// A minimized reader can reopen the same request. A callback from a detached view cannot paint it.
const folded = createStreamPreview();
const detach = folded.subscribe(()=>assert.fail("detached reader"));
folded.onPreview(item(0));
const delayed = [...scheduled.values()][0];
detach();
folded.onPreview(item(1));
assert.equal(scheduled.size,0);
let updates=0;
const detachAgain = folded.subscribe(()=>updates++);
delayed();
assert.equal(updates,0);
tick();
assert.deepEqual(folded.getSnapshot(),[item(0),item(1)]);
folded.onPreview(item(2));
document.hidden = true;
document.dispatchEvent(new Event("visibilitychange"));
assert.deepEqual(folded.getSnapshot(),[]);
assert.equal(scheduled.size,0);
assert.equal(updates,2);
document.hidden = false;
folded.onPreview(item(3));
assert.equal(scheduled.size,0);
detachAgain();
assert.equal(require("node:events").getEventListeners(document,"visibilitychange").length, 0);
console.log("PASS preview: 200 ordered blocks, one notification, terminal, revocation, hidden tab and stale frames");
