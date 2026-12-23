"""D(e) minus max_w I(w), where I(w) is the least integer number of questions after which at most one hypothesis
is consistent with the fixed answer word w. max_w I(w) is the stationary cost up to reading each question once.
Inputs are the files written by exhaustive_families (3 and 4 hypotheses) and random_families 5 12 400 1, every 10th line."""
import json,sys,itertools
import numpy as np
from scipy.optimize import milp, LinearConstraint, Bounds
from collections import Counter
def I0(Q,M,w,e):
    # min sum t, integer, at most one y with cover_y <= e: choose survivor z (or none); others cover >= e+1
    n=len(Q);best=10**9
    for z in list(range(M))+[None]:
        A=[[0 if w[i]>>y&1 else 1 for i in range(n)] for y in range(M) if y!=z]
        if any(not any(r) for r in A):continue
        res=milp(np.ones(n),constraints=LinearConstraint(np.array(A,float),lb=(e+1)*np.ones(len(A)),ub=np.inf),integrality=np.ones(n),bounds=Bounds(0,np.inf))
        if res.status==0:best=min(best,round(res.fun))
    return best
C=Counter()
for M,f,step in [(3,'m3.txt',1),(4,'m4.txt',1),(5,'r5.txt',10)]:
    for l in [x for i,x in enumerate(open(f)) if i%step==0]:
        d=json.loads(l);Q=d['q'];W=list(itertools.product(*Q))
        diffs=tuple(sorted({De-max(I0(Q,M,w,e) for w in W) for e,De in enumerate(d['D']) if e<=6}))
        C[(M,diffs)]+=1
for k,v in sorted(C.items()):print(k,v)
