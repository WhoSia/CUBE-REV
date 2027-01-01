"""Finite checks for the metric-noise adaptivity bound F_int <= M * A (standard library only).

Hypothesis i answers query q with x[q][i]; reply a adds d[q][x[q][i]][a] hits to i.
S_i is the query multiset met by an optimal adaptive strategy when every reply is x_i.
The claim is that the multiset sum of all S_i closes the game under every reply word.
"""
from functools import lru_cache
from itertools import combinations
from random import Random


def solve(x, d, cost, r, labels):
    def child(s, q, a):
        return tuple(max(v - d[q][x[q][i]][a], 0) for i, v in enumerate(s))

    @lru_cache(None)
    def rec(s):
        if len({f for f, v in zip(labels, s) if v}) <= 1:
            return 0, None
        best = None
        for q, c in enumerate(cost):
            nxt = [child(s, q, a) for a in range(len(d[q]))]
            if s not in nxt:
                v = c + max(rec(t)[0] for t in nxt)
                if best is None or v < best[0]:
                    best = v, q
        assert best, "no query forces progress"
        return best

    def path(i):
        s, out = r, []
        while (q := rec(s)[1]) is not None:
            out.append(q)
            s = child(s, q, x[q][i])
        return out

    return rec(r)[0], [path(i) for i in range(len(r))]


def closes(x, d, schedule, r, labels):
    """Exact test: no reply word leaves two differently labelled hypotheses alive."""
    for i, j in combinations(range(len(r)), 2):
        if labels[i] == labels[j]:
            continue
        cur = {(0, 0)}
        for q in schedule:
            cur = {(a + d[q][x[q][i]][z], b + d[q][x[q][j]][z])
                   for a, b in cur for z in range(len(d[q]))}
            cur = {(a, b) for a, b in cur if a < r[i] and b < r[j]}
        if cur:
            return False
    return True


def random_game(rng, metric):
    M, N = rng.choice((2, 3, 4)), rng.choice((1, 2, 3))
    x, d, cost = [], [], []
    for _ in range(N):
        k = rng.choice((2, 3))
        if metric:
            # Shortest paths in a positive complete graph give an integer metric.
            D = [[0] * k for _ in range(k)]
            for a, b in combinations(range(k), 2):
                D[a][b] = D[b][a] = rng.randrange(1, 4)
            for m in range(k):
                D = [[min(D[a][b], D[a][m] + D[m][b]) for b in range(k)] for a in range(k)]
        else:
            D = [[0 if a == b else rng.randrange(0, 4) for b in range(k)] for a in range(k)]
        x.append([rng.randrange(k) for _ in range(M)])
        d.append(D)
        cost.append(rng.randrange(1, 4))
    r = tuple(rng.randrange(1, 5) for _ in range(M))
    labels = tuple(range(M))
    ok = all(any(all(d[q][x[q][i]][a] or d[q][x[q][j]][a] for a in range(len(d[q])))
                 for q in range(N)) for i, j in combinations(range(M), 2))
    return (x, d, cost, r, labels) if ok else None


def counterexamples():
    """Negative controls: each removed assumption makes the schedule fail."""
    def schedule(x, d, r, labels):
        paths = solve(x, d, [1] * len(x), r, labels)[1]
        return [q for p in paths for q in p], paths
    # (i) maximum instead of multiset sum: two copies close, one copy does not.
    d = [[[0, 1, 2], [1, 0, 1], [2, 1, 0]]]
    s, paths = schedule([[0, 2]], d, (2, 2), (0, 1))
    assert closes([[0, 2]], d, s, (2, 2), (0, 1)) and len(s) == 2
    assert not closes([[0, 2]], d, [0], (2, 2), (0, 1))
    # (ii) asymmetric d.
    d = [[[0, 3, 1], [3, 0, 1], [2, 1, 0]]]
    s, _ = schedule([[0, 1]], d, (3, 3), (0, 1))
    assert not closes([[0, 1]], d, s, (3, 3), (0, 1))
    # (iii) triangle inequality violated: d(0,1)=3 > d(0,2)+d(2,1)=2.
    d = [[[0, 3, 1], [3, 0, 1], [1, 1, 0]]]
    s, _ = schedule([[0, 1]], d, (3, 3), (0, 1))
    assert not closes([[0, 1]], d, s, (3, 3), (0, 1))
    print("COUNTEREXAMPLES maximum asymmetric triangle: PASS (each breaks the union schedule)")


def main():
    rng = Random(20270101)
    done = 0
    while done < 2000:
        g = random_game(rng, True)
        if not g:
            continue
        x, d, cost, r, labels = g
        A, paths = solve(x, d, cost, r, labels)
        union = [q for p in paths for q in p]
        assert closes(x, d, union, r, labels)
        assert sum(cost[q] for q in union) <= len(r) * A
        done += 1
    # Negative control: without symmetry and the triangle inequality the union can fail.
    failures = tried = 0
    while tried < 2000:
        g = random_game(rng, False)
        if not g:
            continue
        x, d, cost, r, labels = g
        paths = solve(x, d, cost, r, labels)[1]
        failures += not closes(x, d, [q for p in paths for q in p], r, labels)
        tried += 1
    assert failures
    # Lower family: one m-ary address query and one private bit per address.
    for m in (2, 3, 4):
        for h in (1, 2, 3):
            hyps = [(k, b) for k in range(m) for b in (0, 1)]
            x = [[k for k, _ in hyps]] + [[b if k == t else 0 for k, b in hyps] for t in range(m)]
            d = [[[int(a != z) for z in range(n)] for a in range(n)] for n in [m] + [2] * m]
            r, labels = (h,) * (2 * m), tuple(range(2 * m))
            A = solve(x, d, [1] * (m + 1), r, labels)[0]
            assert A <= 4 * h - 2
            full = [0] * (2 * h - 1) + [q for q in range(1, m + 1) for _ in range(2 * h - 1)]
            assert closes(x, d, full, r, labels)
            # Any schedule with only 2h-2 copies of one private bit fails, whatever else it holds.
            short = [0] * 20 + [1] * (2 * h - 2) + [q for q in range(2, m + 1) for _ in range(20)]
            assert not closes(x, d, short, r, labels)
            print(f"family m={m} M={2 * m} h={h} A={A} private_lower={m * (2 * h - 1)}")
    counterexamples()
    print(f"PASS metric_games={done} nonmetric_control_failures={failures}/{tried}")


if __name__ == "__main__":
    main()
