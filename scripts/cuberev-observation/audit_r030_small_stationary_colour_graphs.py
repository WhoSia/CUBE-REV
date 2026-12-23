"""Exact finite certificates for all simple colour graphs with 3 or 4 edges."""
from itertools import combinations, permutations, product
from collections import Counter
import json

def canon(edges):
    ds = Counter(x for edge in edges for x in edge)
    groups = [tuple(v for v in sorted(ds) if ds[v] == d)
              for d in sorted(set(ds.values()))]
    best = None
    for ps in product(*(permutations(g) for g in groups)):
        m = {v:i for i,v in enumerate(sum(ps, ()))}
        key = tuple(sorted(tuple(sorted((m[a],m[b]))) for a,b in edges))
        if best is None or key < best:
            best = key
    return best

def next_graphs(graphs):
    out = set()
    for g in graphs:
        v = 1 + max((x for p in g for x in p), default=-1)
        for p in combinations(range(v+2), 2):
            if p not in g:
                out.add(canon(g+(p,)))
    return out

def codes(g):
    n = len(g)
    for p in permutations(range(n)):
        if sum(a>b for i,a in enumerate(p) for b in p[i+1:])%2:
            continue
        for f in product((0,1), repeat=n):
            if sum(f)%2 == 0:
                yield sum((g[j][::-1] if t else g[j] for j,t in zip(p,f)), ())

def weights(n):
    """Grid of exact half-integer covers of cost n-1."""
    N=2*n
    for d in (2,):
        for t in product(range(d+1), repeat=N):
            if sum(t)!=d*(n-1):
                continue
            bad=0
            for s in range(1<<N):
                if sum(t[j] for j in range(N) if s>>j&1)<d:
                    bad |= 1<<s
            yield bad,t,d

def verify(g, candidates):
    n=len(g); u=sum(g,()); C=list(codes(g))
    deg=Counter(x for edge in g for x in edge)
    leaves=sum(d==1 for d in deg.values())
    assert 2 in deg.values() or leaves>=2 or (leaves==1 and 3 in deg.values())
    opts=g+tuple(p[::-1] for p in g)
    words=(sum(seq,()) for seq in product(opts,repeat=n))
    near=halves=thirds=0
    for w in words:
        if sum(a!=b for a,b in zip(w,u))>2:
            continue
        near+=1
        supports=Counter(sum(1<<i for i,(a,b) in enumerate(zip(w,c)) if a!=b) for c in C)
        present=sum(1<<s for s in supports)
        multi=sum(1<<s for s,k in supports.items() if k>1)
        for bad,t,d in candidates:
            if (bad&present).bit_count()<=1 and not bad&multi:
                # Recheck with the literal code words (including duplicates).
                uncovered=sum(sum(t[i] for i,(a,b) in enumerate(zip(w,c)) if a!=b)<d for c in C)
                assert uncovered<=1 and sum(t)==d*(n-1)
                halves+=d==2; thirds+=d==3
                break
        else:
            raise AssertionError((g,w))
    return dict(edges=g,legal=len(C),near_valid_words=near,half_covers=halves,third_covers=thirds)

def main():
    graphs={()}
    result=[]
    for n in range(1,5):
        graphs=next_graphs(graphs)
        if n<3:continue
        assert len(graphs)=={3:5,4:11}[n]
        candidates=list(weights(n))
        result.append(dict(n=n,graphs=[verify(g,candidates) for g in sorted(graphs)]))
    print(json.dumps(dict(status='PASS',results=result),sort_keys=True))

if __name__=='__main__':
    main()
