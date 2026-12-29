import unittest
from research_v2.discrimination import bind,digest,parse,interval_excludes
from research_v2.allocation import allocate
from research_v2.coverage import summarize
class ResearchTests(unittest.TestCase):
    def test_claim(self):
        p={'passages':['Allocation was randomized.'],'complete':True}
        r=bind('{"decision":"support","id":1}','Not randomized',p,digest(p))
        self.assertEqual(r['scientific_validity'],'not_evaluated')
        self.assertEqual(r['claim'],'Not randomized')
    def test_digest(self):
        with self.assertRaises(ValueError): bind('{}','claim',{'passages':['x'],'complete':True},'wrong')
    def test_scope(self):
        p={'passages':['x'],'complete':False}
        self.assertEqual(bind('{"decision":"support","id":1}','claim',p,digest(p))['source_verdict'],'UNASSESSABLE')
    def test_bad(self):
        self.assertIsNone(parse('{"decision":[],"id":1}',['x']))
        self.assertIsNone(parse('{"decision":"support","id":true}',['x']))
    def test_interval(self):
        self.assertFalse(interval_excludes(-.04,.61))
        self.assertTrue(interval_excludes(.01,.61))
        with self.assertRaises(ValueError): interval_excludes(float('nan'),1)
    def test_allocation(self):
        tasks=[{'id':'setup','requires':[],'cost':{'gpu':1,'human':1},'value_lower':0},{'id':'test','requires':['setup'],'cost':{'gpu':2,'human':1},'value_lower':5}]
        self.assertEqual(allocate(tasks,{'gpu':3,'human':2}),(5,('setup','test')))
        self.assertEqual(allocate(tasks,{'gpu':3,'human':1}),(0,()))
    def test_coverage(self):
        self.assertEqual(summarize(['a'],[{'id':'a','status':'failed'}])['failed'],1)
        with self.assertRaises(ValueError): summarize(['a'],[])
    def test_deep_nesting_is_rejected(self):
        self.assertIsNone(parse('['*200000,['x']))
    def test_interval_large_integer(self):
        self.assertFalse(interval_excludes(0,10**400))
        with self.assertRaises(ValueError): interval_excludes(0,float('inf'))



class ValidityContractRegressionTests(unittest.TestCase):
    def _contract(self, correspondence="matched", span="source passage", scope=True):
        from research_v2.contracts import ValidityContract
        return ValidityContract("claim-1", span, correspondence, "supports", scope,
                                ("byte_correspondence", "scientific_support"), (), "a" * 64)

    def test_support_promotion_requires_matched_correspondence(self):
        for status in ("not_matched", "not_checked"):
            with self.subTest(status=status):
                self.assertFalse(self._contract(correspondence=status).permits_support_promotion())
        self.assertTrue(self._contract().permits_support_promotion())
        self.assertFalse(self._contract(scope=False).permits_support_promotion())

    def test_matched_correspondence_requires_nonblank_source_span(self):
        for span in (None, "", "  ", "\t\n", 17):
            with self.subTest(span=span), self.assertRaises(ValueError):
                self._contract(span=span)

    def test_correspondence_only_never_promotes_support(self):
        from research_v2.contracts import ValidityContract
        self.assertFalse(ValidityContract.correspondence_only(
            "claim-1", "source passage", b"source passage").permits_support_promotion())
