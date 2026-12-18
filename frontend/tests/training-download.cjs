const assert = require('node:assert/strict');
process.env.NEXT_PUBLIC_AUTH_MODE = 'google';
const {setAuthSession} = require(process.argv[2] + '/authRequest.js');
const {downloadTraining, datasetBase} = require(process.argv[2] + '/datasetApi.js');

(async () => {
  const data = '{"id":9007199254740993}\n';
  let status = 200, clicks = 0, download, payload;
  global.document = {createElement: () => ({click() {
    clicks++;
    download = this.download;
    payload = this.href;
  }})};
  let blob;
  URL.createObjectURL = value => {blob = value; return 'blob:test';};
  URL.revokeObjectURL = () => {};
  setAuthSession({uid: 'reviewer', token: async () => 'test-token'});
  global.fetch = async (url, init) => {
    assert.equal(String(url), datasetBase + '/training.jsonl');
    assert.equal(init.headers.get('Authorization'), 'Bearer test-token');
    assert.equal(init.cache, 'no-store');
    return status === 200 ? new Response(data) : Response.json({detail: 'Từ chối truy cập'}, {status});
  };
  await downloadTraining();
  assert.equal(await blob.text(), data);
  assert.equal(download, 'approved-training.jsonl');
  assert.equal(payload, 'blob:test');
  status = 403;
  await assert.rejects(downloadTraining(), error =>
    /Từ chối truy cập/.test(error.message) && error.problem?.code === 'access_denied');
  assert.equal(clicks, 1);
  console.log('PASS training download preserves bytes and checks authorization');
})().catch(error => {console.error(error); process.exitCode = 1;});
