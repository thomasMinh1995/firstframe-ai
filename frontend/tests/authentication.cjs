const assert = require('node:assert/strict');
const { existsSync } = require('node:fs');
const output = process.argv[2];
process.env.NEXT_PUBLIC_AUTH_MODE = 'google';
const base = process.env.NEXT_PUBLIC_API_BASE_URL ?? 'http://localhost:8000';
const { listProjects, request } = require(`${output}/projectsApi.js`);
const { downloadScreenplayPdf } = require(`${output}/screenplayExport.js`);
const transport = `${output}/authRequest.js`;
const auth = existsSync(transport) ? require(transport) : null;
const user = (uid) => ({ uid, token: async () => `${uid}-session` });

(async () => {
  const calls = [];
  global.fetch = async (url, init) => {
    calls.push({ url: String(url), init });
    return new Response('[]');
  };
  auth?.setAuthSession(user('alice'));
  await listProjects();
  assert.equal(new Headers(calls[0].init.headers).get('Authorization'), 'Bearer alice-session');

  const { authenticatedFetch, setAuthSession } = auth;
  await assert.rejects(authenticatedFetch('https://other.example/api/projects'), /ngoài API/);
  assert.equal(calls.length, 1);
  setAuthSession(null);
  await assert.rejects(authenticatedFetch(`${base}/api/projects`), /đăng nhập/);
  assert.equal(calls.length, 1);

  let release;
  setAuthSession({ uid: 'alice', token: () => new Promise(resolve => { release = resolve; }) });
  const importAccount = auth.currentAccount();
  assert.equal(importAccount.owner, 'user:alice');
  const pending = authenticatedFetch(`${base}/api/projects`, { method: 'POST' });
  setAuthSession(user('bob'));
  assert.equal(importAccount.signal.aborted, true, 'an import cannot open after changing accounts');
  assert.equal(auth.currentAccount().owner, 'user:bob');
  release('alice-session');
  await assert.rejects(pending, /Tài khoản đã thay đổi/);
  assert.equal(calls.length, 1, 'queued write never leaves under a changed account');

  let signal;
  global.fetch = async (_url, init) => {
    signal = init.signal;
    return new Response(new ReadableStream({ start(controller) {
      signal.addEventListener('abort', () => controller.error(signal.reason), { once: true });
    } }));
  };
  const caller = new AbortController();
  const stream = await authenticatedFetch(`${base}/api/projects/p/plan/stream`, { signal: caller.signal });
  const reading = stream.body.getReader().read();
  setAuthSession(user('bob'));
  assert.equal(signal.aborted, false, 'refresh for the same account keeps the stream');
  setAuthSession(user('alice'));
  await assert.rejects(reading, /Tài khoản đã thay đổi/);
  assert.equal(caller.signal.aborted, false);

  let requests = 0, notices = 0;
  global.window = { dispatchEvent(event) { assert.equal(event.type, 'firstframe:reauthenticate'); notices++; } };
  global.fetch = async (_url, init) => {
    requests++;
    assert.equal(init.headers.get('Authorization'), 'Bearer alice-session');
    return new Response('{}', { status: 401 });
  };
  await assert.rejects(request('', 'POST'), error => error.status === 401);
  await assert.rejects(downloadScreenplayPdf('p', 'selection'), /PDF/);
  assert.equal(requests, 2, 'no retries after an unauthorized write or download');
  assert.equal(notices, 2);
  console.log('PASS auth transport: API origin, missing session, token race, streamed body abort, refresh, PDF and 401');
})().catch(error => { console.error(error); process.exitCode = 1; });
