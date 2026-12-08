import unittest
from microscientist import *
class Tests(unittest.TestCase):
    def setUp(self):
        self.p={"text":"Allocation was randomized.","scope_complete":False}
        self.f={"category":"missing_control","paper_sha256":digest(self.p["text"]),"start":0,"end":10,"quote":"Allocation"}
    def test_source(self): self.assertEqual(validate(self.p,self.f),"SOURCE_MATCH_ONLY")
    def test_fabricated(self):
        with self.assertRaises(ValueError): validate(self.p,dict(self.f,quote="Fabricated"))
    def test_scope(self): self.assertEqual(validate(self.p,dict(self.f,category="omitted_reporting")),"UNASSESSABLE")
    def test_budget(self): self.assertEqual(allocate([Experiment("a",3,4),Experiment("b",2,3),Experiment("c",5,6)],5),(7,("a","b")))
    def test_duplicate(self):
        with self.assertRaises(ValueError): allocate([Experiment("a",1,1)]*2,2)

