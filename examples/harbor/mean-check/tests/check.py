import json,math,sys
try:
    a=json.load(open(sys.argv[1]))
    assert set(a)=={"mean","matches_report"}
    assert type(a["mean"]) in (int,float) and math.isfinite(a["mean"])
    assert abs(a["mean"]-5.0)<=1e-6
    assert a["matches_report"] is False
except (AssertionError,ValueError,TypeError,KeyError,OSError):
    sys.exit(1)
