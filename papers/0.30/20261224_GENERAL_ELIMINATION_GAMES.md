# The Rate of an Elimination Game with Arbitrary Costs

CUBE-REV 0.30 · 2026-12-24 · CR-ERROR-BELIEF

Status: Theorems 1, 2 and 4 are **PROVED** (written proofs, no human review). Lemma 1 and the counterexample of Theorem 3 are **FORMALLY VERIFIED** in Lean 4.34.1. A first literature check (see Prior work) found no statement of Theorems 1 to 3 in this generality; it was not exhaustive, so no novelty is claimed.

## Game

There are `M` hypotheses `y`, a function `f` on them and finitely many questions `q`, each with finitely many replies `a`. Each reply has a set `u_{q,a}` of hypotheses for which it is wrong; we also write `u` for its 0/1 vector. In `r - u`, entries below zero are set to zero. Nothing else is assumed. A hypothesis may have several correct replies to a question, or none, and a reply may be wrong for nobody. A state `r` gives every hypothesis a residual; `y` is live while `r_y >= 1` and loses 1 with every reply in whose set it lies. The game is over when the live hypotheses have at most one value of `f`; a set of hypotheses with two values is called open. `D(r)` is the worst-case number of questions.

**Assumption.** For every open set `L` there is a question whose every reply is wrong for some member of `L`. Then `D(r)` is finite.

The model of the earlier notes is the case in which the sets `u_{q,a}`, over the replies to one question, are the complements of the blocks of a partition. The general form covers ambiguous observations, where several replies are consistent with one truth.

## Lemma 1

**Lemma 1.** If `y` is live in `r`, then `D(r + e_y) <= D(r) + 1`.

*Proof.* The proof of Lemma 1 in `20261224_LIE_RATE_SQUARE_ROOT_BOUND.md` with one change. Induct on `D(r)`. Ask an optimal question `q` of `r` at `r + e_y`, with reply `a`. If `y` stays live in `r - u_a`, use induction. Otherwise `r_y = 1`, `y` lies in `u_a`, and the new state is `r - u_a + e_y`. Ask `q` again, with reply `b`. If `y` is not in `u_b`, the state `r - u_a - u_b + e_y` is at most `r - u_b`. If `y` is in `u_b`, then `y` is excluded and the state is at most `r - u_a`. Either way at most `D(r) - 1` further questions are needed. ∎

Lean: `raise_one` in `formal/030/EliminationGame.lean`, for arbitrary types.

## Theorem 1: the rate exists, with a square root upper error

**Theorem 1.** For every open state `r` the limit `ϱ(r) = lim D(kr)/k` exists, and for every real `δ > M/2`

    D(r) <= ϱ(r)/(1 - M/(2δ)) + Mδ,      hence      D(r) <= ϱ(r) + 2M sqrt(ϱ(r)) + M^2.

For an open set `L` and a real vector `s >= 0` on `L` let `n_K(s) = floor(Ks) + 1` on `L` (zero outside), and

    G_L(s) = liminf of D(n_K(s))/K as the real number K grows.

**Properties.** `G_L` is defined on the whole closed orthant; where `s_y = 0` it still treats `y` as live. `G_L` is finite, nondecreasing, homogeneous of degree 1 because `n_K(λs) = n_{λK}(s)`, and 1-Lipschitz in the sum norm by Lemma 1 and monotonicity. For an open `L'` inside `L`, `G_{L'}(s restricted) <= G_L(s)`.

**Lemma 2.** Let `s >= 0`, `p` and `δ > 0` satisfy `G_L(s') >= G_L(s) + <p, s' - s> - |s' - s|^2/(2δ)` for all `s' >= 0`. Then some question `q` has, for every reply `a`, either `<p, u_{q,a}> >= 1` or a member `y` of `u_{q,a}` in `L` with `s_y = 0`.

*Proof.* Otherwise every `q` has a reply `a(q)` that hits no `y` with `s_y = 0` and has `<p, u_{q,a(q)}> <= 1 - η`, with one `η > 0`. Take `K_j` growing with `D(n_{K_j}(s))/K_j -> G_L(s)`, a `c > 0` below every positive `s_y`, and `t = floor(c K_j)`. From `n = n_{K_j}(s)` let an optimal strategy play, and reply `a(q)` to its first `t` questions. No hypothesis of `L` dies, so the game is not over, and `D(n) >= t + D(n')` for the state `n'` reached. Let `K_j h_j` be the sum of the `t` vectors `u`. It is integral, so `n' = n_{K_j}(s - h_j)` exactly, and `0 <= h_j <= c`. Pass to a subsequence with `h_j -> h`. By Lemma 1, `D(n') >= D(n_{K_j}(s - h)) - K_j |h_j - h|_1 - M`, and `D(n_{K_j}(s - h)) >= K_j (G_L(s - h) - o(1))` because `G_L` is a lower limit. Dividing by `K_j`,

    G_L(s) >= c + G_L(s - h) >= c + G_L(s) - <p, h> - |h|^2/(2δ).

Here `<p, h> <= (1 - η) c` and `|h|^2 <= M c^2`. So `0 >= η c - M c^2/(2δ)`, which is false for small `c`. ∎

*Proof of Theorem 1.* Lemma 2 is all that the potential strategy of `20261224_LIE_RATE_SQUARE_ROOT_BOUND.md` uses, besides the properties above. That gives `D(r) <= G_L(r)/(1 - M/(2δ)) + Mδ` for the live set `L` of `r` (Theorem 2 below repeats the argument). Apply it at `kr` with `δ = sqrt(k)`: `limsup D(kr)/k <= G_L(r)`. On the other side, `G_L(r)` is a lower limit over real `K` of `D(floor(Kr) + 1)/K`, hence at most the lower limit over integers `k` of `D(kr + 1)/k`, and `D(kr + 1) <= D(kr) + M`. So `G_L(r) <= liminf D(kr)/k`. The limit exists and equals `G_L(r)`. The second bound follows as in the earlier note. ∎

The earlier existence proof used the scaling inequality `D(mr) + 1 <= m(D(r) + 1)`. Theorem 3 shows that it is not available here.

## Theorem 2: certificates for upper bounds

Call a family `W_L`, one function on `R_{>=0}^L` for every open `L`, a **supersolution** if

1. every `W_L` is nonnegative, nondecreasing and `Λ`-Lipschitz in the sum norm;
2. `W_{L'}(s restricted) <= W_L(s)` for open `L'` inside `L`;
3. whenever `W_L(s') >= W_L(s) + <p, s' - s> - |s' - s|^2/(2δ)` for all `s' >= 0`, the conclusion of Lemma 2 holds for `s` and `p`.

**Theorem 2.** For every supersolution `W`, open state `r` with live set `L` and `δ > M/2`, `D(r) <= W_L(r)/(1 - M/(2δ)) + MΛδ`. Hence `ϱ(r) <= liminf W_L(kr)/k`. The family `G = ϱ` is a supersolution with `Λ = 1`. So `G` is the smallest homogeneous supersolution.

*Proof.* Let `w_L(r) = min over s >= 0 of W_L(s) + |r - s|^2/(2δ)`. It is nonnegative, at most `W_L(r)` and nondecreasing in `r`. Let `s` attain it and `p = (r - s)/δ`. Expanding the square gives the inequality of condition 3, and raising `s_y` shows `p_y <= Λ`. So some `q` satisfies the conclusion of Lemma 2; ask it. If the reply has `<p, u> >= 1`, then `w_L(r - u) <= W_L(s) + |r - u - s|^2/(2δ) <= w_L(r) - (1 - M/(2δ))`. Otherwise it hits a `y` with `s_y = 0`, so `r_y = δ p_y <= Λδ`; this `y` loses 1 and `w_L` does not grow. When hypotheses die, `w` does not grow by condition 2. The first case occurs at most `W_L(r)/(1 - M/(2δ))` times and the second at most `Λδ` times for each `y`. That `G` is a supersolution is Lemma 2 with the properties of `G`. A homogeneous supersolution `W` has `G <= W` at integer states by the first claim, hence at rational points by homogeneity and everywhere by continuity. ∎

So an upper bound on the rate is proved by exhibiting one function and checking a local condition. No game value has to be computed, but condition 3 has to be checked against all `s'`. The identification potential of `20261223_RESTRICTED_LIAR_RATE.md` is the case where `W_L` is the maximum of `<x, s>` over a fixed set of weights. **OPEN:** find supersolutions that are not of this form for the seven- and nine-word states of `20261224_LIE_SCALING_AND_THIRD_PHASE.md`. Lower certificates are Theorem 4.

## Theorem 3: the scaling inequality fails

Take `M = 4`, `f = (0, 1, 0, 0)` and three questions with two replies each, with sets

    {1,2} or {0,2};      {0,2,3} or {1};      {3} or {3}.

**Theorem 3.** At `r = (1, 3, 2, 1)`, `D(r) = 3` and `D(2r) = 8`. So `D(2r) > 2 (D(r) + 1) - 1`.

Lean: `scaling_fails` in `formal/030/EliminationGame.lean`, by evaluating the game in the kernel (`decide`, no `native_decide`); axioms `propext`, `Quot.sound`.

So `D(mr) + 1 <= m (D(r) + 1)` needs some assumption on the replies. It is proved when every truth has exactly one correct reply. At least one correct reply is not enough: with `f = (0,1,0,1)`, reply sets `{0,1,2,3}, {1,2,3}, {0}`; `{3}, {0,2}`; `{1}, {2}, {2,3}`; `{0,1,3}, {}`, and `r = (2,3,2,2)`, one has `D(r) = 7` and `D(2r) = 16` (computed). In the computations `D(kr) = 5k - 2` for `k <= 16`, so the rate is presumably 5 and `D(r) = ϱ(r) - 2`; that is a **CONJECTURE**. **OPEN:** is there a constant `c_M` with `D(r) >= ϱ(r) - c_M` in every game? A lower bound with a square root error is proved in `20261224_TWO_SIDED_RATE_THEOREM.md`; the constant exists by `20261228_BOUNDED_RATE_ERROR.md`.

## Theorem 4: certificates for lower bounds

Fix one open set `L`. For a live set inside `L`, hypotheses outside it have residual 0. Let `V_K`, for open `K` inside `L`, be nonnegative, nondecreasing, `Λ`-Lipschitz functions of the residuals on `K` (sum norm) with `V_K(0) = 0`. Write `|s|` for the sum of the entries. Fix `θ > 0`, `κ >= 0` and `δ > 0`, and suppose:

> Whenever `K` is open, all `s_y > 0`, and `V_K(s') <= V_K(s) + <p, s' - s> + |s' - s|^2/(2δ)` for all `s' >= 0`, every question `q` has a reply `a` with `<p, u_{q,a}> <= 1` such that, for every set `Z` of members `y` of `u_{q,a}` in `K` with `s_y <= θ|s|`: either `K - Z` is open and `V_{K-Z}(s restricted) >= V_K(s) - κ (sum of s_y over Z)`, or `K - Z` is not open and `V_K(s) <= κ (sum of s_y over Z)`.

**Theorem 4.** For every open state `r` with live set `L`,

    D(r) >= (V_L(r) - Λ(1 + Λδ)/θ - M(Λ + κ)(1 + Λδ)) / (1 + M/(2δ)).

Hence `ϱ(r) >= V_L(r)` if `V_L` is homogeneous of degree 1 and the condition holds for one `δ`: it then holds for every larger `δ`, as its premise only gets stronger.

*Proof.* The adversary uses `v_K(r) = max over s >= 0 of V_K(s) - |r - s|^2/(2δ)`, which is at least `V_K(r)`. Let `s` attain it at the current state `r` with live set `K`. Because `V_K` is monotone, `s >= r`; because it is `Λ`-Lipschitz, `p = (s - r)/δ` has `0 <= p_y <= Λ`. So all `s_y >= 1`, and expanding the square gives the inequality of the condition. Stop as soon as `θ|r| < 1 + Λδ`. Until then, answer with the reply of the condition. A `y` in `K` dies only if `r_y = 1` and `y` is in the set of the reply, and then `s_y <= 1 + Λδ <= θ|r| <= θ|s|`. So the set `Z` of those who die is covered by the condition. If `K - Z` is not open, this question ends the game, it still counts, and `v_K(r) <= V_K(s) <= κ(1 + Λδ)|Z|`. Otherwise

    v_{K-Z}(r - u) >= V_{K-Z}(s restricted) - |r - u - s|^2/(2δ) >= v_K(r) - 1 - M/(2δ) - κ (1 + Λδ) |Z|.

So each question that leaves the game open lowers `v` by at most `1 + M/(2δ)`, plus at most `κ(1 + Λδ)` for each hypothesis that dies, at most `M` in all. In the first case the count of these terms still covers the last question. If the process stops because `θ|r|` is small, `v <= V_K(s) <= Λ|s| <= Λ(|r| + MΛδ)`. Compare with `v_L(r) >= V_L(r)` at the start. ∎

The condition is the mirror image of condition 3 of Theorem 2, with one addition: a hypothesis with a small residual must either be protected by the reply or be of no weight in `V`.

**Example: identification with any yes/no questions.** Let the hypotheses have different values, let every question have two replies with complementary sets, and let `V_K(s)` be the sum of the three largest entries (of all, if `|K| <= 3`). Then `Λ = κ = 1` and `θ < 1/(2M)` work. `V_K` is convex, so the inequality of the condition forces `V_K` to be differentiable at `s` with `p` the indicator of one largest triple `T`. One of the two replies is wrong for at most one member of `T`, which gives `<p, u> <= 1`; removing hypotheses `Z` of that side leaves at least two hypotheses, and lowers the sum by at most the sum over `Z`. If `|K| = 2` and the question separates the two, both replies have `<p, u> = 1`, and one of them is not wrong for the member with the small residual, of which there is at most one as `θ < 1/2`; if it does not separate them, take the reply wrong for neither. Hence, for every such set of questions that separates the hypotheses and every open state,

    ϱ(r) >= the sum of the three largest residuals.

This potential is Spencer and Winkler's (see Prior work), stated there for at least five hypotheses. With equal residuals and all yes/no questions it gives the rate 3. The theorem says that the same kind of argument works for any monotone Lipschitz function satisfying the local condition.

The second alternative in the condition matters. Without it no function at all qualifies in many games: with `f = (0, 1)`, a question with reply sets `{0}`, `{1}` and one with reply sets `{0,1}`, `{0,1}`, one has `D(r) = min(r_0, r_1)`, and at a state with `r_0` much smaller than `r_1` the second question kills the first hypothesis whatever is replied. With it, `V = min(s_0, s_1)` qualifies.

**OPEN:** whether `ϱ` itself satisfies a condition of this form, so that `ϱ` is both the smallest supersolution and the largest function certified in this way. At points with all `s_y > 0` the first part, `<p, u> <= 1`, holds for `ϱ` by the mirror of Lemma 2: if every reply of `q` had `<p, u> > 1`, asking `q` about `cK` times would contradict the quadratic bound. What is missing is the behaviour where a residual tends to 0. `20261224_TWO_SIDED_RATE_THEOREM.md` settles the question for a different boundary condition: there `ϱ` is the smallest supersolution and the largest subsolution.

## Prior work

One case of the rate is classical. Take `f` the identity and every yes/no question, so that `D(E+1, ..., E+1)` is the number of questions needed against `E` changing lies. Spencer and Winkler, "Three thresholds for a liar" (read in the 1991 author manuscript), Version B: with at most `rq` lies among `q` questions and `n >= 5`, the questioner wins for `r < 1/3` once `q` is large enough and cannot win for `r >= 1/3`. Hence the rate at the uniform state is 3. The same threshold for three or more messages goes back to Berlekamp's 1964 thesis (read only as restated in Gupta, Guruswami and Zhang, arXiv 2212.05673, introduction and Appendix A.2). Their impossibility proof for `n >= 5` uses the potential `x_1 + x_2 + min(x_3, E+1)` of the three smallest lie counts, which grows by at most 1 per question: an explicit lower certificate, recovered for the rate as the example of Theorem 4.

Other neighbours:

- Dumitriu and Spencer, "The liar game over an arbitrary channel" (author manuscript): arbitrary lie types, but a fixed number of lies and a growing number of hypotheses, the opposite limit.
- Ahlswede, Cicalese and Deppe, "Searching with lies under error cost constraints": weighted lies under a total cost; the asymptotics are again in the number of questions with a fixed budget (seen only as a fetched summary).
- Abernethy and Warmuth, "Repeated games against budgeted adversaries" (NeurIPS 2010): the player mixes and pays an expected loss; for diagonal losses the value is the expected length of a random walk (fetched summary only). It is a different game.
- Kobzar, Kohn and Wang, arXiv 1911.01641 (abstract, introduction and set-up read): sub- and supersolutions of a PDE serve as potentials for the two players of prediction with expert advice. The method of Theorem 2, a supersolution used as a strategy, is therefore a known kind of argument.

Not checked: the general convergence theory of discrete schemes for first-order equations and differential games, which may give Theorems 1 and 2 as special cases, and the literature on multi-dimensional energy games.

## Replay

- `python3 scripts/cuberev-observation/elimination_games/audit.py` (under a minute, output in `receipt.txt`): 400 random games, 115,524 pairs for Lemma 1 with largest increase 1; 112,455 tests of the scaling inequality with 45 violations; the counterexample for `k <= 16`; 300 identification games, 279,200 states for the example of Theorem 4, smallest `D(r)` minus the three largest residuals `-1`.
- `lake build EliminationGame` in `formal/030` (under a minute). Two altered statements (`D(2r) > 8`, and Lemma 1 with `+ 0`) are rejected.

Another AI agent of the same model family attacked the statements with its own code and checked each step. It found no counterexample and no fatal gap, supplied the example with at least one correct reply, and its corrections are included. It did not build the Lean file. This is not an independent human review.

The audit does not test Theorems 1 and 2, and for Theorem 4 only the example.

A third agent of the same model family attacked Theorem 4. It found no counterexample and a correct proof, but showed that the condition as first written, without the second alternative, was satisfiable in too few games, and that one sentence of the example was false; both are corrected here. It tested the adversary's step of the example at 652,980 states and linear functions on random games. It did not check the literature. This is not an independent human review.
