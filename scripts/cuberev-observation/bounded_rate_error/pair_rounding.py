"""Exact finite checks for the hit-magnitude-free pair lower bound."""
from fractions import Fraction as F
from itertools import combinations
from math import gcd
from random import Random
from pair_rate import corners, exact_cost, random_game

def basic(q, r):
    """Independent primal vertex enumeration; return (weight, reply) support."""
    opts=[]
    for u in q:
        w=min(F(r[i],u[i]) for i in range(2) if u[i])
        opts.append([(w,u)])
    for u,v in combinations(q,2):
        det=u[0]*v[1]-u[1]*v[0]
        if det:
            a=F(r[0]*v[1]-r[1]*v[0],det)
            b=F(u[0]*r[1]-u[1]*r[0],det)
            if a>=0 and b>=0:
                opts.append([(w,z) for w,z in [(a,u),(b,v)] if w])
    return max(opts,key=lambda s:sum(w for w,_ in s))

def main():
    rng=Random(20261230)
    games=states=prefixes=primal=0
    maxgap=F(0)
    for _ in range(240):
        U=rng.choice([2,5,12,35,100])
        game=random_game(rng,U,rng.choice([1,8,20]))
        good=[(q,c) for q,c in game if all(map(any,q))]
        pts=[(corners(q,c),c) for q,c in good]
        total=sum(c for _,c in good)
        D=exact_cost(game,24)
        for i in range(1,25):
            for j in range(1,25):
                g=min(x*i+y*j for p,_ in pts for x,y in p)
                assert D[i,j]>=g-total
                maxgap=max(maxgap,(g-D[i,j])/max(c for _,c in game))
                states+=1
        for q,c in good:
            for _ in range(8):
                r=(rng.randint(1,500),rng.randint(1,500))
                s=basic(q,r)
                mass=sum(w for w,_ in s)
                assert mass*c==min(x*r[0]+y*r[1] for x,y in corners(q,c))
                assert all(sum(w*u[i] for w,u in s)<=r[i] for i in range(2))
                primal+=1
                if len(s)==2:
                    p=s[0][0]/mass; u=s[0][1];v=s[1][1]
                    m=[p*u[i]+(1-p)*v[i] for i in range(2)]
                    old=0
                    for n in range(1,65):
                        k=((n+1)*p).__floor__()
                        assert k-old in (0,1);old=k
                        assert all(k*u[i]+(n-k)*v[i]<=(n+1)*m[i] for i in range(2))
                        prefixes+=1
        games+=1
    direction_steps=0
    for U in (1,2,4,8,16,32):
        group={}
        for _ in range(10000):
            a,b=rng.randint(1,U),rng.randint(1,U)
            l=gcd(a,b); a//=l;b//=l
            h=U//max(a,b);z=group.get((a,b),F(0))
            p=F(rng.randint(0,1000),1000)
            opts=[z+l*(1-p),z-l*p]
            choices=[t for t in opts if -F(h,2)<=t<=F(h,2)]
            assert choices
            group[a,b]=choices[0];direction_steps+=1
        assert abs(sum(z*a for (a,b),z in group.items()))<=F(U**3,2)
        assert abs(sum(z*b for (a,b),z in group.items()))<=F(U**3,2)
    # Negative control: nearest rounding can exceed a single mean when a rare,
    # very large reply is rounded up early.
    p=F(1,100);u=100;v=0;n=50
    k=(n*p+F(1,2)).__floor__()
    assert k*u+(n-k)*v>(n+1)*(p*u+(1-p)*v)
    print(f"PASS games={games} exact_states={states} primal_dual={primal} biased_prefixes={prefixes} grouped_steps={direction_steps} max_sample_gap_over_C={maxgap}")
    print("negative control: nearest rounding violates one-mean bound")

if __name__=='__main__':main()
