"""Read only the current Codex thread and turn. Never select by mtime."""
from collections import Counter
from contextlib import closing
import json
import os
from pathlib import Path
import re
import sqlite3

from fingerprint import require
from route import label

UUID = re.compile(r'[0-9a-fA-F]{8}(?:-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12}')


def logged_route(root, sid, turn):
    # Codex 0.180.0: diagnostic spans contain the *requested* model.
    # Only the specific server message carries a reported name.
    path = root/'logs_2.sqlite'
    auth, wire, server, changes = set(), set(), set(), set()
    if not path.is_file() or path.resolve() != path:
        return auth, wire, server, changes
    pattern = re.compile(r'\b(?:turn\.id|turn_id)="?'+re.escape(turn)+r'(?=["\s},:]|$)')
    try:
        with closing(sqlite3.connect(path.as_uri()+'?mode=ro', uri=True, timeout=1)) as db:
            sql = """SELECT target,feedback_log_body FROM logs WHERE thread_id=?
                     AND target IN ('feedback_tags','codex_core::session','codex_core::client')
                     AND instr(feedback_log_body,?)>0"""
            for target, body in db.execute(sql, (sid, turn)):
                if not pattern.search(body):
                    continue
                if target == 'codex_core::session':
                    m = re.search(r'\bserver reported model (\S+) (?:\(matches requested model\)|while requested model was (\S+))\s*$',body)
                    if m and label(m[1]) != '?':
                        server.add(label(m[1]))
                        if m[2]:
                            changes.add((label(m[2]),label(m[1])))
                elif 'wire_api=responses' in body or 'wire_api="responses"' in body:
                    for value in re.findall(r'\bauth_mode="?([A-Za-z]+)\b',body):
                        auth.add(value if value in ('Chatgpt','ApiKey','ChatgptAuthTokens') else 'other')
                    for value in re.findall(r'\btransport="?([a-z_]+)\b',body):
                        wire.add(value if value in ('responses_websocket','responses_http','responses_sse') else 'other')
    except sqlite3.Error:
        return set(), set(), set(), set()
    return auth, wire, server, changes


def current():
    sid = os.environ.get('CODEX_THREAD_ID','')
    require(UUID.fullmatch(sid), '缺少合法的当前 Codex 线程 ID，不选择其他会话')
    home = Path(os.environ.get('CODEX_HOME') or Path.home()/'.codex')
    require(home.is_absolute() and not str(home).startswith(('//','\\\\')), '需要本地 Codex 目录')
    home = home.resolve()
    sessions = home/'sessions'
    require(sessions.resolve()==sessions, '不跟随会话目录链接')
    paths = list(sessions.glob('????/??/??/rollout-*-'+sid+'.jsonl'))
    require(len(paths)==1 and paths[0].resolve()==paths[0] and paths[0].is_file(),
            '当前线程未匹配唯一的本地记录，未读取其他会话')
    meta, ctx, settings, started = {}, {}, {}, None
    usage, changes = {}, set()
    completed = False
    with paths[0].open(encoding='utf-8-sig',errors='replace') as stream:
        for line in stream:
            if len(line)>8_000_000:
                continue
            try:
                obj = json.loads(line)
            except (ValueError,RecursionError):
                continue
            if not isinstance(obj,dict) or not isinstance(obj.get('payload'),dict):
                continue
            kind, item = obj.get('type'),obj['payload']
            tag = item.get('type') if kind=='event_msg' else None
            if kind=='session_meta':
                require(item.get('id')==sid,'会话标识不匹配')
                meta = item
            elif tag=='thread_settings_applied' and item.get('thread_id')==sid:
                settings = item.get('thread_settings') or {}
            elif tag=='task_started':
                started = item.get('turn_id')
                ctx = {}
            elif kind=='turn_context':
                if item.get('turn_id')!=ctx.get('turn_id'):
                    usage.clear()
                    changes.clear()
                    completed = False
                ctx = item
            elif not ctx or item.get('turn_id',ctx.get('turn_id'))!=ctx.get('turn_id'):
                continue
            elif tag in ('task_complete','turn_aborted'):
                completed = True
            elif tag=='model_reroute':
                changes.add((label(item.get('from_model')),label(item.get('to_model'))))
            elif (kind=='token_usage_record' and item.get('thread_id')==sid
                  and item.get('turn_id')==ctx['turn_id'] and item.get('response_id')):
                usage[item['response_id']] = label(item.get('model'))
    turn = ctx.get('turn_id','')
    require(meta and UUID.fullmatch(turn) and (not started or started==turn),
            '本轮上下文尚未就绪，不沿用以前的请求')
    require(Path(ctx.get('cwd') or meta.get('cwd') or '').resolve()==Path.cwd().resolve(),
            '工作目录与当前会话不一致')
    auth, wire, server, transitions = logged_route(home,sid,turn)
    return dict(home=home, sid=sid, turn=turn, complete=completed, model=label(ctx.get('model')),
                provider=label(settings.get('model_provider_id') or meta.get('model_provider')),
                effort=label(ctx.get('effort')), tier=label(ctx.get('service_tier') or settings.get('service_tier') or 'default'),
                host='Mira → Codex' if meta.get('originator')=='mirasim' else 'Codex',
                usage=Counter(usage.values()),auth=auth,wire=wire,server=server,changes=transitions|changes)


def show():
    r = current()
    print(f"{r['host']} | {r['provider']} | 本轮请求 {r['model']} | 强度 {r['effort']} | 服务层 {r['tier']}")
    auth = {'Chatgpt':'ChatGPT','ChatgptAuthTokens':'ChatGPT 外部登录','ApiKey':'API Key'}
    print('认证方式', ', '.join(auth.get(a,a) for a in sorted(r['auth'])) or '未记录',
          '| 传输', ', '.join(sorted(r['wire'])) or '未记录')
    print('客户端用量标签', ', '.join(f'{k} × {v}' for k,v in r['usage'].items()) or '无',
          '（来自采样设置，不能确认上游）')
    if any(k!=r['model'] for k in r['usage']):
        print('注意，用量标签与本轮请求不一致。')
    print('服务端报告', ', '.join(sorted(r['server'])) or '未取得')
    for a,b in sorted(r['changes']):
        print('检测到转路由记录',a,'→',b)
    if not r['changes']:
        print('本轮可读记录未见明确转路由。实时通知可能不落盘，不能排除换模。')
    print('实际算力和能力变化未知。')
