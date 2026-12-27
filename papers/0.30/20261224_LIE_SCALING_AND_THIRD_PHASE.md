# Scaling the Number of Lies, and an Adversary with Three Phases

CUBE-REV 0.30 · 2026-12-24 · CR-ERROR-BELIEF

Status: Theorems 1 to 3 are **PROVED** (written proofs, no human review). Theorem 1 is also **FORMALLY VERIFIED** in Lean (see Lean); Theorems 2 and 3 have no Lean proof. The state form of the corrected conjecture in `20261224_PARTIAL_FUNCTION_RATE.md` is **REFUTED** by Theorem 3, whose finite part is checked in exact fractions. Tables are **COMPUTATIONALLY VERIFIED** for the listed ranges. Novelty of Theorems 1 to 3 has not been established; for classical neighbours see Prior work in `20261224_GENERAL_ELIMINATION_GAMES.md`. Proposition 4 sharpens the lower bounds of Theorem 3 with exact rational dual certificates (`phase_length_sweep.py`, refined in `phase_length_refine.py`); no human review.

## Setting

As in `20261224_PARTIAL_FUNCTION_RATE.md`: finitely many hypotheses `y`, a function `f` on them, finitely many questions `q` with true answers `q(y)`. Questions are chosen adaptively and may be repeated. Wrong answers are adversarial and may change between repetitions. A state is a vector `r` of residuals: `y` is live while `r_y >= 1` and loses 1 with every answer that is wrong for it. The game ends when the live hypotheses have at most one value of `f`; before that the state is called open. Hypotheses with different values are separated by some question. `D(r)` is the worst-case number of further questions, so `D_E(f) = D(E+1, ..., E+1)`. Residuals are cut off at 0, and `D` is nondecreasing in every residual.

## Theorem 1: scaling

**Theorem 1.** For every open state `r` and every `m >= 1`, `D(mr) + 1 <= m (D(r) + 1)`.

For `r = (1,...,1)` this is the generic bound `D_E <= (D_0+1)(E+1) - 1` of repeating every question. The point is that it holds from every state, with the same constant.

**Lemma.** (a) If `r-1` (one less for every live hypothesis) is open, then `D(r) >= D(r-1) + 2`. (b) If `y, z` are live with different values, then `D(r) >= r_y + r_z - 1`.

*Proof.* (b) Any answer lowers `r_y + r_z` by at most 1 if chosen as follows: answer `q(y)` while `r_z >= 2`, and `q(z)` otherwise. Both stay live until `r_y = r_z = 1`, which takes at least `r_y + r_z - 2` questions, and one more is needed. (a) Play an optimal adversary for `r-1`. Before its question number `D(r-1)` that game is still open, so in the game from `r` two hypotheses with different values have residual at least 2. By (b) at least 3 more questions are needed, and `D(r) >= D(r-1) - 1 + 3`. ∎

*Proof of the theorem.* An optimal question at `r` separates two live hypotheses, since otherwise the adversary could make it useless. Write `Δ(r) = D(r) + 1`. We show, by induction on `D(r)`: if `0 <= w < m`, `r` is open, and `ρ` is an open state with `ρ <= m r - w` for every hypothesis live in `ρ`, then

    D(ρ) <= m Δ(r) - 2w - 1.

The theorem is the case `w = 0`. Let `q` be an optimal first question at `r`. From `ρ`, ask `q` again and again. After `s` answers, let `c_a` be the number of answers `a`, and `λ_a = w + s - c_a`. A hypothesis of type `a` (that is, `q(y) = a`) has residual at most `m r_y - λ_a`. Stop when the state is no longer open, or when some answer leads every other answer by `m`.

*While the state is open and no answer leads by `m`:* `s + 2w <= mΔ(r) - 2`. Take live `y, z` with different values.

- Different types `a, b`. Then `m r_y > λ_a`, so `r_y >= floor(λ_a/m) + 1`, and the same for `z`. By (b), `Δ(r) >= floor(λ_a/m) + floor(λ_b/m) + 2`, so `λ_a + λ_b <= m(Δ(r)-2) + 2(m-1)`. Also `λ_a + λ_b = 2w + 2s - c_a - c_b >= 2w + s`.
- The same type `b`. The question `q` does not lower `y` or `z` when answered `b`, so `D(r) >= 1 + (r_y + r_z - 1)` and `Δ(r) >= 2 floor(λ_b/m) + 3`. Hence `2λ_b <= m(Δ(r)-3) + 2(m-1)`. Since `b` does not lead by `m`, `c_b - (s - c_b) <= m - 1`, so `s + 2w = 2λ_b + 2c_b - s <= mΔ(r) - 3`.

So the process stops. If it stops because the state is closed, the last question was asked in an open state with no lead, and the number of questions is at most `mΔ(r) - 2w - 1`.

Otherwise `a` leads by `m` and the state `ρ'` is open. Let `r_a` be the state after the answer `a` at `r`, and write `λ_a = jm + w'` with `0 <= w' < m`. Hypotheses of another type `b` have `λ_b >= λ_a + m`, so `ρ' <= m(r_a - j) - w'` for all hypotheses, before cutting off at 0. What is dead in `r_a - j` is dead in `ρ'`, so `r_a - j` is open, and so are `r_a, ..., r_a - j + 1`. By (a) and the choice of `q`, `Δ(r_a - j) <= Δ(r_a) - 2j <= Δ(r) - 1 - 2j`. By induction the total number of questions is at most

    s + m(Δ(r) - 1 - 2j) - 2w' - 1 = mΔ(r) + s - m - 2λ_a - 1.

At the first moment of a lead the last answer was `a`, and some other answer has exactly `c_a - m` occurrences, so `2c_a - s <= m`, and `s - m - 2λ_a = 2c_a - s - m - 2w <= -2w`. ∎

**Corollary 1 (the rate exists and is approached from above).** For every open `r` the limit `ϱ(r) = lim D(kr)/k` exists, and

    ϱ(r) = inf over k of (D(kr)+1)/k,      so      D(kr) >= ϱ(r) k - 1 for every k >= 1.

*Proof.* `b_k = D(kr)+1` is nondecreasing and `b_{mk} <= m b_k`. So `b_K <= ceil(K/k) b_k`, and `limsup b_K/K <= b_k/k` for every `k`. ∎

So `D_E >= ϱ(E+1) - 1` holds with the true rate `ϱ` of `f`, not only with the formulas of the companion notes. The `-1` is attained, for example by `D_E = 3E + 2` below.

**Corollary 2 (one game value can prove a rate).** Let `L` be a lower bound for the rate, for example `R*` or `R+`. If `D_E = L(E+1) - 1` for a single `E`, then `L` is the rate, and `D_{E'} = L(E'+1) - 1` whenever `E'+1` is a multiple of `E+1`. Without equality, every value still gives `L <= ϱ <= (D_E+1)/(E+1)`.

Example: the function on `1001, 1111, 0100, 0011, 1010` with values `1, 0, 0, 1, 0` has `R* = 3` and `D_0 = 2`. So `D_E = 3E + 2` for every `E`. The earlier note had this for `E <= 14` only and listed the upper bound as not proved.

**OPEN:** an upper bound `D(kr) <= ϱ(r) k + O(1)`. With `O(sqrt(k))` instead of `O(1)` it is proved in `20261224_LIE_RATE_SQUARE_ROOT_BOUND.md`. Update 2026-12-28: `O(1)` is proved in `20261228_BOUNDED_RATE_ERROR.md`.

### Lean

`formal/030/LieScaling.lean`, for arbitrary types of questions, replies, hypotheses and values, and any state:

- `scaling`: `D(r) <= d` and `m >= 1` give `D(mr) <= m(d+1) - 1`. `scaling_budget` says the same for strategies: depth `d` against `e` changing lies gives depth `m(d+1) - 1` against `m(e+1) - 1` lies.
- `five_words`: for the example above, a strategy of depth `d` against `e` lies exists if and only if `d >= 3e + 2`. It joins `scaling` with `last_rival` of `PartialFunctionLower.lean`, and shows that the constant 1 in Theorem 1 cannot be lowered.

No Mathlib, no `sorry`, no `native_decide`; axioms `propext`, `Classical.choice`, `Quot.sound`. The proof stops repeating `q` when an answer `a` has `2c_a >= s + m`, instead of a lead of `m` over every other answer. The estimates are the same, and the case of a question with a single possible answer needs no separate treatment.

**Check.** Fresh clone of commit `119a694`, pinned Lean 4.34.1 (`5045d005`): `lake build` in `formal/030` completed all 15 jobs, `leanchecker` replayed the 13 modules, and no output mentions `sorryAx`. Five altered versions of the file (a bound smaller by 1, `3e+1`, `3e+3`, a stronger Lemma (a), one changed value) were all rejected.

## Theorem 2: binary letters

Let the hypotheses be a set `X` of words with `n` binary letters, read as vectors of `+1` and `-1`. Let `p_q` be the number of answers `+1` minus the number of answers `-1` to letter `q`, and

    g(p) = second largest, over the values c of f, of max { <p, y> : f(y) = c }.

**Theorem 2.** `D_E(f)` is the least `N` with `u_N(0) <= N - 2(E+1)`, where `u_0 = g` and `u_{k+1}(p) = min over q of max(u_k(p + e_q), u_k(p - e_q))`. So `D_0, ..., D_E` are computed with `O(n N^{n+1})` steps after `g` is known, however many hypotheses there are.

*Proof.* After `N` questions the number of agreements minus disagreements of `y` with the answers is `<p, y>`, so `y` has `(N - <p, y>)/2` errors. It is live iff `<p, y> >= N - 2(E+1) + 2`. All `<p, y>` have the parity of `N`, so at most one value is live iff `g(p) <= N - 2(E+1)`. A finished game stays finished, so stopping early gives nothing new. The recursion is the value of the `N`-question game with final cost `g`. ∎

The same recursion from another point `p` gives the values at states reached from the uniform start. The residual table used before has `(E+2)^|X|` entries. For the nine words below and `E = 7` both methods agree.

## Theorem 3: two phases are not enough

The last-rival bound `D(r) >= V+(r) - 1` lets the adversary follow one word and then one hypothesis. The conjecture was `D(r) = V+(r) + O(1)`.

**Theorem 3.** Let `X9 = 0000, 0011, 0110, 1000, 1001, 1010, 1101, 1110, 1111` with values `1,0,0,1,1,0,1,1,0` and residuals `r = (2,1,1,2,2,1,2,1,1)`. Let `X7 = 0001, 0010, 0011, 0101, 0111, 1100, 1111` with values `1,0,1,1,0,0,1` and residuals `r = (1,2,1,1,1,2,1)`. For every `k >= 1`

    X9:  V+(kr) = 4k,   D(kr) >= 13k/3 - 1,
    X7:  V+(kr) = 4k,   D(kr) >= 17k/4 - 1.

So `D(kr) - V+(kr)` is unbounded, and the state form of the corrected conjecture is **REFUTED**. Both states occur in play from the uniform start: they arise when one letter has been answered the same way `k` times out of a budget of `2k`.

*Proof.* The adversary gives the answers of one word, `1110` for X9 and `0111` for X7, for the first `2k` questions. If letter `q` was asked `k t_q` times, then `t >= 0`, `sum t = 2`, and `y` keeps `k a_y(t)`, or 0 if this is negative, with `a_y(t) = r_y - (sum of t_q over the letters where y differs from the word)`. For every such `t` both values keep a live hypothesis (the script proves this), so the strategy cannot stop during these `2k` questions. From the state reached, use Theorem 2 of the companion note with a second word that depends on `t`. By linear programming duality it is enough to show: for every `t` there is a word `w` such that for every live rival `v`, every plan `z', z'' >= 0` with

    sum_{y_q != w_q} z'_q + [f(y) != f(v)] sum_{y_q != v_q} z''_q >= a_y(t) for all y, with equality for y = v,

has size `sum z' + sum z'' >= G`, where `G = 7/3` for X9 and `9/4` for X7. If this failed at some `t`, there would be a rival `v_w` and a small plan for each word `w`. `three_phase.py` branches over the choices of `v_w` for a few words and refutes every branch by a linear program in `t` and the plans. The programs include the boundary `a_v(t) = 0`, which only makes the claim stronger. The multipliers of every program are checked in exact fractions: 305 branches for X9 and 247 for X7, each with four second words. The total is `2k + Gk - 1`. The values of `V+` are exact rational programs. ∎

For this first word, a first phase of `2k` questions and the last-rival bound afterwards, `G` cannot be raised: numerically the bound is attained at `t = (1/3, 2/3, 1/3, 2/3)` for X9 and `t = (1/2, 3/4, 1/2, 1/4)` for X7. Other first words, other lengths and better continuations are not excluded; the next section takes the first two.

## Proposition 4: another first word and phase length

The proof of Theorem 3 spends `2k` questions on one word. The same argument works for a rational `T > 0` and any first word `w`. The adversary answers `w` for the first `floor(T k)` questions. If letter `q` was asked `c_q` times, `s_q = c_q / k` satisfies `s >= 0`, `sum s <= T`, so `s` extends to a `t` with `sum t = T`, and `a_y(s) >= a_y(t)`. The certificate condition is the one of Theorem 3 with `t` in the simplex `sum t = T`: for every `t` there is a word `w` such that every live rival `v` needs a plan of size `>= G`. Then

    D(kr) >= (T + G) k - 2   for every k >= 1,

and `(T + G) k - 1` when `k T` is an integer.

**Proposition 4.** The following exact certificates hold, with both values kept alive during phase 1 for every `t`:

| state | first word | `T` | `G` | `T + G` | leaves / impossible leaves |
|---|---|---|---|---|---|
| X9 | `1110` | `18/7` | `13/7` | `31/7` | 152 / 129 |
| X7 | `0111` | `12/5` | `19/10` | `43/10` | 214 / 75 |
| X9 | `1110` | `5/2` | `23/12` | `53/12` | 152 / 129 |
| X7 | `0111` | `7/3` | `47/24` | `103/24` | 214 / 75 |

So `ϱ(X9 r) >= 31/7` and `ϱ(X7 r) >= 43/10`. For X9 the alive test gives residuals at least `k/7` (value 0) and `k` (value 1); for X7, `k` (value 0) and `k/5` (value 1). For the refined rows the control `G + 1/768` (X9) and `G + 1/6144` (X7) is rejected at `t = (4/7, 1, 0, 1)` and `t = (3/5, 9/10, 3/5, 3/10)`; for the coarse rows the control `G + 1/96` is rejected at `t = (5/12, 5/6, 5/12, 5/6)` for X9 and at `t = (7/12, 7/8, 7/12, 7/24)` for X7.

The scan (`phase_length_sweep.py`) covers all 16 first words and `T = j/12` for `j = 12..36` (`T >= 1`); 180 pairs for X9 and 150 for X7 keep both values alive, and the last alive-feasible length is `35/12` for both (the alive test fails for every larger `T` checked up to `T = 5`). Pairs whose fixed-`t` value at the uniform `t = (T/4, ..., T/4)` is below the target are skipped (a skipped pair cannot add a certificate; 88 and 59 pairs were skipped). The best `T + G` found on that grid is `53/12` for X9 and `103/24` for X7; the old `T = 2` bounds are reproduced as controls. `phase_length_refine.py` refines `T` off the grid around the sweep winner in two passes (`T = T0 + i/16`, then `+ j/256` around the best point), simplifies the best total to the rational with denominator at most 64, and certifies it with the same tree: `T = 18/7`, `G = 13/7` for X9 and `T = 12/5`, `G = 19/10` for X7. Both coarse certificates and the `T = 2` certificates are replayed as regression controls with their recorded leaf counts. The bounds stay below the conjectured rates `9/2` and `13/3`; other continuations, non-uniform phase lengths or a fourth phase are not excluded.

The exact values suggest that the true rates are larger than these bounds:

| state | `D(kr)`, `k = 1, 2, ...` | proved bracket for the rate |
|---|---|---|
| X9 | 4, 9, 13, 18, 22, 27, 31, 36, 40, 45, 49, 54, 58 | `31/7 <= ϱ <= 59/13` |
| X7 | 4, 8, 13, 17, 21, 26, 30, 34, 39, 43, 47, 52, 56, 60 | `43/10 <= ϱ <= 61/14` |

The values follow `floor(9k/2)` and `floor(13k/3)`; that these are the rates is a **CONJECTURE**. The lower ends come from Proposition 4 (`phase_length_refine.py`; Theorem 3 gave `13/3` and `17/4`, the coarse sweep `53/12` and `103/24`); the upper ends come from Corollary 1.

From the uniform start both functions have rate exactly 4 (`D_0 = 3 = R* - 1` and Corollary 2). So `R+` is still not refuted as the rate `lim D_E/E`, but the formula it came from is not the value of the game, and an induction over states cannot use `V+`.

## The uniform start

`certify_rates.cpp` compares `D_E` with `R*(E+1) - 1` for every partial boolean function on 4 letters, up to permuting letters, flipping letters and exchanging the two values: 66,122 functions.

| result | functions |
|---|---|
| `D_E = R*(E+1) - 1` for some `E <= 2`, so `R*` is the exact rate (Corollary 2) | 55,322 |
| of these, already for `E = 0`; then `D_E = R*(E+1) - 1` for every `E` | 53,149 |
| not decided by this test (total functions among them are settled by `20261223_FAULT_TOLERANT_FUNCTIONS.md`) | 10,800 |

In the undecided cases `D_E - R*(E+1)` is constant in the computed range: 0 for 10,716 functions and 1 for 84 functions, with `R* = 3` (`E <= 8`) or `R* = 4` (`E <= 6`). Their rate is at most `R* + 2/9`. No function shows a slope above `R*`. A search outside the replay extended the two examples of Theorem 3 by a fifth letter and up to six random words, 5,028 functions with `E <= 10` at most, and also found no growing difference.

The exact costs for partitioned unit words in `20261224_PARTITIONED_UNIT_WORDS.md` fit the second row: there `D_0 = n - M`, so the generic upper bound `(D_0+1)(E+1) - 1` already equals the lower bound proved in that note.

## The limit equation (remark, not used above)

For binary letters the recursion of Theorem 2 is a monotone difference scheme for `u_τ = min_q |∂u/∂p_q|`, `u(p,0) = g(p)`. If `c` is the viscosity solution at `p = 0`, `τ = 1`, the rate should be `2/(1-c)`. The initial value is a minimum of convex functions, and the Hamiltonian is neither convex nor concave, so the Hopf and Lax formulas do not apply. For identification of a set in the convex case they give one-phase formulas. This explains why a formula with a fixed number of phases is not to be expected at general states. The convergence theorem was not checked against its source, so this is a **CONJECTURE** here.

## Replay

`sh scripts/cuberev-observation/lie_scaling/replay.sh` (about 1 minute), and `replay.sh full` with the exhaustive run (8 minutes; output in `receipt.txt`). Proposition 4: `python3 scripts/cuberev-observation/lie_scaling/phase_length_sweep.py nine` and the same with `seven` (about 3 and 2 minutes; output in `phase_length_sweep_receipt.txt`), refined by `python3 scripts/cuberev-observation/lie_scaling/phase_length_refine.py all` (about 40 s; output in `phase_length_refine_receipt.txt`). The scaling theorem and part (a) of the Lemma were compared with exact residual tables at about 1.2 million pairs `(r, m)` for binary, ternary and 5-ary letters and up to 3 values. The minimum slack is 0, so the constant 1 cannot be lowered; without it the inequality fails. Another AI agent of the same model family checked the proofs, found no error, and tested the stronger induction claim with its own code at 94,020,004 triples `(r, m, w)` without a failure; its corrections are included. This is not an independent human review.

## Next

1. A function with rate larger than `R+` at the uniform start, or a proof that there is none.
2. An upper bound `D(kr) <= ϱ(r)k + O(1)` (done: `20261228_BOUNDED_RATE_ERROR.md`).
3. Lean proof of Theorem 3.
4. Close the gap from `31/7` to `9/2` (X9) and from `43/10` to `13/3` (X7): other continuations or a fourth phase below, supersolutions above (`20261224_GENERAL_ELIMINATION_GAMES.md`).
