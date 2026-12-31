"""Exact checks for the single-question three-hypothesis rate note (papers/0.30/20261231_M3_SINGLE_QUESTION_RATE.md).

Standard library only. Checks, with integer and Fraction arithmetic:
  A. the finite identity  D(r) = c (1 + max_P n_P(r_P))  for single-question M = 3 games,
  B. the rate bound  |D(k r) - k rho(r)| <= c  with  rho(r) = max_P G^P_q(r_P) = Gmax(r),
  C. the three-hypothesis yes/no game:  D(r) = sum r_i - 1  and  rho(r) = sum r_i  on a grid,
plus negative controls. Writes m3_single_question_receipt.txt and prints it.
"""
import itertools
import os
import random
import sys
from fractions import Fraction as F

import m3_rate_court as m

PAIRS = ((0, 1), (0, 2), (1, 2))
SEED, GAMES, TOP = 20261231, 60, 8
YESNO = [([(0, 1, 1), (1, 0, 0)], 1), ([(1, 0, 1), (0, 1, 0)], 1), ([(1, 1, 0), (0, 0, 1)], 1)]
RAYS = ((1, 1, 1), (1, 2, 1), (2, 1, 3), (1, 1, 2), (2, 2, 1), (3, 1, 1))
KINK = [([(1, 1, 1), (1, 3, 3), (3, 2, 2)], 3)]


def n_pair(replies, s1, s2):
    """Largest number of replies (repetition allowed) whose projected sums fit in (s1, s2)."""
    neg = -10**9
    f = [[neg] * (s2 + 1) for _ in range(s1 + 1)]
    f[0][0] = 0
    for x in range(s1 + 1):
        for y in range(s2 + 1):
            v = f[x][y]
            if v < 0:
                continue
            for a, b in replies:
                nx, ny = x + a, y + b
                if nx <= s1 and ny <= s2 and f[nx][ny] < v + 1:
                    f[nx][ny] = v + 1
    return max(max(row) for row in f)


def closed_D(game, r):
    """Theorem 1 value c (1 + max_P n_P(r_P)); None means infinity (an alive pair has a zero reply)."""
    q, c = game[0]
    alive = [i for i in range(3) if r[i] > 0]
    if len(alive) <= 1:
        return 0
    best = 0
    for P in PAIRS:
        if r[P[0]] <= 0 or r[P[1]] <= 0:
            continue
        proj = sorted({(u[P[0]], u[P[1]]) for u in q})
        if (0, 0) in proj:
            return None
        best = max(best, n_pair(proj, r[P[0]] - 1, r[P[1]] - 1))
    return c * (1 + best)


def main():
    rng = random.Random(SEED)
    ident = bad = 0
    rate_checks = rate_bad = 0
    worst_gap = F(0)
    finite_games = 0
    for _ in range(GAMES):
        U, k = rng.randint(1, 4), rng.randint(1, 3)
        allu = list(itertools.product(range(U + 1), repeat=3))
        q = sorted(rng.sample(allu, k))
        c = rng.randint(1, 3)
        game = [(q, c)]
        D = m.cost_table(game, TOP)
        pp = m.pair_points(game)
        for r in itertools.product(range(0, TOP + 1), repeat=3):
            if (r[0] > 0) + (r[1] > 0) + (r[2] > 0) <= 1:
                continue
            d, cf = D(*r), closed_D(game, r)
            ident += 1
            bad += (d == m.INF and cf is not None) or (d != m.INF and (cf is None or d != cf))
        if D(TOP, TOP, TOP) == m.INF:
            continue
        finite_games += 1
        for r in RAYS:
            kmax = TOP // max(r)
            g = m.Gmax(pp, r)
            if kmax < 2 or g == m.INF:
                continue
            for kk in range(1, kmax + 1):
                dd = D(kk * r[0], kk * r[1], kk * r[2])
                if dd == m.INF:
                    continue
                gap = abs(F(dd) - kk * g)
                rate_checks += 1
                worst_gap = max(worst_gap, gap / c)
                rate_bad += gap > c
    # negative control 1: on the kink game, D = 3 median = max_P G_P on [1,24]^3, never min_P G_P
    Dk = m.cost_table(KINK, 24)
    kink_g = m.pair_points(KINK)
    kink_bad = min_bad = 0
    for r in itertools.product(range(1, 25), repeat=3):
        gs = [m.G_pair(kink_g[P], (r[P[0]], r[P[1]])) for P in PAIRS]
        kink_bad += Dk(*r) != max(gs)
        min_bad += Dk(*r) != min(gs)
    # negative control 2: the yes/no game is not a single-question game (its D is sum - 1, theta rate)
    top = 14
    Dy = m.cost_table(YESNO, top)
    yn_total = yn_bad = 0
    for r in itertools.product(range(0, top + 1), repeat=3):
        if (r[0] > 0) + (r[1] > 0) + (r[2] > 0) < 2:
            continue
        yn_total += 1
        yn_bad += Dy(*r) != sum(r) - 1
    ppy = m.pair_points(YESNO)
    gmax111 = m.Gmax(ppy, (1, 1, 1))
    rate111 = Dy(14, 14, 14)  # 41 = 3 * 14 - 1, the ratio tends to 3
    lines = [
        f"seed: {SEED}",
        f"single_question_games: {GAMES} (finite at (top,top,top): {finite_games})",
        f"grid_top: {TOP}",
        f"identity_checks: {ident}",
        f"identity_violations: {bad}",
        f"rate_checks: {rate_checks}",
        f"rate_bound_c_violations: {rate_bad}",
        f"rate_worst_gap_over_c: {worst_gap}",
        f"kink_grid_checks_top24: 13824",
        f"kink_D_equals_3_median_or_max_pair_violations: {kink_bad}",
        f"kink_D_equals_min_pair_violations: {min_bad}",
        f"yesno_grid_top: {top}",
        f"yesno_states_checked: {yn_total}",
        f"yesno_D_equals_sum_minus_1_violations: {yn_bad}",
        f"yesno_Gmax_at_111: {gmax111}",
        f"yesno_D_at_14_14_14: {rate111}",
    ]
    text = "\n".join(lines) + "\n"
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "m3_single_question_receipt.txt"), "w") as f:
        f.write(text)
    print(text, end="")
    ok = (bad == 0 and rate_bad == 0 and kink_bad == 0 and yn_bad == 0
          and min_bad > 0 and gmax111 == 2 and rate111 == 41)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
