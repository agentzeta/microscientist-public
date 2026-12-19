import io,json,tempfile,unittest
from unittest.mock import patch
import faultline as f
class Checks(unittest.TestCase):
 def setUp(self):
    self.b,self.d,self.g=f.archive(64,19,18)
    self.rows=f.join(self.d)
 def test_controls(self):
    for seed in [1,2,19,44,80]:
        b,d,g=f.archive(64,seed,18)
        self.assertEqual(f.grade(f.join(d),b,g)['exact'],64)
        self.assertEqual(sum(f.classify(v)=='unknown' for v in g.values()),6)
 def test_missed(self):
    s=f.grade([],self.b,self.g)
    self.assertEqual(s['unresolved'],sum(x['amount'] for x in self.b));self.assertEqual(s['risk'],{})
 def test_duplicate(self):
    self.assertEqual(f.grade(self.rows+[self.rows[0]],self.b,self.g)['exact'],63)
 def test_swap(self):
    self.rows[0][1:]=self.rows[0][1:][::-1]
    self.assertEqual(f.grade(self.rows,self.b,self.g)['exact'],63)
 def test_unsigned(self):
    key=self.rows[0][0];v=next(o['vendors'][0] for o in self.b if o['id']==key)
    self.rows[0][1][0]=next(k for k,r in self.d.items() if r.startswith('DRAFT') and v in r)
    self.assertEqual(f.grade(self.rows,self.b,self.g)['exact'],63)
 def test_stream(self):
    self.assertEqual(f.read_stream(io.BytesIO(b'data: {"choices":[{"delta":{"content":"[]"},"finish_reason":"stop"}]}\n\ndata: [DONE]\n'))[0],'[]')
    with self.assertRaises(ValueError):f.read_stream(io.BytesIO(b'data: {"choices":[{"delta":{"content":"[]"},"finish_reason":"length"}]}\n'))
 def test_format(self):
    self.assertEqual(f.parse_answer(chr(96)*3+'json\n[]\n'+chr(96)*3),[])
    with self.assertRaises(ValueError):f.parse_answer('{}')
 def test_mock(self):
    with tempfile.TemporaryDirectory() as t,patch.object(f,'savant',return_value=('[]',{})) as call:
        r=f.run(6,19,3,True,t);call.assert_called_once();self.assertEqual(r['score']['exact'],0)
        self.assertNotIn('gold',call.call_args[0][0])
 def test_no_secret(self):
    with tempfile.TemporaryDirectory() as t,patch.dict(f.os.environ,{'SUBQ_API_KEY':'fake-only-for-test'}):
        r=f.run(6,19,3,False,t)
        for p in f.pathlib.Path(t).glob('*/*'):self.assertNotIn('fake-only-for-test',p.read_text())
