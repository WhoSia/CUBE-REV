# The Cost of an Elimination Game Is Its Rate up to a Square Root, on Both Sides

CUBE-REV 0.30 · 2026-12-24 · CR-ERROR-BELIEF

Status: Theorems 1 to 3 are **PROVED** (written proofs, no human review, not in Lean). Lemma 1 is **FORMALLY VERIFIED** in Lean 4.34.1 for natural-number costs; the same written proof covers real costs. No literature check was made for this note beyond the one recorded in `20261224_GENERAL_ELIMINATION_GAMES.md`; no novelty is claimed. An error of `O(1)` was left open here; it is proved in `20261228_BOUNDED_RATE_ERROR.md`.

This note answers three questions left open earlier the same day: a lower bound for `D(r)` in terms of the rate in every game, the missing boundary condition for lower certificates, and the existence of the rate with weights and an adversary who may change replies.

## Game

Finitely many hypotheses `y` (`M` of them) with values `f(y)`; finitely many questions `q` with cost `c_q > 0` (real) and finitely many replies `a`. Reply `a` to `q` lowers the residual of `y` by a nonnegative integer `u_{q,a}(y) <= U`, where `U >= 1`; residuals are cut off at 0. A state `r` is a vector of integer residuals; `y` is live while `r_y >= 1`. The adversary chooses every reply freely, also when a question is repeated. The game is over when the live hypotheses have at most one value; a set with two values is **open**. `D(r)` is the smallest total cost that suffices against every adversary.

**Assumption.** For every open set there is a question whose every reply lowers some member of it. Then `D` is finite.

Write `C = max c_q`, `h = M U^2 / (2 min c_q)`, `|x|_1` for the sum of absolute values and `|x|` for the Euclidean norm. With unit costs and 0/1 hits, `C = U = 1`, `h = M/2`, and this is the game of `20261224_GENERAL_ELIMINATION_GAMES.md`.

**Lemma 1.** If `y` is live in `r`, then `D(r + e_y) <= D(r) + C`.

*Proof.* Induct along an optimal strategy for `r`, played from `r + e_y`. It can only go wrong when a reply `a` to `q` kills `y` in the game from `r` but leaves it with residual 1 here. Ask `q` once more, at cost at most `C`. If the reply `b` lowers `y`, then `y` is dead and the state is at most `r - u_{q,a}`. If not, the state is at most `r - u_{q,b}`. In both cases the strategy for `r` continues. ∎ Lean: `raise_one` in `formal/030/WeightedElimination.lean`, with `c_q` and the budgets in the natural numbers.

For an open set `L` and real `s >= 0` on `L`, let `n_λ(s) = floor(λs) + 1` on `L` and 0 outside. So all of `L` is live, also where `s_y = 0`.

## Theorem 1: the rate exists with weights

**Theorem 1.** For every open `L` and `s >= 0` on `L`, the limit `G_L(s) = lim D(n_λ(s))/λ` over real `λ` exists. For a state `r` with live set `L`, `ϱ(r) := lim D(kr)/k = G_L(r)`, and for every `δ > h`

    D(r) <= ϱ(r)/(1 - h/δ) + M C^2 δ.

`G_L` is nonnegative, nondecreasing, homogeneous of degree 1, and `C`-Lipschitz in `|.|_1`; the convergence is uniform on bounded sets; and `G_{L'}(s restricted to L') <= G_L(s)` for open `L'` inside `L`.

*Proof.* This is the proof of Theorem 1 of `20261224_GENERAL_ELIMINATION_GAMES.md`; only the constants change. First let `G_L` be the lower limit. By Lemma 1 and monotonicity, `|D(n_λ(s)) - D(n_λ(s'))| <= C(λ|s - s'|_1 + M)`, which gives the Lipschitz bound and, once limits exist, uniform convergence.

*A good question.* Let `G_L(s') >= G_L(s) + <p, s'-s> - |s'-s|^2/(2δ)` for all `s' >= 0`. Then some `q` has, for every reply `a`, `<p, u_{q,a}> >= c_q`, or a `y` in `L` with `u_{q,a}(y) >= 1` and `s_y = 0`. Otherwise every `q` has a reply `a(q)` that lowers no `y` with `s_y = 0` and has `<p, u> <= c_q - η`, with one `η > 0`. Take `λ` along a sequence realising the lower limit, and let the adversary reply `a(q)` until the cost `T` of the questions first reaches `cλ`. For small fixed `c > 0` nobody in `L` dies, so the strategy cannot stop before. The state is `n_λ(s - x)`, where `λx` is the sum of the hits, and along a subsequence `x` converges. As `T/λ -> c` and at least `T/C` questions were asked, `<p, x> <= c - ηc/C`, and `|x|^2 <= M(Uc/min c_q)^2` in the limit. So `G_L(s) >= c + G_L(s - x) >= G_L(s) + ηc/C - O(c^2)`, which is false for small `c`.

*The strategy.* Let `w_L(r) = min over s >= 0 of G_L(s) + |r-s|^2/(2δ)`, let `s` attain it, and `p = (r-s)/δ`. Then the hypothesis above holds and `p_y <= C`. Also `w_L` is nondecreasing: for `0 <= r' <= r` use `s' = max(s - (r - r'), 0) <= s`, which has `|r'_y - s'_y| <= |r_y - s_y|`. Ask the good question `q`. If `<p, u> >= c_q`, then `w` falls by at least `c_q - |u|^2/(2δ) >= c_q(1 - h/δ)`: compare with the same `s` at the vector `r - u`, not cut off at 0; coordinates of hypotheses that die are dropped afterwards. Otherwise a `y` with `s_y = 0`, hence `r_y <= Cδ`, is lowered by at least 1, and `w` does not grow. The death of hypotheses does not raise `w`: terms of the square are dropped and `G_{L'} <= G_L`. The first case costs at most `w_L(r)/(1 - h/δ) <= G_L(r)/(1 - h/δ)` in all; the second occurs at most `Cδ` times for each `y`, at cost at most `C` each. This is the bound, with `G_L(r)` for `ϱ(r)`. Apply it to `n_λ(s)` with `δ = sqrt(λ)`: as `G_L(n_λ(s)) <= λG_L(s) + CM`, the upper limit of `D(n_λ(s))/λ` is at most `G_L(s)`. So the limit exists. Finally `D(kr) <= D(kr+1) <= D(kr) + CM`, where 1 is added on the live set. ∎

## Theorem 2: the lower side

**Lemma 2 (protection).** Let `K` be open, `s >= 0` on `K`, `Z` a subset of `K` with `s = 0` on `Z` and `s_y > 0` on `K - Z`. Let `p` be a vector on `K - Z` and `δ > 0` with

    G_K(s') <= G_K(s) + <p, s'-s> + |s'-s|^2/(2δ)   for all s' >= 0 on K with s' = 0 on Z.      (*)

Put `G_{K'} = 0` for sets `K'` that are not open. Then at least one of these holds:

1. `G_{K-Z'}(s) >= G_K(s)` for some nonempty `Z'` inside `Z`;
2. every question `q` has a reply `a` that lowers nobody in `Z` and has `<p, u_{q,a}> <= c_q`.

*Proof.* Suppose both fail. There are `g > 0` with `G_{K-Z'}(s) <= G_K(s) - g` for all nonempty `Z'` inside `Z`, and a question `q` and `η > 0` such that every reply to `q` lowers somebody in `Z` or has `<p, u> >= c_q + η`. From `n_λ(s)` let the questioner ask only `q`, up to `floor(cλ)` times, and stop asking it once a reply lowers somebody in `Z`; then continue optimally. Here `c > 0` is a small constant, so that nobody in `K - Z` dies during these questions.

If no reply lowers `Z`, the state is `n_λ(s - x)` with `x = 0` on `Z`, `<p, x> >= (c_q + η)c - o(1)` and `|x|^2 <= M U^2 c^2`. By uniform convergence and (*), `G_K(s) <= c_q c + G_K(s-x) + o(1) <= G_K(s) - ηc + M U^2 c^2/(2δ) + o(1)`: false for small `c` and large `λ`.

If a reply lowers a nonempty set `Z'` inside `Z`, these die at once, since they have residual 1, and the others in `Z` still have residual 1. So `G_K(s) <= c_q c + G_{K-Z'}(s) + o(1) <= G_K(s) + c_q c - g + o(1)`: false if `c_q c < g`. Along a sequence of `λ` one of the two cases occurs infinitely often, with the same `Z'`. ∎

**Theorem 2.** For every open state `r` and every `δ > 0`

    D(r) >= (ϱ(r) - M C (U + Cδ)) / (1 + h/δ).

*Proof.* The adversary keeps a set `K` of hypotheses it still counts, and a protected subset `Z` of `K`, all live. Others may be live too; ignoring them can only help the questioner. Its potential is

    v_{K,Z}(r) = max over s >= 0 on K with s = 0 on Z of  G_K(s) - |r - s|^2_{K-Z} / (2δ),

with the norm taken over `K - Z`. It starts with `K` the live set and `Z` empty, so `v >= G_K(r) = ϱ(r)`. Let `s` attain the maximum at the current state and `p = (s - r)/δ` on `K - Z`. As `G_K` is nondecreasing, `s >= r` may be assumed, so `s_y >= 1` on `K - Z`. As `G_K` is `C`-Lipschitz, `p_y <= C`, so `s_y <= r_y + Cδ`. Comparing `s` with any other `s'` and expanding the squares gives (*). Before every question, while `v > 0`, the adversary does the following.

- *Protect.* If some `y` in `K - Z` has `r_y <= U`, put it into `Z`. Setting `s_y = 0` shows that `v` falls by at most `C s_y <= C(U + Cδ)`. This happens at most once for every hypothesis.
- *Drop.* If case 1 of Lemma 2 holds at `s`, replace `K, Z` by `K - Z', Z - Z'`. The same `s` shows that `v` does not fall. Here `K - Z'` is open, since `G_K(s) >= v > 0`.

After finitely many such steps, every `y` in `K - Z` has `r_y > U` and case 2 holds. As `v > 0`, `K` is open and consists of live hypotheses, so the game is not over. To the question `q` the adversary gives the reply of case 2. Nobody in `K` dies: those in `Z` are not lowered, the others had `r_y > U`. With the old `s`,

    v_{K,Z}(r - u) >= G_K(s) - |r - u - s|^2/(2δ) = v_{K,Z}(r) - <p, u> - |u|^2/(2δ) >= v_{K,Z}(r) - c_q (1 + h/δ).

So the game continues at least until `v <= 0`, and by then `ϱ(r) <= M C (U + Cδ) + (1 + h/δ)(cost so far)`. ∎

**Corollary.** With `δ = max(2h, sqrt(ϱ(r)))` in both theorems, for every open state

    |D(r) - ϱ(r)| <= (2h + M C^2) sqrt(ϱ(r)) + M C (2hC + U).

With unit costs and 0/1 hits, `δ = sqrt(ϱ)` in Theorem 2 gives `D(r) >= ϱ(r) - (3/2) M sqrt(ϱ(r)) - M`. Applied to `kr`, the corollary gives `|D(kr)/k - ϱ(r)| = O(1/sqrt(k))` with explicit constants, so the rate of every such game can be computed to any accuracy from finitely many exact values.

*Proof.* `1/(1 - h/δ) <= 1 + 2h/δ` for `δ >= 2h`, `(A - B)/(1 + x) >= A(1 - x) - B` for `A, B, x >= 0`, `ϱ/δ <= sqrt(ϱ)` and `δ <= 2h + sqrt(ϱ)`. ∎

## Theorem 3: the rate is the only function certified from both sides

Theorem 4 of `20261224_GENERAL_ELIMINATION_GAMES.md` gave lower certificates, but it was open whether the rate satisfies a condition of that form. Here the condition is a different one: protection of the hypotheses with residual 0 replaces the constants `κ` and `θ`. The rate satisfies it. Whether the rate satisfies the older condition is not decided.

Call a family `F_K` of functions on `[0, ∞)^K`, for open `K`, with `F_K = 0` for other sets, a **subsolution** if every `F_K` is nonnegative, nondecreasing and `Λ`-Lipschitz in `|.|_1`, and Lemma 2 holds with `F` in place of `G` for all `K, s, p, δ` as there with `F_K(s) > 0`. Call a family `W_L` a **supersolution** if it has the same regularity, `W_{L'}(s restricted) <= W_L(s)` for open `L'` inside `L`, and the good question in the proof of Theorem 1 exists whenever `W_L` satisfies the inequality there.

**Theorem 3.** For every subsolution `F`, supersolution `W`, open state `r` with live set `L`, and `δ > h`

    (F_L(r) - MΛ(U + Λδ)) / (1 + h/δ)  <=  D(r)  <=  W_L(r)/(1 - h/δ) + M C Λ δ,

with the constant `Λ` of the family used. `G` is both a subsolution and a supersolution with `Λ = C`. So among homogeneous families it is the largest subsolution and the smallest supersolution, and it is the only homogeneous family that is both.

*Proof.* The proofs of Theorems 1 and 2 use only the listed properties, with `p_y <= Λ`. In Theorem 2, `K = Z` with `v > 0` does not occur, because `F_K(0) = 0` for every open `K`: otherwise take a smallest open `K` with `F_K(0) > 0`, and `s = 0`, `Z = K`. Case 2 would give every question a reply that lowers nobody in `K`, against the assumption, and case 1 would give a smaller such set. For homogeneous families divide by `k` at `kr` with `δ = sqrt(k)`; equality or inequality at integer states extends to rational and then real points by homogeneity and continuity. Points with `s_y = 0` follow by continuity from points with all `s_y > 0`. ∎

So a proposed formula for a rate can be proved by the two touching conditions, together with monotonicity and the Lipschitz bound, with no game value computed. The conditions are local: for a Lipschitz family a quadratic bound near `s` becomes a global one after `δ` is made smaller, and the conclusions do not mention `δ`. The new part is at zero residuals: either some of these hypotheses can be dropped together without loss, or every question has a good reply that spares all of them.

## Relation to the stationary game

If the adversary must repeat its reply to a repeated question, the weighted rate is the value `F(r)` of a family of linear programs (`20261224_WEIGHTED_STATIONARY_ELIMINATION.md`). That note left the existence of a weighted rate for changing replies open; Theorem 1 supplies it. As a changing adversary can also repeat its replies, `F(r) <= ϱ(r)`.

## What stays open

- `D(r) = ϱ(r) + O(1)`: open when this note was written, now **PROVED** in `20261228_BOUNDED_RATE_ERROR.md`. In exact tables for 1,100 random games (two to four hypotheses, hits up to 3, unit costs) `2D(r) - D(2r)` stayed between -2 and 2. Its extremes over the states with all `r_y <= S` still changed when `S` was raised from its smallest value (4, 5 or 7) in 22 games, all with hits above 1. This is a finite search and proves nothing. Heuristically, a growing error would need a kink or curvature of `ϱ` that one player can use again and again.
- **OPEN:** whether `ϱ` is always piecewise linear.
- The rate itself: no formula is given here.

## Replay

- `python3 scripts/cuberev-observation/two_sided_rate/audit.py` (under three minutes, standard library; first four lines of `receipt.txt`). Lemma 1 on 87,120 pairs from 300 random weighted games. The adversary of Theorem 2 on 60 identification games with yes/no questions and 8,532 states, for the subsolution "sum of the three largest residuals" (the replies do not depend on `δ`; the bound was taken at its best `δ` of six): the reply of case 2 always existed and the forced cost respected the bound; without protection the adversary found no reply or forced less at 7,524 states. So the adversary was run only with unit costs, 0/1 hits and one explicit subsolution, and the strategy of Theorem 1 was not run here.
- The same script recomputes two results of the GPT notes of the same day with separate code: the integer-cover bounds for weighted stationary games on 150 random games, and for binary unit words with unequal residuals the changing cost and the bounds on the stationary cost at 21,078 states. All agree.
- `g++ -std=c++17 -O3 scripts/cuberev-observation/two_sided_rate/scale_defects.cpp -o sd`, then `sd` with `3 128 300 1 1`, `3 128 300 3 2`, `4 40 100 1 3`, `4 40 100 2 5`, `2 1000 300 3 4` (about five minutes; last five lines of the receipt).
- `lake build WeightedElimination` in `formal/030`. Axioms `propext`, `Classical.choice`, `Quot.sound`; no Mathlib, `sorry` or `native_decide`. With `d + C` replaced by `d`, `1 <= r y` by `0 <= r y`, or `r y + 1` by `r y + 2` in the statement of `raise_one`, the proof is rejected (done by hand, no script).

Another AI agent of the same model family looked for counterexamples with its own code before reading the proofs, then checked each step. It found no counterexample and no fatal gap. Its corrections are included: one false sentence in the proof of Theorem 3, the missing monotonicity of `w`, and the scope of the Lean statement. With `G` approximated from large tables it also tested the one-step inequality of `w` at 27,000 states and of `v` at 15,754 states of weighted games without a violation, while versions without the protection or the drop step failed; that code is not in the repository. It read the Lean statement but did not build it. This is not an independent human review.
