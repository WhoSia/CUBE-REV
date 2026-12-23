from itertools import permutations, product, combinations
from math import ceil
import json

def words(edges):
 n=len(edges)
 for p in permutations(range(n)):
  if sum(p[i]>p[j] for i in range(n) for j in range(i+1,n))%2: continue
  for b in product(range(2),repeat=n-1):
   bits=b+(sum(b)%2,)
   yield tuple(c for j,f in zip(p,bits) for c in (edges[j][::-1] if f else edges[j]))
def support(a,b):return sum((x!=y)<<i for i,(x,y) in enumerate(zip(a,b)))
def weight(k,n):
 m,r=divmod(k,3)
 low={0:n,1:2,2:1}[r]
 return [m if i<low else m+1 for i in range(n) for _ in range(2)]
graphs={
 'star4':[(0,i) for i in range(1,5)],
 'triangle_tail':[(0,1),(0,2),(1,2),(0,3)],
 'star3_plus_edge':[(0,1),(0,2),(0,3),(4,5)],
 'star5':[(0,i) for i in range(1,6)],
 'cycle4_plus_diagonal':[(0,1),(1,2),(2,3),(0,3),(0,2)],
 'K4':list(combinations(range(4),2)),
 'star6':[(0,i) for i in range(1,7)],
}
result={}
for name,edges in graphs.items():
 n=len(edges); ws=list(words(edges)); ref=ws[0]
 if n<=5: masks={support(a,b) for i,a in enumerate(ws) for b in ws[i+1:]}
 else:
  # Group normalization: row permutation and even side flips preserve parity sector if row permutation even.
  # For upper bound use ALL row/side permutations of support *profiles* (possibly super-set).
  profiles={tuple(sorted(sum((support(ref,w)>>(2*j+s))&1 for s in range(2)) for j in range(n))) for w in ws[1:]}
  masks=set()
  for p in profiles:
   for rp in set(permutations(p)):
    ones=[j for j,x in enumerate(rp) if x==1]; base=sum(3<<(2*j) for j,x in enumerate(rp) if x==2)
    for sides in product(range(2),repeat=len(ones)):masks.add(base+sum(1<<(2*j+s) for j,s in zip(ones,sides)))
 # For n<=5 literal all pairs; for n6 profile closure is an upper control only. Construct actual witnesses for each triple below.
 triples=[sum(1<<(2*j+s) for j,s in zip(rows,sides)) for rows in combinations(range(n),3) for sides in product(range(2),repeat=3)]
 assert all(m in masks for m in triples)
 wset=set(ws); witness_count=0
 degree={v:sum(v in ed for ed in edges) for v in set(sum((list(ed) for ed in edges),[]))};v=max(degree,key=degree.get)
 star=[i for i,ed in enumerate(edges) if v in ed][:3]
 for rows in combinations(range(n),3):
  for sides in product(range(2),repeat=3):
   p=[None]*n
   for row,label in zip(rows,star):p[row]=label
   for row,label in zip([i for i in range(n) if i not in rows],[i for i in range(n) if i not in star]):p[row]=label
   if sum(p[i]>p[j] for i in range(n) for j in range(i+1,n))%2:p[rows[0]],p[rows[1]]=p[rows[1]],p[rows[0]]
   bits=[0]*n
   for row,side in zip(rows,sides):bits[row]=edges[p[row]].index(v)^(1-side)
   outside=next(i for i in range(n) if i not in rows);bits[outside]=sum(bits)%2
   a=tuple(c for j,f in zip(p,bits) for c in (edges[j][::-1] if f else edges[j]))
   b=list(a)
   others=[a[2*j+s] for j,s in zip(rows,sides)]
   for j,s,c in zip(rows,sides,others[1:]+others[:1]):b[2*j+s]=c
   b=tuple(b);assert a in wset and b in wset;assert support(a,b)==sum(1<<(2*j+s) for j,s in zip(rows,sides));witness_count+=1
 for e in range(1,65):
  k=2*e+1;w=weight(k,n)
  assert sum(w)==2*(k+(n-3)*ceil(k/3))
  assert min(sum(w[i] for i in range(2*n) if (mask>>i)&1) for mask in masks)>=k
 result[name]={'states':len(ws),'supports':len(masks),'literal_triple_witnesses':witness_count,'budget_support_checks':64*len(masks),'pair_method':'all pairs' if n<=5 else 'normalized support profile superset'}
# negative control: degree-two graph with no triple supports
ws=list(words([(0,1),(1,2),(2,3),(0,3)])); assert min(support(a,b).bit_count() for i,a in enumerate(ws) for b in ws[i+1:])==4
print(json.dumps(result,indent=2))
