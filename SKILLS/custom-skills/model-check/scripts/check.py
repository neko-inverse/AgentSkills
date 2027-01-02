"""Model Check 3.0。默认只读，主动测试必须明确选择原生 Codex 或本机代理。"""
import argparse
from contextlib import nullcontext
from collections import Counter
from datetime import datetime, timezone
import json
from pathlib import Path
import subprocess
import sys

sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from fingerprint import CheckError, Detector, DIGEST, parse, require, validate
import batch,rank
from probe import EFFORTS, MODES, TASKS, interactive
from route import label, status

HISTORY=Path.home()/'.model-check'/'history'


def config_ok(config,native=False):
    extra={'provider','tier','cli'} if native else {'port'}
    require(type(config) is dict and set(config)=={'mode','alias','expect','effort'}|extra,'采样条件不完整')
    require(config['mode'] in MODES and config['effort'] in EFFORTS,'模式或推理设置无法识别')
    if native:
        require(config['provider']=='openai' and config['tier'] in ('default','fast','flex')
                and label(config['cli'])!='?','原生入口信息不完整')
    else:
        require(type(config['port']) is int and 1<=config['port']<=65535,'端口无效')
    for key in ('alias','expect'):
        require(label(config[key])!='?', '模型名必须是简短的模型 ID，不能是 URL 或凭据')


def check_record(record,detector,partial=False):
    base={'schema','utc','config','samples','bank'}
    require(isinstance(record,dict) and set(record) in (base,base|{'suite','seed'}),'结果格式错误')
    require(type(record['schema']) is int and record['schema'] in (1,2) and record['bank']==DIGEST,
            '方法或参考库版本不同，不可直接比较')
    native=record['schema']==2
    stamp=datetime.fromisoformat(record['utc'])
    require(stamp.tzinfo==timezone.utc and stamp.isoformat(timespec='seconds')==record['utc'],
            '记录时间不是标准 UTC 秒级时间')
    config_ok(record['config'],native)
    mode=record['config']['mode'];rows=record['samples']
    require(type(rows) is list and (len(rows)==MODES[mode] or
            (partial and mode!='ability' and 1<=len(rows)<=MODES[mode])),'采样不完整')
    choice,seed=batch.suite(record)
    require(choice!='context' or mode=='deep','背景对照须使用九题')
    require(mode!='ability' or 'suite' not in record,'能力题不能指定指纹模板')
    qs=batch.questions(detector,choice,seed)
    for i,row in enumerate(rows):
        expected={'reported','routes','verified'} if native else {'model','headers'}
        expected.add('pass' if mode=='ability' else 'numbers')
        require(isinstance(row,dict) and set(row)==expected,'样本字段不合法')
        if native:
            require(type(row['verified']) is bool and type(row['routes']) is list and len(row['routes'])<=16
                    and all(type(pair) is list and len(pair)==2 and all(label(k)==k for k in pair)
                            for pair in row['routes']),'转路由记录异常')
            labels=row['reported']
        else:
            require(label(row['model'])==row['model'],'样本字段不合法')
            labels=row['headers']
        require(type(labels) is list and len(labels)<=(16 if native else 2)
                and all(label(h)==h for h in labels),'模型标识格式异常')
        if mode=='ability':require(type(row['pass']) is bool,'题测成绩格式错误')
        else:validate(row['numbers'],qs[i][0])
    if mode!='ability':
        require(len({tuple(r['numbers'][:64]) for r in rows})==len(rows),'存在重复前缀，样本不独立')


def local_file(path):
    require(not str(path).startswith(('//','\\\\')) and path.is_file() and not path.is_symlink() and path.stat().st_size<=500_000,'需要单个小型本地结果文件')
    return path.read_text(encoding='utf-8-sig')


def load(path,detector,expected=None):
    require(not str(path).startswith(('//',chr(92))),'只接受本地文件或断点目录')
    if path.is_dir():
        record=batch.checkpoint(path,detector,check_record)['record']
        require(not expected or expected==record['config']['expect'],'预期型号与当时记录不一致')
        return record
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
        require(len({tuple(r['numbers'][:64]) for r in rows})==3,'旧版样本重复')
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
    config=record['config'];rows=record['samples']
    if config['mode']=='ability':return tuple(row['pass'] for row in rows)
    return [dict(first=r['top'] or '无',line=rank.assess(r)[0]) for r in rank.invoke(batch.packets(record,detector))]


def native_route(config,rows):
    print(f"Codex {config['cli']} | openai | 请求 {config['alias']} | 预期 {config['expect']} | "
          f"{config['effort']} | 服务层 {config['tier']}")
    print(f"ChatGPT WebSocket 传输日志匹配 {sum(s['verified'] for s in rows)}/{len(rows)} 条。"
          "独立临时线程，无法追溯正在聊天的回复。")
    if not all(s['verified'] for s in rows):
        print('缺少部分传输日志，只能按客户端设置对照。')
    changes=[f"第 {i} 条 {a} → {b}" for i,s in enumerate(rows,1) for a,b in s['routes']]
    print('转路由记录', '，'.join(changes) or '未捕获，无法排除静默替换')
    print('逐条服务端报告', ' / '.join(','.join(s['reported']) or '缺失' for s in rows))
    if any(v!=config['expect'] for s in rows for v in s['reported']):
        print('注意，服务端报告与预期型号不一致。')


def report(record,detector):
    config=record['config'];rows=record['samples'];expected=config['expect']
    native=record.get('schema')==2
    if native:
        print(record['utc'],config['mode'])
        native_route(config,rows)
        conflict=any(s['routes'] or any(x!=expected for x in s['reported']) for s in rows)
    else:
        reported=Counter(r['model'] for r in rows)
        mismatch=bool(expected) and any(r['model'] not in (expected,'?') or any(h!=expected for h in r['headers']) for r in rows)
        all_labels=({h for r in rows for h in r['headers']} | set(reported))-{'?'}
        conflict=mismatch or len(all_labels)>1
        if conflict:
            print('先核对标识：预期、响应标签或模型头存在差异。别名和转发改写也能造成差异，指纹不能消除矛盾。')
    ability=config['mode']=='ability'
    if ability:
        results=evaluate(record,detector)
        print(f'题测：严格通过 {sum(results)}/{len(results)}。只反映这套题，不能证明模型或推理预算。')
    if record.get('legacy'):
        print('旧版三题回放；日志没有记录请求别名、实际推理强度、响应头或日期。')
        print('用户指定的预期上游：'+(expected or '未指定'))
    elif not native:
        print(f"{record['utc']} | {config['mode']} | 127.0.0.1:{config['port']} | 请求 {config['alias']} | 预期 {expected} | 请求强度 {config['effort']}")
    if not native:
        print('响应标签：'+'，'.join(f'{k} × {n}' for k,n in reported.items()))
        print('逐条模型头：'+' / '.join(','.join(r['headers']) or '缺失' for r in rows))
        if conflict or len(reported)>1:
            print('逐条响应标签：'+' / '.join(r['model'] for r in rows))
    if ability:
        print('；'.join(t[0]+(' ✓' if ok else ' 未通过') for t,ok in zip(TASKS,results)))
        return
    choice,seed=batch.suite(record)
    print('Model Check 3.0 |',choice,'种子',seed,'|',len(rows),'条',sum(len(r['numbers']) for r in rows),'个数')
    rank.display(rank.invoke(batch.packets(record,detector)),expected,
                 incomplete=len(rows)!=MODES[config['mode']],conflict=conflict,suite=choice)


def history(detector):
    require(not HISTORY.parent.is_symlink() and not HISTORY.is_symlink(),'拒绝读取链接目录')
    files=sorted(HISTORY.glob('????????-??????-??????Z.json'),reverse=True)[:100]
    groups={};skipped=0
    for f in files:
        try:
            r=load(f,detector);c=r['config']
            if r['schema']==2:
                entry=('Codex',c['cli'],c['provider'],c['tier'],
                       'WS已核对' if all(s['verified'] for s in r['samples']) else '传输未核全')
            else:entry=('代理',c['port'])
            key=entry+(c['alias'],c['expect'],c['effort'],*batch.suite(r),c['mode'])
            warnings=[]
            for i,s in enumerate(r['samples'],1):
                for a,b in s.get('routes',[]):warnings.append(f'第{i}条 {a} → {b}')
                names=s['reported'] if r['schema']==2 else [s['model']]+s['headers']
                if any(k not in (c['expect'],'?') for k in names):
                    warnings.append(f'第{i}条标识有差异')
            groups.setdefault(key,[]).append((r['utc'],r,'，'.join(warnings)))
        except (TypeError,ValueError,KeyError,IndexError,OSError,RecursionError):skipped+=1
    print('最近最多 100 条本机保存的记录；格式或版本不符跳过',skipped,'条。相同入口未必是同一上游账号。')
    if not groups: print('没有可比较记录。未保存的测试不会自动进入历史。')
    jobs=[j for runs in groups.values() for _,r,_ in runs[:5] if r['config']['mode']!='ability'
          for j in batch.packets(r,detector)]
    scores=iter(rank.invoke(jobs) if jobs else [])
    for key,runs in groups.items():
        print(' / '.join(map(str,key)),f'，共 {len(runs)} 次，显示最近 5 次：')
        recent_runs=[]
        for date,r,warn in runs[:5]:
            if key[-1]=='ability':values=evaluate(r,detector)
            else:
                values=[]
                for i in range(0,len(r['samples']),3):
                    result=next(scores)
                    family,exact,_=rank.assess(result)
                    values.append(dict(line=family,first=result['top'] or '无'))
            recent_runs.append((date,values,warn))
        runs=recent_runs
        for date,values,warn in runs:
            if key[-1]=='ability':info=f'{sum(values)}/6 '+''.join('✓' if b else '×' for b in values)
            else:info=' | '.join((s['line'] or '不确定')+'（首位 '+s['first']+'）' for s in values)
            print(' ',date,info,warn)
        if len(runs)==1:print('仅有一次记录，不能判断能力或系列变化。')
        if len(runs)>1 and key[-1]=='ability':
            new,old=runs[0][1],runs[1][1]
            print('较上次由对变错：'+('、'.join(t[0] for t,x,y in zip(TASKS,old,new) if x and not y) or '无')+'；由错变对：'+('、'.join(t[0] for t,x,y in zip(TASKS,old,new) if y and not x) or '无'))
        elif len(runs)>1:
            recent=[tuple(s['line'] for s in x) for _,x in runs[:2]]
            if any(None in row for row in recent):print('最近两次中有不确定轮次，不判漂移。')
            elif recent[0]!=recent[1]:print('和上次相比出现系列变化线索；排查代理轮换、配置和采样波动。')
            else:print('最近两次系列判断一致，不证明身份相同。')


def run_native(args,detector):
    from native import target,client,collect
    require(args.confirm and label(args.expect)!='?', '原生测试需要 --confirm 及有效的 --expect 预期上游')
    opts=vars(args)
    if args.test=='audit':
        require(not opts.get('resume') and opts.get('budget') is None,
                'audit 固定为 6+3 题，续测或限制指纹题数请单独使用 native quick')
    if args.test=='ability':
        require(all(opts.get(k) is None for k in ('checkpoint','resume','budget','suite','seed')),
                '能力题不支持指纹选项')
    r=target()
    modes=('ability','quick') if args.test=='audit' else (args.test,)
    plan=None
    if modes[-1]!='ability':
        config=dict(mode=modes[-1],alias=r['model'],expect=args.expect,effort=r['effort'],
                    provider=r['provider'],tier=r['tier'])
        plan=batch.Plan(args,detector,config,check_record)
    limit=(6 if 'ability' in modes else 0)+(len(plan.indices) if plan else 0)
    print(f"Codex 原生 {r['model']} {r['effort']}，最多 {limit} 道独立测试题，会消耗额度。",flush=True)
    with (plan.active() if plan else nullcontext()),client(r) as rpc:
        for mode in modes:
            record=collect(rpc,r,mode,args.expect,detector,plan if mode!='ability' else None)
            check_record(record,detector,partial=True)
            report(record,detector)
            if args.save and len(record['samples'])==MODES[mode]:save(record)


def fingerprint_options(cmd):
    cmd.add_argument('--suite',choices=batch.SUITES)
    cmd.add_argument('--seed',type=int,help='多语种题组种子')
    cmd.add_argument('--budget',type=int,help='本次新增题数上限，续测必填')
    dest=cmd.add_mutually_exclusive_group()
    dest.add_argument('--checkpoint',type=Path,help='同意逐题保存至此新建本地目录')
    dest.add_argument('--resume',type=Path,help='从同条件断点接着测，限一小时内')


def manual(args,d):
    require(args.suite=='classic' or args.seed is not None,'多语种手动题须指定种子')
    qs=batch.questions(d,args.suite,args.seed if args.seed is not None else 0)[:3]
    if args.mode=='prompts':
        for i,(n,q) in enumerate(qs,1):print(f'第 {i} 题（单独新会话）\n{q}\n')
        return
    require(1<=len(args.files)<=3,'按顺序提供一至三份纯数字答案')
    require(not args.expect or label(args.expect)!='?','预期型号无效')
    rows=[{'numbers':parse(local_file(p),n)} for p,(n,_) in zip(args.files,qs)]
    require(len({tuple(r['numbers'][:64]) for r in rows})==len(rows),'样本重复')
    print('手动导入，未核验回答来源、题目和传输。')
    rank.display(rank.invoke([rank.packet(rows,qs)]),args.expect,incomplete=len(rows)<3,suite=args.suite)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest='mode');sub.add_parser('status');sub.add_parser('history');sub.add_parser('selftest')
    sub.add_parser('preflight',help='核实 Codex 原生临时线程，不发题')
    native=sub.add_parser('native',help='当前 Codex 线路，audit 为 6 道能力题加 3 道指纹题')
    native.add_argument('test',choices=[*MODES,'audit'])
    native.add_argument('--expect',required=True)
    native.add_argument('--confirm',action='store_true',help='已获准使用当前线路额度')
    native.add_argument('--save',action='store_true')
    fingerprint_options(native)
    for task in ('manual','prompts'):
        cmd=sub.add_parser(task,help='离线列题或按序导入独立数字回答')
        cmd.add_argument('--suite',choices=['classic','multi'],default='classic')
        cmd.add_argument('--seed',type=int)
        if task=='manual':
            cmd.add_argument('files',type=Path,nargs='+')
            cmd.add_argument('--expect',default='')
    replay=sub.add_parser('replay');replay.add_argument('file',type=Path);replay.add_argument('--expect')
    for mode,limit in MODES.items():
        cmd=sub.add_parser(mode,help=f'交互确认，最多 {limit} 条本机代理请求')
        if mode!='ability':fingerprint_options(cmd)
        cmd.add_argument('--alias',required=True);cmd.add_argument('--expect',required=True)
        cmd.add_argument('--effort',required=True,choices=EFFORTS);cmd.add_argument('--port',type=int,default=8317)
        cmd.add_argument('--save',action='store_true',help='另存本机历史；默认不保存')
    args=p.parse_args()
    if args.mode in (None,'status'):
        print('只读检查，不发测试请求。');status();return
    d=Detector()
    if args.mode=='preflight':
        from native import preflight
        return preflight()
    if args.mode=='selftest':return rank.selftest(d,verbose=True)
    if args.mode in ('manual','prompts'):return manual(args,d)
    if args.mode=='history':history(d);return
    if args.mode=='native':return run_native(args,d)
    if args.mode=='replay':report(load(args.file,d,args.expect),d);return
    config={k:getattr(args,k) for k in ('mode','alias','expect','effort','port')}
    config_ok(config)
    if args.save:print('将把模型标签、条件、数字样本或题测对错另存本机历史。')
    plan=batch.Plan(args,d,config,check_record) if args.mode!='ability' else None
    with (plan.active() if plan else nullcontext()):
        record=interactive(config,d,plan)
        check_record(record,d,partial=True)
        report(record,d)
        if args.save and len(record['samples'])==MODES[args.mode]:save(record)


if __name__=='__main__':
    try:main()
    except (KeyboardInterrupt,EOFError):print('已取消，不重发。');sys.exit(130)
    except Exception as exc:
        # Never echo a response, authentication header, transcript or traceback.
        safe = str(exc) if isinstance(exc,CheckError) else type(exc).__name__
        if isinstance(exc,json.JSONDecodeError):safe='没有收到有效 JSON，或结果文件格式不对'
        if isinstance(exc,subprocess.SubprocessError):safe='无法核实或关闭本机客户端进程'
        extra='不自动重试；若已发送，仍可能计费。' if sys.argv[1:2] and sys.argv[1] in (*MODES,'native') else '没有发起测试请求。'
        print('停止：'+safe+'。'+extra,file=sys.stderr)
        sys.exit(2)
