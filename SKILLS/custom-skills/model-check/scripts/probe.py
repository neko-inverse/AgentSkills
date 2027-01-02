"""Opt-in transport for the Windows loopback CLIProxyAPI workflow. No settings or key discovery."""
from datetime import datetime, timezone
from getpass import getpass, GetPassWarning
import http.client
import json
import os
from pathlib import Path
import subprocess
import sys
import warnings

from fingerprint import DIGEST, parse, require
from route import header_labels, label

MODES={'quick':3,'deep':9,'ability':6}
EFFORTS=('low','medium','high','xhigh','max')
# Fixed, independently gradable smoke tests. The answers never go on the wire.
TASKS=[
    ('条件筛选','记录格式为编号/金额/状态。A/71/已付，B/64/退款，C/45/已付，D/59/已付，E/32/待付，F/88/已付。只保留金额小于80且已付的记录，按金额降序，不要第一名，按顺序连接剩余编号，不加分隔符。','DC'),
    ('代码跟踪','按 Python 语义求最终 a，用英文逗号分隔所有元素，无空格、无方括号。\na=[2,5,3,7,4,6]\nfor i in range(1,len(a)):\n    a[i]=(a[i-1]*3+a[i])%11\na[1:5]=a[1:5][::-1]','2,8,5,3,0,8'),
    ('区间','资源忙碌时段为分钟半开区间 [3,11),[8,16),[18,21),[20,26),[29,31),[35,40),[37,43)。在 [0,45) 内，总共有多少分钟是空闲的？只写整数。','14'),
    ('约束推理','A、B、C、D、E 排一行，各用一次。A 在 C 左侧，B 紧挨在 D 左边，E 不在端点，且 C 和 D 不相邻。合法排列有多少种？只写整数。','5'),
    ('状态更新','队列从左到右为 P Q R S T U V。依次执行：头两个按原顺序移到尾部；反转当前第2至第5个（从1计）；删除当前倒数第三个；将末尾元素移到最前。无分隔符连接最终序列。','QRVUTP'),
    ('组合计数','从1到12中选4个不同整数，不计顺序。任意两个都不能相邻，且总和为偶数。只写方案数。','66')]


def owner(port):
    require(sys.platform=='win32' and type(port) is int and 1<=port<=65535,'主动检测只支持 Windows 本机 CLIProxyAPI')
    exe=Path(os.environ['SystemRoot'])/'System32/WindowsPowerShell/v1.0/powershell.exe'
    query=(f'Get-NetTCPConnection -State Listen -LocalPort {port} -ErrorAction Stop | '
           'Select-Object -ExpandProperty OwningProcess -Unique | ForEach-Object { '
           '$p=Get-Process -Id $_ -ErrorAction Stop; if ($p.ProcessName -ne "cli-proxy-api") {exit 1}; $p.Id }')
    pid=subprocess.check_output([str(exe),'-NoProfile','-NonInteractive','-Command',query],
                                timeout=15,stderr=subprocess.DEVNULL).strip()
    require(pid.isdigit(),'监听者不唯一或无法验证，未继续')
    return pid


def exchange(port,key,payload):
    # No proxy environment, redirect handling, SDK retries or persistent connections.
    conn=http.client.HTTPConnection('127.0.0.1',port,timeout=150)
    try:
        body=json.dumps(payload,ensure_ascii=False).encode('utf-8')
        conn.request('POST','/v1/messages',body=body,headers={'Content-Type':'application/json',
                     'anthropic-version':'2023-06-01','x-api-key':key})
        res=conn.getresponse()
        require(res.status==200,f'HTTP {res.status}；不跟随重定向，不重试')
        raw=res.read(2_000_001)
        require(len(raw)<=2_000_000,'响应过大')
        msg=json.loads(raw)
        require(isinstance(msg,dict) and msg.get('type')=='message' and msg.get('role')=='assistant','不是标准 Messages 回复')
        require(msg.get('stop_reason')=='end_turn','回答截断、拒绝或未正常结束')
        blocks=msg.get('content')
        require(isinstance(blocks,list) and all(isinstance(b,dict) and b.get('type') in ('text','thinking','redacted_thinking') for b in blocks),'未知内容或工具调用')
        text=' '.join(b['text'] for b in blocks if b['type']=='text').strip()
        require(text,'没有可见回答，整轮不计分')
        # Do not store raw headers, identifiers, free-form output or reasoning.
        reported=label(msg.get('model'))
        heads=header_labels(res.getheaders())
        require(len(heads)<=2,'模型头返回超过两个不同的标识，停止采样')
        require(key not in text and all(key not in h for h in [reported]+heads),'回答含认证信息，已丢弃')
        return text,reported,heads
    finally:
        conn.close()


def collect(config,detector,key,pid,plan=None):
    mode=config['mode']
    tests=(detector.questions[:MODES[mode]] if mode!='ability' else
           [(i,q+'\n只返回最终答案，不解释，不使用工具。') for i,(_,q,_) in enumerate(TASKS)])
    if plan:tests=plan.questions[:plan.count]
    records=plan.rows if plan else []
    for idx in (plan.indices if plan else range(len(tests))):
        n,prompt=tests[idx]
        i=idx+1
        require(owner(config['port'])==pid,'代理进程改变，已停止')
        payload={'model':config['alias'],'messages':[{'role':'user','content':prompt}],
                 'max_tokens':8192 if mode!='ability' else 4096,'stream':False,
                 'thinking':{'type':'adaptive'},'output_config':{'effort':config['effort']}}
        print(f'第 {i}/{len(tests)} 条：等待回答…',flush=True)
        text,reported,heads=exchange(config['port'],key,payload)
        row={'model':reported,'headers':heads}
        if mode=='ability':
            row['pass']=text==TASKS[n][2]
        else:
            row['numbers']=parse(text,n)
            require(all(r['numbers'][:64]!=row['numbers'][:64] for r in records),'疑似重复回答，停止采样')
        records.append(row)
        if plan:plan.capture()
    if plan:return plan.record()
    return {'schema':1,'bank':DIGEST,'utc':datetime.now(timezone.utc).isoformat(timespec='seconds'),
            'config':config,'samples':records}


def interactive(config,detector,plan=None):
    require(config['alias']!='my-astra-alias','请将示例别名 my-astra-alias 替换为实际请求 ID')
    require(sys.stdin.isatty() and sys.stdout.isatty() and sys.stdin is sys.__stdin__,'请在本机交互终端运行；不接受重定向密钥')
    pid=owner(config['port'])
    count=len(plan.indices) if plan else MODES[config['mode']]
    print(f"127.0.0.1:{config['port']} → /v1/messages | 请求 {config['alias']} | 预期 {config['expect']} | {config['effort']}")
    print(f"{config['mode']} 最多发 {count} 条独立请求，会消耗额度。脚本不重试；代理可能自行重试或换线路。")
    print('仅用于你获准测试的接口。只输入本机代理客户端密钥，不是管理密钥或上游账号令牌。空回车取消。')
    with warnings.catch_warnings():
        warnings.simplefilter('error',GetPassWarning)
        key=getpass('确认本次检测，输入本机 API Key（隐藏）：').strip()
    require(bool(key),'已取消，未发送请求')
    require(key.isascii() and key.isprintable() and len(key)<=1024,'本机密钥格式异常')
    return collect(config,detector,key,pid,plan)
