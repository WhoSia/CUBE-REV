"""Exact small packing LPs via rational vertex enumeration."""
from fractions import Fraction as F
from itertools import combinations, product
import json

def solve(rows, m):
    constraints = [(list(row), 1) for row in rows]
    for i in range(m):
        constraints += [([int(j == i) for j in range(m)], 1),
                        ([-int(j == i) for j in range(m)], 0)]
    best = F(0)
    for active in combinations(constraints, m):
        a = [[F(x) for x in r] + [F(b)] for r,b in active]
        for j in range(m):
            p = next((i for i in range(j,m) if a[i][j]), None)
            if p is None:
                break
            a[p],a[j] = a[j],a[p]
            a[j] = [x/a[j][j] for x in a[j]]
            for i in range(m):
                if i != j:
                    c = a[i][j]
                    a[i] = [x-c*y for x,y in zip(a[i],a[j])]
        else:
            x = [row[-1] for row in a]
            if all(sum(v*w for v,w in zip(row,x)) <= b for row,b in constraints):
                best = max(best,sum(x))
    return best

def rates(answers):
    m = len(answers[0])
    out = []
    for w in product(*(sorted(set(q)) for q in answers)):
        rows = [[int(a != b) for a in q] for q,b in zip(answers,w)]
        compatible = [y for y in range(m) if all(row[y]==0 for row in rows)]
        r = solve(rows,m)
        s = min(solve([[v for i,v in enumerate(row) if i != z] for row in rows],m-1)
                for z in (compatible or range(m)))
        assert 0 <= r-s <= 1
        out.append(dict(word=w,R=str(r),S=str(s),compatible=bool(compatible)))
    return dict(R=str(max(F(x['R']) for x in out)),
                S=str(max(F(x['S']) for x in out)),words=out)

a = rates([[int(i==j) for j in range(3)] for i in range(3)])
b = rates([[0,1]])
assert (a['R'],a['S']) == ('3','2')
assert (b['R'],b['S']) == ('2','1')
assert any(x['R']=='3' and not x['compatible'] for x in a['words'])
print(json.dumps(dict(singleton_three=a,binary_two=b,status='PASS'),sort_keys=True))
