import unittest
from research_v2.predicateengine import *
def fixture():
    c={"id":"c","text":"The interval excludes zero","kind":"mechanical","scope":"synthetic"}
    args=[{"field":"lo"},{"field":"hi"},{"literal":{"type":"decimal","value":"0"}}]
    q={"schema":VERSION,"claim":c,"claim_sha256":checksum(c),"evidence_id":"e","operator":"ci_excludes","operands":args}
    p={"schema":VERSION,"scope":"synthetic","complete":True,"blocks":{"a":"Interval [-0.04, 0.61]"},"evidence":{"e":{"anchor":"a","quote":"[-0.04, 0.61]","valid":True,"facts":{"lo":{"type":"decimal","value":"-0.04"},"hi":{"type":"decimal","value":"0.61"}},"bindings":{"c":{k:q[k] for k in ("claim_sha256","operator","operands")}}}}}
    q["packet_sha256"]=checksum(p)
    return q,p
class Tests(unittest.TestCase):
    def test_exact_but_false(self):
        q,p=fixture();r=check(q,p,expected_packet_sha256=checksum(p))
        self.assertEqual((r["mechanical"],r["scientific_validity"]),("false","not_evaluated"))
    def test_tamper(self):
        q,p=fixture();old=checksum(p);p["evidence"]["e"]["facts"]["lo"]["value"]="0.04";q["packet_sha256"]=checksum(p)
        with self.assertRaises(PredicateError):check(q,p,expected_packet_sha256=old)
    def test_units(self):
        self.assertTrue(apply("equal",[typed({"type":"quantity","value":"1","unit":"kg"}),typed({"type":"quantity","value":"1000","unit":"g"})]))
    def test_mismatched_dimensions_raise(self):
        g,m=(typed({"type":"quantity","value":"1","unit":u}) for u in ("g","m"))
        for op in ("equal","lt","le","gt","ge"):
            with self.assertRaises(PredicateError):apply(op,[g,m])
        self.assertFalse(apply("unit_compatible",[g,m]))
    def test_nonfinite(self):
        for v in ("NaN","Infinity"):
            with self.assertRaises(PredicateError):typed({"type":"decimal","value":v})
        with self.assertRaises(PredicateError):parse_json('{"x":1,"x":2}')
        with self.assertRaises(PredicateError):parse_json('['*200000)
    def test_scope(self):
        q,p=fixture();p["complete"]=False;q["packet_sha256"]=checksum(p)
        self.assertEqual(check(q,p,expected_packet_sha256=checksum(p))["mechanical"],"abstain")
    def test_reversed(self):
        with self.assertRaises(PredicateError):apply("ci_excludes",[("integer",2),("integer",1),("integer",0)])

