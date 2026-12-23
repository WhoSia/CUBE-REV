"""Finite check of the sparse colour-graph stationary cover certificates."""
from itertools import combinations
from collections import Counter
import json

def near(edges, sign, orientation):
    """All legal words <=4 away from the canonical ordered endpoint word."""
    n = len(edges)
    options = []
    for a,b in edges:
        opts = []
        for j,(c,d) in enumerate(edges):
            for f,(x,y) in enumerate(((c,d),(d,c))):
                diff = int(a!=x)+int(b!=y)
                mask = (int(a!=x),int(b!=y))
                opts.append((j,f,diff,mask))
        options.append(opts)
    def go(i, used, inv, flip, distance, support):
        if i == n:
            if inv==sign and flip==orientation:
                yield tuple(support)
            return
        for j,f,d,mask in options[i]:
            if used>>j&1 or d+distance>4:
                continue
            extra = [2*i+k for k in range(2) if mask[k]]
            yield from go(i+1,used|1<<j,inv^((used>>(j+1)).bit_count()%2),
                          flip^f,distance+d,support+extra)
    return list(go(0,0,0,0,0,[]))

def cover(edges):
    blocks = {}
    for i,(a,b) in enumerate(edges):
        blocks.setdefault(a,[]).append(2*i+1)
        blocks.setdefault(b,[]).append(2*i)
    leaves = [l[0] for l in blocks.values() if len(l)==1]
    twos = [l for l in blocks.values() if len(l)==2]
    threes = [l for l in blocks.values() if len(l)==3]
    t = [1]*(2*len(edges))  # units of half a query
    omitted = None
    if twos:
        omitted = tuple(twos[0])
        for j in omitted: t[j] = 0
    elif len(leaves)>=2:
        for j in leaves[:2]: t[j] = 0
    elif threes:
        triple = threes[0]
        # If a leaf exists, avoid omitting the adjacent row's address.
        pair = next(p for p in combinations(triple,2)
                    if not leaves or all(j//2 != leaves[0]//2 for j in p))
        omitted = tuple(sorted(pair))
        for j in pair: t[j] = 0
        t[next(j for j in triple if j not in pair)] = 2
        if leaves: t[leaves[0]]=0
    elif leaves:
        t[leaves[0]]=0
    return t,omitted

def audit(name, edges):
    edges = tuple(sorted(tuple(sorted(x)) for x in edges))
    n=len(edges)
    deg=Counter(x for p in edges for x in p)
    t, omitted=cover(edges)
    odd=near(edges,1,0)
    # At most one hypothesis on any particular two-element support.
    assert len([x for x in odd if x==omitted]) <= 1
    assert not any(len(x)==3 for x in odd)
    assert all(sum(t[j] for j in s)>=2 for s in odd if s!=omitted), (name,t,omitted)
    assert len(odd)==len(set(odd)) or all(len(x)!=2 for x in odd if odd.count(x)>1)
    even=near(edges,0,1)
    flip_t=[0,0]+[1]*(2*n-2)
    assert all(sum(flip_t[j] for j in s)>=2 for s in even if s!=(0,1))
    assert all(not (0 in s and 1 in s) for s in even if len(s)==3)
    assert len([x for x in even if x==(0,1)])==1
    # The challenger cover omits at most one state; d>=5 automatically covered.
    assert t.count(0)<=3
    return dict(name=name,n=n,degrees=sorted(deg.values()),
                sign_near=len(odd),orientation_near=len(even),
                sign_cover_twice=sum(t),omitted_support=omitted)

K4=list(combinations(range(4),2))
K5=list(combinations(range(5),2))
graphs = [
    ('matching5',[(2*i,2*i+1) for i in range(5)]),
    ('star5',[(0,i) for i in range(1,6)]),
    ('K4_minus_edge',K4[:-1]),
    ('matching6',[(2*i,2*i+1) for i in range(6)]),
    ('path6',[(i,i+1) for i in range(6)]),
    ('star6',[(0,i) for i in range(1,7)]),
    ('K4',K4),('K4_leaf',K4+[(0,4)]),
    ('K4_external_leaf',K4+[(4,5),(0,4),(1,4),(2,4)]),
    ('K5',K5),('K5_leaf',K5+[(0,5)]),
    ('K5_two_leaves',K5+[(0,5),(1,6)]),
    ('K5_degree2',K5+[(0,5),(1,5)]),
]
print(json.dumps(dict(status='PASS',cases=[audit(*x) for x in graphs]),sort_keys=True))
