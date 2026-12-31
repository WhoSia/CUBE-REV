"""Preregistered small-state court for the elimination rate with three hypotheses (papers/0.30/20261230_M3_RATE.md).

Exact integer value iteration for D(r), tests T1, F1, F2 and the lower-constant deficit as fixed in the note.
Standard library only; reuses corners() of pair_rate.py. Output: m3_rate_receipt.json and m3_rate_receipt.txt.
"""
import json
import math
import os
import random
import sys
import time
from fractions import Fraction as F
from itertools import combinations, product

from pair_rate import corners

INF = float("inf")
PAIRS = ((0, 1), (0, 2), (1, 2))
STEPS = ((1, 0, 0), (0, 1, 0), (0, 0, 1), (1, 1, 0), (1, 0, 1), (0, 1, 1), (1, 1, 1), (1, -1, 0), (1, 0, -1), (0, 1, -1))
MULTS = (1, 2, 4, 8)
SEED, TOP, GAMES = 20261230, 24, 240


def cost_table(game, top):
    """D on {0..top}^3 as a dict; game = [(replies, cost)], replies are triples. inf if the adversary can avoid the end."""
    s1, s2 = top + 1, (top + 1) ** 2
    D = [0] * (s1 * s2)
    for i in range(top + 1):
        for j in range(top + 1):
            for k in range(top + 1):
                if (i > 0) + (j > 0) + (k > 0) <= 1:
                    continue
                best = INF
                for q, c in game:
                    worst = 0
                    for a, b, d in q:
                        ni, nj, nk = max(i - a, 0), max(j - b, 0), max(k - d, 0)
                        if (ni, nj, nk) == (i, j, k):
                            worst = INF
                            break
                        v = D[ni * s2 + nj * s1 + nk]
                        if v > worst:
                            worst = v
                    if c + worst < best:
                        best = c + worst
                D[i * s2 + j * s1 + k] = best
    return lambda i, j, k: D[i * s2 + j * s1 + k]


def pair_points(game):
    """For each pair P: list of corner sets of the usable questions of the pair game."""
    out = {}
    for P in PAIRS:
        pts = []
        for q, c in game:
            proj = sorted({(u[P[0]], u[P[1]]) for u in q})
            p = corners(proj, c)
            if p:
                pts.append(p)
        out[P] = pts
    return out


def G_pair(pts, s):
    if not pts:
        return INF
    return min(min(x * s[0] + y * s[1] for x, y in p) for p in pts)


def Gmax(pp, r):
    return max(G_pair(pp[P], (r[P[0]], r[P[1]])) for P in PAIRS)


def random_game(rng):
    """Returns (game, N, U). Same draw order everywhere, so the seed fixes the sample."""
    U, N = rng.randint(1, 3), rng.randint(1, 3)
    game = []
    for _ in range(N):
        allu = list(product(range(U + 1), repeat=3))
        q = sorted(rng.sample(allu, rng.randint(1, 3)))
        game.append((q, rng.randint(1, 3)))
    return game, N, U


def court_game(game, N, U, top=TOP, check_rays=True):
    """Run T1, F1, F2 and the deficit on one game. Returns a dict of counters."""
    D = cost_table(game, top)
    pp = pair_points(game)
    C = max(c for _, c in game)
    K = C * (3 + N * U)
    res = dict(states=(top + 1) ** 3, t1_viol=0, t1_checked=0, f1_viol=0, f1_lines=0, f1_worst=F(-10**9),
               f2_viol=0, f2_rays=0, f2_worst=F(-10**9), def_min=None, def_max=None, finite=D(top, top, top) != INF)
    if not res["finite"]:
        return res
    half = F(N * U, 2)
    # G values only depend on their pair arguments: tabulate them once per pair.
    shifted = [max(t - half, 0) for t in range(top)]
    g_shift = {P: [[G_pair(pp[P], (shifted[a], shifted[b])) for b in range(top)] for a in range(top)] for P in PAIRS}
    g_rate = {P: [[G_pair(pp[P], (a, b)) for b in range(top + 1)] for a in range(top + 1)] for P in PAIRS}
    for i, j, k in product(range(1, top + 1), repeat=3):
        d = D(i, j, k)
        if d == INF:
            continue
        r = (i, j, k)
        g = max(g_rate[P][r[P[0]]][r[P[1]]] for P in PAIRS)
        if g != INF:
            x = (d - g) / C
            res["def_min"] = x if res["def_min"] is None else min(res["def_min"], x)
            res["def_max"] = x if res["def_max"] is None else max(res["def_max"], x)
        for P in PAIRS:
            gp = g_shift[P][r[P[0]] - 1][r[P[1]] - 1]
            if gp != INF and gp > 0:
                res["t1_checked"] += 1
                res["t1_viol"] += not d > gp
        # state with D = inf for a finite G_P(s): the adversary can avoid the end, so D > G_P holds trivially
    f1_worst = None
    for h, m in product(STEPS, MULTS):
        for i, j, k in product(range(1, top + 1), repeat=3):
            lo = (i - m * h[0], j - m * h[1], k - m * h[2])
            hi = (i + m * h[0], j + m * h[1], k + m * h[2])
            if min(lo) < 1 or min(hi) < 1 or max(hi) > top:
                continue
            a, b, c = D(*lo), D(*hi), D(i, j, k)
            if INF in (a, b, c):
                continue
            defect = a + b - 2 * c
            res["f1_lines"] += 1
            if f1_worst is None or defect > f1_worst:
                f1_worst = defect
            res["f1_viol"] += defect > 2 * K
    if f1_worst is not None:
        res["f1_worst"] = F(f1_worst, C)
    if check_rays:
        for d in product((1, 2, 3), repeat=3):
            if math.gcd(math.gcd(d[0], d[1]), d[2]) != 1 or 8 * max(d) > top:
                continue
            a, b = D(*(8 * x for x in d)), D(*(4 * x for x in d))
            if INF in (a, b):
                continue
            gap = abs(F(a, 8) - F(b, 4))
            res["f2_rays"] += 1
            res["f2_worst"] = max(res["f2_worst"], gap / C)
            res["f2_viol"] += gap > F(K, 4)
    return res


def run(games=GAMES, top=TOP, seed=SEED, log=print):
    rng = random.Random(seed)
    t0 = time.time()
    tot = dict(games=0, rejected=0, states=0, t1_viol=0, t1_checked=0, f1_viol=0, f1_lines=0, f2_viol=0, f2_rays=0)
    f1_worst, f2_worst, dmin, dmax, bad = F(-10**9), F(-10**9), None, None, []
    dmin_game = None
    while tot["games"] < games:
        game, N, U = random_game(rng)
        r = court_game(game, N, U, top)
        if not r["finite"]:
            tot["rejected"] += 1
            continue
        tot["games"] += 1
        for key in ("states", "t1_viol", "t1_checked", "f1_viol", "f1_lines", "f2_viol", "f2_rays"):
            tot[key] += r[key]
        f1_worst, f2_worst = max(f1_worst, r["f1_worst"]), max(f2_worst, r["f2_worst"])
        if r["def_min"] is not None and (dmin is None or r["def_min"] < dmin):
            dmin, dmin_game = r["def_min"], (game, N, U)
        if r["def_max"] is not None:
            dmax = r["def_max"] if dmax is None else max(dmax, r["def_max"])
        if r["f1_viol"] or r["f2_viol"] or r["t1_viol"]:
            bad.append(dict(game=game, N=N, U=U, f1=r["f1_viol"], f2=r["f2_viol"], t1=r["t1_viol"]))
    tot.update(f1_worst_defect_over_C=str(f1_worst), f2_worst_gap_over_C=str(f2_worst),
               deficit_min_over_C=str(dmin), deficit_max_over_C=str(dmax),
               deficit_min_game=dmin_game, pair_note_hill_climb="-7/6",
               seed=seed, top=top, runtime_s=round(time.time() - t0, 1), violating_games=bad)
    if tot["t1_viol"]:
        tot["verdict"] = "INVALID_RUN (T1 failed)"
    elif tot["f1_viol"] or tot["f2_viol"]:
        tot["verdict"] = "FALSIFIED"
    else:
        tot["verdict"] = "SUPPORTED_AT_THIS_SCALE_OPEN"
    return tot


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    tot = run()
    with open(os.path.join(here, "m3_rate_receipt.json"), "w") as f:
        json.dump(tot, f, indent=1)
        f.write("\n")
    lines = [f"{k}: {v}" for k, v in tot.items() if k not in ("violating_games", "deficit_min_game")]
    lines.append(f"violating games: {len(tot['violating_games'])}")
    lines.append(f"deficit_min_game: {tot['deficit_min_game']}")
    text = "\n".join(lines) + "\n"
    with open(os.path.join(here, "m3_rate_receipt.txt"), "w") as f:
        f.write(text)
    print(text, end="")
    return 1 if tot["verdict"].startswith("INVALID") else 0


if __name__ == "__main__":
    sys.exit(main())
