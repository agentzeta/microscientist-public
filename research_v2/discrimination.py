"""Source pointers are not scientific judgments."""
import json
from hashlib import sha256
from math import isfinite

def digest(obj):
    return sha256(json.dumps(obj,sort_keys=True,ensure_ascii=False,allow_nan=False,separators=(',',':')).encode()).hexdigest()

def parse(raw, passages):
    if not isinstance(passages,list) or any(not isinstance(p,str) or not p.strip() for p in passages):
        raise ValueError("invalid passages")
    def unique(pairs):
        if len(dict(pairs))!=len(pairs): raise ValueError("duplicate key")
        return dict(pairs)
    try:
        obj=json.loads(raw,object_pairs_hook=unique)
        if not isinstance(obj,dict) or set(obj)!={'decision','id'} or not isinstance(obj['decision'],str) or obj['decision'] not in ('support','reject','abstain') or type(obj['id']) is not int: raise ValueError("contract")
        i=obj['id']; valid=1<=i<=len(passages) if obj['decision']=='support' else i==0
        if not valid: raise ValueError("pointer")
        return obj
    except (ValueError,TypeError,RecursionError):
        return None

def bind(raw, claim, packet, expected_digest):
    if not isinstance(claim,str) or not claim.strip(): raise ValueError("claim")
    if not isinstance(packet,dict) or set(packet)!={'passages','complete'} or type(packet['complete']) is not bool: raise ValueError("packet")
    if digest(packet)!=expected_digest: raise ValueError("packet mismatch")
    result=parse(raw,packet['passages'])
    out={'claim':claim,'claim_sha256':digest(claim),'packet_sha256':expected_digest,'scientific_validity':'not_evaluated','decision':result,'source_verdict':'NO_SUPPORT_SPAN'}
    if not packet['complete']: out['source_verdict']='UNASSESSABLE'
    elif result and result['decision']=='support':
        i=result['id']-1; out.update(source_verdict='SOURCE_MATCH_ONLY',quote=packet['passages'][i],passage_id=i+1)
    return out

def interval_excludes(lo,hi,target=0):
    if any(type(x) not in (int,float) or (type(x) is float and not isfinite(x)) for x in (lo,hi,target)) or lo>hi: raise ValueError("invalid interval")
    return not lo<=target<=hi

