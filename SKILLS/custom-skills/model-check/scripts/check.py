"""模型核验。默认只读；只在明确选择 quick、deep、ability 后请求本机代理。"""
import argparse
from collections import Counter
from datetime import datetime, timezone
import json
from pathlib import Path
import subprocess
import sys

sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from fingerprint import CheckError, Detector, DIGEST, parse, require, summarize, validate
from probe import EFFORTS, MODES, TASKS, interactive
from route import label, status

HISTORY=Path.home()/'.model-check'/'history'


def config_ok(config):
    require(type(config) is dict and set(config)=={'mode','port','alias','expect','effort'},'采样条件不完整')
    require(config['mode'] in MODES and config['effort'] in EFFORTS,'模式或推理设置无法识别')
    require(type(config['port']) is int and 1<=config['port']<=65535,'端口无效')
    for key in ('alias','expect'):
        require(label(config[key])!='?', '模型名必须是简短的模型 ID，不能是 URL 或凭据')


def check_record(record,detector):
    require(isinstance(record,dict) and set(record)=={'schema','utc','config','samples','bank'},'结果格式错误')
    require(record['schema']==1 and record['bank']==DIGEST,'方法或参考库版本不同，不可直接比较')
    stamp=datetime.fromisoformat(record['utc'])
    require(stamp.tzinfo==timezone.utc and stamp.isoformat(timespec='seconds')==record['utc'],
            '记录时间不是标准 UTC 秒级时间')
    config_ok(record['config'])
    mode=record['config']['mode'];rows=record['samples']
    require(type(rows) is list and len(rows)==MODES[mode],'采样不完整')
    for i,row in enumerate(rows):
        expected={'model','headers','pass' if mode=='ability' else 'numbers'}
        require(isinstance(row,dict) and set(row)==expected and label(row['model'])==row['model'],'样本字段不合法')
        require(type(row['headers']) is list and len(row['headers'])<=2 and all(label(h)==h for h in row['headers']),'模型头格式异常')
        if mode=='ability':require(type(row['pass']) is bool,'题测成绩格式错误')
        else:validate(row['numbers'],detector.questions[i][0])
    if mode!='ability':
        require(len({tuple(r['numbers'][:64]) for r in rows})==len(rows),'存在重复前缀，样本不独立')


def local_file(path):
    require(not str(path).startswith(('//','\\\\')) and path.is_file() and not path.is_symlink() and path.stat().st_size<=500_000,'需要单个小型本地结果文件')
    return path.read_text(encoding='utf-8-sig')


def load(path,detector,expected=None):
    text=local_file(path)
    if path.suffix.lower()=='.jsonl':
        lines=[json.loads(line) for line in text.splitlines() if line.strip()]
        require(len(lines)==6,'旧版日志缺项或混入多轮')
        rows=[]
        for i,(n,_) in enumerate(detector.questions[:3],1):
            a,r=lines[2*i-2:2*i]
            require(a=={'attempt':i,'expected':n} and set(r)=={'sample','model','numbers'} and r['sample']==i,'旧版题序或题长不符')
            validate(r['numbers'],n)
            rows.append({'model':label(r['model']),'headers':[],'numbers':r['numbers']})
        require(not expected or label(expected)!='?','无效预期型号')
        return {'samples':rows,'config':{'mode':'quick','expect':expected or ''},'legacy':True}
    record=json.loads(text)
    check_record(record,detector)
    require(not expected or expected==record['config']['expect'],'预期型号与当时记录不一致')
    return record


def save(record):
    require(not HISTORY.parent.is_symlink() and not HISTORY.is_symlink(),'拒绝写入链接目录')
    HISTORY.mkdir(mode=0o700,parents=True,exist_ok=True)
    name=datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%S-%fZ.json')
    with (HISTORY/name).open('x',encoding='utf8') as out:
        json.dump(record,out,ensure_ascii=False,separators=(',',':'))
    print('本机已保存：~/.model-check/history/'+name)


def evaluate(record,detector):
    config=record['config'];rows=record['samples'];expected=config['expect']
    if config['mode']=='ability':return tuple(row['pass'] for row in rows)
    return [detector.analyze([r['numbers'] for r in rows[i:i+3]],i//3,expected) for i in range(0,len(rows),3)]


def report(record,detector):
    config=record['config'];rows=record['samples'];expected=config['expect']
    results=evaluate(record,detector)
    reported=Counter(r['model'] for r in rows)
    mismatch=bool(expected) and any(r['model'] not in (expected,'?') or any(h!=expected for h in r['headers']) for r in rows)
    all_labels=({h for r in rows for h in r['headers']} | set(reported))-{'?'}
    conflict=mismatch or len(all_labels)>1
    if conflict:
        print('先核对标识：预期、响应标签或模型头存在差异。别名和转发改写也能造成差异，指纹不能消除矛盾。')
    ability=config['mode']=='ability'
    if ability:
        print(f'题测：严格通过 {sum(results)}/{len(results)}。只反映这套题，不能证明模型或推理预算。')
    else:
        print(summarize(results,expected))
    if record.get('legacy'):
        print('旧版三题回放；日志没有记录请求别名、实际推理强度、响应头或日期。')
        print('用户指定的预期上游：'+(expected or '未指定'))
    else:
        print(f"{record['utc']} | {config['mode']} | 127.0.0.1:{config['port']} | 请求 {config['alias']} | 预期 {expected} | 请求强度 {config['effort']}")
    print('响应标签：'+'，'.join(f'{k} × {n}' for k,n in reported.items()))
    print('逐条模型头：'+' / '.join(','.join(r['headers']) or '缺失' for r in rows))
    if conflict or len(reported)>1:
        print('逐条响应标签：'+' / '.join(r['model'] for r in rows))
    if ability:
        print('；'.join(t[0]+(' ✓' if ok else ' 未通过') for t,ok in zip(TASKS,results)))
        return
    print(f'参考：{detector.built[:10]} · {len(detector.models)} 个标签 · 自建频率相似度，不是概率。')
    for i,r in enumerate(results,1):
        print(f"第 {i} 轮，{r['count']} 个数；"+'；'.join(f'{pos}. {k} {score:.4f}' for k,(pos,score) in r['ranking'].items()))
        print('单条首位：'+' / '.join(r['single'])+'；5.6 Luna 单条名次：'+'/'.join(map(str,r['luna_ranks'])))
        print('依次去掉一条后的首位：'+' / '.join(r['omit'])+'；等权平方根复核：'+r['sqrt'])
        if r['below']:print('首位分数低于该型号内部参考线，不能按首位认定版本。')
        if r['reasons']:print('；'.join(r['reasons']))
    print('只描述这些探针，不追溯原对话，不判断算力、计费或整体能力。')


def history(detector):
    require(not HISTORY.parent.is_symlink() and not HISTORY.is_symlink(),'拒绝读取链接目录')
    files=sorted(HISTORY.glob('????????-??????-??????Z.json'),reverse=True)[:100]
    groups={};skipped=0
    for f in files:
        try:
            r=load(f,detector);c=r['config'];key=(c['port'],c['alias'],c['expect'],c['effort'],c['mode'])
            values=evaluate(r,detector)
            groups.setdefault(key,[]).append((r['utc'],values))
        except (TypeError,ValueError,KeyError,IndexError,OSError,RecursionError):skipped+=1
    print('最近最多 100 条本机保存的记录；格式或版本不符跳过',skipped,'条。相同入口未必是同一上游账号。')
    if not groups: print('没有可比较记录。未保存的测试不会自动进入历史。')
    for key,runs in groups.items():
        print(' / '.join(map(str,key)),f'，共 {len(runs)} 次，显示最近 5 次：')
        for date,values in runs[:5]:
            if key[-1]=='ability':info=f'{sum(values)}/6 '+''.join('✓' if b else '×' for b in values)
            else:info=' | '.join((s['line'] or '不确定')+'（首位 '+s['first']+'）' for s in values)
            print(' ',date,info)
        if len(runs)>1 and key[-1]=='ability':
            new,old=runs[0][1],runs[1][1]
            print('较上次由对变错：'+('、'.join(t[0] for t,x,y in zip(TASKS,old,new) if x and not y) or '无')+'；由错变对：'+('、'.join(t[0] for t,x,y in zip(TASKS,old,new) if y and not x) or '无'))
        elif len(runs)>1:
            recent=[tuple(s['line'] for s in x) for _,x in runs[:2]]
            if any(None in row for row in recent):print('最近两次中有不确定轮次，不判漂移。')
            elif recent[0]!=recent[1]:print('和上次相比出现系列变化线索；排查代理轮换、配置和采样波动。')
            else:print('最近两次系列判断一致，不证明身份相同。')


def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest='mode');sub.add_parser('status');sub.add_parser('history');sub.add_parser('selftest')
    replay=sub.add_parser('replay');replay.add_argument('file',type=Path);replay.add_argument('--expect')
    for mode,limit in MODES.items():
        cmd=sub.add_parser(mode,help=f'交互确认，最多 {limit} 条本机代理请求')
        cmd.add_argument('--alias',required=True);cmd.add_argument('--expect',required=True)
        cmd.add_argument('--effort',required=True,choices=EFFORTS);cmd.add_argument('--port',type=int,default=8317)
        cmd.add_argument('--save',action='store_true',help='另存本机历史；默认不保存')
    args=p.parse_args()
    if args.mode in (None,'status'):
        print('只读检查，不发测试请求。');status();return
    d=Detector()
    if args.mode=='selftest':
        for k,control in d.controls.items():
            result=d.analyze([parse(control[str(n)],n) for n,_ in d.questions[:3]])
            require(result['first']==k,'公开对照未通过')
            print('公开对照：',k,'→',result['first'])
        print('离线自检通过，不是你的模型测量结果。');return
    if args.mode=='history':history(d);return
    if args.mode=='replay':report(load(args.file,d,args.expect),d);return
    config={k:getattr(args,k) for k in ('mode','alias','expect','effort','port')}
    config_ok(config)
    if args.save:print('将把模型标签、条件、数字样本或题测对错另存本机历史。')
    record=interactive(config,d)
    check_record(record,d)
    report(record,d)
    if args.save:save(record)


if __name__=='__main__':
    try:main()
    except (KeyboardInterrupt,EOFError):print('已取消，不重发。');sys.exit(130)
    except Exception as exc:
        # Never echo a response, authentication header, transcript or traceback.
        safe = str(exc) if isinstance(exc,CheckError) else type(exc).__name__
        if isinstance(exc,json.JSONDecodeError):safe='没有收到有效 JSON，或结果文件格式不对'
        if isinstance(exc,subprocess.SubprocessError):safe='无法核实监听进程，请确认本机 CLIProxyAPI 及端口'
        extra='不自动重试；若已发送，仍可能计费。' if sys.argv[1:2] and sys.argv[1] in MODES else '离线检查不会发起模型请求。'
        print('停止：'+safe+'。'+extra,file=sys.stderr)
        sys.exit(2)
