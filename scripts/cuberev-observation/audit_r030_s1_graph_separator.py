"""Independent enumeration of near-word candidate separators."""
from itertools import combinations, permutations, product
import json

def parity(p):
    return sum(a > b for i, a in enumerate(p) for b in p[i+1:]) % 2

def code(edges):
    n = len(edges)
    for p in permutations(range(n)):
        if parity(p):
            continue
        for flips in product((0, 1), repeat=n):
            if sum(flips) % 2:
                continue
            yield tuple(x for i, f in zip(p, flips) for x in edges[i][::(-1 if f else 1)])

def distance(a, b):
    return sum(x != y for x, y in zip(a, b))

def check(edges, alphabet):
    u = tuple(x for ed in edges for x in ed)
    neighbours = [v for v in code(edges) if distance(u, v) == 3]
    count = max_rivals = 0
    for i, a in enumerate(u):
        for b in range(alphabet):
            if a == b:
                continue
            w = u[:i] + (b,) + u[i+1:]
            rivals = [v for v in neighbours if distance(w, v) == 2]
            if not rivals:
                continue
            count += 1
            max_rivals = max(max_rivals, len(rivals))
            candidates = [u] + rivals
            assert any(len({v[j] for v in candidates}) == len(candidates)
                       for j in range(len(u))), (edges, w, candidates)
    return count, max_rivals

def main():
    cases = near_words = max_rivals = 0
    for vertices in range(3, 6):
        possible = list(combinations(range(vertices), 2))
        for n in range(3, min(5, len(possible)) + 1):
            for edges in combinations(possible, n):
                count, rivals = check(edges, vertices)
                cases += 1
                near_words += count
                max_rivals = max(max_rivals, rivals)
    # Larger star tests the high-degree obstruction to the earlier Lambda bound.
    count, rivals = check(tuple((0, i) for i in range(1, 7)), 7)
    cases += 1
    near_words += count
    max_rivals = max(max_rivals, rivals)
    assert max_rivals == 4
    # Original arbitrary-code slope claim need not be exact: one binary
    # constant bit repeated eight times has minimax cost 2e+1.
    print(json.dumps(dict(graphs=cases, nonempty_near_cases=near_words,
                          max_rivals=max_rivals, status="PASS"), sort_keys=True))

if __name__ == "__main__":
    main()
