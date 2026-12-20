// 只连接本机一次性任务页；不接受网页消息或跨域重定向。
(async () => {
  if (location.origin !== 'http://127.0.0.1:49369' || !/^\/bili-video-v2\/[0-9a-f]{48}$/.test(location.pathname)) return;
  const task = document.querySelector('meta[name=bili-task]')?.content;
  if (!task || window !== top) return;
  chrome.runtime.onMessage.addListener((message, sender, answer) => answer(message.confirm === location.href));
  const status = document.querySelector('p');
  try {
    status.textContent = '本机助手已连接，请稍候…';
    // 本机其他进程也能占用相同端口，不能只靠网页路径就自动使用登录态。
    const approved = task === 'check' || window.confirm(`允许本机助手使用此浏览器打开指定视频，并向本机工具返回临时音视频地址吗？\n${task}\n如果不是你发起的任务，请取消。`);
    const result = approved ? await chrome.runtime.sendMessage({ task }) : { error: 'cancelled' };
    const response = await fetch(location.href, {
      method: 'POST', redirect: 'error', credentials: 'omit',
      headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(result),
    });
    if (!response.ok) throw new Error();
    status.textContent = result.error ? '本次任务已停止，请查看对话中的提示。' : '已连接本机工具，可以关闭此页。';
    chrome.runtime.sendMessage({ done: true }).catch(() => {});
  } catch {
    status.textContent = '本机连接已结束，请关闭此页。';
  }
})();
