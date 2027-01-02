"""No model requests. The interrupted scenario crosses the actual Python entrypoints."""
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch, Mock
import argparse
import io
import json
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import check, native, probe, rank, batch
from fingerprint import CheckError, Detector, FOCUS,parse
import itertools

A,B,L=FOCUS
D=Detector()
BASE=dict(provider='openai',tier='default',model=A,effort='xhigh')


class V3(unittest.TestCase):
    def setUp(self):
        tmp=TemporaryDirectory(dir=Path.cwd())
        self.addCleanup(tmp.cleanup)
        self.folder=Path(tmp.name)/'断点 example'
        self.out=io.StringIO()
        self.args=argparse.Namespace(test='quick',expect=A,confirm=True,save=False,checkpoint=self.folder,
                                     resume=None,budget=None,suite=None,seed=None)
        self.rpc=Mock(version='0.180.0')
        self.res=[(D.controls[A][str(n)],dict(reported=[],routes=[],verified=True)) for n,_ in D.questions[:3]]

    def go(self,settings=BASE):
        with patch('native.target',return_value=settings),patch('native.client') as client, redirect_stdout(self.out):
            client.return_value.__enter__.return_value=self.rpc
            check.run_native(self.args,D)

    def interrupt(self):
        self.rpc.ask.side_effect=[self.res[0],CheckError('停在第二题')]
        with self.assertRaisesRegex(CheckError,'停在第二题'):self.go()
        self.assertEqual(self.rpc.ask.call_count,2)
        self.assertIn('初步',self.out.getvalue())
        self.assertNotIn('相对分',self.out.getvalue())
        self.args.resume=self.folder
        self.args.checkpoint=None
        self.args.budget=2
        self.rpc.ask.reset_mock()

    def test_resume_only_missing(self):
        self.interrupt()
        self.rpc.ask.side_effect=self.res[1:]
        self.go()
        self.assertEqual([c.args[1] for c in self.rpc.ask.call_args_list],[q for n,q in D.questions[1:3]])
        record=check.load(self.folder,D,A)
        self.assertEqual(len(record['samples']),3)
        self.assertIn(A,self.out.getvalue())
        self.rpc.ask.reset_mock()
        with self.assertRaises(CheckError):self.go()
        self.rpc.ask.assert_not_called()

    def test_guard_conditions_and_budget(self):
        self.interrupt()
        with self.assertRaises(CheckError):self.go(dict(BASE,effort='low'))
        self.rpc.ask.assert_not_called()
        self.args.budget=1
        self.rpc.ask.side_effect=self.res[1:]
        self.go()
        self.assertEqual(self.rpc.ask.call_count,1)
        self.assertEqual(len(check.load(self.folder,D,A)['samples']),2)

    def test_reject_corrupt_expired_and_busy(self):
        self.args.budget=1
        self.rpc.ask.side_effect=self.res
        self.go()
        self.rpc.ask.reset_mock()
        self.args.resume,self.args.checkpoint=self.folder,None
        p=self.folder/'sample-1.json'
        original=p.read_bytes()
        entry=json.loads(original)
        entry['started']='2000-01-01T00:00:00+00:00'
        p.write_text(json.dumps(entry),encoding='utf8')
        with self.assertRaisesRegex(CheckError,'内容'):self.go()
        entry.pop('digest')
        entry['digest']=batch.checksum(entry)
        p.write_text(json.dumps(entry),encoding='utf8')
        with self.assertRaisesRegex(CheckError,'一小时'):self.go()
        p.write_bytes(original)
        (self.folder/'.running').touch()
        with self.assertRaisesRegex(CheckError,'并发'):self.go()
        self.assertTrue((self.folder/'.running').exists())
        self.rpc.ask.assert_not_called()

    def test_permissions_and_options(self):
        for test,params in [('audit',dict(resume=self.folder)),('audit',dict(budget=2)),
                            ('ability',dict(budget=1)),('quick',dict(seed=-1,suite='multi')),
                            ('quick',dict(suite='context')),('quick',dict(resume=self.folder)),
                            ('quick',dict(budget=4)),('quick',dict(confirm=False))]:
            self.args=argparse.Namespace(**(vars(self.args)|dict(test=test,checkpoint=None)|params))
            with self.assertRaises(CheckError):self.go()
            self.rpc.ask.assert_not_called()
            self.args=argparse.Namespace(test='quick',expect=A,save=False,confirm=True)
        with patch('rank.invoke',side_effect=CheckError('engine')):
            with self.assertRaisesRegex(CheckError,'engine'):self.go()
        self.rpc.ask.assert_not_called()

    def test_proxy_checkpoint(self):
        config=dict(mode='quick',port=8317,expect=A,alias='example',effort='high')
        self.args.budget=1
        plan=batch.Plan(self.args,D,config,check.check_record)
        with patch('probe.owner',return_value=1),patch('probe.exchange') as send,redirect_stdout(self.out):
            send.side_effect=[(text,A,[]) for text,_ in self.res]
            with plan.active():probe.collect(config,D,'private',1,plan)
            self.args.resume,self.args.checkpoint,self.args.budget=self.folder,None,2
            with self.assertRaises(CheckError):batch.Plan(self.args,D,dict(config,port=1234),check.check_record)
            plan=batch.Plan(self.args,D,config,check.check_record)
            with plan.active():record=probe.collect(config,D,'private',1,plan)
            self.assertEqual(send.call_count,3)
            self.assertEqual(check.load(self.folder,D)['samples'],record['samples'])
            for f in self.folder.iterdir():self.assertNotIn('private',f.read_text('utf8'))

    def test_suites(self):
        q=batch.questions(D,'multi',19)
        self.assertEqual(q,batch.questions(D,'multi',19))
        self.assertNotEqual(q,batch.questions(D,'multi',20))
        self.assertEqual(len(q),9)
        for n,s in q:
            self.assertIn(str(n),s)
            self.assertNotIn('{n}',s)
        q=batch.questions(D,'context',0)
        for i in range(3):
            self.assertTrue(q[i+3][1].endswith(q[i][1]))
            self.assertEqual(q[i+3][0],q[i][0])
        self.assertEqual(q[6:],D.questions[3:6])

    def test_error_redaction(self):
        self.assertEqual(native.error_kind(dict(message='private: Stream disconnected xyz')),'流中断提示')
        self.assertEqual(native.error_kind(dict(codexErrorInfo={'private':404})),'未分类')

    def test_blind_partial_and_mixed(self):
        def job(names):
            return rank.packet([dict(numbers=parse(D.controls[k][str(n)],n))
                                for k,(n,_) in zip(names,D.questions)],D.questions)
        jobs=[job([A]*3),job([A]),job([A,A]),job([A,A,L])]
        jobs.extend(job(ks) for ks in itertools.product((A,B),repeat=3) if len(set(ks))>1)
        self.assertNotIn(A,json.dumps(jobs))
        one,part,two,mixed,*near=rank.invoke(jobs)
        self.assertEqual(rank.assess(one)[:2],('Astra',A))
        for r in (part,two):
            self.assertIsNone(r['p'])
            self.assertIsNone(rank.assess(r)[0])
        self.assertGreater(mixed['p'],.95)
        self.assertIsNone(rank.assess(mixed)[0])
        self.assertTrue(all(rank.assess(r)[1] is None for r in near))
        self.assertIsNone(rank.assess(dict(one,replay=True))[0])
        with redirect_stdout(self.out):
            rank.display([one],L)
            rank.display([one],'absent')
        self.assertIn('跨系列',self.out.getvalue())
        self.assertIn('未单独收录',self.out.getvalue())

    def test_manual_offline(self):
        files=[self.folder.parent/f'{i}.txt' for i in range(3)]
        for p,(text,_) in zip(files,self.res):p.write_text(text,encoding='utf8')
        with redirect_stdout(self.out),patch('native.client') as client,patch('probe.exchange') as proxy:
            with patch.object(sys,'argv',['check.py','manual',*map(str,files),'--expect',L]):check.main()
            self.assertIn('跨系列',self.out.getvalue())
            files[1].write_text('private',encoding='utf8')
            with patch.object(sys,'argv',['check.py','manual',*map(str,files)]):
                with self.assertRaises(CheckError):check.main()
            client.assert_not_called()
            proxy.assert_not_called()
            self.assertNotIn('private',self.out.getvalue())
