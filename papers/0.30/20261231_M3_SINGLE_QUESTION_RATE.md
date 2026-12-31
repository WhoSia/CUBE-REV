# Three Hypotheses With One Question: A Polyhedral Rate, And The Yes/No Game

CUBE-REV 0.30 · 2026-12-31 · CR-ERROR-BELIEF

Status: Theorems 1 and 2 are **PROVED** (short written proofs, no independent review, not in Lean); the finite checks in `m3_single_question_rate.py` are COMPUTATIONALLY VERIFIED. Novelty unchecked. This partially answers the piecewise-linearity question of `20261230_M3_RATE.md` for games with a single question, and gives an exact multi-question game whose rate is strictly larger than the pair maximum.

## Model

Use the three-hypothesis elimination game of `20261230_M3_RATE.md`: residuals `r` in `Z_{>=0}^3`, a hypothesis is alive when `r_i > 0`, the game ends when at most one is alive. A question `q` has a finite set of replies `u` in `Z_{>=0}^3` and a cost `c > 0`; a reply replaces `r_i` by `max(r_i - u_i, 0)`. `D(r)` is the minimax cost (`D(r) = c_q + max_u D(r - u)` minimized over questions), `rho(r) = lim_{k -> infinity} D(k r) / k`, and for an open pair `P`, `G^P_q(s) = max{ c sum_a w_a : w >= 0, sum_a w_a (u_a|_P) <= s }` is the two-hypothesis single-question packing rate of `20261230_PAIR_RATE.md`.

## Theorem 1 (one question)

Let the game have the single question `q` with replies `u_a` and cost `c`. For an open pair `P` and integer `s >= 0` let

    n_P(s) = max { sum_a k_a : k_a in Z_{>=0}, sum_a k_a (u_a|_P) <= s }   (infinity if some u_a|_P = (0,0)).

Then for every `r` with at least two positive coordinates:

1. `D(r) = c (1 + max_{P open} n_P(r_P))`, where the maximum of an infinite `n_P` gives `D(r) = infinity`.
2. `rho(r) = max_{P open} G^P_q(r_P)` (the value `Gmax` of the court), and `|D(k r) - k rho(r)| <= c` for every `k >= 1`.

So for one question the rate is a maximum of at most three concave polyhedral pair rates: piecewise linear, rational at rational states, and **not concave** in general. This settles the `M = 3` piecewise-linearity question of the M3 note for single-question games; general `M = 3` games stay OPEN.

*Proof of 1.* The questioner has only `q`, so cost is `c` per reply and `D(r) = c (n* + 1)` where `n*` is the largest number of replies the adversary can answer while keeping at least two hypotheses alive. After `n` replies some pair `P` is alive iff the cumulative projected hits satisfy `sum_a k_a (u_a|_P) <= r_P - (1,1)` coordinatewise, i.e. iff `n <= n_P(r_P)` for that `P`. Maximizing over `P` gives `n* = max_P n_P(r_P)`.

*Proof of 2.* `n_P(k s) <= k G^P_q(s) / c`: from an integer solution `k_a` at `k s`, the weights `w_a = k_a / k` are feasible for `s`. Conversely an optimal basic solution of the packing LP for `s` has at most two positive weights (two constraints); `k_a = floor(k w_a)` is feasible for `k s` and loses at most `2`, so `k G^P_q(s)/c - 2 <= n_P(k s)`. With `A = max_P G^P_q(r_P) / c` this gives `k A - 2 <= max_P n_P(k r_P) <= k A`, hence `k rho - c <= D(k r) <= k rho + c` by part 1, and the limit is `rho`. Each `G^P_q` is the minimum of finitely many linear functions (dual vertices of the packing LP), so `rho` is piecewise linear and rational.

## The kink game

For `q = {(1,1,1), (1,3,3), (3,2,2)}`, cost `c = 3` (the case named in the M3 note), every pair projection has dual vertices `(3,0)` and `(0,3)` only, so `G^P_q(s) = 3 min(s)` and Theorem 1 gives `rho(r) = 3 median(r)`. On the whole box `[1,24]^3` the exact table satisfies `D(r) = 3 median(r)` (13,824 states, no exception), and the convex kink is on the exchange directions (for example `r = (9,9,17)`, `h = (1,-1,0)`, `m = 8`: `D(1,17,17) = D(17,1,17) = 51`, `D(9,9,17) = 27`, defect `48 = 16 C`). The corrected M3 court (erratum of 2026-12-31) records the same worst defect on this game.

## Theorem 2 (the three-hypothesis yes/no game)

Let the three questions be `q_0, q_1, q_2` with unit cost, where the two replies of `q_i` hit `i` by 1, or hit each of the other two hypotheses by 1 (the court's identification game: the question is "is it `i`?", and the changing adversary chooses the answer). For every integer `r` with at least two positive coordinates,

    D(r) = r_0 + r_1 + r_2 - 1,        rho(r) = r_0 + r_1 + r_2.

*Proof.* Induction on `T = r_0 + r_1 + r_2`. Upper bound: with three alive ask any `q_i` with `r_i > 0`; the reply that hits `i` leaves `T - 1` with at least two alive, cost `D = T - 2`, while the reply that hits the other two leaves `T - 2` with `D <= T - 3` or a finished game. With two alive, say `j, k`, the only productive questions are `q_j` and `q_k`; `q_j` hits `j` or `k`, and if both residuals are 1 either reply ends the game (`1 = T - 1`), otherwise one reply reaches a state with `T - 1` and two alive. So `D(r) <= T - 1`. Lower bound: with three alive and question `q_i` the adversary takes the reply that hits `i`, leaving `T - 1` with at least two alive and value `T - 2`. With two alive `{j, k}` and a productive question, the adversary answers to leave `T - 1` with two alive whenever one of the two residuals exceeds 1 (whichever coordinate that question can hit), and otherwise both residuals are 1 and both replies end the game, value `0 = T - 2`. So `D(r) >= 1 + T - 2 = T - 1`. The rate follows from `D(k r) = k T - 1`. (A question `q_i` with `i` dead has a reply that changes nothing and is never productive.)

At `(1,1,1)` the pair maximum is `Gmax = 2` (each of the three pair projections gives `G_P(1,1) = 2`), while `rho(1,1,1) = 3`: for multi-question `M = 3` games the rate is strictly larger than `max_P G_P`, so Theorem 1 does not extend.

## Replay

    python3 scripts/cuberev-observation/bounded_rate_error/m3_single_question_rate.py

Receipt `m3_single_question_receipt.txt`, seed 20261231:

- A (identity): 60 random single-question games (`U <= 4`, 1 to 3 replies, cost 1 to 3), all states of `{0..8}^3` with at least two alive: 42,240 checks, 0 violations (28 games have `D = infinity` at `(8,8,8)` because an alive pair has a zero-projection reply, and the identity gives infinity there as well).
- B (rate): 768 checks of `|D(k r) - k rho(r)| <= c` on six rays; 0 violations, worst gap exactly `c`.
- Kink game on `[1,24]^3`: `D(r) = max_P G_P(r)` holds at all 13,824 states (it equals `3 median(r)`); the `min_P G_P` rule fails at 12,972 states (negative control).
- C (yes/no game), all 3,332 states of `{0..14}^3` with at least two alive: `D(r) = T - 1` with 0 violations; `Gmax(1,1,1) = 2`; `D(14,14,14) = 41`.

No external literature used. Novelty and formal verification remain separate.

---

## Erratum (2026-12-31): Theorem 1 part 1 off-by-one

Recomputed on the kink game over all 13,824 states of `[1,24]^3`: the printed formula `D(r) = c (1 + max_P n_P(r_P))` disagrees with the exact table at every state (at `(1,1,1)` it gives 6, the table gives 3). The correct statement, which the proof and `closed_D()` already use, is

    D(r) = c (1 + max_{P open} n_P(r_P - (1,1))).

`closed_D()` agrees with the table at all 13,824 states; its early `None` is equivalent to an infinite `n_P` in the maximum. Part 2 as written bounds `n_P(k s)`, not `n_P(k s - (1,1))`. The upper bound `D(k r) <= k rho + c` survives (monotone in the argument). The lower bound loses `y.(1,1)/c` extra, where `y` is the optimal dual vertex; for projections with entries `<= 3` this is at most 2 (exact enumeration), so the proved range is `-3c <= D(k r) - k rho <= c`. The observed worst gap is `c` (768 checks), so the `c` constant is COMPUTATIONALLY VERIFIED, not PROVED, until re-derived (general `U` unchecked).
