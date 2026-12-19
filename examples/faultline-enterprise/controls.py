from corpus import *
def parse(docs):
    aliases={};signed={};dispatch={};orders={}
    for k,v in docs.items():
        header,line=v.splitlines()
        c=[k,line]
        def match(pattern):return re.fullmatch(pattern,line)
        if header.startswith('OPEN PURCHASE'):
            orders[k]=match(r'Primary: (.+) \| Alternate: (.+)').groups()
        elif m:=match(r'(.+) now trades as (.+)\.'):aliases[m[1]]=m[2],c
        elif m:=match(r'(.+) took over all obligations of (.+)\.'):aliases[m[2]]=m[1],c
        elif '• SIGNED •' in header:
            m=match(r'(.+) will tender under (Bay \d+)\.') or match(r'For (.+), book (Bay \d+) instead\.')
            signed[m[1]]=max(signed.get(m[1],('',)),(header[-10:],m[2],c))
        elif m:=match(r'(Bay \d+) clears at (\w+)\.'):dispatch[m[1]]=c,m[2]
        elif m:=match(r'(\w+) consolidates (Bay \d+)\.'):dispatch[m[2]]=c,m[1]
    def path(name):
        alias,a=aliases.get(name,('',None))
        _,bay,b=signed.get(alias,('',None,None))
        return [a,b,*dispatch.get(bay,(None,None))]
    return {k:list(map(path,vs)) for k,vs in orders.items()}

def compare(docs,book,gold,width=3500,limit=8):
    chunks=[{}];size=0
    for k,v in docs.items():
        if size+len(v)>width:chunks.append({});size=0
        chunks[-1][k]=v;size+=len(v)
    terms=lambda s:collections.Counter(re.findall(r'\w+',s.lower()))
    tf=[terms(' '.join(c.values())) for c in chunks]
    df=collections.Counter(t for b in tf for t in b)
    avg=sum(sum(b.values()) for b in tf)/len(tf)
    def rank(q,k):
        def score(i):
            b=tf[i];norm=1.2*(.25+.75*sum(b.values())/avg)
            return sum(math.log(1+(len(tf)-df[w]+.5)/(df[w]+.5))*b[w]*2.2/(b[w]+norm) for w in terms(q))
        return heapq.nlargest(k,range(len(tf)),key=score)
    out={'One query':0,'Three rounds':0,'Full parser':0}
    full=parse(docs)
    for key,o in book.items():
        out['Full parser']+=full.get(key)==gold[key]
        for name,rounds in [('One query',[limit]),('Three rounds',[2,3,3])]:
            picked={key:docs[key]};q=' '.join(o['pair'])
            for i,k in enumerate(rounds):
                for ix in rank(q,k):picked.update(chunks[ix])
                a=parse(picked)[key]
                if i==0:q=' '.join(p[0][1].split(' as ')[-1].split(' took over')[0] for p in a if p[0]) or q
                else:q=' '.join(re.search(r'Bay (\d+)',p[1][1])[1] for p in a if p[1]) or q
            out[name]+=parse(picked)[key]==gold[key]
    return out
