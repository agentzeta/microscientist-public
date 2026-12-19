import argparse,datetime,json,time,webbrowser,urllib.error,sys,hashlib
from pathlib import Path
from controls import generate,compare,parse,SIZES,prompt,HUBS,SYSTEM
from verifier import score,pe,peers
from savant import savant,MODEL
from corpus import intervene

def digest(s):return hashlib.sha256(s.encode()).hexdigest()
def write(path,obj):
    path.write_text(json.dumps(obj,ensure_ascii=True,indent=2,allow_nan=False),encoding='utf8')
def run(scale='demo',seed=19,live=False,answer=None,peer=None,opener=False,change=False,before=None):
    d,b,g,t=generate(scale,seed)
    base=digest(SYSTEM+'\n'+prompt(d))
    changed=intervene(d,g,t) if change else None
    mode="api" if live else "import" if answer else "control"
    prior=None
    if before=='latest':
        before=Path('runs')/('base-'+scale+'-'+str(seed)+'-'+mode+'.json')
    if before:
        prior=pe.parse_json(Path(before).read_text())
        if not change or prior['prompt_sha256']!=base:raise ValueError('Wrong base')
    q=prompt(d)
    p=Path('runs')/(datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')+'-'+scale+'-'+mode)
    p.mkdir(parents=True)
    (p/'prompt.txt').write_text(q,encoding='utf8')
    (p/'system.txt').write_text(SYSTEM,encoding='utf8')
    write(p/'truth.json',g)
    print(p.resolve(),len(d),'documents,',len(q.encode()),'user prompt bytes',flush=True)
    usage={};seconds=None
    if live:
        print('One Savant API request. Wait here. No automatic retries.',flush=True)
        start=time.monotonic()
        raw,u=savant(q)
        seconds=round(time.monotonic()-start,2)
        usage={k:u[k] for k in ('prompt_tokens','completion_tokens','total_tokens') if type(u.get(k))==int}
    elif answer:raw=Path(answer).read_text(encoding='utf-8-sig')
    else:raw=json.dumps([[k,*v] for k,v in parse(d).items()])
    (p/'answer.txt').write_text(raw,encoding='utf8')
    write(p/'usage.json',dict(usage=usage,seconds=seconds))
    rows=pe.parse_json(raw)
    s=score(rows,d,b,g,t)
    report=dict(changed=changed,mode=mode,scale=scale,seed=seed,model=MODEL if live else None,documents=len(d),orders=len(b),
        bytes=len(q.encode()),prompt_sha256=digest(SYSTEM+'\n'+q),answer_sha256=digest(raw),seconds=seconds,usage=usage,
        controls=compare(d,b,g),score=s,hubs=HUBS)
    if prior:
        if prior['mode']!=mode:raise ValueError('Mismatched mode')
        old={x['id']:x for x in prior['score']['details']}
        oid,key=changed
        target=next(x for x in s['details'] if x['id']==oid)
        report['contrast']=dict(order=oid,notice=key,both_target_exact=old[oid]['ok'] and target['ok'],
            before=old[oid]['terminals'],after=target['terminals'],
            regressions=[x['id'] for x in s['details'] if x['id']!=oid and old[x['id']]['ok'] and not x['ok']],
            stable_exact=sum(x['id']!=oid and old[x['id']]['ok'] and x['ok'] for x in s['details']))
    if peer:report['overlap']=peers(report,pe.parse_json(Path(peer).read_text()))
    write(p/'result.json',report)
    summary={**report,'score':{k:v for k,v in s.items() if k!='details'}}
    write(p/'review.json',summary)
    page=Path(__file__).with_name('report.html').read_text(encoding='utf8')
    target=p/'index.html'
    target.write_text(page.replace('/*DATA*/null',json.dumps(report,ensure_ascii=True).replace('<','\\u003c')),encoding='utf8')
    if not change and not peer:
        write(Path('runs')/('base-'+scale+'-'+str(seed)+'-'+mode+'.json'),report)
    print(mode,s['exact'],'/',len(b),'exact',s['risk'],report['controls'],flush=True)
    print('Open',target.resolve(),' | Share review.json and index.html only after inspection.')
    if opener:webbrowser.open(target.resolve().as_uri())
    return report

if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('--scale',choices=SIZES,default='demo')
    a.add_argument('--seed',type=int,default=19)
    source=a.add_mutually_exclusive_group()
    source.add_argument('--live',action='store_true')
    source.add_argument('--answer')
    a.add_argument('--change',action='store_true')
    a.add_argument('--before',help='base result.json for a single-notice intervention')
    a.add_argument('--peer',help='prior result.json for the same prompt')
    a.add_argument('--open',dest='opener',action='store_true')
    try:run(**vars(a.parse_args()))
    except urllib.error.HTTPError as e:sys.exit(f'SubQ HTTP {e.code}. Check access, quota or request limits. No retry.')
    except (ValueError,OSError,KeyError,TypeError,IndexError,pe.PredicateError) as e:
        sys.exit(f'Stopped ({type(e).__name__}). Check connectivity, Python certificates or JSON. Inspect local runs before retrying. Do not share keys.')
