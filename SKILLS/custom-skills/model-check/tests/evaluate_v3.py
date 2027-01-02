"""Repeatable local comparison. Supply the two pinned public files. No API access."""
from collections import defaultdict,Counter
import itertools
import json
from pathlib import Path
import random
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from build_reference import checked,SAMPLES_SHA
from fingerprint import Detector,FOCUS,CheckError,parse,require
import rank

CASES_SHA='4261b911ce5f85904dcf32d105d250540e3fd7b0c253af1e6c6a2d95345f3bbd'


def conformance(path):
    cases=json.loads(checked(path,CASES_SHA))['cases']
    jobs=[dict(verify=True,strict=c['strict'],rows=[dict(n=u['expected_count'],text=u['text'])
          for u in c['outputs']]) for c in cases]
    for c,r in zip(cases,rank.invoke(jobs)):
        e=c['expected']
        require(r['state']==e['decision'] and r['rank']==[a['model'] for a in e['results']]
                and r['replay']==bool(e.get('replay')) and len(r['scores'])==len(e['results'])
                and all(abs(a['score']-b)<1e-6 for a,b in zip(e['results'],r['scores'])),c['name'])
    print('Dubias conformance cases',len(jobs),flush=True)


def evaluate(path):
    d=Detector()
    records=defaultdict(list)
    for line in checked(path,SAMPLES_SHA).splitlines():
        r=json.loads(line)
        records[r['model'],r['group_id']].append(r)
    def pick(items,qs,first):
        rows=[]
        for n,q in qs:
            matches=[a for a in items if a['expected_count']==n and a['prompt']==q
                     and (first or a['status']=='accepted')]
            if not matches:return []
            item=matches[0 if first else -1]
            if item['status']!='accepted':return []
            rows.append(parse(item['text'],n))
        return rows
    jobs={}
    def add(rows,idx=0):
        key=tuple(tuple(row) for row in rows)
        jobs[key]=rank.packet([dict(numbers=row) for row in rows],d.questions[3*idx:])
        return key
    selected=[]
    totals=Counter()
    controls={}
    for method in ('first','last'):
        for (m,g),rs in sorted(records.items()):
            if g not in ('group-1','group-2'):continue
            if m not in d.models and m!='openpangu-2.0-flash':continue
            if m in d.models:totals[method]+=1
            idx=int(g[-1])-1
            try:
                rows=pick(rs,d.questions[3*idx:3*idx+3],method=='first')
                if not rows:continue
                old=d.analyze(rows,idx,m)
            except CheckError:continue
            key=add(rows,idx)
            if m in d.models:selected.append((method,m,g,key,old['first']))
            elif method=='last':controls['out-of-bank',g]=key
    for model in FOCUS[:2]:
        for names in itertools.product((model,FOCUS[2]),repeat=3):
            if len(set(names))==1:continue
            controls['mixed',names]=add([parse(d.controls[k][str(n)],n)
                                          for k,(n,_) in zip(names,d.questions)])
    rng=random.Random(27)
    for i in range(50):
        controls['random',i]=add([[rng.randint(1,355) for _ in range(n)] for n,_ in d.questions[:3]])
    print('Unique input groups',len(jobs),flush=True)
    output=dict(zip(jobs,rank.invoke(list(jobs.values()))))
    for method,total in totals.items():
        stats=Counter(eligible=total)
        for a,m,g,key,old in selected:
            if a!=method:continue
            r=output[key]
            family,version,_=rank.assess(r)
            stats['valid']+=1
            stats['old_top']+=int(old==m)
            stats['new_top']+=int(r['top']==m)
            stats['family']+=int(bool(family))
            stats['version']+=int(bool(version))
            stats['wrong_family']+=int(bool(family and family!=rank.line(m)))
            stats['wrong_version']+=int(bool(version and version!=m))
            if m in FOCUS:print(method,m,g,r['top'],family,version)
        print(method,dict(stats))
    for kind in ('mixed','out-of-bank','random'):
        rr=[output[k] for (tag,_),k in controls.items() if tag==kind]
        rejected=sum(rank.assess(r)[0] is None for r in rr)
        print(kind,'unassigned',rejected,'of',len(rr))
        require(rejected==len(rr),'negative control regression')


if __name__=='__main__':
    conformance(sys.argv[2])
    evaluate(sys.argv[1])
