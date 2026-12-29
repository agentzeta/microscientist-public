"""Mechanical, source-bound checks; never scientific approval.
The expected packet digest must be provisioned by a trusted caller.
"""
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
import json,re

VERSION="predicateengine.v1"
UNITS={"g":("mass",1),"kg":("mass",1000),"mg":("mass",Fraction(1,1000)),
       "m":("length",1),"cm":("length",Fraction(1,100)),"s":("time",1),"min":("time",60),"count":("count",1)}
OPS={"ci_includes","ci_excludes","lt","le","gt","ge","equal","unit_compatible","sum_consistent","member","sample_reconcile","covariate_present","allocation_consistent"}
ALLOCATION={"computer_random","sealed_random","alternation","date_of_birth","self_selection","nonrandom_other"}
class PredicateError(ValueError): pass
def expect(ok,message):
    if not ok: raise PredicateError(message)
def checksum(record):
    try: return sha256(json.dumps(record,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()
    except (ValueError,TypeError) as e: raise PredicateError("noncanonical value") from e
def parse_json(text):
    def unique(items):
        expect(len(dict(items))==len(items),"duplicate JSON key")
        return dict(items)
    def nonfinite(_): raise PredicateError("nonfinite JSON value")
    try: return json.loads(text,object_pairs_hook=unique,parse_constant=nonfinite)
    except (ValueError,TypeError,RecursionError) as e: raise PredicateError("invalid JSON") from e
def fields(node,names,why):
    expect(isinstance(node,dict) and set(node)==set(names.split()),why)
def typed(node):
    expect(isinstance(node,dict) and "type" in node and "value" in node,"typed value missing")
    kind,value=node["type"],node["value"]
    expect(isinstance(kind,str),"invalid declared type")
    fields(node,"type value unit" if kind=="quantity" else "type value","unexpected typed fields")
    if kind in ("decimal","quantity"):
        expect(isinstance(value,str) and len(value)<=60 and re.fullmatch(r"-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?",value),"malformed decimal")
        n=Fraction(Decimal(value))
        if kind=="quantity":
            u=node["unit"]; expect(isinstance(u,str) and u in UNITS,"unknown unit")
            d,s=UNITS[u];return kind,(d,n*s)
        return kind,n
    if kind=="integer": expect(type(value) is int and abs(value)<10**60,"integer")
    elif kind=="boolean": expect(type(value) is bool,"boolean")
    elif kind=="string": expect(isinstance(value,str) and bool(value.strip()),"string")
    elif kind=="string_set":
        expect(isinstance(value,list) and all(isinstance(x,str) and x.strip() for x in value),"string set")
        expect(len(set(value))==len(value),"duplicate set element")
        return kind,frozenset(value)
    else: raise PredicateError("unsupported type")
    return kind,value
def apply(op,args):
    kinds=[k for k,_ in args];v=[x for _,x in args]
    if op in ("ci_includes","ci_excludes","lt","le","gt","ge","sum_consistent"):
        n=3 if op.startswith("ci_") else 2
        expect(len(v)>=2 if op=="sum_consistent" else len(v)==n,"numeric arity")
        expect(len(set(kinds))==1 and kinds[0] in ("integer","decimal","quantity"),"numeric types")
        if kinds[0]=="quantity":
            expect(len({x[0] for x in v})==1,"unit dimensions")
            v=[x[1] for x in v]
        if op.startswith("ci_"):
            lo,hi,t=v;expect(lo<=hi,"reversed interval")
            return (lo<=t<=hi)==(op=="ci_includes")
        if op=="sum_consistent": return v[0]==sum(v[1:])
        a,b=v;return {"lt":a<b,"le":a<=b,"gt":a>b,"ge":a>=b}[op]
    if op=="equal":
        expect(len(v)==2 and kinds[0]==kinds[1],"equality types")
        if kinds[0]=="quantity": expect(v[0][0]==v[1][0],"unit dimensions")
        return v[0]==v[1]
    if op=="unit_compatible":
        expect(kinds==["quantity","quantity"],"quantity types");return v[0][0]==v[1][0]
    if op in ("member","covariate_present"):
        expect(kinds==["string","string_set"],"membership types");return v[0] in v[1]
    if op=="sample_reconcile":
        expect(kinds==["integer"]*3 and all(x>=0 for x in v),"nonnegative counts");return v[0]==v[1]+v[2]
    if op=="allocation_consistent":
        expect(kinds==["string","string"] and all(x in ALLOCATION for x in v),"allocation procedures");return v[0]==v[1]
    raise PredicateError("unsupported operator")
def check(request,packet,*,expected_packet_sha256):
    fields(request,"schema claim claim_sha256 packet_sha256 evidence_id operator operands","request contract")
    claim=request["claim"];fields(claim,"id text kind scope","claim contract")
    expect(all(isinstance(x,str) and x.strip() for x in claim.values()),"invalid claim")
    fields(packet,"schema scope complete blocks evidence","packet contract")
    expect(request["schema"]==packet["schema"]==VERSION and claim["scope"]==packet["scope"],"scope/version")
    expect(checksum(claim)==request["claim_sha256"] and checksum(packet)==request["packet_sha256"]==expected_packet_sha256,"digest mismatch")
    op=request["operator"];expect(isinstance(op,str) and op in OPS,"operator")
    key=request["evidence_id"];expect(isinstance(key,str) and bool(key.strip()),"evidence ID")
    expect(type(packet["complete"]) is bool,"scope flag")
    if not packet["complete"] or claim["kind"]!="mechanical":
        return {"mechanical":"abstain","reason":"incomplete_scope" if not packet["complete"] else "scientific_claim_requires_review","scientific_validity":"not_evaluated"}
    expect(isinstance(packet["evidence"],dict) and key in packet["evidence"],"missing evidence")
    rec=packet["evidence"][key];fields(rec,"anchor quote valid bindings facts","evidence contract")
    expect(isinstance(packet["blocks"],dict) and isinstance(rec["anchor"],str) and rec["anchor"] in packet["blocks"],"anchor")
    text=packet["blocks"][rec["anchor"]];quote=rec["quote"]
    expect(isinstance(text,str) and isinstance(quote,str) and quote.strip() and quote in text,"quotation")
    start=text.find(quote);expect(text.find(quote,start+1)==-1,"ambiguous span")
    expect(rec["valid"] is True,"unvalidated extraction")
    bindings=rec["bindings"];expect(isinstance(bindings,dict) and claim["id"] in bindings,"claim binding")
    expect(bindings[claim["id"]]=={"claim_sha256":request["claim_sha256"],"operator":op,"operands":request["operands"]},"operand binding")
    expect(isinstance(request["operands"],list) and len(request["operands"])<=32 and isinstance(rec["facts"],dict),"operands")
    args=[];n=0
    for arg in request["operands"]:
        if isinstance(arg,dict) and set(arg)=={"field"}:
            f=arg["field"];expect(isinstance(f,str) and f in rec["facts"],"unproven operand")
            args.append(typed(rec["facts"][f]));n+=1
        else:
            fields(arg,"literal","operand contract");args.append(typed(arg["literal"]))
    expect(n>0,"no source-backed operand")
    return {"mechanical":"true" if apply(op,args) else "false","scientific_validity":"not_evaluated","evidence_id":key,"claim_sha256":request["claim_sha256"],"packet_sha256":expected_packet_sha256,"span":{"anchor":rec["anchor"],"start":start,"end":start+len(quote)}}

