import itertools as it, random,json
rng=random.Random(482026)
checks=paths=transitions=0
for trial in range(72):
 n=rng.randrange(2,6); q=rng.randrange(2,4); t=rng.randrange(1,7); M=rng.randrange(1,5)
 # deterministic reversible actions, Markov probabilities as integer weights / 8
 A=[rng.sample(range(n),n) for _ in range(q)]
 P=[]
 for j in range(t):
  p=[]
  for s in range(n):
   cuts=sorted([0,8]+[rng.randrange(9) for _ in range(q-1)])
   p.append([b-a for a,b in zip(cuts,cuts[1:])])
  P.append(p)
 g=[rng.randrange(1+rng.randrange(n)) for s in range(n)]
 # each record = (integer probability numerator, action history, current state, memory index)
 kept={0:[(1,(),0,0)]}; maps=[]; dec={}
 for j in range(t):
  cand={}
  for s,ls in kept.items():
   for w,h,_,m in ls:
    for a in range(q):
     z=A[a][s]; key=g[z] if j==t-1 else z
     cand.setdefault(key,[]).append((w*P[j][s][a],h+(a,),z,(s,m,a)))
  nxt={}; mp={}
  for key,ls in cand.items():
   for m,(w,h,z,old) in enumerate(sorted(ls,key=lambda x:(-x[0],x[1]))[:M]):
    mp[old]=m
    nxt.setdefault(z,[]).append((w,h,z,m))
    if j==t-1:dec[(g[z],m)]=h
  maps.append(mp);transitions+=len(mp);kept=nxt
 brute={};actual=0
 for h in it.product(range(q),repeat=t):
  s=m=0;w=1
  for j,a in enumerate(h):
   w*=P[j][s][a];m=maps[j].get((s,m,a),0);s=A[a][s]
  brute.setdefault(g[s],[]).append(w)
  if dec.get((g[s],m))==h:actual+=w
  paths+=1
 expected=sum(sum(sorted(ls,reverse=True)[:M]) for ls in brute.values())
 assert actual==expected,(trial,actual,expected)
 checks+=1
# Explicit non-submodularity and non-supermodularity of sensor success with M=1.
def success(states,qs,M=1):
 f={}
 for s in states:f.setdefault(tuple(s[j] for j in qs),[]).append(1)
 return sum(min(M,len(v)) for v in f.values())
a=list(it.product(range(2),repeat=2));b=[(0,0),(1,1)]
x=[success(a,z) for z in [[],[0],[1],[0,1]]];y=[success(b,z) for z in [[],[0],[1],[0,1]]]
assert x[1]+x[2]<x[0]+x[3] and y[1]+y[2]>y[0]+y[3]
print(json.dumps(dict(markov_cases=checks,literal_histories=paths,encoder_transitions=transitions,non_submodular_numerators=x,non_supermodular_numerators=y),indent=2))
