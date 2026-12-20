const { test } = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const { browserTask } = require('./browser.cjs');
const { loggedInCapture, resolveVideo } = require('./fetch.cjs');
const ext = path.join(__dirname, 'extension');
const source = name => fs.readFileSync(path.join(ext, name), 'utf8');
const url = 'https://www.bilibili.com/video/BV0000000000/?p=2';
const video = 'https://example.bilivideo.com/v.m4s';
const audio = 'https://example.bilivideo.com/a.m4s';

test('扩展只声明本机工具路径和 B 站视频页，不申请 Cookie、调试或全站权限', () => {
  const manifest = JSON.parse(source('manifest.json'));
  assert.equal(manifest.manifest_version, 3);
  assert.equal(manifest.permissions, undefined);
  assert.equal(manifest.host_permissions, undefined);
  assert.deepEqual([...new Set(manifest.content_scripts.flatMap(c => c.matches))],
    ['http://127.0.0.1/bili-video-v2/*', 'https://www.bilibili.com/video/*']);
  for (const name of manifest.content_scripts.flatMap(c => c.js)) new vm.Script(source(name));
});

test('本机页取消时不访问视频，非规范任务不启动浏览器', async () => {
  await assert.rejects(browserTask('https://example.org/', () => assert.fail()), /规范/);
  const win = { confirm: () => false };
  let reply;
  await vm.runInNewContext(source('local.js'), {
    location: new URL('http://127.0.0.1:49369/bili-video-v2/' + 'a'.repeat(48)), window: win, top: win,
    document: { querySelector: () => ({ content: url }) },
    chrome: { runtime: { onMessage: { addListener() {} }, sendMessage: async msg => assert.equal(msg.done, true) } },
    fetch: async (_, opts) => { reply = JSON.parse(opts.body); return { ok: true }; },
  });
  assert.deepEqual(reply, { error: 'cancelled' });
});

test('本机单次通道拒绝错误路径、跨域提交和并发，任务结束释放端口', async () => {
  const open = (run) => (address, fail) => run(address).catch(fail);
  const result = await browserTask('check', open(async address => {
    const { origin } = new URL(address);
    assert.equal((await fetch(address + '0')).status, 403);
    const page = await fetch(address);
    assert.match(await page.text(), /name="bili-task" content="check"/);
    const post = origin => fetch(address, { method: 'POST', headers: { origin, 'content-type': 'application/json' }, body: '{"ready":true}' });
    assert.equal((await post('https://www.bilibili.com')).status, 403);
    await assert.rejects(browserTask('check', () => assert.fail()), /占用/);
    await post(origin);
  }));
  assert.deepEqual(result, { ready: true });
  await assert.rejects(browserTask('check', (_, fail) => fail(new Error('released'))), /released/);
});

test('后台只允许本机指定的一条视频，并且只接受对应标签的回传', async () => {
  let listener, created;
  const chrome = { runtime: { id: 'test', onMessage: { addListener: f => { listener = f; } } },
    tabs: { onRemoved: { addListener() {} }, create: async options => { created = options; return { id: 10 }; }, sendMessage: async () => false } };
  vm.runInNewContext(source('worker.js'), { chrome, setTimeout, clearTimeout });
  const send = (id, location, data, respond) => listener(data, { url: location, id: 'test', frameId: 0, tab: { id } }, respond);
  const local = 'http://127.0.0.1:49369/bili-video-v2/' + '0'.repeat(48);
  send(1, 'https://example.org/', { task: url }, () => assert.fail());
  send(1, local, { task: 'file:///test' }, reply => assert.equal(reply.error, 'invalid'));
  assert.equal(created, undefined);
  const result = new Promise(answer => send(1, local, { task: url }, answer));
  await new Promise(resolve => setImmediate(resolve));
  assert.equal(created.url, url + '#bili-video-capture');
  send(11, created.url, { result: 'unrelated' });
  send(10, 'https://www.bilibili.com/video/av123/', { result: 'wrong destination' });
  send(10, created.url, { result: 'expected' });
  assert.equal(await result, 'expected');
});

test('模拟登录播放器只传必要字段，复用分 P 及域名校验，不传用户标识', async () => {
  let poll, detail;
  class XHR { open() {} addEventListener(_, fn) { this.done = fn; } }
  const original = XHR.prototype.open;
  const item = { aid: 1, bvid: 'BV0000000000', pages: [{ page: 2, cid: 42, duration: 90 }] };
  const win = { __INITIAL_STATE__: { videoData: item }, player: { getUserInfo: () => ({ mid: 987654321 }) }, dispatchEvent(event) { detail = event.detail; } };
  const context = { location: new URL(url), window: win, XMLHttpRequest: XHR, URL,
    CustomEvent: class { constructor(_, options) { this.detail = options.detail; } },
    setInterval(fn) { poll = fn; }, clearInterval() {}, setTimeout() {}, clearTimeout() {} };
  vm.runInNewContext(source('player.js'), context);
  assert.equal(XHR.prototype.open, original);
  context.location.hash = '#bili-video-capture';
  vm.runInNewContext(source('player.js'), context);
  const xhr = new XHR();
  xhr.open('GET', 'https://api.bilibili.com/x/player/wbi/playurl?cid=42');
  assert.equal(XHR.prototype.open, original);
  xhr.status = 200;
  xhr.responseText = JSON.stringify({ code: 0, data: { timelength: 90000, dash: {
    video: [{ baseUrl: video, private: 'extra' }], audio: [{ baseUrl: audio }],
  } } });
  xhr.done();
  poll();
  assert.doesNotMatch(detail, /987654321|extra/);
  const target = await resolveVideo(url);
  const run = reply => loggedInCapture(target, () => reply);
  const reply = JSON.parse(detail);
  assert.deepEqual(await run(reply), { video, audio, seconds: 90 });
  await assert.rejects(run({ ...reply, cid: 43 }), /分 P/);
  await assert.rejects(run({ ...reply, loggedIn: false }), /登录/);
  await assert.rejects(run({ error: 'blocked' }), /验证/);
  await assert.rejects(run({ error: 'restricted' }), /付费/);
});
