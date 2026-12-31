"""Offline rebuild only. Inputs: pinned Dubias files, NOT project/session data."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import random

BANK_SHA = '25029b7342d9236babfe37312906c0eb3a56eee93d4d52c3dda695149c5a70b6'
SAMPLES_SHA = '0fa2d267919ba02e133805244aa25657be4203838ee2a744ae1b8915a2e464af'


def checked(path, digest):
    raw = Path(path).read_bytes()
    if hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError('reference version mismatch')
    return raw


def unit(xs):
    n = math.sqrt(sum(x*x for x in xs))
    return [x/n for x in xs]


def frequencies(counts):
    n = sum(counts)
    return [x/n for x in counts]


def floor_for(m, total, size):
    # Leave out a trio from both the target profile and centering vector.
    rows = m['frequency_references'][:]
    random.Random(108).shuffle(rows)
    counts = m['counts']
    assert list(map(sum, zip(*rows))) == counts and len(counts) == 355
    old = frequencies(counts)
    similarities = []
    for i in range(0, len(rows)-2, 3):
        held = list(map(sum, zip(*rows[i:i+3])))
        fit = frequencies([x-y for x,y in zip(counts, held)])
        mean = [(t-a+b)/size for t,a,b in zip(total, old, fit)]
        a = unit([x-y for x,y in zip(frequencies(held), mean)])
        b = unit([x-y for x,y in zip(fit, mean)])
        similarities.append(sum(x*y for x,y in zip(a,b)))
    return round(sorted(similarities)[int(.05*(len(similarities)-1))], 6)


def build(bank, samples):
    source = json.loads(checked(bank, BANK_SHA))
    models = source['models']
    total = list(map(sum, zip(*(frequencies(m['counts']) for m in models))))
    result = {'built':source['built_at'], 'models':{}, 'questions':[], 'controls':{}}
    for m in models:
        result['models'][m['id']] = {'counts':m['counts'], 'n':m['response_count'],
                                      'floor':floor_for(m,total,len(models))}
    for line in checked(samples,SAMPLES_SHA).splitlines():
        r = json.loads(line)
        if r['status'] != 'accepted' or r['model'] not in ('gpt-6.3-astra','gpt-5.6-luna','gpt-6.2-astra'):
            continue
        if r['model']=='gpt-6.3-astra':
            result['questions'].append([r['expected_count'],r['prompt'],r['group_id']])
        if r['group_id']=='group-1':
            result['controls'].setdefault(r['model'],{})[str(r['expected_count'])] = r['text']
    lookup = {n:q for n,q,_ in result['questions']}
    result['questions'] = [[n,lookup[n]] for n in (322,303,312,294,325,297)]
    for i,n in enumerate((309,318,301)):
        original,question = result['questions'][i]
        assert question.count(str(original))==1
        result['questions'].append([n,question.replace(str(original),str(n))])
    assert len(result['models']) == 90 and len(lookup) == 6
    return json.dumps(result,ensure_ascii=False,separators=(',',':'),sort_keys=True).encode('utf-8')


if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for arg in ('bank','samples','new_output'):p.add_argument(arg)
    args=p.parse_args()
    raw=build(args.bank,args.samples)
    with open(args.new_output,'xb') as f:f.write(raw)
    print(len(raw),hashlib.sha256(raw).hexdigest())
