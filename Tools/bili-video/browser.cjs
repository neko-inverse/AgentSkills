const http = require('node:http');
const { randomBytes } = require('node:crypto');
const { execFile } = require('node:child_process');
const { once } = require('node:events');

const port = 49369;
const host = `127.0.0.1:${port}`;
const origin = `http://${host}`;
class Stop extends Error {}

function openDefault(url, fail) {
  if (process.platform !== 'win32') throw new Stop('登录扩展模式仅支持 Windows。');
  const opener = require('node:path').join(process.env.SystemRoot, 'System32', 'rundll32.exe');
  execFile(opener, ['url.dll,FileProtocolHandler', url], { windowsHide: true }, err => {
    if (err) fail(new Stop('无法打开默认浏览器。'));
  });
}

// 本机单次返回通道。没有常驻服务、跨域接口或保存到磁盘的配对信息。
async function browserTask(task, open = openDefault) {
  if (task !== 'check' && !/^https:\/\/www\.bilibili\.com\/video\/(BV[0-9A-Za-z]{10}|av[1-9]\d{0,18})\/\?p=[1-9]\d{0,3}$/.test(task)) {
    throw new Stop('不是单条规范视频地址。');
  }
  const route = `/bili-video-v2/${randomBytes(24).toString('hex')}`;
  const { promise, resolve, reject } = Promise.withResolvers();
  let opened = false;
  const server = http.createServer(async (req, res) => {
    res.setHeader('Cache-Control', 'no-store');
    res.setHeader('Referrer-Policy', 'same-origin');
    res.setHeader('Content-Security-Policy', "default-src 'none'; connect-src 'self'; frame-ancestors 'none'");
    const deny = () => res.writeHead(403).end();
    if (req.headers.host !== host || req.url !== route) return deny();
    if (req.method === 'GET' && !opened) {
      opened = true;
      res.setHeader('Content-Type', 'text/html; charset=utf-8');
      return res.end(`<!doctype html><meta charset="utf-8"><title>B 站参考视频</title><meta name="bili-task" content="${task}"><p>正在等待本机助手。如果此页没有变化，请确认在当前浏览器中启用了 B 站助手扩展。</p>`);
    }
    const length = Number(req.headers['content-length']);
    if (!opened || req.method !== 'POST' || req.headers.origin !== origin ||
        req.headers['content-type'] !== 'application/json' || !(length > 0 && length <= 400000)) return deny();
    try {
      const chunks = [];
      for await (const chunk of req) chunks.push(chunk);
      const result = JSON.parse(Buffer.concat(chunks));
      res.writeHead(204, { Connection: 'close' }).end(() => resolve(result));
    } catch { deny(); }
  });
  server.listen(port, '127.0.0.1');
  let timer;
  try {
    await once(server, 'listening');
    timer = setTimeout(() => reject(new Stop('未收到扩展回复，请在默认浏览器中加载并启用 B 站助手扩展。')), task === 'check' ? 12000 : 90000);
    open(origin + route, reject);
    return await promise;
  } catch (error) {
    if (error.code === 'EADDRINUSE') throw new Stop('本机连接端口正被占用，未打开浏览器。请勿并发获取。');
    throw error;
  } finally {
    clearTimeout(timer);
    server.close();
    server.closeAllConnections();
  }
}

module.exports = { browserTask, Stop };
