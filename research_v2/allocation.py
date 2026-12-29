"""Exact small-instance precedence and multi-resource allocation; no learned values."""
from itertools import combinations
def allocate(tasks,budgets):
    if not isinstance(budgets,dict) or not budgets or any(type(v) is not int or v<0 for v in budgets.values()): raise ValueError("budgets")
    if not isinstance(tasks,list) or len(tasks)>16: raise ValueError("at most 16 tasks")
    by={}
    for t in tasks:
        if not isinstance(t,dict) or set(t)!={'id','requires','cost','value_lower'}: raise ValueError("task")
        i=t['id']
        if not isinstance(i,str) or not i.strip() or i in by: raise ValueError("id")
        if not isinstance(t['requires'],list) or any(not isinstance(x,str) for x in t['requires']): raise ValueError("dependencies")
        if not isinstance(t['cost'],dict) or set(t['cost'])!=set(budgets) or any(type(v) is not int or v<0 for v in t['cost'].values()): raise ValueError("cost")
        if type(t['value_lower']) is not int or not 0<=t['value_lower']<=1000000: raise ValueError("value")
        by[i]=t
    def visit(i,trail):
        if i not in by or i in trail: raise ValueError("unknown dependency or cycle")
        for j in by[i]['requires']: visit(j,trail|{i})
    for i in by: visit(i,set())
    best=(0,())
    for n in range(len(by)+1):
        for ids in combinations(sorted(by),n):
            chosen=set(ids)
            if any(not set(by[i]['requires'])<=chosen for i in ids): continue
            if any(sum(by[i]['cost'][k] for i in ids)>v for k,v in budgets.items()): continue
            score=sum(by[i]['value_lower'] for i in ids)
            if score>best[0]: best=(score,ids)
    return best

