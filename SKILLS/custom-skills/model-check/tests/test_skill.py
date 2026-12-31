"""Offline regression checks. No accounts, real model calls, or configuration required."""
from itertools import combinations, permutations, product
from contextlib import redirect_stdout
import io
import json
from pathlib import Path
import random
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import check, probe, route
from fingerprint import CheckError, Detector, FOCUS, group, parse, summarize

D=Detector()
A,B,L=FOCUS
ROWS={k:[parse(v[str(n)],n) for n,_ in D.questions[:3]] for k,v in D.controls.items()}
KEY='FAKE-LOCAL-SECRET-NEVER-PRINT'
CFG={'port':8317,'effort':'xhigh','mode':'quick','alias':'my-astra-alias','expect':A}


def mock_body(values):
    return {'type':'message','role':'assistant','stop_reason':'end_turn','model':A,
            'content':[{'type':'thinking','thinking':'SKIP-ME'}, {'type':'text','text':json.dumps(values)}]}


class Offline(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.folder=Path(self.tmp.name)
        self.out=io.StringIO();self.enter(redirect_stdout(self.out))
        self.enter(patch.object(check,'HISTORY',self.folder/'history'))
        self.conn=self.enter(patch('http.client.HTTPConnection'))
        self.owner=self.enter(patch.object(probe,'owner',return_value=b'123'))

    def enter(self,cm):
        result=cm.__enter__();self.addCleanup(cm.__exit__,None,None,None);return result

    def test_answers(self):
        buyer=[('A',71),('C',45),('D',59)]
        order=''.join(k for k,_ in sorted(buyer,key=lambda item:-item[1])[1:])
        a=[2,5,3,7,4,6]
        for i in range(1,len(a)):a[i]=(a[i-1]*3+a[i])%11
        a[1:5]=a[1:5][::-1]
        busy=[(3,11),(8,16),(18,21),(20,26),(29,31),(35,40),(37,43)]
        free=sum(not any(s<=i<e for s,e in busy) for i in range(45))
        ways=sum(p.index('A')<p.index('C') and p.index('B')+1==p.index('D') and 0<p.index('E')<4 and abs(p.index('C')-p.index('D'))!=1 for p in permutations('ABCDE'))
        q=list('PQRSTUV');q=q[2:]+q[:2];q[1:5]=q[1:5][::-1];q.pop(-3);q.insert(0,q.pop())
        even=sum(sum(t)%2==0 and all(b-a>1 for a,b in zip(t,t[1:])) for t in combinations(range(1,13),4))
        self.assertEqual([order,','.join(map(str,a)),str(free),str(ways),''.join(q),str(even)],[t[2] for t in probe.TASKS])

    def test_public_controls_and_unknown(self):
        for k in FOCUS:
            result=D.analyze(ROWS[k]);self.assertEqual((result['first'],result['line']),(k,group(k)))
            self.assertIn('不在库',summarize([result],'unseen-test-model'))
        self.assertIn('不同轮次',summarize([D.analyze(ROWS[A]),D.analyze(ROWS[L])],A))

    def test_mixed_and_null(self):
        for k in (A,B):
            for names in product([k,L],repeat=3):
                if len(set(names))==1:continue
                result=D.analyze([ROWS[name][i] for i,name in enumerate(names)])
                self.assertIsNone(result['line'],names)
        rng=random.Random(27)
        for _ in range(50):
            self.assertIsNone(D.analyze([[rng.randint(1,355) for _ in range(n)] for n,_ in D.questions[:3]])['line'])

    def test_invalid_samples(self):
        for text in ('1 2 3','123 '*300,'1.2 '*300,'-4 '*300,'7, '*300+'356', 'a'*10001, ' '.join(map(str,range(1,301)))):
            with self.assertRaises(CheckError):parse(text,300)
        with self.assertRaises(CheckError):D.analyze([ROWS[A][0],ROWS[A][0][:303],ROWS[A][2]])
        with self.assertRaises(CheckError):D.analyze(ROWS[A][:2])

    def test_sample_bounds_are_exact(self):
        for n,_ in D.questions:
            low=(9*n+9)//10
            high=11*n//10
            values=ROWS[A][0]*2
            for length in (low,high):
                self.assertEqual(len(parse(json.dumps(values[:length]),n)),min(length,n))
            for length in (low-1,high+1):
                with self.assertRaises(CheckError):parse(json.dumps(values[:length]),n)

    def test_no_visible_answer_aborts_ability(self):
        c=self.conn.return_value
        res=c.getresponse.return_value
        res.status=200
        res.getheaders.return_value=[]
        for blocks in ([],[{'type':'thinking','thinking':'private'}],[{'type':'text','text':' '} ]):
            c.request.reset_mock()
            res.read.return_value=json.dumps(dict(mock_body([]),content=blocks)).encode()
            with self.assertRaises(CheckError):probe.collect(dict(CFG,mode='ability'),D,KEY,b'123')
            self.assertEqual(c.request.call_count,1)
            self.assertFalse(check.HISTORY.exists())

    def test_repeated_model_headers_keep_conflicts(self):
        res=self.conn.return_value.getresponse.return_value
        res.status=200
        res.read.return_value=json.dumps(mock_body(ROWS[A][0])).encode()
        for fields in ([('OpenAI-Model',L),('OpenAI-Model',A)], [('X-OpenAI-Model',L+', '+A)]):
            res.getheaders.return_value=fields+[('x-request-id',KEY)]
            self.assertEqual(probe.exchange(8317,KEY,{})[2],sorted([A,L]))

    def test_replay_dates_must_be_canonical_utc(self):
        record={'schema':1,'bank':check.DIGEST,'config':dict(CFG,mode='ability'),
                'samples':[{'model':A,'headers':[],'pass':True} for _ in probe.TASKS]}
        for bad in ['2026-12-31\n01:00:00+00:00','2026-12-31T01:00:00+03:00']:
            with self.assertRaises(ValueError):check.check_record(dict(record,utc=bad),D)

    def test_status_isolation(self):
        p=self.folder/'demo.jsonl'
        msg={'type':'assistant','sessionId':'this','requestedModel':'my-astra-alias','message':{'id':'one','model':A,'content':KEY}}
        events=[msg,msg,dict(msg,isSidechain=True,message={'id':'two','model':L}),dict(msg,sessionId='other',message={'id':'three','model':L}),dict(msg,type='user',message={'id':'four','model':L})]
        p.write_text('\n'.join(map(json.dumps,events))+'\n{"incomplete":',encoding='utf8')
        result=' '.join(route.summarize_session(p,'this'));self.assertIn('× 1',result)
        for text in [L,KEY]:self.assertNotIn(text,result)
        self.assertEqual(route.header_labels({'x-codex-safety-buffering-faster-model':L,'OPENAI-MODEL':A}),[A])
        self.assertEqual(route.label('sk-secret'),'?' )

    def test_old_log(self):
        lines=[]
        for i,(n,_) in enumerate(D.questions[:3]):
            lines.extend([{'attempt':i+1,'expected':n},{'sample':i+1,'numbers':ROWS[A][i],'model':A}])
        p=self.folder/'old.jsonl';p.write_text('\n'.join(map(json.dumps,lines)),encoding='utf8')
        check.report(check.load(p,D,A),D);self.assertIn('旧版',self.out.getvalue())
        p.write_text('\n'.join(map(json.dumps,lines[:-1])),encoding='utf8')
        with self.assertRaises(CheckError):check.load(p,D,A)

    def test_http_and_history(self):
        c=self.conn.return_value;res=c.getresponse.return_value;res.status=200
        res.getheaders.return_value=[('OpenAI-Model',A),('x-random',KEY)]
        res.read.side_effect=[json.dumps(mock_body(v)).encode() for v in ROWS[A]]
        record=probe.collect(CFG,D,KEY,b'123');self.assertEqual(c.request.call_count,3)
        self.assertEqual(self.conn.call_args.args,('127.0.0.1',8317))
        for i,call in enumerate(c.request.call_args_list):
            self.assertEqual(call.args,('POST','/v1/messages'));body=json.loads(call.kwargs['body'])
            self.assertEqual(body['messages'],[{'role':'user','content':D.questions[i][1]}]);self.assertNotIn('tools',body)
            self.assertNotIn(KEY,str(body));self.assertEqual(body['model'],CFG['alias'])
        check.check_record(record,D);check.report(record,D);self.assertFalse(check.HISTORY.exists())
        check.save(record);file=next(check.HISTORY.iterdir());self.assertEqual(record,check.load(file,D))
        check.history(D)
        for private in (KEY,'SKIP-ME'):
            self.assertNotIn(private,self.out.getvalue()+file.read_text('utf8'))
        record['bank']='changed'
        with self.assertRaises(CheckError):check.check_record(record,D)

    def test_conflicting_header_precedes_fingerprint(self):
        record={'utc':'2026-12-31T01:00:00+00:00','config':CFG,
                'samples':[{'numbers':x,'model':A,'headers':[L]} for x in ROWS[A]]}
        check.report(record,D)
        self.assertTrue(self.out.getvalue().startswith('先核对标识'))
        self.assertIn('逐条模型头：'+L,self.out.getvalue())

    def test_http_fail_closed(self):
        c=self.conn.return_value;res=c.getresponse.return_value;res.getheaders.return_value=[]
        for code in (301,401,429,500):
            res.status=code;c.request.reset_mock()
            with self.assertRaises(CheckError):probe.collect(CFG,D,KEY,b'123')
            self.assertEqual(c.request.call_count,1);self.assertTrue(c.close.called)
        res.status=200
        for reason in ('max_tokens','tool_use','refusal'):
            res.read.return_value=json.dumps(dict(mock_body(ROWS[A][0]),stop_reason=reason)).encode()
            with self.assertRaises(CheckError):probe.collect(CFG,D,KEY,b'123')
        c.request.reset_mock();c.getresponse.side_effect=TimeoutError
        with self.assertRaises(TimeoutError):probe.collect(CFG,D,KEY,b'123')
        self.assertEqual(c.request.call_count,1)
        self.owner.return_value=b'456';c.request.reset_mock()
        with self.assertRaises(CheckError):probe.collect(CFG,D,KEY,b'123')
        c.request.assert_not_called()

    def test_deep_and_ability(self):
        rng=random.Random(311)
        with patch.object(probe,'exchange',side_effect=[(json.dumps([rng.randint(1,355) for _ in range(n)]),A,[]) for n,_ in D.questions]) as send:
            record=probe.collect(dict(CFG,mode='deep'),D,KEY,b'123');check.check_record(record,D)
            self.assertEqual(send.call_count,9);self.assertEqual(len(check.evaluate(record,D)),3)
        with patch.object(probe,'exchange',side_effect=[(x[2],A,[]) for x in probe.TASKS]*2) as send:
            record=probe.collect(dict(CFG,mode='ability'),D,KEY,b'123');check.check_record(record,D)
            self.assertEqual(send.call_count,6);self.assertEqual(sum(check.evaluate(record,D)),6)
            check.save(record);record['samples'][0]['pass']=False;check.save(record);check.history(D)
            self.assertIn('由对变错：条件筛选',self.out.getvalue())

    def test_example_alias_never_prompts_or_sends(self):
        with patch.object(probe,'getpass') as ask:
            with self.assertRaisesRegex(CheckError,'示例别名'):probe.interactive(CFG,D)
            ask.assert_not_called();self.owner.assert_not_called();self.conn.assert_not_called()

    def test_no_noninteractive_auth(self):
        with patch.object(sys,'stdin',io.StringIO(KEY)),patch.object(probe,'getpass') as ask:
            with self.assertRaisesRegex(CheckError,'交互终端'):probe.interactive(dict(CFG,alias='test-route'),D)
            ask.assert_not_called();self.conn.assert_not_called()


if __name__=='__main__':unittest.main(verbosity=2)
