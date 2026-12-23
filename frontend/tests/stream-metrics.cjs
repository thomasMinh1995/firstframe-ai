const assert=require('node:assert/strict');
const {measurement}=require(process.argv[2]+'/streamMetrics.js');
let now=0;
const make=()=>measurement('plan',()=>now);
const a=make();
now=10;a.event('heartbeat');
now=50;a.event('progress');
const b=make();
now=400;a.event('checkpoint');
now=450;a.readable();
now=460;a.readable();b.end('error');
now=900;a.end('success');a.end('left');
assert.deepEqual(a.row,{kind:'plan',start:0,first:50,available:400,readable:450,total:900,token:null,outcome:'success',hidden:false});
assert.equal(b.row.total,410);
assert.equal(b.row.readable,null);
assert.equal(b.row.first,null);
for(const outcome of ['left','cancelled','error']){
 const m=make();m.event('checkpoint');m.end(outcome);m.readable();
 assert.equal(m.row.outcome,outcome);assert.equal(m.row.readable,null);
}
const writing=measurement('writing',()=>now);
now+=10;writing.event('progress');
now+=30;writing.event('preview');
now+=5;writing.readable();
now+=90;writing.event('result');writing.end('success');
assert.deepEqual([writing.row.first,writing.row.available,writing.row.readable,writing.row.total],[10,40,45,135]);
const hidden=make();hidden.event('checkpoint');hidden.hide();hidden.readable();
assert.equal(hidden.row.hidden,true);assert.equal(hidden.row.readable,null);
console.log('PASS first event, first readable frame, terminal, background and independent measurements');
