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

