from collections import Counter,defaultdict
from pathlib import Path
import sys,hashlib
# ZIP bundles the public modules. A checkout uses the repository root.
if not (Path(__file__).parent/'research_v2').exists():
    sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from research_v2.contracts import ValidityContract
from research_v2 import predicateengine as pe
from controls import parse

def citation(c,docs):
    if not isinstance(c,list) or len(c)!=2 or not all(isinstance(x,str) for x in c):return None
    k,q=c
    if k not in docs or not q.strip():return None
    b=docs[k].encode();span=q.encode()
    start=b.find(span)
    if start<0 or b.find(span,start+1)!=-1:return None
    vc=ValidityContract.correspondence_only(k,q,b)
    return dict(id=k,quote=q,sha256=vc.provenance_hash,offset=start,end=start+len(span))

def score(rows,docs,book,gold,drafts):
    if not isinstance(rows,list):raise ValueError('Expected JSON array')
    found=defaultdict(list);invalid=0
    for row in rows:
        if not isinstance(row,list) or not row or not isinstance(row[0],str) or row[0] not in book:
            invalid+=1;continue
        found[row[0]].append(row[1:])
    exact=0;hits=0;total=0;risk=Counter();details=[];counts=Counter()
    for k,o in book.items():
        choices=found[k];a=choices[0] if len(choices)==1 else []
        reason='omitted' if not choices else 'duplicate' if len(choices)>1 else 'shape'
        trails=[]
        if len(a)==2 and all(isinstance(p,list) and len(p)==4 for p in a):
            reason=''
            for path,truth in zip(a,gold[k]):
                trace=[]
                for j,c in enumerate(path[:3]):
                    if c is None and j==2 and truth[j] is None:continue
                    total+=1
                    proof=citation(c,docs)
                    if proof:hits+=1;trace.append(proof)
                    if not proof:reason=reason or 'missing or invalid quote'
                    elif c!=truth[j]:reason=reason or ['wrong entity','draft or stale notice','wrong dispatch'][j]
                if path[-1]!=truth[-1]:reason=reason or 'terminal mismatch'
                trails.append(trace)
        ok=not reason and a==gold[k]
        exact+=ok
        terms=[p[-1] for p in gold[k]]
        state=('missing' if None in terms else terms[0] if terms[0]==terms[1] else 'diverse') if ok else 'unverified'
        if state not in ('unverified','missing','diverse'):risk[state]+=o['amount']
        counts[state]+=1
        details.append(dict(id=k,**o,ok=ok,state=state,reason=reason,terminals=terms if ok else [],trails=trails if ok else [],
            drafts=[docs[d] if d else None for d in drafts[k]] if ok else []))
    for hub,usd in risk.items():
        args=[pe.typed(dict(type='integer',value=i)) for i in [usd]+[z['amount'] for z in details if z['state']==hub]]
        if not pe.apply('sum_consistent',args):raise ValueError('Subtotal mismatch')
    return dict(exact=exact,invalid_rows=invalid,quotes_matched=hits,quotes_checked=total,
        risk=dict(risk.most_common()),counts=dict(counts),details=details,
        unresolved_usd=sum(x['amount'] for x in details if x['state'] in ('missing','unverified')))

def peers(one,two):
    # Error overlap on orders. No statistical independence assumption.
    if one['prompt_sha256']!=two['prompt_sha256']:raise ValueError('Different archives')
    if one['mode']=='control' or two['mode']=='control':raise ValueError('No controls as peers')
    if one['answer_sha256']==two['answer_sha256']:raise ValueError('Identical answer files cannot establish separate attempts')
    a={x['id']:x for x in one['score']['details']}
    b={x['id']:x for x in two['score']['details']}
    if a.keys()!=b.keys():raise ValueError('Order sets differ')
    return dict(both_exact=[k for k in a if a[k]['ok'] and b[k]['ok']],
        shared_failures=[k for k in a if not a[k]['ok'] and not b[k]['ok']],
        one_exact=[k for k in a if a[k]['ok']!=b[k]['ok']])
