"""Exact small-game court for the fixed-schedule rate (standard library only)."""
from fractions import Fraction as F
from itertools import combinations, product
from functools import lru_cache
from random import Random
from pair_rate import corners

def dot(x,y):
    return sum(a*b for a,b in zip(x,y))

def solve(rows, rhs):
    n=len(rows)
    A=[list(map(F,row))+[F(z)] for row,z in zip(rows,rhs)]
    for j in range(n):
        k=next((k for k in range(j,n) if A[k][j]),None)
        if k is None:return None
        A[j],A[k]=A[k],A[j]
        z=A[j][j]; A[j]=[v/z for v in A[j]]
        for k in range(n):
            if k!=j:
                z=A[k][j]
                A[k]=[a-z*b for a,b in zip(A[k],A[j])]
    return tuple(row[-1] for row in A)

def projected(game,pair):
    i,j=pair
    return [([(u[i],u[j]) for u in q],c) for q,c in game]

def constraints(game,r,pair):
    i,j=pair; pg=projected(game,pair); P={F(0),F(1)}
    for q,_ in pg:
        for (a,b),(c,d) in combinations(q,2):
            den=a-b-c+d
            if den:
                l=F(d-b,den)
                if 0<=l<=1:P.add(l)
    return set((tuple(min(l*a+(1-l)*b for a,b in q) for q,_ in pg),l*r[i]+(1-l)*r[j]) for l in P)

def fixed_rate(game,r,pairs):
    N=len(game); groups=[constraints(game,r,p) for p in pairs]
    allrows=set().union(*groups)
    allrows.update((tuple(int(i==j) for i in range(N)),F(0)) for j in range(N))
    best=None
    for sel in combinations(allrows,N):
        x=solve([v for v,b in sel],[b for v,b in sel])
        if x is None or min(x)<0:continue
        if not all(any(dot(a,x)>=b for a,b in g) for g in groups):continue
        cost=dot(x,[c for q,c in game])
        best=cost if best is None else min(best,cost)
    assert best is not None
    return best

def fixed_exact(game,r,pairs):
    # cap is enough: an individually usable q kills any pair after cap
    # reads; a q with projected zero reply cannot help against that pair.
    cap=max(r[i]+r[j]-1 for i,j in pairs)
    opts=[]
    for i,j in pairs:
        arr=[]
        for q,c in game:
            cur={(0,0)}; z=[cur]
            for _ in range(cap):
                cur={(a+u[i],b+u[j]) for a,b in cur for u in q
                     if a+u[i]<r[i] and b+u[j]<r[j]}
                z.append(cur)
            arr.append(z)
        opts.append((i,j,arr))
    def works(counts):
        for i,j,arr in opts:
            cur={(0,0)}
            for n,z in zip(counts,arr):
                cur={(a+c,b+d) for a,b in cur for c,d in z[n]
                     if a+c<r[i] and b+d<r[j]}
                if not cur:break
            if cur:return False
        return True
    best=sum(c*cap for q,c in game)
    for n in product(range(cap+1),repeat=len(game)):
        cost=dot(n,[c for q,c in game])
        if cost<best and works(n):best=cost
    return best

def adaptive(game,r,labels):
    @lru_cache(None)
    def rec(s):
        if len({f for f,v in zip(labels,s) if v})<=1:return 0
        opts=[]
        for q,c in game:
            nxt=[tuple(max(v-a,0) for a,v in zip(u,s)) for u in q]
            if s not in nxt:opts.append(c+max(rec(t) for t in nxt))
        assert opts
        return min(opts)
    return rec(r)

def pair_lower(game,r,pairs):
    g=[]
    for i,j in pairs:
        val=[x*r[i]+y*r[j] for q,c in projected(game,(i,j)) for x,y in corners(q,c)]
        g.append(min(val))
    return max(g),sum(g)

def main():
    rng=Random(20261230); states=cases=0; max_gap=F(0)
    for _ in range(220):
        M=rng.choice((2,3,3,4)); N=rng.choice((1,2,2,3))
        labels=tuple(rng.randrange(2) for _ in range(M))
        pairs=[(i,j) for i,j in combinations(range(M),2) if labels[i]!=labels[j]]
        if not pairs:continue
        game=[([tuple(rng.randrange(4) for _ in range(M)) for _ in range(rng.randrange(1,4))],rng.randrange(1,4)) for _ in range(N)]
        if not all(any(all(u[i] or u[j] for u in q) for q,c in game) for i,j in pairs):continue
        cases+=1
        for _ in range(2):
            r=tuple(rng.randrange(1,6) for _ in range(M))
            f=fixed_rate(game,r,pairs); z=fixed_exact(game,r,pairs); C=sum(c for _,c in game)
            lo,hi=pair_lower(game,r,pairs)
            assert lo<=f<=hi
            assert f-C<=z<=f+C
            assert adaptive(game,r,labels)<=z
            assert fixed_rate(game,tuple(2*v for v in r),pairs)==2*f
            if N==1:assert f==lo
            max_gap=max(max_gap,abs(z-f));states+=1
    examples=0
    for M in range(2,6):
        for labels in (tuple(range(M)),tuple(i%2 for i in range(M))):
            pairs=[(i,j) for i,j in combinations(range(M),2) if labels[i]!=labels[j]]
            game=[([tuple(int(k==i) for k in range(M)),tuple(int(k==j) for k in range(M))],1) for i,j in pairs]
            for r in product(range(1,4),repeat=M):
                assert adaptive(game,r,labels)==sum(r)-1
                examples+=1
                if M<=3:
                    assert fixed_exact(game,r,pairs)==sum(r[i]+r[j]-1 for i,j in pairs)
                    assert fixed_rate(game,r,pairs)==sum(r[i]+r[j] for i,j in pairs)
    print(f"PASS random_games={cases} random_states={states} max_sample_abs_fixed_error={max_gap} pair_family_adaptive_states={examples}")
    print("pair-family fixed exact and polyhedral checks: all M=2..3, residuals 1..3; both label patterns")
    assert cases>100 and states>200

if __name__=='__main__':main()
