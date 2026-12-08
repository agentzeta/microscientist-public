def summarize(expected, rows):
    """Explicit population accounting; no silent loss of failed or abstained cases."""
    if len(set(expected))!=len(expected): raise ValueError("duplicate expected ID")
    index={}
    for row in rows:
        i=row['id']; s=row['status']
        if i in index or s not in ('correct','incorrect','abstained','failed'): raise ValueError("invalid result")
        index[i]=s
    if set(index)!=set(expected): raise ValueError("population mismatch")
    return {s:sum(v==s for v in index.values()) for s in ('correct','incorrect','abstained','failed')}

