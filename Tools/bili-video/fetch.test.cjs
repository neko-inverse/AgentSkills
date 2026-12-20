const { test } = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const os = require('node:os');
const { acquire, resolveVideo, selectMedia } = require('./fetch.cjs');

const id = 'BV0000000000';
const url = `https://www.bilibili.com/video/${id}/?p=2`;
const media = { video: 'https://a.bilivideo.com/v.m4s', audio: 'https://a.bilivideo.com/a.m4s', seconds: 89.89 };
function temporary(t) {
  const dest = fs.mkdtempSync(path.join(os.tmpdir(), 'bili-test-'));
  t.after(() => fs.rmSync(dest, { recursive: true, force: true }));
  return dest;
}

test('只保留分 P，短链接只解析一次，不跟随站外地址', async () => {
  assert.equal((await resolveVideo(`https://m.bilibili.com/video/${id}?p=2&share_source=copy`)).url, url);
  assert.equal((await resolveVideo('https://www.bilibili.com/video/av123/')).part, 1);
  const redirect = async (link, opts) => {
    assert.equal(link, 'https://b23.tv/AbC');
    assert.equal(opts.redirect, 'manual');
    return Response.redirect(url, 302);
  };
  assert.equal((await resolveVideo('https://b23.tv/AbC?tracking=1', redirect)).url, url);
  await assert.rejects(resolveVideo('https://b23.tv/ABC', () => Response.redirect('https://localhost/')));
  for (const bad of [url + '&p=1', url.replace('p=2', 'p=0'), url.replace('.com', '.com.evil'), 'file:///etc/passwd']) {
    await assert.rejects(resolveVideo(bad));
  }
});

test('只选对应分 P 的完整访客轨道，不接受预览、登录限制或站外媒体', async () => {
  const video = await resolveVideo(url);
  const state = { videoData: { bvid: id, pages: [{}, { page: 2, cid: 42, duration: 90 }] } };
  const dash = { video: [{ baseUrl: media.video }], audio: [{ base_url: media.audio }] };
  const play = { code: 0, data: { timelength: 89890, dash } };
  const select = (cid = 42) => selectMedia(video, state, cid, play);
  assert.deepEqual(select(), media);
  assert.throws(() => select(41), /分 P/);
  play.code = -352;
  assert.throws(() => select(), /验证/);
  play.code = 0;
  play.data.is_preview = 1;
  assert.throws(() => select(), /完整/);
  play.data.is_preview = 0;
  play.data.timelength = 30000;
  assert.throws(() => select(), /预览/);
  play.data.timelength = 89890;
  dash.video[0].baseUrl = 'https://a.bilivideo.com.evil/v';
  assert.throws(() => select(), /轨道/);
});

test('拒绝访问或媒体截断时停止，不重试、不留下半成品', async t => {
  const dest = temporary(t);
  for (const status of [403, 412, 429, 200]) {
    let calls = 0;
    await assert.rejects(acquire(url, dest, () => media, () => {
      calls++;
      return new Response(new Uint8Array(2), { status, headers: { 'content-length': 10 } });
    }), status === 200 ? /不完整/ : new RegExp(`HTTP ${status}`));
    assert.equal(calls, 1);
    assert.deepEqual(fs.readdirSync(dest), []);
  }
});

test('稍后再看只接受唯一的 BV 号，不访问列表或携带分享追踪参数', async () => {
  const source = `https://www.bilibili.com/list/watchlater?bvid=${id}&p=2&vd_source=private`;
  assert.equal((await resolveVideo(source)).url, url);
  await assert.rejects(resolveVideo(source + '&bvid=' + id));
  await assert.rejects(resolveVideo(source.replace('watchlater', 'other')));
  await assert.rejects(resolveVideo(source.replace(id, '../bad')));
});

test('合成一秒音画，完成流式写入、合并、双轨校验和缓存复用', async t => {
  const { execFileSync } = require('node:child_process');
  const dest = temporary(t), requests = [];
  const result = await acquire(url, dest, () => ({ ...media, seconds: 1 }), (link, options) => {
    requests.push(link);
    assert.equal(options.redirect, 'manual');
    assert.deepEqual(options.headers, { referer: url });
    const isVideo = link === media.video;
    const body = execFileSync(process.env.BILI_FFMPEG || 'ffmpeg', ['-v', 'error', '-f', 'lavfi', '-i',
      isVideo ? 'color=s=64x64:r=10:d=1' : 'sine=duration=1', '-c', isVideo ? 'libx264' : 'aac',
      '-movflags', 'frag_keyframe+empty_moov', '-f', 'mp4', 'pipe:1'], { timeout: 15000 });
    return new Response(body, { headers: { 'content-length': body.length } });
  });
  assert.deepEqual(requests, [media.video, media.audio]);
  assert.ok(Math.abs(result.seconds - 1) < 0.1 && result.width === 64 && result.height === 64);
  assert.equal(result.cached, false);
  assert.ok(fs.existsSync(result.file));
  assert.deepEqual(await acquire(url, dest, () => assert.fail('缓存命中不应重新访问网页')), { ...result, cached: true });
});
