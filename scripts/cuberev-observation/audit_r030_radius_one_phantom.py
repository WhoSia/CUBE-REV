"""Exact bounded games for radius-one phantoms and distance-two codes."""
from functools import lru_cache
from itertools import product, permutations, combinations
import json

def game(code,e,stationary=False):
    n=len(code[0]); m=len(code)
    # Include one symbol not realized at each coordinate (all candidates miss).
    blocks=[]
    for q in range(n):
        syms=sorted({x[q] for x in code})
        blocks.append(tuple(sum(1<<i for i,c in enumerate(code) if c[q]==a) for a in syms)+(0,))
    @lru_cache(None)
    def f(r,seen):
        live=sum(1<<i for i,a in enumerate(r) if a)
        if live.bit_count()<=1:return 0
        best=sum(r)  # A separating query on two live hypotheses always makes progress.
        for q,bs in enumerate(blocks):
            inds=(seen[q],) if stationary and seen[q]>=0 else range(len(bs))
            outcomes=[]
            valid=True
            for j in inds:
                b=bs[j]
                nr=tuple(max(0,a-int(not (b>>i&1))) for i,a in enumerate(r))
                if not any(nr):continue
                if nr==r:
                    # First stationary read can still constrain future responses.
                    if not stationary or seen[q]>=0:
                        valid=False;break
                ns=seen[:q]+(j,)+seen[q+1:] if stationary and seen[q]<0 else seen
                outcomes.append(f(nr,ns))
            # No feasible response means this stationary prefix has no
            # continuation under the selected read. Charge the read itself.
            if valid:best=min(best,1+max(outcomes,default=0))
        return best
    return f((e+1,)*m,(-1,)*n)

def parity(n,q):
    return tuple(x for x in product(range(q),repeat=n) if sum(x)%q==0)

def matching(n):
    return tuple(tuple(2*j+b for j,b in zip(p,flips))
                 for p in permutations(range(n))
                 if sum(a>b for i,a in enumerate(p) for b in p[i+1:])%2==0
                 for flips in product((0,1),repeat=n) if sum(flips)%2==0)

def main():
    cases=[]
    for name,code,es in [('binary2',parity(2,2),range(5)),
                         ('binary3',parity(3,2),range(5)),
                         ('binary4',parity(4,2),range(4)),
                         ('ternary3',parity(3,3),range(3)),
                         ('matching3',matching(3),range(2))]:
        n=len(code[0])
        for e in es:
            d=game(code,e);s=game(code,e,True)
            assert d==n*(e+1)-1 and s==(n-1)*(e+1),(name,e,d,s)
            cases.append([name,e,d,s])
    # Distance-one full product attains the distinct d=1 bound,
    # and falsifies applying the distance-two bound without its premise.
    c=tuple(product((0,1),repeat=2))
    assert game(c,2)==8 > 2*3-1 and game(c,2,True)==6
    # Non-phantom distance>=2 control: upper bound need not be attained.
    c=((0,0,0),(1,1,1))
    assert game(c,2)==5 < 3*3-1
    print(json.dumps(dict(status='PASS',cases=cases,negative_controls=2),sort_keys=True))
if __name__=='__main__':main()
