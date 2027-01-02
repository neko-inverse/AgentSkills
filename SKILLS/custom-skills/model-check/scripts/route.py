"""Read only the current session's main assistant metadata. Never open client/proxy settings."""
from collections import Counter
import json
import os
from pathlib import Path
import re
from urllib.parse import urlsplit


def label(value):
    if not isinstance(value,str) or len(value)>85: return '?'
    if not re.fullmatch(r'[a-zA-Z0-9][a-zA-Z0-9._:+-]*(?:\[1m\])?',value): return '?'
    if re.match(r'(?i)(sk-|eyJ|gh[pousr]_|bearer|api[-_]key|token|secret)',value): return '?'
    return value


def header_labels(headers):
    # HTTP can repeat a header or combine its values with commas.
    if isinstance(headers,dict): headers=headers.items()
    elif not isinstance(headers,list): return []
    names=set()
    for item in headers:
        if not isinstance(item,(tuple,list)) or len(item)!=2:continue
        key,value=item
        if not isinstance(key,str) or key.lower() not in ('openai-model','x-openai-model'):continue
        if isinstance(value,str): names.update(label(part.strip()) for part in value.split(','))
    return sorted(names-{'?'})


def summarize_session(path,sid):
    ids={}
    with path.open('r',encoding='utf-8-sig',errors='replace') as stream:
        for line in stream:
            if len(line)>8_000_000:continue
            try:e=json.loads(line)
            except (ValueError,RecursionError):continue
            if not isinstance(e,dict) or e.get('sessionId')!=sid or e.get('type')!='assistant' or e.get('isSidechain'):continue
            msg=e.get('message')
            if not isinstance(msg,dict) or not isinstance(msg.get('id'),str) or not msg['id']:continue
            target=label(e.get('requestedModel') or msg.get('requestedModel'))
            returned=label(msg.get('model'))
            if returned=='?' and target=='?':continue
            headers=set(header_labels(e.get('headers'))+header_labels(msg.get('headers')))
            old=ids.get(msg['id'])
            if old:
                headers.update(old[2]);target=old[0] if target=='?' else target;returned=old[1] if returned=='?' else returned
            ids[msg['id']]=(target,returned,tuple(sorted(headers)))
    latest=list(ids.values())[-20:]
    if not latest:return ['当前主会话没有可用的模型记录。']
    result=[f'当前主会话最近 {len(latest)} 条不同消息（不是请求次数）／请求 → 响应标签：']
    for (a,b,h),n in Counter(latest).most_common():
        result.append(f'  {a} → {b} × {n}；模型头：{", ".join(h) or "未记录"}')
    a,b,_=latest[-1]
    result.append(f'最新：{a} → {b}。不同可能是代理别名；相同也不证明实际路由。')
    return result


def status():
    if 'CODEX_THREAD_ID' in os.environ:
        from codex_session import show
        return show()
    sid=os.environ.get('CLAUDE_CODE_SESSION_ID','')
    try:
        u=urlsplit(os.environ.get('ANTHROPIC_BASE_URL',''))
        if u.hostname in ('localhost','127.0.0.1','::1') and u.port:
            print(f'当前进程配置了回环入口，端口 {u.port}。不表示已核实上游。')
        elif u.hostname:print('当前入口不是已识别的本机回环，不能按本机模式代测。')
        else:print('当前进程没有提供入口地址。')
    except ValueError:print('无法核对入口地址。')
    if not re.fullmatch(r'(?:local_)?[0-9a-fA-F]{8}(?:-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12}',sid):
        print('当前会话 ID 不可用；不猜测其他会话。');return
    root=Path(os.environ.get('CLAUDE_CONFIG_DIR') or Path.home()/'.claude')
    if not root.is_absolute() or str(root).startswith(('\\\\','//')):
        print('不是本地配置目录，已跳过。');return
    projects=root/'projects'
    slug=re.sub('[^A-Za-z0-9]','-',str(Path.cwd()))
    path=projects/slug/(sid+'.jsonl')
    if not slug or not path.is_file() or path.resolve()!=projects.resolve()/slug/(sid+'.jsonl'):
        print('当前目录未精确匹配会话记录；未扫描其他项目。');return
    for line in summarize_session(path,sid):print(line)
