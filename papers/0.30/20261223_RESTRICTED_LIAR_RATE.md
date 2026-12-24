# The Price of a Lie for Restricted Questions

CUBE-REV 0.30 · 2026-12-23 · CR-ERROR-BELIEF (general theory behind CR-PHYSICAL-NOISE)

Status: `D(e) = R(e+1) + O(1)` for every fixed family that separates the hypotheses: **FORMALLY VERIFIED** in Lean as two theorems, `lower_bound` and `identify_upper` (see Formal versions). The version for arbitrary states `r` is **PROVED** (written proof, no human review). The stronger claim `D <= f` made in an earlier version is **REFUTED**. Novelty is not established; see Literature.

## Question

`M` hypotheses, a fixed finite family of questions, each question a partition of the hypotheses (its answer is the block that contains the truth). Questions may be repeated, at most `e` answers are wrong, and a wrong answer may differ between repetitions. `D(e)` is the adaptive worst-case number of questions that identifies the truth. For a fixed family, what is `lim D(e)/e`?

When every binary subset question is available and `M >= 3`, the rate is 3. This agrees with the total-lie threshold of Spencer and Winkler (1992) in its own setting; the fixed-hypothesis rate follows independently from the packing formula below. The cube result of `20261223_CHANGING_ERRORS_EXACT_OPTIMUM.md` gives 12 for the cube family. Here is a candidate formula for every family.

## The rate

Assumption: for any two hypotheses some question puts them in different blocks. For a block `b` of question `q` let `miss_b` be the 0/1 vector of the hypotheses outside `b`. For `x` in `[0,1]^M` let

    mu_q(x) = min over blocks b of q of <x, miss_b>,
    P       = { x in [0,1]^M : mu_q(x) <= 1 for every q },
    f(r)    = max { <x, r> : x in P },      R = f(1,...,1).

`P` is a finite union of polytopes, one for each answer word `w` (a choice of one block `w_q` per question), and it is closed under decreasing coordinates. So `R` is the largest of finitely many linear programs.

A state is an integer vector `r`, where `r_y = e + 1 - (number of answers that y missed)`. Hypothesis `y` is live if `r_y >= 1`. The game ends when at most one hypothesis is live. `D(r)` is the worst-case number of further questions under optimal play, so `D(e) = D(e+1,...,e+1)`.

**Theorem.** There is a constant `A`, depending only on the family, such that for every state `r >= 0` with at least two live hypotheses

    f(r) - 1 <= D(r) <= f(r) + A.

In particular `R(e+1) - 1 <= D(e) <= R(e+1) + A`, so each further allowed lie costs `R` questions on average.

**Corollary.** If the number of lies in an `n`-question game is at most `rho n`, the truth can be found for all large `n` when `rho < 1/R`, and for no large `n` when `rho > 1/R`. When every binary subset question is available and `M >= 3`, `R = 3`. Indeed unit weights on three hypotheses satisfy every partition constraint (one side has at most one unit). Conversely if the total weight exceeds 3 and every weight is at most 1, greedily collect a subset of weight strictly above 1 and at most 2; its complement also exceeds 1, violating that question constraint. This fixed-M argument needs no threshold theorem.

### The earlier R_1 and R_2

The first version used `LP(w,Z) = min sum t + sum_{z in Z} s_z` and `R_k = max_w min_{|Z|=k} LP(w,Z)`. For every separating family `R_1 = R_2 = R`. If no hypothesis agrees with `w` everywhere, each slack `s_z` can be moved to some `t_q` with `q` missed by `z` at the same cost, so `LP(w,Z)` does not depend on `Z`. If `y` agrees with `w` everywhere, it is unique, `LP` is infinite unless `y` is in `Z`, and every other slack can be moved as before. Linear programming duality then gives `max <x,1>` over the part of `P` belonging to `w`. This settles the open question whether `R_1 = R_2`.

## Lower bound: `D(r) >= f(r) - 1`

Take `x` in `P` with `<x,r> = f(r)`, and for each `q` a block `w_q` with `<x, miss_{w_q}> <= 1`. The adversary answers `w_q` as long as at least two hypotheses stay live. While it does, `<x, r^+>` falls by at most 1 per question.

Consider the first question `q` at which `w_q` would leave at most one live hypothesis, and let `t` be the number of questions before it. If there is none, the game never ends. Let `r` now denote the state at that moment and `L`, `|L| >= 2`, its live set, so `sum_L x_y r_y >= f - t`. A live hypothesis that would die has residual 1 and lies outside `w_q`. Choose `y` in `L` to be the survivor if there is one, and any member of `L` otherwise. All other members have residual 1 and lie outside `w_q`, so their total weight is at most 1, and

    sum_L x_y r_y <= x_y r_y + 1 <= r_y + 1.

From here the adversary plays a duel between `y` and any other `z` in `L`. It answers with the common block if there is one, and otherwise with the block that hurts the one with the larger residual. Each question lowers `r_y + r_z` by at most 1, and when one of them dies the other has residual at most 1. So at least `r_y + r_z - 1 = r_y` more questions are needed. The total is at least `t + r_y >= f - 1`.

**Formal version.** `formal/030/LiarRateLowerBound.lean` proves the lower bound at the start in Lean 4.34.1 (no Mathlib, no `sorry`, no `native_decide`; axioms `propext`, `Classical.choice`, `Quot.sound`). The family is arbitrary: any type of questions with any answer function on `Fin M`. `x` is given as integer weights `a_y <= N` with `sum_{y : ans q y != w q} a_y <= N` for one answer word `w`. The theorem `lower_bound` states that every identifying strategy of depth `d` against `e` changing lies satisfies `(e+1) sum a <= N (d+1)`, for `M >= 2`. The duel step is the separate theorem `duel`.

## Upper bound: `D(r) <= f(r) + A`

The potential `f` alone does not work. At points where several `x` are optimal there may be no question that lowers all of them together. The proof adds a fixed concave correction that separates such ties.

**Construction.** Let `B = conv P`, a polytope. Let `ell_1..ell_m` be the distinct affine functions `<x, miss_b> - 1` over all questions and blocks, and `psi(x) = sum_j |ell_j(x)|`. The hyperplanes `ell_j = 0` cut `B` into finitely many polytopes. Let `V` be the finite set of all their vertices. Choose

- `C >= 1/d1`, where `d1` is the smallest nonzero `|ell_j(v)|` over `v` in `V` (it exists because `0` is in `V` and `ell_j(0) = -1`),
- `K = C m + 1/d0`, where `d0 > 0` is defined in Step 2.

For a state `r` (coordinates may be negative, nothing is clipped) put

    G_r(x) = <x, r + K(1,...,1)> - C psi(x),   F(r) = max { G_r(x) : x in B }.

`G_r` is concave, and it is affine on each piece, so the maximum is attained in `V`. Write `slack(x) = F(r) - G_r(x)`. It is convex and nonnegative on `B`. Fix a state with at least two live hypotheses and let `T` be the set of `v` in `V` with `slack(v) < 1`. `T` is not empty.

**Step 1: no `ell_j` takes strictly opposite signs on `T`.** Suppose `ell_j(u) < 0 < ell_j(v)` with `u, v` in `T`. At the midpoint `p`, `|ell_j(p)|` is smaller than the average of `|ell_j(u)|` and `|ell_j(v)|` by exactly `min(|ell_j(u)|, |ell_j(v)|) >= d1`, and the other terms of `psi` are convex. So `slack(p) < 1 - C d1 <= 0`, which is impossible.

**Step 2: the barycentre `c` of `T` satisfies `mu_q(c) >= 1` for some `q`.** Suppose `mu_q(c) < 1` for every `q`.

- At most one hypothesis `y` has `c_y = 1`. Such a `y` must lie in the block that attains `mu_q(c) < 1`, for every `q`. Two of them would never be separated.
- So some live `z` has `c_z < 1`. Raise `c_z` by `d = min(1 - c_z, 1 - max_q mu_q(c)) > 0`. The new point stays in `[0,1]^M` and every `mu_q` rises by at most `d`, so it is in `P`, hence in `B`.
- `d0` is the minimum of this `d` over all nonempty subsets `T` of `V` whose barycentre has `mu_q(c) < 1` for every `q`, and all `z` with `c_z < 1`. These are finitely many positive numbers and do not depend on `r`. (If there are none, take `d0 = 1`.)
- `G_r` rises by at least `d (r_z + K) - C m d >= d0 (1 + 1/d0) > 1`. But `slack(c) < 1` by convexity. Contradiction.

**Step 3: ask this `q`.** Each `ell` that belongs to a block of `q` is nonnegative at the barycentre `c`, and by Step 1 it has no strictly opposite signs on `T`. So it is nonnegative on all of `T`, that is `mu_q(v) >= 1` for `v` in `T`. For any answer `b` and any `v` in `V`

    G_{r - miss_b}(v) = F(r) - slack(v) - <v, miss_b> <= F(r) - slack(v) - mu_q(v) <= F(r) - 1,

because either `v` is in `T` and `mu_q(v) >= 1`, or `slack(v) >= 1`. So `F(r - miss_b) <= F(r) - 1` for every answer.

**Count.** `F(r) >= G_r(0) = -C m` always. At the start `F(r) <= f(r) + K R`, because a linear function has the same maximum over `P` and `B`. So the game ends after at most `f(r) + K R + C m` questions. This is the theorem with `A = K R + C m`. QED

The proof is a policy: compute `T` and ask a question with `mu_q >= 1` on `T`. The constant `A` is explicit but far from sharp. Finding the true additive constant is a separate problem; for the cube it is 0 or 5 depending on parity.

## A shorter upper bound with explicit constants

Found while formalizing. It needs no vertices and no finite minimum, so every constant is explicit. Let `n` be the number of questions, `k` the number of possible answers, `m = nk`, `C = n` and `K = nm + 2n`. Use the same `B = conv P`, `ell`, `psi` and `G_r`. A number `T` is an *upper level* at `r` if `G_r <= T` on `B`. At the start `T = R(e+1+K)` works, and `T >= G_r(0) = -Cm` always.

**Claim.** If `T` is an upper level at `r` and two hypotheses are live, there is a question after which `T - 1` is an upper level for every answer.

The claim fails only if for every question `q` there are an answer `b_q` and a point `x_q` in `B` with `slack(x_q) := T - G_r(x_q) < a_q := -ell_{q,b_q}(x_q)`. Put `kappa = 1 / sum_q (1/a_q)`, `p_q = kappa / a_q` and `c = sum p_q x_q`, so `sum p_q slack(x_q) < n kappa`.

- If `ell_{q,b_q}(c) >= -kappa/2` for some `q`, that term of `psi` is smaller at `c` than on average by at least `p_q a_q = kappa`. So `slack(c) < n kappa - C kappa = 0`, a contradiction.
- Otherwise every question has slack `kappa/2` at `c`. Two live hypotheses cannot both have weight above `1 - kappa/2`, because a question that separates them would have less slack. Raise the other one by `kappa/2`. The point stays in `P` and `G_r` grows by at least `(K + 1 - Cm) kappa/2 > n kappa > slack(c)`, a contradiction.

Hence `D(e) <= R(e+1) + A` with `A = R(n^2 k + 2n) + n^2 k`. This is still far from sharp.

## Formal versions

Lean 4.34.1, no Mathlib, no `sorry`, no `native_decide`; axioms `propext`, `Classical.choice`, `Quot.sound`. Build with `lake build` in `formal/030`.

- `LiarRateLowerBound.lower_bound`: the lower bound at the start.
- `LiePotential.step`: the claim above for any convex set of rational weights in which live hypotheses can be raised.
- `LieUpperBound.identify_upper`: for finite lists of hypotheses, questions and answers and a separating family, if every rational point of `P` has total at most `R`, then a strategy of depth `d` that identifies the truth against `e` changing lies exists whenever `R(e+1) + A < d + 1`, with `A` as above.

The two theorems use the same error model: `lie` is 1 exactly when the reply differs from the true answer. They are not combined into one statement, and the existence of a rational optimal vertex of `P` (so that both hold with the same `R`) is not formalized.

## Computation

`bash scripts/cuberev-observation/restricted_liar_rate/replay.sh` computes `D(e)` exactly by dynamic programming over residual vectors, together with `R_1` and `R_2` (both equal to `R`) by linear programming over all answer words. Slopes are measured over the last `h` budgets, so they are finite-range estimates.

| hypotheses | families | budgets | slope = `R_1` = `R_2` |
|---|---|---|---|
| 3 | all families of pairwise non-refining partitions, up to relabelling | `e <= 24` | 3 of 3 |
| 4 | all families of pairwise non-refining partitions, up to relabelling | `e <= 24` | 42 of 42 |
| 5 | 120 random | `e <= 12` | 120 of 120 |
| 6 | 25 random | `e <= 6` | 25 of 25 |

Observed rates: 2, 5/2, 3, 7/2, 4, 5. The exhaustive rows exclude families in which one question refines another; the coarser question never helps.

`bounded_potential.py` builds `V`, `C` and `F` in exact rational arithmetic. On all 3 non-refining families with 3 hypotheses and all 42 with 4 hypotheses, some question lowered `F` by 1 for every answer in every one of 5,400 sampled states, and the exact values satisfied `R(e+1) - 1 <= D(e) <= R(e+1)` (`e <= 24` and `e <= 12`). The bare potential `f` fails the same test on the family `{0},{1,2},{3}` and `{1},{2},{0,3}` with `r = (9,9,9,9)`, where `F` passes. The script uses the trial value `d0 = 1/60`, not the constant of the proof.

## Review by Claude (2026-12-23)

Claude read the lower and upper bounds line by line and found no error. This is a second AI model reading the proof, not an independent human review.

- **Step 1.** At the midpoint the `j`-term of `psi` drops by exactly `min(|ell_j(u)|, |ell_j(v)|)`.
- **Step 2.** The raised coordinate `z` can be chosen live, because at most one coordinate of the barycentre equals 1. `psi` is `m`-Lipschitz along a coordinate direction.
- **Step 3 and the count.** Checked as written.
- **`R_1 = R_2 = R`.** Checked, including the case where some hypothesis agrees with `w` everywhere.
- **Duel in the lower bound.** Each question lowers `r_y + r_z` by at most 1, and the larger residual is hit, so the survivor has residual at most 1.

Independent numbers come from `offset_check.py`. It computes `R` from the definition of `P` and does not use `bounded_potential.py`. On 505 families with 3 to 6 hypotheses, with exact game values, `D(e) - R(e+1)` lies in `[-1, 0]` for every computed `e` (receipt `offset_receipt.txt`).

The theorem therefore supersedes the earlier `R_1` conjecture, and this review answers the request to prove the upper bound.

## Additive constant and stationary lies (observations, Claude)

These are finite computations, not theorems (receipt `stationary_gap_receipt.txt`).

- **Small families.** At the end of the computed range `D(e)` equals `ceil(R(e+1)) - 1` or `ceil(R(e+1))`, with period 1 when `R` is an integer and period 2 when `R` is a half-integer (`offset_period.py`). The cube has `+5` for even `e`, so the additive constant is not bounded by 1 in general; there it comes from integrality, `ceil(h/2)` per block of the phantom.
- **Stationary lies.** A wrong answer that repeats is a fixed answer word `w`. The stationary cost is then `max_w I(w)` up to one reading per question, where `I(w)` is the least integer number of questions that leaves at most one hypothesis consistent with `w`. Up to `e = 6` (`stationary_gap.py`): of the 42 families with 4 hypotheses, `D(e) - max_w I(w)` stays 0 for 4, reaches 3 for 6 and grows by 1 per lie for 32. It grows in all 40 tested families with 5 hypotheses and in all 3 with 3 hypotheses. Changing lies are then asymptotically costlier. For the cube the two costs are equal.
- **Question.** For which families do changing and stationary lies have the same rate? A natural guess is that the maximum defining `R` must be attained at an answer word that no hypothesis matches everywhere, as the phantom for the cube. This is not checked.

## Refuted: `D <= f`

An earlier version conjectured `f(r) - 1 <= D(r) <= f(r)` for every family and state, and a two-question drop of `f` that would imply it. The left inequality is proved above. The right one is false:

- All binary questions on 9 hypotheses, `e = 0`: `D(0) = 4`, while `f = R = 3` (`refute_strong_form.py`).
- The cube with `e = 2`: `D(2) = 41` by the exact optimum, while the theorem forces `R = 12` and `f = 36`.

The samples that supported it had only 4 hypotheses. The two-question drop is therefore also false in general, since by induction it would give `D <= f`. Its check in `potential_steps.py` stands only for the sampled states. Those samples (1,302 states of all 42 families with 4 hypotheses, `e <= 12`; 320 states of 20 random families with 5 hypotheses, `e <= 6`; receipt `potential_steps_receipt.txt`) contain no counterexample, so the failure needs more hypotheses.

### Two classical families (2026-12-24, Claude)

**Bit questions** (`M = 2^n`, "is bit `i` of the truth 1?"). `R = n+1`. Upper: in `x` in `P`, let `w` take on each bit the side of larger weight. The other side of each bit then weighs at most 1, and every `y != w` differs from `w` in some bit, so the total is at most `x_w + n <= n+1`. Lower: weight 1 on a word and its `n` neighbours.

**Comparison questions** (`M >= 3` ordered items, "is the truth below `c`?"). `R = 3`, the same as with all subset questions. Upper: if the total exceeds 1, let `k` be the first prefix weighing more than 1. The suffix after `k` then weighs at most 1, so the total is at most 1 (prefix before `k`) + 1 (`x_k`) + 1. Lower: weight 1 on three items.

**Known results that these special cases match.** Dhagat, Gacs and Winkler, *On Playing "Twenty Questions" with a Liar* (BUCS Tech Report 91-006, [copy read](https://sites.cs.ucsb.edu/~suri/cs231/Rlist/20qLies.pdf), pp. 1-8 on screen; Appendix A not read), study changing lies with at most `floor(rQ)` of `Q` answers false.
- Theorem 4: `Q` adaptive bit questions suffice iff `N <= 2^floor((Q - floor(rQ)) / (floor(rQ) + 1))`. With `e` lies and `N = 2^n` this is exactly `D(e) = (n+1)e + n`. So the bit case of the theorem here was known, with the exact additive term, and it shows that the lower bound `R(e+1) - 1` is attained.
- Theorem 5: with cut questions Paul wins for every `r < 1/3` in `ceil(8 log N / (1-3r)^2)` questions, and Carole wins for `r >= 1/3`. The threshold 1/3 for comparison questions is therefore known. Their bound is uniform in `N`; the theorem here fixes `M` and gives `D(e) = 3e + A(M)` with a much weaker dependence on `M`.

So the general formula must not be presented as new for these two families. What neither source contains is a rate for an arbitrary finite family of partitions.

Exact values (`known_families.py`, receipt `known_families_receipt.txt`): bit questions equal `(n+1)e+n` for `n = 1, 2` with `e <= 6` and `n = 3` with `e <= 4`; comparison questions have slope 3 for `M = 3..6`.

## Literature

Not found so far, which does not establish novelty. Two-batch liar games on a general channel (arXiv:0903.4866) fix the number of lies, let the search space grow and allow every partition. The two-batch paper was checked through an extracted summary, not read in full. Dagan, Filmus, Kane and Moran, *The Entropy of Lies* (ITCS 2021, conference version read in full; arXiv full version with proofs not read), bound the expected number of questions for a distribution `mu` with `k` changing lies by `H(mu) + k H_2(mu)` up to lower-order terms, with comparison queries for the upper bound. Their error terms include `k log k`, so for a fixed number of hypotheses and growing `k` they do not give the worst-case rate studied here. Spencer and Winkler, *Three Thresholds for a Liar* (1992; author manuscript dated 1991-11-05, pp. 2–4 and total-lie game pp. 7–11), study arbitrary subset questions at fixed lie fraction with the hypothesis count increasing and have a total-lie adversary threshold of 1/3 (their boundary lower bound uses at least five hypotheses). The fixed-M rate for all subset questions above is a separate consequence of our packing formula, and their theorem does not establish the rate for a restricted question family. The Drive author manuscript and shared study note were consulted; journal version not collated. Pelc's survey *Searching games with errors* (Theoretical Computer Science 270, 2002; sections 3.2 and 9 read from a text extraction on 2026-12-24, the rest not read) lists comparison, interval and bi-interval, prefix, small-set, variable-cost and non-repeating questions. The results it reports there fix or bound the number of lies and let the search space grow or vary, or concern feasibility; none of them gives the growth per lie of a given question family on a fixed hypothesis set. A survey from 2002 says nothing about later work. Dumitriu and Spencer (2005) and Kenyon and Yao (1990) have not been read in the original. The proof has the form of a potential-function argument for a repeated vector-payoff game, so results on approachability with fast rates should also be checked.

## Next

1. Human review of the Lean statements and of the model they encode.
2. The additive constant: when is `D(r) <= f(r)`, and what is the smallest `A`? The parity term 5 of the cube is an instance.
3. Read the sources named above.
4. Weighted questions and answers with unequal penalties. The definition of `P` suggests an analogue; nothing is proved.
