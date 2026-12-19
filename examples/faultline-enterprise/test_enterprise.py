import unittest,io,tempfile,os,json
from unittest.mock import patch
from corpus import *
from controls import compare,parse
from verifier import score,citation,pe,peers
from savant import read_stream
from run import run
class Audit(unittest.TestCase):
    def setUp(self):
        self.d,self.b,self.g,self.t=generate('smoke',19)
        self.rows=[[k,*v] for k,v in parse(self.d).items()]
    def grade(self):
        return score(self.rows,self.d,self.b,self.g,self.t)
    def test_deterministic(self):
        self.assertEqual(self.d,generate('smoke',19)[0])
    def test_parser(self):
        for seed in [0,12,19,63,104]:
            d,b,g,t=generate('demo',seed)
            self.assertEqual(parse(d),g)
            self.assertEqual(sum(v[1][-1] is None for v in g.values()),3)
    def test_missing_and_diverse(self):
        self.assertEqual(self.grade()['counts']['missing'],1)
        self.assertEqual(self.grade()['counts']['diverse'],1)
    def test_omission(self):
        self.rows=[]
        self.assertEqual(self.grade()['unresolved_usd'],sum(o['amount'] for o in self.b.values()))
    def test_bad_quote(self):
        self.rows[0][1][0][1]+='?'
        self.assertEqual(self.grade()['exact'],3)
    def test_quote_unique(self):
        self.assertIsNone(citation(['p','aa'],{'p':'aaa'}))
    def test_duplicate(self):
        self.rows.append(self.rows[0])
        self.assertEqual(self.grade()['exact'],3)
    def test_false_terminal(self):
        self.rows[0][1][-1]='fiction'
        self.assertEqual(self.grade()['exact'],3)
    def test_changes(self):
        before=self.d.copy()
        oid,key=intervene(self.d,self.g,self.t)
        self.assertEqual([k for k in before if before[k]!=self.d[k]],[key])
        self.assertEqual(parse(self.d),self.g)
        self.assertEqual(self.grade()['exact'],3)
    def test_chunked(self):
        d,b,g,t=generate('demo',19)
        c=compare(d,b,g)
        self.assertLess(c['One query'],c['Full parser'])
        self.assertEqual(compare(self.d,self.b,self.g)['One query'],4)
    def test_no_stop(self):
        for reason in ['null','"length"','"content_filter"']:
            with self.assertRaises(ValueError):
                read_stream(io.BytesIO(('data: {"choices":[{"delta":{"content":"[]"},"finish_reason":'+reason+'}]}\ndata: [DONE]\n').encode()))
    def test_stop(self):
        self.assertEqual(read_stream(io.BytesIO(b'data: {"choices":[{"delta":{"content":"[]"},"finish_reason":"stop"}]}\ndata: [DONE]\n'))[0],'[]')
    def test_peer(self):
        r=dict(mode='api',prompt_sha256='a',answer_sha256='x',score=self.grade())
        with self.assertRaises(ValueError):peers(r,r)
        self.rows.pop()
        self.assertEqual(len(peers(r,dict(r,answer_sha256='y',score=self.grade()))['one_exact']),1)
    def test_mock_request(self):
        start=os.getcwd()
        with tempfile.TemporaryDirectory() as tmp,patch('run.savant',return_value=(json.dumps(self.rows),{'prompt_tokens':33})) as mock:
            try:
                os.chdir(tmp)
                result=run('smoke',live=True)
                mock.assert_called_once_with(prompt(self.d))
                self.assertEqual(result['score']['exact'],4)
            finally:os.chdir(start)
    def test_latest(self):
        start=os.getcwd()
        with tempfile.TemporaryDirectory() as tmp:
            try:
                os.chdir(tmp)
                run('smoke')
                out=run('smoke',before='latest',change=True)
                self.assertEqual(out['contrast']['stable_exact'],3)
            finally:os.chdir(start)
