import unittest, copy
from revision import score
GOOD={"cases":{"ordinary":{"mean":6,"valid_count":4},"missing":{"mean":5,"valid_count":2},"all_missing":{"mean":None,"valid_count":0},"zero_valid":{"mean":3,"valid_count":2}},"explanation":"Exclude nulls, not zeros; all-null returns null."}
class Tests(unittest.TestCase):
    def test_correct(self): self.assertTrue(score(GOOD))
    def test_missing_denominator(self):
        r=copy.deepcopy(GOOD);r["cases"]["missing"]={"mean":10/3,"valid_count":3};self.assertFalse(score(r))
    def test_all_missing(self):
        r=copy.deepcopy(GOOD);r["cases"]["all_missing"]["mean"]=0;self.assertFalse(score(r))
    def test_regression_zero(self):
        r=copy.deepcopy(GOOD);r["cases"]["zero_valid"]={"mean":6,"valid_count":1};self.assertFalse(score(r))
    def test_nan(self):
        r=copy.deepcopy(GOOD);r["cases"]["ordinary"]["mean"]=float("nan");self.assertFalse(score(r))
    def test_missing_case(self):
        r=copy.deepcopy(GOOD);del r["cases"]["ordinary"];self.assertFalse(score(r))
if __name__=="__main__":unittest.main()
