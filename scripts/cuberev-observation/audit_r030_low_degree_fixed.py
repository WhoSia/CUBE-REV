import itertools as it, json
import numpy as np
from scipy.optimize import milp, Bounds, LinearConstraint

def parity(p): return sum(p[i]>p[j] for i in range(len(p)) for j in range(i+1,len(p)))%2

def words(edges,sign):
 n=len(edges)
 for p in it.permutations(range(n)):
  if parity(p)!=sign: continue
  for o in it.product(range(2),repeat=n):
   if sum(o)%2: continue
   yield tuple(x for i,b in zip(p,o) for x in (edges[i][::(-1 if b else 1)]))

def supports(edges,sign):
 w=np.array(list(words(edges,sign))); out=set(); powers=1<<np.arange(w.shape[1]);
 for i in range(len(w)-1): out.update(((w[i+1:]!=w[i]) @ powers).tolist())
 return out,len(w)

def formula(n,e,a,b):
 if e%2 or not(a or b):return n*(e+1)-1
 if a and not b:return n*(e+1)
 return n*(e+2)-(3 if a else 4)

graphs={'matching':[(2*i,2*i+1) for i in range(5)],'single_pair':[(0,1),(1,2),(3,4),(5,6),(7,8)],'path3':[(0,1),(1,2),(2,3),(4,5),(6,7)],'triangle':[(0,1),(1,2),(0,2),(3,4),(5,6)],'two_P2':[(0,1),(1,2),(3,4),(4,5),(6,7)],'path4':[(0,1),(1,2),(2,3),(3,4),(5,6)],'cycle5':[(0,1),(1,2),(2,3),(3,4),(0,4)]}
results=[]
for name,g in graphs.items():
 n=len(g); adj=[(i,j) for i,j in it.combinations(range(n),2) if set(g[i])&set(g[j])]; A=any(set(x)&set(y) for x,y in it.combinations(adj,2)); B=any(not set(x)&set(y) for x,y in it.combinations(adj,2));
 for sign in (0,1):
  ss, nw=supports(g,sign); assert min(x.bit_count() for x in ss)==4
  # independently classify supports with four addresses by row occupancy
  types={tuple(sorted([((x>>(2*i))&3).bit_count() for i in range(n) if (x>>(2*i))&3])) for x in ss if x.bit_count()==4}
  assert ((1,1,2) in types)==A and ((1,1,1,1) in types)==B
  # literal required witnesses, every prescribed row/side placement
  for i,j in it.combinations(range(n),2): assert ((3<<(2*i))|(3<<(2*j))) in ss
  if A:
   for i in range(n):
    for j,l in it.combinations([z for z in range(n) if z!=i],2):
     for a,b in it.product(range(2),repeat=2):assert ((3<<(2*i))|(1<<(2*j+a))|(1<<(2*l+b))) in ss
  if B:
   for rows in it.combinations(range(n),4):
    for sides in it.product(range(2),repeat=4):assert sum(1<<(2*i+s) for i,s in zip(rows,sides)) in ss
  # retain inclusion-minimal supports; all other inequalities redundant
  mins=[x for x in sorted(ss) if not any(y!=x and y&x==y for y in ss)]
  mat=np.array([[(x>>i)&1 for i in range(2*n)] for x in mins],dtype=float)
  vals=[]
  for e in range(1,7):
   k=2*e+1
   res=milp(np.ones(2*n),integrality=np.ones(2*n),bounds=Bounds(0,k),constraints=LinearConstraint(mat,k,np.inf),options={'time_limit':12})
   assert res.success,(name,sign,e,res.message)
   v=round(res.fun);assert v==formula(n,e,A,B),(name,sign,e,v,formula(n,e,A,B)); assert np.min(mat@np.rint(res.x))>=k
   vals.append(v)
  results.append(dict(graph=name,sign=sign,states=nw,all_pair_count=nw*(nw-1)//2,supports=len(ss),minimal_supports=len(mins),A=A,B=B,optima=vals))
  print(name,sign,A,B,vals,flush=True)
with open('graph_receipt.json','w') as f:json.dump(results,f,indent=2)
