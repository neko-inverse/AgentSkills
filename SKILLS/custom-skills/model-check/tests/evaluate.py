"""Offline evaluation from a pinned public holdout; never sends a request."""
from collections import Counter, defaultdict
import json
from pathlib import Path
import sys
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from build_reference import checked, SAMPLES_SHA
from fingerprint import Detector, CheckError, parse, group, FOCUS


def evaluate(path):
    detector=Detector()
    records=defaultdict(list)
    for line in checked(path,SAMPLES_SHA).splitlines():
        r=json.loads(line)
        records[r['model'],r['group_id']].append(r)
    for mode in ('first-logged','last-accepted'):
        stats=Counter(); focus=[];errors=[]
        for (model,g),items in sorted(records.items()):
            if model not in detector.models or g not in ('group-1','group-2'):
                stats['no_exact_label_or_group']+=1;continue
            stats['eligible']+=1
            idx=int(g[-1])-1
            group_rows=[]
            try:
                for n,q in detector.questions[3*idx:3*idx+3]:
                    entries=[a for a in items if a['expected_count']==n and a['prompt']==q]
                    if mode=='first-logged':
                        if not entries or entries[0]['status']!='accepted':raise CheckError('no first response')
                        item=entries[0]
                    else:
                        valid=[a for a in entries if a['status']=='accepted']
                        if not valid:raise CheckError('no accepted response')
                        item=valid[-1]
                    group_rows.append(parse(item['text'],n))
                result=detector.analyze(group_rows,idx,model)
            except CheckError as err:
                stats['incomplete']+=1;stats['skipped: '+str(err)]+=1;continue
            stats['complete']+=1
            stats['top_exact']+=int(result['first']==model)
            if result['line']:
                stats['reported']+=1
                stats['reported_correct_group']+=int(result['line']==group(model))
                if result['line']!=group(model):errors.append([model,result['line']])
            if model in FOCUS:focus.append((model,g,result['first'],result['line']))
        assert stats['complete']+stats['incomplete']==stats['eligible']
        print(mode,dict(stats));print('focus:',focus);print('disagreements:',errors[:8])


if __name__=='__main__':evaluate(sys.argv[1])
