"""Transparent comparison of fixed numerical samples, not a model identity oracle."""
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent.parent
DIGEST = '4edb7ba8712e9bc3b9fc72c83270cf038194d64fa340b503c74ede91d1896131'
FOCUS = ('gpt-6.3-astra', 'gpt-6.2-astra', 'gpt-5.6-luna')


class CheckError(ValueError):
    """Only fixed local diagnostics, never user or network content."""


def require(ok, message):
    if not ok:
        raise CheckError(message)


def group(name):
    # Only pool known same-line GPT revisions, never all models from a vendor.
    match = re.fullmatch(r'gpt-\d+(?:\.\d+)?-(astra|luna|terra|sol)', name)
    return match[1].title() if match else name


def parse(text, target):
    require(isinstance(text, str) and len(text) <= 10000, '回答格式或长度异常')
    # Do not silently strip reasoning, echoes, ranges, signed numbers or decimals.
    require(re.fullmatch(r'[0-9\s，、,;；|\[\]]+[。.]?', text.strip()), '回答不是纯数字列表')
    parts = re.findall(r'[0-9]+', text)
    require(all(len(v)<=3 and 1<=int(v)<=355 for v in parts), '数字越界')
    require(10 * len(parts) <= 11 * target, '回答过长')
    values = list(map(int, parts[:target]))
    validate(values, target)
    return values


def validate(row, target):
    require(type(row) is list and 9 * target <= 10 * len(row) <= 10 * target,
            '数字量不足 90% 或超过规定长度')
    require(all(type(x) is int and 1 <= x <= 355 for x in row), '非法数字')
    steps = Counter(b-a for a,b in zip(row, row[1:]))
    require(len(set(row)) >= 30 and steps.most_common(1)[0][1] < .3*len(row)
            and len(set(zip(row,row[1:],row[2:]))) > .8*len(row), '序列过于机械，不判定')


def distribution(row):
    counts = Counter(row)
    return [counts[i]/len(row) for i in range(1,356)]


def direction(x, mean):
    d = [a-b for a,b in zip(x,mean)]
    length = math.sqrt(sum(v*v for v in d))
    require(length > 1e-12, '无可区分信号')
    return [v/length for v in d]


class Detector:
    def __init__(self):
        raw=(ROOT/'assets'/'reference.json').read_bytes()
        require(hashlib.sha256(raw).hexdigest()==DIGEST, '参考库损坏或版本不匹配')
        data=json.loads(raw)
        self.built, self.questions, self.controls = data['built'], data['questions'], data['controls']
        self.models = data['models']
        freq = {}
        for name,m in self.models.items():
            n=sum(m['counts'])
            freq[name]=[x/n for x in m['counts']]
        self.space=[]
        for features in (freq, {k:list(map(math.sqrt,v)) for k,v in freq.items()}):
            mean = [sum(col)/len(features) for col in zip(*features.values())]
            self.space.append((mean,{k:direction(v,mean) for k,v in features.items()}))

    def rank(self, rows, sqrt=False):
        # Sensitivity check: equal response weights, square-root transform.
        if sqrt:
            freq = [math.sqrt(sum(col)/len(rows)) for col in zip(*(distribution(row) for row in rows))]
        else:
            freq = distribution([x for row in rows for x in row])
        mean, vectors = self.space[int(sqrt)]
        direction_ = direction(freq, mean)
        scores = {k:sum(x*y for x,y in zip(direction_,v)) for k,v in vectors.items()}
        return dict(sorted(scores.items(),key=lambda pair: -pair[1]))

    def analyze(self, rows, index=0, expect=''):
        require(len(rows)==3 and index in (0,1,2),'每轮必须独立取得三条样本')
        for j,row in enumerate(rows):
            validate(row, self.questions[3*index+j][0])
        require(len({tuple(r[:64]) for r in rows})==3,'重复或同前缀回答，不能当成独立样本')
        scores=self.rank(rows)
        top=next(iter(scores))
        family=group(top)
        singles=[self.rank([r]) for r in rows]
        removed=[next(iter(self.rank(rows[:i]+rows[i+1:]))) for i in range(3)]
        alt=next(iter(self.rank(rows,True)))
        ranked=list(scores)
        # An internal low quantile is a quality gate, never a p-value.
        near=[k for k in ranked if group(k)==family and scores[k]>=max(.2,self.models[k]['floor'])]
        single_groups=[group(next(iter(s))) for s in singles]
        reasons=[]
        if not near: reasons.append('没有同系列候选达到内部参考线')
        if any(group(k)!=family for k in removed): reasons.append('去掉一条会改变首位系列')
        if group(alt)!=family: reasons.append('改变计分方式会改变首位系列')
        if single_groups.count(family)<2: reasons.append('单条结论分散')
        runner=next(k for k in ranked if group(k)!=family)
        if scores[top]-scores[runner] < .03: reasons.append('跨系列分差过小')
        conflicts=[]
        for i,s in enumerate(singles,1):
            first=next(iter(s))
            if group(first)!=family and s[first]>=.30 and s[first]-max(v for k,v in s.items() if group(k)==family)>=.12:
                conflicts.append(i)
        if conflicts: reasons.append('单条有明显异向信号，不能排除混合或波动')
        same_version=not reasons and all(k==top for k in removed+[alt]) and top in near
        def place(k):return [ranked.index(k)+1,round(scores[k],5)]
        show=list(dict.fromkeys(ranked[:3]+list(FOCUS)+([expect] if expect in scores else [])))
        return {'count':sum(map(len,rows)), 'ranking':{k:place(k) for k in show},
                'first':top,'line':family if not reasons else None,'reasons':reasons,
                'single':[next(iter(s)) for s in singles], 'omit':removed, 'sqrt':alt,
                'stable_top':same_version,'below':top not in near, 'conflicts':conflicts,
                'luna_ranks':[list(s).index(FOCUS[2])+1 for s in singles]}


def summarize(rounds, expected):
    lines=[r['line'] for r in rounds]
    if not lines or None in lines:
        return '证据不足：存在弱信号或矛盾轮次，不用其他轮次覆盖。'
    if len(set(lines))>1:
        return '不同轮次的首位系列变化；可能是采样波动或混合，不能推算比例。'
    family=lines[0]
    if not expected:
        return f'行为较接近 {family}；未指定预期上游，不判替换。'
    if expected not in rounds[0]['ranking']:
        return f'预期型号不在库中；最近的是 {family}，不能据此判替换。'
    if group(expected)!=family:
        return f'与预期不同，{len(lines)} 轮更接近 {family}；这是行为差异线索，不是路由证明。'
    note = ''
    if family=='Astra' and all(r['ranking'][FOCUS[2]][0]>3 and min(r['luna_ranks'])>3 for r in rounds):
        note='单条与合并的频率排名中，5.6 Luna 均未进前三。'
    if all(r['stable_top'] and r['first']==expected for r in rounds):
        return f'行为与 {expected} 参考样本相近，不能证实真实身份。'+note
    return f'更像 {family} 系列；不能据此区分相邻版本或判定降级。'+note
