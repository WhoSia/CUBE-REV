import unittest
from fractions import Fraction as F

import m3_rate_court as m
import m3_single_question_rate as sq


class SingleQuestionRate(unittest.TestCase):
    def test_identity_on_a_fixed_game(self):
        # one question, replies (1,0,0), (0,2,1), (1,1,1); cost 2
        game = [([(1, 0, 0), (0, 2, 1), (1, 1, 1)], 2)]
        D = m.cost_table(game, 6)
        for r in ((1, 1, 1), (4, 3, 2), (1, 2, 5), (0, 1, 1), (0, 3, 2), (5, 0, 1)):
            cf = sq.closed_D(game, r)
            if cf is None:
                self.assertEqual(D(*r), m.INF)  # the pair (1,2) has the zero reply (1,0,0)
            else:
                self.assertEqual(D(*r), cf)

    def test_identity_counts_a_zero_pair_reply_as_infinity(self):
        # (1,1,1) has zero projection on the pair (0,1) -> the adversary keeps that pair alive
        game = [([(0, 0, 1), (1, 1, 0)], 1)]
        D = m.cost_table(game, 4)
        self.assertEqual(D(2, 2, 2), m.INF)
        self.assertIsNone(sq.closed_D(game, (2, 2, 2)))

    def test_kink_game_is_three_median_and_not_min_pair(self):
        D = m.cost_table(sq.KINK, 24)
        g = m.pair_points(sq.KINK)
        for r in ((9, 9, 17), (1, 17, 17), (17, 1, 17), (2, 3, 1), (24, 24, 24)):
            self.assertEqual(D(*r), 3 * sorted(r)[1])
            self.assertEqual(D(*r), m.Gmax(g, r))
        r = (1, 17, 17)  # D = 51 = max_P G_P, while min_P G_P = 3 (negative control)
        self.assertEqual(min(m.G_pair(g[P], (r[P[0]], r[P[1]])) for P in sq.PAIRS), 3)

    def test_yesno_game_value_is_sum_minus_one(self):
        D = m.cost_table(sq.YESNO, 10)
        for r in ((1, 1, 1), (2, 2, 2), (3, 1, 2), (1, 1, 0), (4, 3, 0), (2, 5, 1)):
            self.assertEqual(D(*r), sum(r) - 1)
        self.assertEqual(m.cost_table(sq.YESNO, 4)(1, 1, 1), 2)
        self.assertEqual(m.Gmax(m.pair_points(sq.YESNO), (1, 1, 1)), 2)

    def test_rate_bound_on_a_ray(self):
        game = [([(1, 1, 1), (1, 3, 3), (3, 2, 2)], 3)]
        D = m.cost_table(game, 24)
        g = m.Gmax(m.pair_points(game), (1, 1, 1))
        for k in (1, 2, 4, 8):
            self.assertLessEqual(abs(F(D(k, k, k)) - k * g), 3)


if __name__ == "__main__":
    unittest.main()
