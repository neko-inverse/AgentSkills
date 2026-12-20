// 仅转交本次标记页的结果，后台还会核对标签页 ID。
if (location.hash === '#bili-video-capture') {
  chrome.runtime.onMessage.addListener((message, sender, answer) => answer(message.confirm === location.href));
  window.addEventListener('bili-video-ready', event => {
    if (typeof event.detail === 'string' && event.detail.length < 400000) {
      let result;
      try { result = JSON.parse(event.detail); } catch { result = { error: 'invalid' }; }
      chrome.runtime.sendMessage({ result }).catch(() => {});
    }
  }, { once: true });
}
