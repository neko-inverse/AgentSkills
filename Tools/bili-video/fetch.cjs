// 本地版猫抓思路：只监听当前播放器的清单，不读取其他标签页或用户配置。
// 参考 https://github.com/xifangczy/cat-catch/blob/33b21ba98995d01602cd289f082754fa00ccf042/js/background.js
const fs = require('node:fs');
const path = require('node:path');
const { execFileSync } = require('node:child_process');
const { pipeline } = require('node:stream/promises');
const { Transform } = require('node:stream');

const output = path.resolve(process.env.BILI_OUTPUT_DIR || path.join(require('node:os').homedir(), 'Downloads', 'bili-video'));
const site = 'https://www.bilibili.com';
const limit = 2 * 1024 ** 3;
const { Stop, browserTask } = require('./browser.cjs');

function checkStatus(status) {
  if (status !== 200) throw new Stop(`站点返回 HTTP ${status}，已停止，未重试。`);
}

async function resolveVideo(input, request = fetch) {
  const invalid = new Stop('请提供单个 B 站 BV、av 视频链接或 b23.tv 短链接。');
  if (!input || /[\s\\]/.test(input) || !URL.canParse(input)) throw invalid;
  const url = new URL(input);
  if (!['https:', 'http:'].includes(url.protocol) || url.username || url.password || url.port) throw invalid;
  const parts = url.searchParams.getAll('p');
  if (parts.length > 1 || (parts.length && !/^[1-9]\d{0,3}$/.test(parts[0]))) throw invalid;
  if (url.hostname === 'b23.tv' && /^\/[a-zA-Z0-9_-]{1,40}\/?$/.test(url.pathname)) {
    const response = await request(`https://b23.tv${url.pathname}`, {
      redirect: 'manual', signal: AbortSignal.timeout(15000),
    });
    await response.body?.cancel();
    if (![301, 302, 303, 307, 308].includes(response.status)) checkStatus(response.status);
    const target = response.headers.get('location');
    if (!target || !URL.canParse(target)) throw invalid;
    const to = new URL(target);
    if (to.hostname === 'b23.tv') throw invalid;
    if (parts.length) to.searchParams.set('p', parts[0]);
    return resolveVideo(to.href, request);
  }
  if (url.pathname === '/list/watchlater') {
    const ids = url.searchParams.getAll('bvid');
    if (ids.length !== 1 || !/^BV[A-Za-z0-9]{10}$/.test(ids[0])) throw invalid;
    url.pathname = `/video/${ids[0]}/`;
  }
  const match = url.pathname.match(/^\/video\/(BV[0-9A-Za-z]{10}|av[1-9]\d{0,18})\/?$/);
  if (!['www.bilibili.com', 'bilibili.com', 'm.bilibili.com'].includes(url.hostname) || !match) throw invalid;
  const id = match[1], part = Number(parts[0] || 1);
  return { id, part, url: `${site}/video/${id}/?p=${part}` };
}

function selectTrack(tracks) {
  for (const track of tracks || []) {
    for (const raw of [track.baseUrl, track.base_url, ...(track.backupUrl || track.backup_url || [])]) {
      if (!raw || !URL.canParse(raw)) continue;
      const url = new URL(raw);
      if (url.protocol === 'https:' && url.hostname.endsWith('.bilivideo.com') &&
          !url.username && !url.password && !url.port) return url.href;
    }
  }
  throw new Stop('未找到可用的 B 站 HTTPS 音视频轨道。');
}

function selectMedia(video, state, cid, play) {
  const item = state?.videoData;
  const page = item?.pages?.[video.part - 1];
  if (!page || !Number.isSafeInteger(Number(cid)) || Number(cid) <= 0 || ![item.bvid, `av${item.aid}`].includes(video.id) ||
      Number(page.page) !== video.part || Number(page.cid) !== Number(cid)) {
    throw new Stop('无法核对视频或分 P，未下载其他分集。');
  }
  const data = play?.data;
  if (play?.code !== 0 || !data?.dash || data.is_preview || data.isPreview || data.has_paid === false ||
      item.is_upower_exclusive || item.rights?.pay || item.rights?.ugc_pay || item.rights?.is_cooperation_pay) {
    throw new Stop('未取得公开完整播放清单，可能需要验证、登录或购买，已停止。');
  }
  const seconds = Number(data.timelength) / 1000;
  if (!Number.isFinite(seconds) || seconds <= 0 || !(page.duration > 0) || Math.abs(seconds - page.duration) > 2) {
    throw new Stop('播放器只提供了预览或时长不完整，已停止。');
  }
  const videos = [...data.dash.video].sort((a, b) => b.height - a.height ||
    Number(b.codecs?.startsWith('avc1')) - Number(a.codecs?.startsWith('avc1')));
  const audio = [...(data.dash.audio || [])].sort((a, b) => b.bandwidth - a.bandwidth);
  return { video: selectTrack(videos), audio: selectTrack(audio), seconds };
}

async function capture(video) {
  const { chromium } = require('playwright');
  const browser = await chromium.launch({ channel: 'msedge', headless: true });
  try {
    const page = await browser.newPage({ acceptDownloads: false, serviceWorkers: 'block' });
    await page.route('**/*', route => {
      const req = route.request(), url = new URL(req.url());
      // 暂停播放器自身的媒体请求，拿到清单就关页，不让播放器反复切源。
      if (req.resourceType() === 'media' || /\.(m4s|mp4)$/i.test(url.pathname)) return;
      if (req.isNavigationRequest() && url.origin !== site) return route.abort();
      return route.continue();
    });
    const manifest = page.waitForResponse(r => {
      const url = new URL(r.url());
      return r.request().method() === 'GET' && url.origin === 'https://api.bilibili.com' &&
        /^\/x\/player\/(wbi\/)?playurl$/.test(url.pathname);
    }, { timeout: 25000 }).catch(() => null);
    const document = await page.goto(video.url, { waitUntil: 'domcontentloaded', timeout: 20000 });
    checkStatus(document?.status());
    if (new URL(page.url()).origin !== site) throw new Stop('页面跳转到非视频站点，已停止。');
    const { state, embedded } = await page.evaluate(() => {
      const s = window.__INITIAL_STATE__;
      return { state: { videoData: s?.videoData, cid: s?.cid }, embedded: window.__playinfo__ };
    });
    if (embedded?.data?.dash) return selectMedia(video, state, state.cid, embedded);
    const response = await manifest;
    if (!response) throw new Stop('未收到播放器清单，可能要求验证或该视频不可用，已停止。');
    checkStatus(response.status());
    const cid = new URL(response.url()).searchParams.get('cid');
    return selectMedia(video, state, cid, await response.json());
  } finally {
    await browser.close();
  }
}

async function download(url, referer, file, request = fetch) {
  const signal = AbortSignal.timeout(10 * 60 * 1000);
  const res = await request(url, { headers: { referer }, redirect: 'manual', signal });
  if (res.status !== 200) {
    await res.body?.cancel();
    checkStatus(res.status);
  }
  const length = Number(res.headers.get('content-length'));
  if (!(length > 0 && length <= limit) || /text|html|json/i.test(res.headers.get('content-type'))) {
    await res.body?.cancel();
    throw new Stop('媒体响应异常或单轨超过 2 GiB，已停止。');
  }
  let received = 0;
  const count = new Transform({ transform(chunk, encoding, done) {
    received += chunk.length;
    if (received > length) return done(new Stop('媒体大小异常，已停止。'));
    done(null, chunk);
  }});
  await pipeline(res.body, count, fs.createWriteStream(file, { flags: 'wx' }), { signal });
  if (received !== length) throw new Stop('媒体传输不完整，未生成成片。');
}

function mediaTool(name, args) {
  const program = process.env[`BILI_${name.toUpperCase()}`] || name;
  return execFileSync(program, ['-v', 'error', ...args], {
    encoding: 'utf8', windowsHide: true, timeout: 120000, stdio: ['ignore', 'pipe', 'pipe'],
  });
}

function inspect(file, expected) {
  const { streams } = JSON.parse(mediaTool('ffprobe', ['-protocol_whitelist', 'file', '-f', 'mov',
    '-show_entries', 'stream=codec_type,width,height,duration', '-of', 'json', file]));
  const v = streams.find(s => s.codec_type === 'video'), a = streams.find(s => s.codec_type === 'audio');
  if (!v?.width || !v.height || ![v, a].every(s => Number(s?.duration) > 0 && Math.abs(s.duration - (expected ?? v.duration)) <= 2)) {
    throw new Stop('音视频轨道不完整或时长不符，未交付文件。');
  }
  return { seconds: Number(v.duration), width: v.width, height: v.height };
}

async function loggedInCapture(video, run = browserTask) {
  const reply = await run(video.url);
  const errors = {
    login: '未确认登录，请在默认浏览器的同一用户配置中登录 B 站。',
    blocked: '播放器拒绝访问或要求验证，已停止。',
    restricted: '付费、预览或不支持的播放清单，已停止。',
    timeout: '未收到播放器清单，请检查页面是否要求验证。',
    cancelled: '未授权本次浏览器任务，已停止。',
    closed: '本次任务页被关闭，已停止。', busy: '已有任务正在进行，请勿并发获取。',
  };
  if (reply?.error || reply?.loggedIn !== true) {
    throw new Stop(Object.hasOwn(errors, reply?.error) ? errors[reply.error] : '扩展未确认视频或登录状态，已停止。');
  }
  const pages = [];
  pages[video.part - 1] = reply.page;
  return selectMedia(video, { videoData: { bvid: reply.bvid, aid: reply.aid, pages } }, reply.cid,
    { code: 0, data: { timelength: reply.timelength, dash: reply.dash } });
}

async function acquire(input, dest = output, getMedia = capture, request = fetch) {
  const video = await resolveVideo(input, request);
  const name = `${video.id}-P${video.part}${getMedia === capture ? '' : '-浏览器'}`;
  const folder = path.join(dest, name), file = path.join(folder, `${name}.mp4`);
  if (fs.existsSync(file)) return { file, cached: true, ...inspect(file) };
  const media = await getMedia(video);
  fs.mkdirSync(dest, { recursive: true });
  const work = fs.mkdtempSync(path.join(dest, '.fetch-'));
  try {
    const inputs = [];
    for (const kind of ['video', 'audio']) {
      const dir = path.join(work, kind);
      fs.mkdirSync(dir);
      const track = path.join(dir, 'track.m4s');
      await download(media[kind], video.url, track, request);
      inputs.push('-protocol_whitelist', 'file', '-f', 'mov', '-i', track);
    }
    const merged = path.join(work, `${name}.mp4`);
    mediaTool('ffmpeg', ['-nostdin', '-n', ...inputs, '-map', '0:v:0', '-map', '1:a:0',
      '-map_metadata', '-1', '-c', 'copy', '-movflags', '+faststart', merged]);
    const info = inspect(merged, media.seconds);
    fs.mkdirSync(folder, { recursive: true });
    fs.linkSync(merged, file); // 同盘原子发布，不覆盖另一个任务已完成的文件。
    return { file, cached: false, ...info };
  } finally {
    fs.rmSync(work, { recursive: true, force: true });
  }
}

async function main(args) {
  if (args.length === 1 && args[0] === '--check') {
    const result = await browserTask('check');
    if (result?.ready !== true) throw new Stop('扩展未就绪。');
    return { extension: 'connected' };
  }
  if (args.length === 1 && args[0] === '--help') {
    return { usage: 'node fetch.cjs [--guest | --browser] <URL> | --check | --doctor', defaultMode: 'guest' };
  }
  if (args.length === 1 && args[0] === '--doctor') {
    const versions = {};
    for (const name of ['ffmpeg', 'ffprobe']) versions[name] = mediaTool(name, ['-version']).split(/\r?\n/)[0];
    try { require.resolve('playwright'); versions.playwright = true; } catch { versions.playwright = false; }
    return { ...versions, output };
  }
  const [mode, input] = args.length === 1 ? ['--guest', args[0]] : args;
  if (args.length > 2 || !['--guest', '--browser'].includes(mode)) throw new Stop('参数错误，请查看 --help。');
  return acquire(input, output, mode === '--browser' ? loggedInCapture : capture);
}

module.exports = { resolveVideo, selectMedia, capture, loggedInCapture, download, acquire };
if (require.main === module) {
  main(process.argv.slice(2)).then(
    result => console.log(JSON.stringify({ ok: true, ...result })),
    error => {
      const reason = error instanceof Stop ? error.message :
        error.code === 'MODULE_NOT_FOUND' ? '访客模式需要 Playwright，请查看 README。' :
        error.code === 'ENOENT' ? '找不到所需文件或 FFmpeg 工具，请用 --doctor 检查。' :
        error.name === 'TimeoutError' ? '访问超时，未重试。' : '浏览器、网络或媒体处理失败，已停止。';
      console.error(JSON.stringify({ ok: false, error: reason }));
      process.exitCode = 1;
    });
}
