const local = /^http:\/\/127\.0\.0\.1:49369\/bili-video-v2\/[0-9a-f]{48}$/;
const video = /^https:\/\/www\.bilibili\.com\/video\/(BV[0-9A-Za-z]{10}|av[1-9]\d{0,18})\/\?p=[1-9]\d{0,3}$/;
let job;

async function closeOwnedTab(id, expected) {
  try {
    // 不申请 tabs 权限；仅关闭仍运行对应助手脚本的原页面。
    if (await chrome.tabs.sendMessage(id, { confirm: expected }, { frameId: 0 })) await chrome.tabs.remove(id);
  } catch { /* 用户已关页 */ }
}

function finish(result) {
  const current = job;
  job = null;
  clearTimeout(current.timer);
  current.answer(result);
  if (current.id != null) closeOwnedTab(current.id, current.url);
}

chrome.tabs.onRemoved.addListener(id => {
  if (job && (job.id === id || job.owner === id)) finish({ error: 'closed' });
});

chrome.runtime.onMessage.addListener((message, sender, answer) => {
  if (sender.id !== chrome.runtime.id || sender.frameId !== 0 || !sender.tab || sender.tab.incognito) return;
  if (local.test(sender.url)) {
    if (message.done) {
      closeOwnedTab(sender.tab.id, sender.url);
      return;
    }
    if (message.task === 'check') return answer({ ready: true });
    if (!video.test(message.task)) return answer({ error: 'invalid' });
    if (job) return answer({ error: 'busy' });
    const current = job = { owner: sender.tab.id, answer, url: message.task + '#bili-video-capture' };
    current.timer = setTimeout(() => finish({ error: 'timeout' }), 24000);
    chrome.tabs.create({ url: current.url, active: false }).then(tab => {
      if (job === current) current.id = tab.id;
      else closeOwnedTab(tab.id, current.url);
    }).catch(() => { if (job === current) finish({ error: 'closed' }); });
    return true;
  }
  if (job && job.id === sender.tab.id && sender.url === job.url && message.result) {
    finish(message.result);
  }
});
