# The Cost of Lies Is the Rate up to a Square Root

CUBE-REV 0.30 · 2026-12-24 · CR-ERROR-BELIEF

Status: Theorem 1 and Lemmas 2 and 3 are **PROVED** (written proofs, no human review). Lemma 1 is also **FORMALLY VERIFIED** in Lean 4.34.1. The bound `D(kr) <= ϱ(r)k + O(1)` was open here and is proved in `20261228_BOUNDED_RATE_ERROR.md`. Smoothing a value function by an infimal convolution is a standard device. For identification with every yes/no question the rate 3 is classical (see Prior work in `20261224_GENERAL_ELIMINATION_GAMES.md`); the first literature check found no statement of the general bound, and it was not exhaustive.

## Result

The model is that of `20261224_LIE_SCALING_AND_THIRD_PHASE.md`: finitely many hypotheses `y`, a function `f` on them, finitely many repeatable questions, adaptive strategies, adversarial wrong replies that may change. A state `r` gives every hypothesis a residual; `y` is live while `r_y >= 1`. `D(r)` is the worst-case number of further questions. That note proves that `ϱ(r) = lim D(kr)/k` exists and `D(r) >= ϱ(r) - 1`. It left the other side open.

**Theorem 1.** Let `M` be the number of hypotheses. For every open state `r` and every real `δ > M/2`,

    D(r) <= ϱ(r) / (1 - M/(2δ)) + Mδ,      hence      ϱ(r) - 1 <= D(r) <= ϱ(r) + 2M sqrt(ϱ(r)) + M^2.

In particular `D_E(f) = ϱ(E+1) + O(sqrt(E+1))` for every nonconstant function, partial or total, and every finite family of questions that separates its values. The constants are explicit, so the rate can be computed to any accuracy from finitely many exact game values, although no formula for it is known.

The strategy of the proof asks a question that lowers a smoothed rate function, or else a residual that is already at most `δ`. Its question depends only on the current residuals, but finding it needs the rate function `ϱ`, for which no formula is known in general.

## Lemma 1: one more residual costs at most one question

**Lemma 1.** If `y` is live in `r`, then `D(r + e_y) <= D(r) + 1`.

*Proof.* Induction on `D(r)`. If `r` is closed, so is `r + e_y`, because the same hypotheses are live. Otherwise let `q` be an optimal question at `r`, and ask it at `r + e_y`. Let the reply be `a`, and `r_a` the state after `a` in the game from `r`. If `y` is live in `r_a`, the new state is `r_a + e_y` and the claim follows by induction. If not, then `r_y = 1`, the reply `a` is wrong for `y`, and the new state is `r_a` together with `y` at residual 1. Ask `q` again. If the reply is the true answer `b` of `y`, the state is at most `r_b`. If it is anything else, `y` is excluded and the state is at most `r_a`. Both need at most `D(r) - 1` more questions, so the total is at most `D(r) + 1`. ∎

The hypothesis must be live. A dead hypothesis that comes back can cost arbitrarily many questions.

Lean: `raise_one` in `formal/030/LieScaling.lean`, for arbitrary types; axioms `propext`, `Classical.choice`, `Quot.sound`; no Mathlib, `sorry` or `native_decide`. Dropping "live", or replacing `+ 1` by `+ 0`, makes the proof fail. Checked with the pinned Lean 4.34.1 at commit `119a694` (`lake build` in `formal/030`, `leanchecker`).

## The rate as a function of real states

Fix a set `L` of hypotheses with at least two values of `f` and let `s` be a real vector on `L` with `s >= 0`. Let `n_K(s) = floor(Ks) + 1` on `L`, with everything outside `L` dead. So all of `L` is live, also where `s_y = 0`. Put `G_L(s) = lim_K D(n_K(s))/K`.

**Lemma 2.** The limit exists. `G_L` is nondecreasing, homogeneous of degree 1, and `|G_L(s) - G_L(s')| <= sum |s_y - s'_y|`. If `L` is the set of live hypotheses of `r`, then `G_L(r) = ϱ(r)`. If `L'` is a subset of `L` with at least two values, `G_{L'}(s restricted to L') <= G_L(s)`.

*Proof.* Let `s` be rational with denominator `n0`, `p = n0 s`, and `β_m = D(mp + 1) + 1`. Since `jmp + 1 <= j(mp + 1)`, the scaling theorem gives `β_{jm} <= j β_m`, and `β` is nondecreasing, so `β_m/m` converges. Other `K` lie between neighbouring multiples of `n0`. By Lemma 1 and monotonicity, `D(n_K(s))` and `D(n_K(s'))` differ by at most `K sum|s_y - s'_y| + |L|`. This gives the Lipschitz bound and the limit for real `s`. `D(kr) <= D(kr + 1) <= D(kr) + |L|` gives `G_L(r) = ϱ(r)`. For homogeneity, `n_K(λs) = n_{λK}(s)`, and `n_K(s)` is monotone in real `K`, so the limit along real `K` is the same. The rest is monotonicity of `D`. ∎

## Lemma 3: a good question exists wherever the rate is touched from below

For a reply `a` to `q` let `u_{q,a}` be the 0/1 vector on `L` of the hypotheses for which `a` is wrong.

**Lemma 3.** Let `s >= 0` and `p` be vectors on `L` and `δ > 0`, with

    G_L(s') >= G_L(s) + <p, s' - s> - |s' - s|^2/(2δ)   for all s' >= 0.

Then there is a question `q` such that for every reply `a`: `<p, u_{q,a}> >= 1`, or `u_{q,a}` contains some `y` with `s_y = 0`.

*Proof.* Otherwise every `q` has a reply `a(q)` that is right for all `y` with `s_y = 0`, and `<p, u_{q,a(q)}> <= 1 - η` with one `η > 0` for all of the finitely many questions. Let `c > 0` be smaller than every positive `s_y`. From `n = n_K(s)` the adversary replies `a(q)` for `t = floor(cK)` questions. No hypothesis of `L` dies, so the strategy cannot stop. Let `h` be `1/K` times the sum of the vectors `u`. Then `s - h >= 0`, `|h|^2 <= M(t/K)^2`, and the state reached, `n'`, is at least `K(s - h)`. Its live set is `L`, so `D(n') >= ϱ(n') - 1 = G_L(n') - 1 >= K G_L(s - h) - 1`, and

    D(n) >= t + K G_L(s - h) - 1 >= t + K G_L(s) - (1 - η)t - M t^2/(2δK) - 1.

Divide by `K` and let `K` grow: `0 >= ηc - Mc^2/(2δ)`. This is false for small `c`. ∎

## Proof of Theorem 1

For an open set `L` of hypotheses and any `r >= 0` on `L` let

    w_L(r) = min over s >= 0 on L of  G_L(s) + |r - s|^2/(2δ).

The minimum exists, `0 <= w_L(r) <= G_L(r)`, which is `ϱ(r)` if `L` is the live set of `r`, and `w_L` is nondecreasing: for `0 <= r' <= r` replace a minimizer `s` for `r` by `s' = max(s - (r - r'), 0) <= s`, which has `|r'_y - s'_y| <= |r_y - s_y|`.

Let `r` be a state with live set `L`, `s` a minimizer at `r`, and `p = (r - s)/δ`. Expanding the square shows that `s, p` satisfy the hypothesis of Lemma 3. Also `p_y <= 1`, since `G_L` grows by at most `ε` when `s_y` grows by `ε`. So `s_y = 0` implies `r_y <= δ`.

*The strategy asks the question `q` of Lemma 3.* Let `u` be the vector of the reply.

- If `<p, u> >= 1`, then `w_L(r - u) <= G_L(s) + |r - u - s|^2/(2δ) = w_L(r) - <p, u> + |u|^2/(2δ) <= w_L(r) - (1 - M/(2δ))`.
- Otherwise `u` contains some `y` with `s_y = 0`, so with `1 <= r_y <= δ`. This `y` loses 1, and `w_L` does not grow. For each `y` this happens at most `δ` times.

If hypotheses die, `L` shrinks to `L'`. If `L'` still has two values, `w_{L'} <= w_L` at the new state, by the last part of Lemma 2 and because terms of the square are dropped. Otherwise the game is over. Since `w >= 0`, the first case occurs at most `ϱ(r)/(1 - M/(2δ))` times and the second at most `Mδ` times. This is the first bound.

For `δ >= M` we have `1/(1 - M/(2δ)) <= 1 + M/δ`, because `1/(1-x) <= 1 + 2x` for `0 <= x <= 1/2`. Take `δ = max(M, sqrt(ϱ(r)))`. If `ϱ(r) >= M^2` the bound is `ϱ + 2M sqrt(ϱ)`. If `ϱ(r) < M^2` it is `2ϱ + M^2 <= ϱ + M sqrt(ϱ) + M^2`. ∎

## What this settles and what it does not

- The error term of the rate law is `O(sqrt(E))` for every partial function. Before, only the existence of the rate and the lower side were known. For identification and total functions the error is `O(1)` by the companion notes.
- No growth of the difference was seen in the computed ranges, so the square root may be an artefact of the smoothing. It is: `O(1)` is proved in `20261228_BOUNDED_RATE_ERROR.md`.
- The theorem does not identify the rate. Whether `ϱ = R+` or `R*` at the uniform start is still **OPEN**. A refutation can now also be read from one finite value: `D_E > R+(E+1) + 2M sqrt(R+(E+1)) + M^2` would refute it. This is far outside the ranges computed so far.

## Remark: stationary wrong replies

If a wrong reply never changes when the question is repeated, and every wrong reading costs 1, scaling is immediate and has no additive constant. Let `S(r)` be the cost, with nothing asked before. **PROVED:** `S(mr) <= m S(r)`: ask every question of a strategy for `r` exactly `m` times. The `m` replies agree, so the state is `m` times the state in the game from `r`. `S` is nondecreasing in the residuals, as a strategy for the larger state also works for the smaller. Hence `σ(r) = lim S(kr)/k = inf S(kr)/k` exists and `S(kr) >= σ(r)k`. If `S_E` equals a proved lower bound `L(E+1)` for one `E`, then `L` is the stationary rate.

## Replay

`python3 scripts/cuberev-observation/lie_rate_bound/audit.py pot` (under a minute; output in `receipt.txt`; the part `pot` needs numpy and scipy).

- `lip`: 916,640 pairs `(r, y)` with `y` live, from exact tables for 260 random functions. The largest increase is 1. Control: for dead `y` the increase reaches 10.
- `sta`: 4,800 exact stationary games, no violation of `S(mr) <= m S(r)`.
- `pot`: identification of 3 and 4 hypotheses with all binary questions, where `ϱ` is known at every state. The strategy of the proof was run in floating point against every reply. A question as in Lemma 3 was found at all 6,730 states. From residuals 12 the strategy uses 35 questions in both cases, which is the exact optimum there; from residuals 4 with 4 hypotheses it uses 12 and the optimum is 11.

Another AI agent of the same model family looked for counterexamples before reading the proofs, with its own code (14,155,290 pairs for Lemma 1, the strategy in exact fractions at 33,548 state visits), and then checked each step. It found no counterexample and no fatal gap; the four small gaps and the wording it pointed out are repaired here. It did not check the Lean file. This is not an independent human review.

`lip` and `pot` do not test how large the error term is for functions without a known formula.

## Next

1. `O(1)` instead of the square root (done: `20261228_BOUNDED_RATE_ERROR.md`).
2. The value of the rate at the uniform start.
