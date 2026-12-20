// 只在助手打开的标记页等待播放器自己的清单，不额外请求接口。
(() => {
  if (location.hash !== '#bili-video-capture') return;
  const original = XMLHttpRequest.prototype.open;
  let play, cid, finished = false;
  function restore() {
    if (XMLHttpRequest.prototype.open === observe) XMLHttpRequest.prototype.open = original;
  }
  function send(result) {
    if (finished) return;
    finished = true;
    restore();
    clearInterval(poll);
    clearTimeout(deadline);
    window.dispatchEvent(new CustomEvent('bili-video-ready', { detail: JSON.stringify(result) }));
  }
  function observe(method, address, ...args) {
    const result = original.call(this, method, address, ...args);
    const url = new URL(address, location.href);
    if (method === 'GET' && url.origin === 'https://api.bilibili.com' && /^\/x\/player\/(wbi\/)?playurl$/.test(url.pathname)) {
      restore();
      cid = url.searchParams.get('cid');
      this.addEventListener('loadend', () => {
        if (this.status !== 200) return send({ error: 'blocked' });
        try {
          play = this.responseType === 'json' ? this.response : JSON.parse(this.responseText);
          if (play?.code !== 0) send({ error: 'blocked' });
        } catch { send({ error: 'blocked' }); }
      }, { once: true });
    }
    return result;
  }
  XMLHttpRequest.prototype.open = observe;
  const tracks = entries => (entries || []).map(t => ({
    baseUrl: t.baseUrl || t.base_url, backupUrl: t.backupUrl || t.backup_url,
    codecs: t.codecs, height: t.height, bandwidth: t.bandwidth,
  }));
  function ready() {
    const s = window.__INITIAL_STATE__, item = s?.videoData;
    if (!play && window.__playinfo__?.data?.dash) {
      play = window.__playinfo__;
      cid = s?.cid;
      restore();
    }
    if (!item || !play) return;
    const data = play.data;
    if (play.code !== 0 || !data?.dash || data.is_preview || data.isPreview || data.has_paid === false ||
        item.is_upower_exclusive || item.rights?.pay || item.rights?.ugc_pay || item.rights?.is_cooperation_pay) {
      return send({ error: 'restricted' });
    }
    // 只作本页登录判断，不传出用户 ID、账号资料或请求头。
    const loggedIn = Number(window.player?.getUserInfo?.()?.mid) > 0;
    if (!loggedIn) return;
    const page = item.pages?.find(p => String(p.cid) === String(cid));
    if (!page) return send({ error: 'invalid' });
    send({ loggedIn, cid, bvid: item.bvid, aid: item.aid,
      page: { cid: page.cid, page: page.page, duration: page.duration },
      timelength: data.timelength, dash: { video: tracks(data.dash.video), audio: tracks(data.dash.audio) } });
  }
  const poll = setInterval(ready, 150);
  const deadline = setTimeout(() => send({ error: play ? 'login' : 'timeout' }), 20000);
})();
