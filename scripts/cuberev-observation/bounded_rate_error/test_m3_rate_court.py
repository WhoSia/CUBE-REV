import random
import unittest
from fractions import Fraction as F
from itertools import product

import m3_rate_court as m


class M3Court(unittest.TestCase):
    def test_identification_three_yes_no_questions(self):
        # hypotheses 0,1,2; question "is it i?" has replies: yes -> hits the other two, no -> hits i. cost 1.
        game = [([(0, 1, 1), (1, 0, 0)], 1), ([(1, 0, 1), (0, 1, 0)], 1), ([(1, 1, 0), (0, 0, 1)], 1)]
        D = m.cost_table(game, 4)
        self.assertEqual(D(1, 1, 1), 2)  # adversary keeps two alive after one question; second ends it
        self.assertEqual(D(1, 1, 0), 1)  # two alive, one more question ends it
        self.assertEqual(D(1, 0, 0), 0)

    def test_zero_reply_gives_infinity(self):
        D = m.cost_table([([(0, 0, 0), (1, 1, 1)], 1)], 3)
        self.assertEqual(D(2, 2, 2), m.INF)

    def test_single_question_ceiling(self):
        D = m.cost_table([([(2, 2, 2)], 3)], 6)
        self.assertEqual(D(5, 5, 5), 3 * 3)  # ceil(5/2) = 3 asks, but the end needs two dead: all die together
        self.assertEqual(D(1, 1, 1), 3)

    def test_pair_reduction_matches_pair_note(self):
        # game whose third coordinate is always hit hard: reduces to the pair game on (0,1) once the third dies
        pp = m.pair_points([([(1, 0, 0), (0, 1, 0)], 1)])
        self.assertEqual(m.G_pair(pp[(0, 1)], (3, 3)), 6)  # one question, replies (1,0) and (0,1): p >= (1,1)

    def test_t1_holds_on_small_random_games(self):
        rng = random.Random(7)
        seen = 0
        while seen < 6:
            game, N, U = m.random_game(rng)
            r = m.court_game(game, N, U, top=10, check_rays=False)
            if r["finite"]:
                seen += 1
                self.assertEqual(r["t1_viol"], 0)

    def test_negative_control_t1_detects_wrong_cost(self):
        # a deliberately lowered cost table must violate T1 somewhere: replace D by D // 3
        game = [([(1, 1, 0), (0, 1, 1)], 3), ([(1, 0, 1), (0, 0, 1)], 2)]
        D = m.cost_table(game, 12)
        pp = m.pair_points(game)
        wrong = lambda r: D(*r) // 3
        bad = 0
        for r in ((12, 12, 12), (12, 12, 6), (6, 12, 12), (12, 6, 12)):
            for P in m.PAIRS:
                gp = m.G_pair(pp[P], tuple(max(r[y] - 1 - F(2 * 1, 2), 0) for y in P))
                if gp != m.INF and gp > 0 and D(*r) != m.INF:
                    bad += not wrong(r) > gp
        self.assertGreater(bad, 0)

    def test_seeded_sample_is_reproducible(self):
        a, b = random.Random(1), random.Random(1)
        self.assertEqual(m.random_game(a), m.random_game(b))

    def test_f1_boundary_guard_and_corrected_kink_game(self):
        # Regression: the F1 guard must also require min(r + m h) >= 1. With the negative steps
        # (1,-1,0), (1,0,-1), (0,1,-1) the reflected state could leave the box and the flat
        # table then read an unrelated state (for example (23,-3,1) read (22,22,1)), which is
        # not the preregistered rule (all coordinates of r - m h, r, r + m h at least 1).
        game = [([(1, 1, 1), (1, 3, 3), (3, 2, 2)], 3)]
        top = 8
        res = m.court_game(game, 1, 3, top, check_rays=False)
        inside = sum(1 for h in m.STEPS for mm in m.MULTS
                     for i, j, k in product(range(1, top + 1), repeat=3)
                     if min(i - mm * h[0], j - mm * h[1], k - mm * h[2]) >= 1
                     and min(i + mm * h[0], j + mm * h[1], k + mm * h[2]) >= 1
                     and max(i + mm * h[0], j + mm * h[1], k + mm * h[2]) <= top)
        loose = sum(1 for h in m.STEPS for mm in m.MULTS
                    for i, j, k in product(range(1, top + 1), repeat=3)
                    if min(i - mm * h[0], j - mm * h[1], k - mm * h[2]) >= 1
                    and max(i + mm * h[0], j + mm * h[1], k + mm * h[2]) <= top)
        self.assertEqual(res["f1_lines"], inside)
        self.assertLess(inside, loose)  # the old guard counted 5368 instead of 5032 at top = 8
        r24 = m.court_game(game, 1, 3, 24)
        self.assertEqual(r24["f1_viol"], 594)
        self.assertEqual(r24["f1_worst"], F(16))
        D = m.cost_table(game, 24)
        for s in ((9, 9, 17), (1, 17, 17), (17, 1, 17), (2, 3, 1), (24, 24, 24)):
            self.assertEqual(D(*s), 3 * sorted(s)[1])  # D = 3 median on [1,24]^3 for this game


if __name__ == "__main__":
    unittest.main()
