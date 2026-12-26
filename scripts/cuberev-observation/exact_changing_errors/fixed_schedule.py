"""Fixed schedules: brute-force optimum on two four-edge graph codes against 2(K+(n-3)ceil(K/3)), K=2e+1 (Theorem 4 of the manuscript)."""
from itertools import permutations, product

def supports(edges, sign):
    n, words = len(edges), []
    for p in permutations(range(n)):
        if sum(p[i] > p[j] for i in range(n) for j in range(i+1, n)) % 2 != sign: continue
        for f in product((0, 1), repeat=n):
            if sum(f) % 2 == 0: words.append([edges[p[i]][(j+f[i]) % 2] for i in range(n) for j in (0, 1)])
    s = {frozenset(i for i in range(2*n) if a[i] != b[i]) for a in words for b in words if a != b}
    return [t for t in s if not any(u < t for u in s)]

def best(sup, N, K):
    cap = K; lo = [sorted(t) for t in sup]; opt = [N*cap]
    by_last = [[t for t in lo if t[-1] == i] for i in range(N)]
    def rec(i, w, tot):
        if tot >= opt[0]: return
        if i == N: opt[0] = tot; return
        for x in range(cap+1):
            w.append(x)
            if all(sum(w[j] for j in t) >= K for t in by_last[i]): rec(i+1, w, tot+x)
            w.pop()
    rec(0, [], 0); return opt[0]

ok = True
for name, edges in {'star3+edge': [(0,1),(0,2),(0,3),(4,5)], 'paw': [(0,1),(0,2),(0,3),(1,2)]}.items():
    for sign in (0, 1):
        sup = supports(edges, sign)
        for e in (1, 2, 3):
            K = 2*e+1; got = best(sup, 8, K); want = 2*(K+(len(edges)-3)*-(-K//3)); ok &= got == want
            print(f"{name} sign={sign} e={e}: optimum {got} formula {want} minimal supports {len(sup)} {'ok' if got == want else 'FAIL'}")
print('PASS' if ok else 'FAIL'); raise SystemExit(not ok)
