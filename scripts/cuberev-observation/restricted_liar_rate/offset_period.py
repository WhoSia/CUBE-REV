"""Tail of D(e) - R(e+1) and its period, from the same inputs as offset_check.py."""
import json,sys,itertools
import numpy as np
from scipy.optimize import linprog
from fractions import Fraction as Fr
from collections import Counter
def rate(Q,M):
    best=Fr(0)
    for w in itertools.product(*Q):
        A=[[0 if w[i]>>y&1 else 1 for y in range(M)] for i in range(len(Q))]
        res=linprog(-np.ones(M),A_ub=np.array(A,float),b_ub=np.ones(len(Q)),bounds=[(0,1)]*M,method='highs');best=max(best,Fr(-res.fun).limit_denominator(60))
    return best
C=Counter()
for M,f,tail in [(3,'m3.txt',12),(4,'m4.txt',12),(5,'r5.txt',6),(6,'r6.txt',4)]:
    for l in open(f):
        d=json.loads(l);r=rate(d['q'],M);off=[De-r*(e+1) for e,De in enumerate(d['D'])]
        t=off[-tail:];per=next(p for p in range(1,len(t)) if all(t[i]==t[i+p] for i in range(len(t)-p))) if len(set(t))>1 else 1
        C[(M,str(r),tuple(str(x) for x in t[:min(per,4)]),per)]+=1
for k,v in sorted(C.items()):print(k,v)
