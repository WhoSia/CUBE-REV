# Usage: potential_steps.py M E families.jsonl stride K samples  (families from exhaustive_families or random_families)
"""k-step property: the questioner can force f to drop by at least k within k questions, or end the game earlier with f dropping by the number of questions used."""
import itertools, random, sys, json
from functools import lru_cache
import numpy as np
from scipy.optimize import linprog
M=int(sys.argv[1]); E=int(sys.argv[2]); fams=[json.loads(l)['q'] for l in open(sys.argv[3])][::int(sys.argv[4])]; K=int(sys.argv[5]); NS=int(sys.argv[6])
def mk(Q):
    W=list(itertools.product(*Q)); n=len(Q)
    @lru_cache(None)
    def f(r):
        live=[y for y in range(M) if r[y]>0]
        if len(live)<=1: return 0.0
        best=0.0
        for w in W:
            vals=[]
            for z in live:
                A=[];b=[];ok=True
                for y in live:
                    row=[0 if w[i]>>y&1 else 1 for i in range(n)]+[1 if y==z else 0]
                    if not any(row): ok=False;break
                    A.append(row);b.append(r[y])
                if ok: vals.append(linprog(np.ones(n+1),A_ub=-np.array(A,float),b_ub=-np.array(b,float),method='highs').fun)
            best=max(best,min(vals) if vals else 1e9)
        return best
    @lru_cache(None)
    def can(r,k,target):  # within k questions reach f <= target (or <=1 live)
        if f(r)<=target+1e-9 or sum(x>0 for x in r)<=1: return True
        if k==0: return False
        for q in Q:
            ok=True;useful=False
            for blk in q:
                if not any(r[y]>0 and blk>>y&1 for y in range(M)): continue
                r2=tuple(max(0,r[y]-(0 if blk>>y&1 else 1)) if r[y]>0 else 0 for y in range(M))
                if r2!=r: useful=True
                if r2==r or not can(r2,k-1,target+1): ok=False;break
            if ok and useful: return True
        return False
    return f,can
rng=random.Random(5); bad=0; tot=0
for Q in fams:
    f,can=mk(Q)
    states=[tuple(rng.randint(0,E+1) for _ in range(M)) for _ in range(NS)]+[tuple([E+1]*M)]
    for r in states:
        if sum(x>0 for x in r)<2: continue
        tot+=1
        if not can(r,K,f(r)-K): bad+=1; print('FAIL',Q,r,f(r))
print(f"k={K}: states {tot}, fails {bad}")
