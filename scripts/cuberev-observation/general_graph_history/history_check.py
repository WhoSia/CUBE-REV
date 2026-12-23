from collections import defaultdict
from itertools import permutations, product
from math import prod

def check(states,trans,initial,q,T,Ms):
    N={initial:1}; checks=0
    for M in Ms:
        N={initial:1}; R={initial:1}
        for t in range(1,T+1):
            nn=defaultdict(int); rr=defaultdict(int)
            for s,x in N.items():
                for a in range(q): nn[trans(s,a)]+=x
            for s,x in R.items():
                for a in range(q): rr[trans(s,a)]+=x
            N=dict(nn);R={s:min(M,x) for s,x in rr.items()}
            assert sum(N.values())==q**t
            assert R=={s:min(M,x) for s,x in N.items()}
            checks+=len(N)
    return checks
checks=0
for n in range(2,12):
    for moves in [(0,1),(1,n-1),(0,1,2)]:
        checks+=check(range(n),lambda s,a:(s+moves[a])%n,0,len(moves),20,[1,2,3,4,8,16,32])
for n in (3,4,5):
    def step(s,a):
        ss=list(s);ss[a],ss[a+1]=ss[a+1],ss[a];return tuple(ss)
    checks+=check(list(permutations(range(n))),step,tuple(range(n)),n-1,15,[1,2,3,4,8,16,32])
print('visible_state_recurrence_state_checks=',checks,sep='')
