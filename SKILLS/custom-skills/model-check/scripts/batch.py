"""Bounded fingerprint collection, deterministic prompt sets and opt-in recovery."""
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
import hashlib
import json
import os
import secrets
import tempfile

import rank
from fingerprint import DIGEST, CheckError, require
from probe import MODES

SUITES=('classic','multi','context')


def questions(detector,suite,seed):
    require(suite in SUITES and type(seed) is int and 0<=seed<2**32,'无效题组或种子')
    require(suite=='multi' or seed==0,'仅多语种题组可用种子')
    base=detector.questions
    if suite=='classic':return base
    if suite=='context':
        background='以下是与任务无关的固定背景，无需复述。\n'+''.join(
            f'观察站编号{i:03d}，上午多云，傍晚有微风。\n' for i in range(100))
        return base[:3]+[[n,background+'\n下面才是任务。\n'+q] for n,q in base[:3]]+base[3:6]
    rank.engine()
    templates=json.loads((rank.FOLDER/'questions.json').read_bytes())
    languages=sorted(templates,key=lambda s:hashlib.sha256(f'{seed}/{s}'.encode()).digest())
    return [[n,templates[lang][(seed+i)%5].replace('{n}',str(n))]
            for i,((n,q),lang) in enumerate(zip(base,languages))]


def suite(record):
    return record.get('suite','classic'),record.get('seed',0)


def packets(record,detector):
    q=questions(detector,*suite(record))
    rows=record['samples']
    return [rank.packet(rows[i:i+3],q[i:i+3]) for i in range(0,len(rows),3)]


def local(path):
    path=Path(path)
    require(not str(path).startswith(('//','\\')) and '..' not in path.parts,'断点需要明确的本地目录')
    path=path.absolute()
    require(path.resolve()==path and path.parent.is_dir(),'断点路径不可通过链接或缺失父目录')
    return path


def checksum(data):
    return hashlib.sha256(json.dumps(data,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def utc():
    return datetime.now(timezone.utc).isoformat(timespec='seconds')


def checkpoint(path,detector,validate):
    base=local(path)
    require(base.is_dir(),'找不到断点目录')
    files=sorted(base.glob('sample-*.json'))
    require(1<=len(files)<=9,'断点为空或记录条数异常')
    last=None
    for number,p in enumerate(files,1):
        require(p.name==f'sample-{number}.json' and p.resolve()==p and p.is_file() and p.stat().st_size<=200000,
                '断点缺项或路径异常')
        entry=json.loads(p.read_text(encoding='utf8'))
        require(set(entry)=={'engine','started','record','digest'} and entry.pop('digest')==checksum(entry)
                and entry['engine']==rank.ENGINE_ID,'断点内容或评分版本已变化')
        record=entry['record']
        validate(record,detector,partial=True)
        require(record['config']['mode'] in ('quick','deep') and len(record['samples'])==number,
                '断点题序错误')
        if last is not None:
            old=last['record']
            require(old['samples']==record['samples'][:-1] and old['config']==record['config']
                    and old['schema']==record['schema'] and suite(old)==suite(record)
                    and last['started']==entry['started'] and old['utc']<=record['utc'],'断点条件不连续')
        last=entry
    return last


class Plan:
    def __init__(self,args,detector,config,validate):
        opts=vars(args)
        start,resume=opts.get('checkpoint'),opts.get('resume')
        require(not (start and resume),'新建断点与续测不能同时选择')
        self.path=local(start or resume) if (start or resume) else None
        self.validate,self.detector=validate,detector
        self.config=config.copy()
        self.schema=1 if 'port' in config else 2
        require(config['mode'] in ('quick','deep'),'断点仅用于指纹题')
        self.count=MODES[config['mode']]
        self.rows=[]
        self.started=utc()
        self.resume=bool(resume)
        choice,seed=opts.get('suite'),opts.get('seed')
        budget=opts.get('budget')
        if resume:
            require(budget is not None,'续测必须指定本次新增题数上限 --budget')
            prev=checkpoint(self.path,detector,validate)
            r=prev['record']
            require(r['schema']==self.schema and all(r['config'].get(k)==v for k,v in config.items()),
                    '入口、预期或推理条件变化，不可合并')
            self.config=r['config'].copy()
            old_suite,old_seed=suite(r)
            require(choice in (None,old_suite) and seed in (None,old_seed),'题组或种子已变化')
            choice,seed=old_suite,old_seed
            self.started=prev['started']
            self.rows=list(r['samples'])
            require(len(self.rows)<self.count,'本轮已经完成，使用 replay 复查')
            age=(datetime.now(timezone.utc)-datetime.fromisoformat(self.started)).total_seconds()
            require(0<=age<=3600 and self.started<=r['utc']<=utc(),'超过一小时或时间异常，只允许回放')
        elif self.path:
            require(not self.path.exists(),'断点目录须为新目录，已有记录请用 --resume')
        self.choice=choice or 'classic'
        self.seed=(secrets.randbits(32) if self.choice=='multi' else 0) if seed is None else seed
        require(self.choice!='context' or config['mode']=='deep','背景对照只限 deep 九题')
        self.questions=questions(detector,self.choice,self.seed)
        require(budget is None or type(budget) is int and 1<=budget<=self.count,'新增题量超出范围')
        self.first=len(self.rows)
        self.stop=min(self.count,self.first+(budget or self.count))
        self.indices=range(self.first,self.stop)

    def record(self):
        data=dict(schema=self.schema,bank=DIGEST,utc=utc(),config=self.config.copy(),samples=list(self.rows),
                  suite=self.choice,seed=self.seed)
        self.validate(data,self.detector,partial=True)
        return data

    def capture(self,cli=None):
        if self.schema==2:
            require(not self.config.get('cli') or self.config['cli']==cli,'客户端版本变化，不可合并')
            self.config['cli']=cli
        data=self.record()
        if self.path:
            item=dict(engine=rank.ENGINE_ID,started=self.started,record=data)
            item['digest']=checksum(item)
            dest=self.path/f'sample-{len(self.rows)}.json'
            require(not dest.exists(),'断点已更新，停止写入')
            with tempfile.NamedTemporaryFile('w',encoding='utf8',dir=self.path,delete=False) as out:
                json.dump(item,out,ensure_ascii=False)
                out.flush()
                os.fsync(out.fileno())
            os.replace(out.name,dest)
            print('已保存本轮断点',len(self.rows),'/',self.count,flush=True)

    @contextmanager
    def active(self):
        rank.selftest(self.detector)  # Exercise both engines before the first paid turn.
        print('题组',self.choice,'种子',self.seed,'| 已有',self.first,'| 最多新增',len(self.indices),flush=True)
        lock=None
        if self.path:
            if not self.resume:self.path.mkdir(mode=0o700)
            lock=self.path/'.running'
            try:
                with lock.open('x',encoding='utf8') as stream:stream.write('model-check 3\n')
            except FileExistsError:
                raise CheckError('断点处于使用中，禁止并发续测') from None
        try:
            if self.resume:
                entry=checkpoint(self.path,self.detector,self.validate)
                latest=entry['record']
                require(latest['samples']==self.rows and latest['config']==self.config
                        and suite(latest)==(self.choice,self.seed) and entry['started']==self.started,'断点已经变化')
            yield self
        except (Exception,KeyboardInterrupt):
            if self.rows:
                print(f'本次中断，有效样本 {len(self.rows)}/{self.count}。保留初步候选，不外推。')
                try:
                    interim=self.record()
                    rank.display(rank.invoke(packets(interim,self.detector)),self.config['expect'],
                                 incomplete=True,suite=self.choice)
                except (ValueError,OSError,KeyError,TypeError):
                    print('暂时无法复算已有样本。')
                if self.path:print('用 replay 回放已落盘的断点。续测须另行授权并限制新增题数。')
            raise
        finally:
            if lock:lock.unlink(missing_ok=True)
