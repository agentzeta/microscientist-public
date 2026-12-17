"""Public educational revision task. No execution of submitted code in this scorer."""
import json, math

# Fictional results for four differently structured validation examples.
EXPECTED={"ordinary":(6.0,4),"missing":(5.0,2),"all_missing":(None,0),"zero_valid":(3.0,2)}
def score(response):
    if not isinstance(response,dict) or set(response)!={"cases","explanation"}:
        return False
    cases=response["cases"]
    if not isinstance(cases,dict) or set(cases)!=set(EXPECTED):
        return False
    for name,(mean,count) in EXPECTED.items():
        row=cases[name]
        if not isinstance(row,dict) or set(row)!={"mean","valid_count"} or type(row["valid_count"]) is not int or row["valid_count"]!=count:
            return False
        x=row["mean"]
        if mean is None:
            if x is not None: return False
        elif type(x) not in (int,float) or not math.isfinite(x) or abs(x-mean)>1e-9: return False
    return isinstance(response["explanation"],str) and bool(response["explanation"].strip())

if __name__=="__main__":
    import sys
    try:
        with open(sys.argv[1]) as f: r=json.load(f)
        ok=score(r)
        print("pass" if ok else "fail")
        sys.exit(0 if ok else 1)
    except (OSError,IndexError,ValueError,TypeError):
        sys.exit(1)
