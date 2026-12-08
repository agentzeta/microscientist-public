"""Offline reference contracts; no network, model calls or scientific verdict."""
import hashlib
from dataclasses import dataclass
CATEGORIES={"omitted_reporting","missing_control","inapplicable_control","plausible_confounder","unsupported_criticism"}
def digest(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()
def validate(packet, finding):
    if finding.get("category") not in CATEGORIES:
        raise ValueError("unknown category")
    if finding.get("paper_sha256") != digest(packet["text"]):
        raise ValueError("source mismatch")
    if type(finding.get("start")) is not int or type(finding.get("end")) is not int:
        raise ValueError("offsets must be integers")
    a,b=finding["start"],finding["end"]
    if not 0<=a<b<=len(packet["text"]) or packet["text"][a:b]!=finding.get("quote"):
        raise ValueError("source span mismatch")
    if finding["category"]=="omitted_reporting" and packet.get("scope_complete") is not True:
        return "UNASSESSABLE"
    return "SOURCE_MATCH_ONLY"
@dataclass(frozen=True)
class Experiment:
    id: str
    cost: int
    value: int
def allocate(experiments,budget):
    """Exact integer knapsack for small synthetic planning populations."""
    if type(budget) is not int or not 0<=budget<=10000: raise ValueError("budget")
    if len(experiments)>100 or len({e.id for e in experiments})!=len(experiments): raise ValueError("population")
    dp=[(0,()) for _ in range(budget+1)]
    for e in sorted(experiments,key=lambda x:x.id):
        if type(e.cost) is not int or e.cost<=0 or type(e.value) is not int or e.value<0: raise ValueError("cost/value")
        for b in range(budget,e.cost-1,-1):
            v,ids=dp[b-e.cost]
            if v+e.value>dp[b][0]: dp[b]=(v+e.value,ids+(e.id,))
    return dp[budget]

