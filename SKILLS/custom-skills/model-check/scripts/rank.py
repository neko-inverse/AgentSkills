"""Model Check 3.0: local, label-blind scoring and conservative reporting."""
from functools import lru_cache
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess

from fingerprint import ROOT, CheckError, require, group, FOCUS, parse

ENGINE_ID='eb59c59556576a6f3348036b17225267063844cdc2217268f24989e738720561'
FOLDER=ROOT/'assets'/'engines'


@lru_cache(maxsize=1)
def engine():
    manifest=(FOLDER.parent/'engines.json').read_bytes()
    require(hashlib.sha256(manifest).hexdigest()==ENGINE_ID,'评分版本校验失败')
    for name,digest in json.loads(manifest).items():
        p=FOLDER/name
        require(p.resolve()==p and hashlib.sha256(p.read_bytes()).hexdigest()==digest,'评分模块或参考数据不匹配')
    binary=shutil.which('node.exe' if os.name=='nt' else 'node')
    require(binary and Path(binary).is_absolute() and Path.cwd() not in Path(binary).resolve().parents,
            '没有找到可信的 Node.js 22.13+，停止指纹采样')
    env={k:v for k,v in os.environ.items() if k.upper() in ('SYSTEMROOT','WINDIR','SYSTEMDRIVE')}
    command=[binary,'--permission','--allow-fs-read='+str(FOLDER),'--no-addons',
             '--disallow-code-generation-from-strings',str(FOLDER/'run.mjs')]
    return command,env


def invoke(packets):
    command,env=engine()
    try:
        run=subprocess.run(command,env=env,cwd=FOLDER,input=json.dumps(packets).encode(),
                           capture_output=True,timeout=30+3*len(packets),check=True)
        result=json.loads(run.stdout)
    except (subprocess.SubprocessError,ValueError,OSError):
        raise CheckError('本地双引擎不可用，请核对 Node.js 22.13+ 和完整技能目录') from None
    require(len(result)==len(packets),'本地评分缺项')
    return result


def packet(rows,questions):
    require(1<=len(rows)<=3 and len(questions)>=len(rows),'每轮只接受一至三条回答')
    return {'rows':[dict(n=q[0],numbers=r['numbers']) for r,q in zip(rows,questions)]}


def selftest(detector,verbose=False):
    jobs=[]
    for k in FOCUS:
        rows=[dict(numbers=parse(detector.controls[k][str(n)],n)) for n,_ in detector.questions[:3]]
        jobs.append(packet(rows,detector.questions))
    for k,r in zip(FOCUS,invoke(jobs)):
        family,exact,_=assess(r)
        require(r['top']==k and family==line(k) and exact==(None if k==FOCUS[1] else k),
                '公开对照未通过')
        if verbose:print('公开对照',k,'| 主排名',r['top'],'| 复核',r['trace']['accepted'],'| 支持',exact or family)
    if verbose:print('离线自检通过，仅验证引擎和固定公开样本。')


def canon(name):
    # The two banks use different punctuation for these Claude snapshot ids.
    if not name:return ''
    name=name.removesuffix('-20251001') if name=='claude-haiku-4-5-20251001' else name
    return re.sub(r'^(claude-(?:sonnet|haiku|opus)-\d+)-(\d+)$',r'\1.\2',name)


@lru_cache(maxsize=1)
def families():
    engine()
    return {m['id']:m['family_name'] for m in json.loads((FOLDER/'dubias.json').read_bytes())['models']}


def line(name):
    key=canon(name)
    if key.startswith('gpt-'):return group(key)
    return families().get(key,key)


def assess(r):
    """Never use the declared model or a route tag to select a winner."""
    top=r['top']
    if r['replay']:return None,None,'与参考或其他回答高度重复，疑似重放'
    if r['state']=='not_model':return None,None,'序列形态异常'
    if r['state']=='partial':return None,None,'未满三条，仅提供初步排序'
    if r['state']!='scored' or not top or not r.get('trace'):
        return None,None,'有效样本不足'
    family=line(top)
    trace=r['trace']
    second=canon(trace['accepted'])
    if len(r['single'])!=3 or len(r['omit'])!=3 or not all(line(x)==family for x in r['single']+r['omit']):
        return None,None,'单条或去一条后跨系列，可能存在波动或混合'
    if r['p'] is None or r['p']<.75:
        return None,None,'主排名未达到库内 0.75 参考线'
    if second and line(second)!=family:
        return None,None,'两套引擎指向不同系列'
    if top not in {canon(x) for x in r['labels']}:
        if family==top:return None,None,'复核库未覆盖此型号，无法交叉核对'
        return family,None,'复核库未覆盖主候选，不判具体版本'
    if not second:
        return None,None,'复核引擎拒绝归因'
    if top=='gpt-6-astra' or second=='gpt-6.1-sol':
        return None,None,'两库对 6 Astra 与 6.1 Sol 的标签口径不统一'
    if top!=second or any(x!=top for x in r['single']+r['omit']):
        return family,None,'同系列内版本不一致'
    return family,top,'双引擎与单条、去一条排名一致'


def display(results,expected='',incomplete=False,conflict=False,suite='classic'):
    decisions=[]
    if suite!='classic':
        print('实验题组未单独校准，仅比较行为倾向，不判具体版本。')
    if conflict:print('存在路由或标签差异，不能用行为排名消除矛盾。')
    for i,r in enumerate(results,1):
        family,exact,reason=assess(r)
        if exact and suite!='classic':
            exact=None
            reason='实验题组仅报告系列'
        decisions.append((family,exact))
        prefix=('短背景','长背景','短背景复核')[i-1] if suite=='context' else f'第 {i} 组'
        print(prefix,'| Dubias 前三', ' / '.join(r['rank'][:3]) or '无排名')
        if not r['replay'] and r['p'] is not None:
            print('  首位库内相对分',f"{r['p']:.5f}",'（只比较已收录型号，不是身份概率）')
        if r['rank']:
            names=dict.fromkeys([canon(expected),*FOCUS])
            print('  库内名次','，'.join(f'{k} #{r["rank"].index(k)+1}' for k in names if k in r['rank']))
        if r.get('single'):
            print('  单条首位',' / '.join(a or '拒判' for a in r['single']))
            print('  去一条后',' / '.join(a or '拒判' for a in r['omit']))
        t=r.get('trace')
        if t:
            print('  ModelTrace',t['accepted'] or '拒绝归因','| 复核库首位',t['top'])
        print('  判断',exact or family or '证据不足','|',reason)
    if incomplete or not decisions:
        print('尚未完成，不判整轮换模。')
        return
    if suite=='context':
        print('中间组加了固定背景。顺序、随机性或路由均可能影响结果，不能推断触发阈值。')
    fs={x[0] for x in decisions}
    versions={x[1] for x in decisions}
    if len(fs)>1 or None in fs:
        print('存在分歧或弱信号，不归为单一型号。')
        return
    f=decisions[0][0]
    v=decisions[0][1] if len(versions)==1 else None
    if expected and canon(expected) not in families():
        print('预期型号未单独收录，不能判换模。')
    elif v:
        print('样本行为较接近',v,'。')
        if expected and canon(expected)!=v and f==line(expected):
            print('相邻版本的行为有差异，不能仅据此判定降级。')
    else:
        print('样本仅支持系列',f,'，不能确认具体版本。')
    if expected and canon(expected) in families() and f!=line(expected):
        print('存在跨系列行为差异线索，需结合相同请求的服务端记录核实。')
    print('两套算法部分数据同源，不能证明真实身份、算力或过去的路由。')
