"""Codex native probes. JSON-RPC over a private child process's stdio."""
from contextlib import contextmanager
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import queue
import re
import shutil
import subprocess
import tempfile
import threading
import time

from codex_session import current, logged_route, UUID
from fingerprint import CheckError, DIGEST, parse, require
from probe import EFFORTS, MODES, TASKS
from route import label


def error_kind(error):
    if not isinstance(error,dict):return '未分类'
    info=error.get('codexErrorInfo')
    if isinstance(info,dict):
        info=next(iter(info),None)
    allowed=('contextWindowExceeded','sessionBudgetExceeded','usageLimitExceeded','rateLimitExceeded',
             'serverOverloaded','modelNotFound','internalServerError','unauthorized','badRequest',
             'httpConnectionFailed','responseStreamConnectionFailed','responseStreamDisconnected',
             'responseTooManyFailedAttempts','inferenceHookDenied','sandboxError')
    if info in allowed:return info
    message=str(error.get('message','')).lower()
    for token,kind in (('rate limit','限流提示'),('timed out','超时提示'),
                       ('stream disconnected','流中断提示'),('stream closed','流关闭提示')):
        if token in message:return kind
    return '未分类'


def executable():
    # Windows npm shims are shell scripts. Start the installed binary directly.
    root = os.getenv('CODEX_MANAGED_PACKAGE_ROOT')
    if root and Path(root).is_absolute():
        paths = [p for p in (Path(root)/'node_modules/@openai').glob(
            'codex-*/vendor/*/bin/codex'+('.exe' if os.name=='nt' else '')) if p.is_file()]
        if len(paths)==1:
            return paths[0].resolve()
    binary = shutil.which('codex.exe' if os.name=='nt' else 'codex')
    require(binary and Path(binary).is_absolute() and Path.cwd() not in Path(binary).resolve().parents,
            '未找到已安装的原生 Codex 可执行文件')
    return Path(binary).resolve()


def target():
    r = current()
    require(not r['complete'] and r['provider']=='openai' and r['model']!='?' and r['effort'] in EFFORTS,
            '需要活动中的原生 OpenAI Codex 会话和确定的请求设置')
    require(r['wire']=={'responses_websocket'} and r['auth']=={'Chatgpt'},
            '无法核对本轮 ChatGPT WebSocket 入口，不切换服务或账号')
    require(r['tier'] in ('default','fast','flex'), '无法复现服务层')
    require(not any(os.environ.get(k) for k in ('OPENAI_BASE_URL','OPENAI_API_KEY','CODEX_API_KEY')),
            '存在可能改变原生入口的环境覆盖，停止')
    return r


class Client:
    def __init__(self, proc, folder):
        self.proc, self.folder = proc, folder
        self.q = queue.Queue()
        self.seq = 0
        self.sent = 0
        self.seen = set()
        self.version = None
        self.reader = threading.Thread(target=self.read,daemon=True)
        self.reader.start()

    def read(self):
        try:
            while True:
                line = self.proc.stdout.readline(2_000_001)
                if not line or len(line)>2_000_000:
                    break
                self.q.put(json.loads(line))
        except (ValueError,OSError):
            pass
        finally:
            self.q.put(None)

    def send(self, message):
        self.proc.stdin.write(json.dumps(message,ensure_ascii=False).encode('utf8')+b'\n')
        self.proc.stdin.flush()

    def next(self, deadline):
        require(time.monotonic()<deadline,'等待原生客户端超时')
        try:
            event = self.q.get(timeout=max(0,deadline-time.monotonic()))
        except queue.Empty:
            raise CheckError('等待原生客户端超时')
        require(isinstance(event,dict),'原生客户端流中断或格式异常')
        require(not ('id' in event and 'method' in event),'出现工具、授权或登录请求，已停止')
        return event

    def rpc(self, method, params, pending=None):
        self.seq += 1
        self.send({'method':method,'params':params,'id':self.seq})
        deadline = time.monotonic()+45
        while True:
            event = self.next(deadline)
            if event.get('id')==self.seq:
                if 'error' in event:
                    code = event['error'].get('code')
                    if type(code)!=int:
                        code = '?'
                    raise CheckError(f'原生客户端拒绝 {method}（{code}）')
                return event['result']
            if pending is not None:
                pending.append(event)

    def connect(self, r):
        result = self.rpc('initialize',{'clientInfo':{'name':'model-check','version':'3.0.0'},
                         'capabilities':{'experimentalApi':True,'explicitGatewayOauth':True}})
        require(Path(result['codexHome']).resolve()==r['home'],'原生客户端目录不一致')
        self.send({'method':'initialized','params':{}})
        account = self.rpc('account/read',{'refreshToken':False}).get('account') or {}
        require(account.get('type')=='chatgpt','未匹配当前 ChatGPT 登录类型，不启动登录')

    def start(self, r):
        params = dict(ephemeral=True, environments=[], isolatedDynamicTools=True,dynamicTools=[],
                      baseInstructions='Follow the prompt directly. Use no tools.',
                      developerInstructions='Return only the requested answer, without commentary.',
                      cwd=str(self.folder), model=r['model'],allowProviderModelFallback=False,
                      config={'model_reasoning_effort':r['effort']},sandbox='read-only',approvalPolicy='never')
        if r['tier']!='default':
            params['serviceTier']=r['tier']
        result = self.rpc('thread/start',params)
        thread = result['thread']
        require(result.get('isolatedDynamicTools') is True and thread.get('ephemeral') is True
                and not thread.get('turns') and not thread.get('environments'),
                '客户端没有确认临时隔离、空历史与禁用环境')
        require(result['modelProvider']==r['provider'] and result['model']==r['model']
                and result.get('reasoningEffort')==r['effort']
                and (result.get('serviceTier') or 'default')==r['tier'],
                '探针线程与当前请求的提供方、模型、服务层或强度不一致')
        sid = thread['id']
        require(UUID.fullmatch(sid) and sid not in self.seen and sid!=r['sid'],'探针线程重复')
        version = label(thread.get('cliVersion'))
        require(version!='?' and self.version in (None,version),'原生客户端版本无法核对')
        self.version = version
        self.seen.add(sid)
        return sid

    def ask(self, r, prompt):
        sid = self.start(r)
        params = dict(threadId=sid,model=r['model'],effort=r['effort'],environments=[],
                      input=[{'type':'text','text':prompt}])
        pending = []
        self.sent += 1
        turn = self.rpc('turn/start',params,pending)['turn']['id']
        require(UUID.fullmatch(turn),'原生轮次 ID 无效')
        state = Probe(sid,turn)
        deadline = time.monotonic()+210
        try:
            while not state.done:
                state.consume(pending.pop(0) if pending else self.next(deadline))
        except CheckError:
            print('该题未完成，不计入样本，不自动补发。',flush=True)
            raise
        evidence = state.evidence(self.folder,r['home'])
        print('  传输日志', '匹配' if evidence['verified'] else '不全',
              '| 服务端报告', ', '.join(evidence['reported']) or '未取得',flush=True)
        return state.answer(), evidence


class Probe:
    def __init__(self,sid,turn):
        self.sid,self.turn = sid,turn
        self.done = False
        self.answers = {}
        self.changes = set()

    def consume(self, event):
        name = event.get('method')
        p = event.get('params') or {}
        if name in ('modelProvider/authRecoveryStarted','modelProvider/authRecoveryCompleted'):
            raise CheckError('原生登录状态变化，停止')
        if p.get('threadId')!=self.sid:
            return
        if name=='turn/completed':
            turn = p['turn']
            if turn.get('id')!=self.turn:
                return
            require(turn['status']=='completed' and not turn.get('error'),
                    '探针未正常完成，'+error_kind(turn.get('error')))
            self.done = True
            return
        if p.get('turnId')!=self.turn:
            return
        if name=='model/rerouted':
            before,after = label(p.get('fromModel')),label(p.get('toModel'))
            self.changes.add((before,after))
            print('实时转路由',before,'→',after,flush=True)
        elif name=='error':
            kind=error_kind(p.get('error'))
            retry='客户端报告准备重试' if p.get('willRetry') else '未报告重试'
            raise CheckError(f'原生客户端错误 {kind}，{retry}，已停止')
        elif name=='item/completed':
            item = p['item']
            require(item['type'] in ('userMessage','reasoning','agentMessage'),'出现非文本步骤，已停止')
            if item['type']=='agentMessage' and item.get('phase') in (None,'final_answer'):
                self.answers[item['id']] = item['text'].strip()

    def answer(self):
        require(self.done and len(self.answers)==1 and all(self.answers.values()),'缺失或存在多条最终答案')
        return next(iter(self.answers.values()))

    def evidence(self,folder,home):
        # Wait for the local diagnostic writer only. Never repeat a model call.
        auth,wire,models = set(),set(),set()
        for delay in (0.15,0.45,0.8,1.6,2.5):
            time.sleep(delay)
            for root in (folder,home):
                a,w,m,c = logged_route(root,self.sid,self.turn)
                auth.update(a)
                wire.update(w)
                models.update(m)
                self.changes.update(c)
            if auth and wire:
                break
        require(auth<={'Chatgpt'} and wire<={'responses_websocket'},'探针传输或认证与本轮不一致')
        return {'reported':sorted(models),'routes':[list(c) for c in sorted(self.changes)],
                'verified':bool(auth and wire)}


@contextmanager
def client(r):
    binary = executable()
    with tempfile.TemporaryDirectory(prefix='.model-check-',dir=Path.cwd()) as temp:
        folder = Path(temp).resolve()
        process = subprocess.Popen([str(binary),'app-server','--stdio','--log-dir',str(folder)],
                                   cwd=folder,stdin=subprocess.PIPE,stdout=subprocess.PIPE,
                                   stderr=subprocess.DEVNULL)
        rpc = Client(process,folder)
        try:
            rpc.connect(r)
            yield rpc
        finally:
            process.stdin.close()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait(timeout=5)
            rpc.reader.join(timeout=2)
            process.stdout.close()
            print(f'原生客户端已提交 {rpc.sent} 道测试题。')


def preflight():
    r = target()
    with client(r) as rpc:
        rpc.start(r)
        print('预检通过，临时线程隔离已确认。',r['provider'],r['model'],r['effort'],r['tier'])


def collect(rpc,r,mode,expect,detector,plan=None):
    rows = plan.rows if plan else []
    if plan and plan.resume:rpc.version=plan.config['cli']
    count = MODES[mode]
    for i in (plan.indices if plan else range(count)):
        if mode=='ability':
            prompt = TASKS[i][1]+'\n只返回最终答案，不解释，不使用工具。'
        else:
            n,prompt = (plan.questions if plan else detector.questions)[i]
        print(f'{mode} {i+1}/{count}，独立临时线程',flush=True)
        answer,row = rpc.ask(r,prompt)
        if mode=='ability':
            row['pass'] = answer==TASKS[i][2]
            print('  严格判分',TASKS[i][0], '通过' if row['pass'] else '未通过',flush=True)
        else:
            print('  数字个数',len(re.findall(r'[0-9]+',answer)), '目标',n,flush=True)
            row['numbers'] = parse(answer,n)
            require(all(a['numbers'][:64]!=row['numbers'][:64] for a in rows),'样本前缀重复，停止')
        rows.append(row)
        if plan:plan.capture(rpc.version)
    if plan:return plan.record()
    config = dict(mode=mode,alias=r['model'],expect=expect,effort=r['effort'],
                  provider=r['provider'],tier=r['tier'],cli=rpc.version)
    return dict(schema=2,bank=DIGEST,config=config,samples=rows,
                utc=datetime.now(timezone.utc).isoformat(timespec='seconds'))
