"""Offline Codex fixtures. No authenticated client or live model required."""
import contextlib
import io
import json
import os
from pathlib import Path
import sqlite3
import sys
import tempfile
import unittest
from unittest.mock import patch, Mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'scripts'))
import route
import check, native
from fingerprint import CheckError, Detector
from probe import TASKS

A = 'gpt-6.3-astra'
L = 'gpt-5.6-luna'
SID = '01010101-2345-6789-abcd-001122334455'
TURN = '01010101-2345-6789-abcd-001122334456'


class Current(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(dir=Path.cwd())
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name)
        self.folder = self.home/'sessions/2027/01/02'
        self.folder.mkdir(parents=True)
        self.path = self.folder/('rollout-date-'+SID+'.jsonl')
        env = patch.dict(os.environ, {'CODEX_THREAD_ID': SID, 'CODEX_HOME': str(self.home),
                                     'CLAUDE_CODE_SESSION_ID': 'other', 'MIRASIM_SESSION_KEY':'codex:'+SID})
        env.start()
        self.addCleanup(env.stop)
        self.event('session_meta', id=SID, cwd=str(Path.cwd()), model_provider='openai', originator='mirasim')
        self.event('turn_context', turn_id=SID, model=L, effort='low')
        self.event('event_msg', type='model_reroute', from_model=A, to_model=L)
        self.event('turn_context', turn_id=TURN, model=A, effort='xhigh')
        self.event('event_msg', type='user_message', message='server reported model '+L+' SECRET')
        self.event('token_usage_record', thread_id=SID, turn_id=SID, model=L, response_id='old')
        self.event('token_usage_record', thread_id=SID, turn_id=TURN, model=A, response_id='ok')
        self.event('event_msg', type='raw_response_completed', guardian={'model':L})
        with contextlib.closing(sqlite3.connect(self.home/'logs_2.sqlite',isolation_level=None)) as x:
            x.execute('create table logs(thread_id,target,feedback_log_body)')
            x.executemany('insert into logs values (?,?,?)', [
                (SID,'feedback_tags',f'turn.id={TURN} wire_api=responses transport=responses_websocket auth_mode=Chatgpt'),
                (SID,'codex_core::session',f'turn.id={SID} server reported model {L} while requested model was {A}'),
                (TURN,'codex_core::session',f'turn.id={TURN} server reported model {L} while requested model was {A}')])

    def event(self, kind, **payload):
        with self.path.open('a', encoding='utf8') as out:
            print(json.dumps({'type':kind,'payload':payload}),file=out)

    def status(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            route.status()
        return out.getvalue()

    def test_current_not_previous_or_guardian(self):
        answer = self.status()
        for s in (A,'xhigh','responses_websocket','Mira','ChatGPT'):
            self.assertIn(s,answer)
        for s in (L,'SECRET',SID,TURN):
            self.assertNotIn(s,answer)

    def test_no_guess(self):
        self.path.rename(self.folder/('rollout-date-'+TURN+'.jsonl'))
        with self.assertRaisesRegex(CheckError,'未匹配唯一'):
            self.status()

    def test_duplicate(self):
        (self.folder/('rollout-another-'+SID+'.jsonl')).write_bytes(self.path.read_bytes())
        with self.assertRaisesRegex(CheckError,'未匹配唯一'):
            self.status()

    def test_log_mismatch(self):
        with contextlib.closing(sqlite3.connect(self.home/'logs_2.sqlite',isolation_level=None)) as x:
            x.execute('insert into logs values (?,?,?)',(SID,'codex_core::session',
                 f'turn.id={TURN} server reported model {L} while requested model was {A}'))
        self.assertIn(L,self.status())

    def test_no_stale_when_next_started(self):
        self.event('event_msg', type='task_started',turn_id=SID)
        with self.assertRaisesRegex(CheckError,'尚未就绪'):
            self.status()


class Native(unittest.TestCase):
    def setUp(self):
        self.out=io.StringIO()
        redirect=contextlib.redirect_stdout(self.out)
        redirect.__enter__()
        self.addCleanup(redirect.__exit__,None,None,None)
        self.r=dict(model=A,provider='openai',effort='xhigh',tier='default',sid=SID)
        self.d=Detector()
        self.mock=Mock(version='0.180.0')
        self.ok={'reported':[],'routes':[],'verified':True}

    def test_live_notification_and_final_only(self):
        p=native.Probe(SID,TURN)
        def event(method,**args):
            p.consume(dict(method=method,params={'threadId':SID,'turnId':TURN,**args}))
        event('model/rerouted',threadId=TURN,fromModel=A,toModel='wrong')
        event('model/rerouted',turnId=SID,fromModel=A,toModel='wrong')
        event('model/safetyBuffering/updated',fasterModel='wrong')
        event('model/rerouted',fromModel=A,toModel=L)
        event('item/completed',item=dict(type='reasoning',text='private'))
        event('item/completed',item=dict(type='agentMessage',phase='commentary',text='private'))
        event('item/completed',item=dict(id='one',type='agentMessage',phase='final_answer',text=' answer '))
        event('turn/completed',turn=dict(id=SID,status='completed'))
        with self.assertRaises(CheckError):p.answer()
        event('turn/completed',turn=dict(id=TURN,status='completed'))
        self.assertEqual(p.answer(),'answer')
        self.assertEqual(p.changes,{(A,L)})
        self.assertNotIn('private',self.out.getvalue())

    def test_abnormal_stop(self):
        for name,details in [('error',dict(willRetry=True)),
                             ('turn/completed',dict(turn=dict(id=TURN,status='failed'))),
                             ('item/completed',dict(item=dict(type='commandExecution')))]:
            p=native.Probe(SID,TURN)
            with self.assertRaises(CheckError):
                p.consume(dict(method=name,params=dict(threadId=SID,turnId=TURN,**details)))
        self.mock.ask.side_effect=[('42',dict(self.ok)),CheckError('aborted')]
        with self.assertRaises(CheckError):
            native.collect(self.mock,self.r,'ability',A,self.d)
        self.assertEqual(self.mock.ask.call_count,2)

    def test_isolation_and_model_before_turn(self):
        reply=dict(thread=dict(id=TURN,ephemeral=True,turns=[],cliVersion='0.180.0'),
                   model=A,modelProvider='openai',reasoningEffort='xhigh',isolatedDynamicTools=True)
        mock=Mock(folder=Path.cwd(),seen=set(),version=None)
        for change in (dict(model=L),dict(modelProvider='other'),dict(reasoningEffort='low'),
                       dict(isolatedDynamicTools=False),dict(serviceTier='fast'),
                       dict(thread=dict(id=TURN,ephemeral=False))):
            mock.rpc.return_value={**reply,**change}
            with self.assertRaises(CheckError):native.Client.start(mock,self.r)
        mock.rpc.return_value=reply
        self.assertEqual(native.Client.start(mock,self.r),TURN)
        request=mock.rpc.call_args.args[1]
        self.assertEqual(request['dynamicTools'],[])
        self.assertEqual(request['environments'],[])
        self.assertFalse(request['allowProviderModelFallback'])
        with self.assertRaises(CheckError):native.Client.start(mock,self.r)

    def test_ability_baseline_and_history(self):
        self.mock.ask.side_effect=[(t[2],dict(self.ok)) for t in TASKS]
        record=native.collect(self.mock,self.r,'ability',A,self.d)
        check.check_record(record,self.d)
        self.assertEqual(self.mock.ask.call_count,6)
        self.assertEqual(sum(check.evaluate(record,self.d)),6)
        self.assertEqual(self.mock.ask.call_args_list[0].args[1],TASKS[0][1]+'\n只返回最终答案，不解释，不使用工具。')
        with tempfile.TemporaryDirectory(dir=Path.cwd()) as folder, patch.object(check,'HISTORY',Path(folder)/'history'):
            check.save(record)
            self.assertEqual(check.load(next(check.HISTORY.iterdir()),self.d),record)
            record['samples'][0]['pass']=False
            record['samples'][1]['routes']=[[A,L]]
            check.save(record)
            check.history(self.d)
            self.assertIn('由对变错：条件筛选',self.out.getvalue())
            self.assertIn(L,self.out.getvalue())
        record['samples'][1]['routes']=[[A,'sk-private']]
        with self.assertRaises(CheckError):check.check_record(record,self.d)

    def test_luna_label_blind_and_no_invented_server_model(self):
        self.mock.ask.side_effect=[(self.d.controls[L][str(n)],dict(self.ok)) for n,_ in self.d.questions[:3]]
        record=native.collect(self.mock,self.r,'quick',A,self.d)
        check.check_record(record,self.d)
        self.assertEqual(self.mock.ask.call_count,3)
        self.assertTrue(all(s['reported']==[] for s in record['samples']))
        self.assertEqual(check.evaluate(record,self.d)[0]['line'],'Luna')
        check.report(record,self.d)
        self.assertIn('未捕获',self.out.getvalue())
        self.assertIn('缺失',self.out.getvalue())

    def test_full_audit_budget_and_no_implicit_history(self):
        args=Mock(test='audit',confirm=True,expect=A,save=False)
        self.mock.ask.side_effect=([(q[2],dict(self.ok)) for q in TASKS]+
                                  [(self.d.controls[A][str(n)],dict(self.ok)) for n,_ in self.d.questions[:3]])
        with patch('native.target',return_value=self.r),patch('native.client') as client,patch('check.save') as save:
            client.return_value.__enter__.return_value=self.mock
            check.run_native(args,self.d)
            self.assertEqual(self.mock.ask.call_count,9)
            self.assertEqual(self.mock.ask.call_args_list[-1].args[1],self.d.questions[2][1])
            self.assertIn('6/6',self.out.getvalue())
            save.assert_not_called()

    def test_native_deep_and_replay(self):
        import random
        rng=random.Random(154)
        self.mock.ask.side_effect=[(json.dumps([rng.randrange(1,356) for i in range(n)]),dict(self.ok))
                                   for n,_ in self.d.questions]
        record=native.collect(self.mock,self.r,'deep',A,self.d)
        self.assertEqual(self.mock.ask.call_count,9)
        with tempfile.TemporaryDirectory(dir=Path.cwd()) as folder:
            dest=Path(folder)/'test.json'
            dest.write_text(json.dumps(record),encoding='utf8')
            replay=check.load(dest,self.d)
            self.assertEqual(replay,record)
            self.assertEqual(len(check.evaluate(replay,self.d)),3)

    def test_bad_sample_stops_immediately(self):
        self.mock.ask.side_effect=[(self.d.controls[A][str(self.d.questions[0][0])],dict(self.ok)),
                                   ('no digits',dict(self.ok))]
        with self.assertRaises(CheckError):
            native.collect(self.mock,self.r,'quick',A,self.d)
        self.assertEqual(self.mock.ask.call_count,2)

    def test_transport_mismatch(self):
        p=native.Probe(SID,TURN)
        with patch('native.time.sleep'),patch('native.logged_route',return_value=({'ApiKey'},{'responses_http'},set(),set())):
            with self.assertRaises(CheckError):p.evidence(None,None)

    def test_late_log_only_no_more_turns(self):
        p=native.Probe(SID,TURN)
        empty=(set(),set(),set(),set())
        matched=({'Chatgpt'},{'responses_websocket'},{L},{(A,L)})
        with patch('native.time.sleep'),patch('native.logged_route',side_effect=[empty]*6+[matched,empty]):
            result=p.evidence(None,None)
        self.assertTrue(result['verified'])
        self.assertEqual(result['routes'],[[A,L]])
        self.assertEqual(result['reported'],[L])

    def test_error_type_without_remote_message(self):
        p=native.Probe(SID,TURN)
        event=dict(method='error',params=dict(threadId=SID,turnId=TURN,willRetry=True,
                   error={'message':'private','codexErrorInfo':{'responseStreamDisconnected':{}}}))
        with self.assertRaisesRegex(CheckError,'responseStreamDisconnected') as caught:
            p.consume(event)
        self.assertNotIn('private',str(caught.exception))

    def test_reject_current_with_no_auth_evidence(self):
        r=dict(self.r,auth=set(),wire={'responses_websocket'},complete=False)
        with patch('native.current',return_value=r):
            with self.assertRaises(CheckError):native.target()

    def test_no_consent_no_client(self):
        args=Mock(test='audit',confirm=False,expect=A)
        with patch('native.target',return_value=self.r),patch('native.client') as client:
            with self.assertRaises(CheckError):check.run_native(args,self.d)
            client.assert_not_called()


if __name__ == '__main__':
    unittest.main()
