"""Enumerate every distance <= 3 word of the signed colour-graph edge code; check d >= 3 and Lambda = max degree - 2."""
from collections import Counter
from itertools import combinations

def check(name, edges):
    n = len(edges); base = [c for e in edges for c in e]; words = []
    def rec(row, used, par, flip, mism):
        if row == n:
            if par == 0 and flip == 0: words.append(tuple(mism))
            return
        for l, e in enumerate(edges):
            if used >> l & 1: continue
            for o in (0, 1):
                lab = e if o == 0 else e[::-1]
                m = mism + [(2*row+j, lab[j]) for j in (0, 1) if lab[j] != base[2*row+j]]
                if len(m) <= 3:
                    rec(row+1, used | 1 << l, par ^ (bin(used >> (l+1)).count('1') & 1), flip ^ o, m)
    rec(0, 0, 0, 0, [])
    dist = Counter(map(len, words)); lam = max(Counter(p for w in words for p in w).values(), default=0)
    deg = Counter(c for e in edges for c in e); ok = dist[0] == 1 and not dist[1] and not dist[2] and lam == max(deg.values()) - 2
    print(f"{name}: n={n} d3={dist[3]} Lambda={lam} maxdeg={max(deg.values())} {'ok' if ok else 'FAIL'}"); return ok

K = lambda k: list(combinations(range(k), 2))
G = {'K5': K(5), 'K6': K(6), 'K222': [e for e in K(6) if e not in ((0,1),(2,3),(4,5))],
     'K44': [(a, 4+b) for a in range(4) for b in range(4)], 'K3(control)': K(3)}
raise SystemExit(0 if all([check(*g) for g in G.items()]) else 1)
