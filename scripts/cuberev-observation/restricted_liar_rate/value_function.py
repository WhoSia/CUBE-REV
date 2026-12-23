"""Compare the exact value D at sampled states with the LP potential f(r), r_y = residual_y + 1 for live y. Input: output of sample_states."""
import sys,itertools,numpy as np
from scipy.optimize import linprog
from collections import Counter
fams=[];cur=None
for l in open(sys.argv[1]):
    if l.startswith('Q'):cur=([[int(x) for x in b.split(',')] for b in l.split()[1:]],[]);fams.append(cur)
    else:*r,d=map(int,l.split());cur[1].append((r,d))
M=int(sys.argv[2]);E=int(sys.argv[3]);out=Counter()
def f(Q,r):
    live=[y for y in range(M) if r[y]>0]
    if len(live)<=1:return 0
    best=0
    for w in itertools.product(*Q):
        n=len(Q);vals=[]
        for z in live:
            A=[];b=[]
            for y in live:
                row=[0 if w[i]>>y&1 else 1 for i in range(n)]+[1 if y==z else 0]
                if not any(row):A=None;break
                A.append(row);b.append(r[y])
            if A is None:continue
            vals.append(linprog(np.ones(n+1),A_ub=-np.array(A,float),b_ub=-np.array(b,float),method='highs').fun)
        best=max(best,min(vals) if vals else 1e9)
    return best
for Q,rows in fams[::4]:
    diffs=[d-f(Q,r) for r,d in rows]
    out[(round(min(diffs),2),round(max(diffs),2))]+=1
print(out)
