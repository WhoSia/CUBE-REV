# The Cost of an Elimination Game Is Its Rate up to a Bounded Error

CUBE-REV 0.30 · 2026-12-28 · CR-ERROR-BELIEF

Status: Theorem 1 is **PROVED** (written proof, no human review, not in Lean). It settles the question `D(r) = ϱ(r) + O(1)`, left open in `20261224_GENERAL_ELIMINATION_GAMES.md` and `20261224_TWO_SIDED_RATE_THEOREM.md`, in the affirmative for every game of that class. No novelty is claimed; see Prior work.

## Statement

The game is that of `20261224_TWO_SIDED_RATE_THEOREM.md`: `M` hypotheses with values, finitely many questions `q` with real costs `c_q > 0`, finitely many replies `a`; reply `a` to `q` lowers the residual of `y` by an integer `u_{q,a}(y)` between 0 and `U`; the adversary chooses every reply freely, also when a question is repeated; `y` is live while its residual is at least 1; the game is over when the live hypotheses have at most one value, and sets with two values are open. `D(r)` is the smallest total cost that suffices in the worst case. **Assumption:** for every open set some question has only replies that lower a member of it. Write `C = max c_q`, `ϱ(r) = lim D(kr)/k`.

**Theorem 1.** For every such game there is a constant `K`, depending on the game but not on the state, with

    |D(r) - ϱ(r)| <= K    for every open state r.

For unit costs and 0/1 hits there are finitely many games with `M` hypotheses, up to repeated questions and replies, so then `K` can be chosen to depend on `M` alone.

The earlier error was of order `sqrt(ϱ(r))`, from a quadratic penalty. The new idea is a polyhedral penalty whose slopes are arranged in layers, so that one question or reply is good, at least weakly, for all slopes that can become active within one move.

**Consequences.** `|D(kr)/k - ϱ(r)| <= K/k`. For a fixed family of questions and `E` changing lies, the cost is (rate) times `E` plus a bounded term. For rational costs the constant of the proof can be computed, but it is very large (the heights are between about `5 * 10^3` and `7 * 10^6` in the three named games of the replay); nothing is claimed about its true size.

## Lemma 1: a layered penalty

Let `d >= 1`, `C0 > 0`, and let `h_1, ..., h_m` be affine functions on `R^d`, `h_j(p) = <n_j, p> - c_j` with `n_j != 0`, among them `p_y - C0` and `p_y + C0` for every coordinate. The sign vectors of `(h_j)` divide the box `Π = [-C0, C0]^d` into finitely many relatively open convex polytopes, the *faces*. Write `σ <= τ` if `σ` lies in the closure of `τ`; then each `h_j` that is positive (negative, zero) on `τ` is nonnegative (nonpositive, zero) on `σ`.

**Lemma 1.** For every `B > 0` there are a point `p_σ` in each face `σ` and heights `0 <= β_σ <= b` such that, for `φ(z) = max_σ (<p_σ, z> - β_σ)` and every `z` in `R^d`, the faces `σ` with slack `φ(z) - <p_σ, z> + β_σ <= B` form a chain for `<=`.

*Proof.* Take any `p_σ` in `σ`. Let `g(p) = sum_j |h_j(p)|`. It is convex, and affine on the closure of every face. Let `β_σ = g(p_σ) - ε_{dim σ}` with `ε_0 = 0` and `ε_1, ..., ε_d > 0` to be chosen. Let `σ, τ` be incomparable, `m = (p_σ + p_τ)/2`, and suppose both have slack at most `θ` at `z`. The affine function `l(p) = <p, z> - φ(z)` satisfies `l(p_ω) <= β_ω` for all faces `ω`, and `l(p_σ) >= β_σ - θ`, `l(p_τ) >= β_τ - θ`. So `l(m) >= (g(p_σ) + g(p_τ))/2 - max(ε_{dim σ}, ε_{dim τ}) - θ`. Let `ρ` be the face of `m`. Its closure is a polytope whose vertices are faces of dimension 0. As `m` lies in the relatively open `ρ`, it is a convex combination of `p_ρ`, with a weight `μ > 0`, and vertices of `ρ`. Hence `l(m) <= g(m) - μ ε_{dim ρ}`.

- If some `h_j` has strictly opposite signs on `σ` and `τ`, then `g(m) <= (g(p_σ) + g(p_τ))/2 - γ` with `γ = min(|h_j(p_σ)|, |h_j(p_τ)|) > 0`. So `γ <= max ε + θ`.
- Otherwise `σ` and `τ` lie in the closure of `ρ`, `g` is affine there, and, as they are incomparable, `ρ` has larger dimension than both. So `μ ε_{dim ρ} <= max(ε_{dim σ}, ε_{dim τ}) + θ`.

There are finitely many pairs. The `ε_k` will be nondecreasing in `k`. Choose `ε_d` below half of every `γ`, then `ε_{d-1}, ..., ε_1` in turn so that each `ε_{k-1}` is at most `ε_k` and at most half of `μ ε_k` for every `μ` that occurs with `dim ρ = k`, and finally `θ > 0` so small that both inequalities fail. So for this `θ` the claim holds. Multiplying all heights by `t > 0` multiplies the slacks at `tz` by `t`; take `t = B/θ`. Adding a constant to all heights changes no slack and makes them nonnegative. ∎

For the game, fix `C0 = 2C` and `B = 4CMU`. For every nonempty set `L` of hypotheses let `φ_L` be the function of Lemma 1 on `R^L` for the functions `<p, u_{q,a}> - c_q` with `u_{q,a}` restricted to `L` and nonzero there, and the box functions. Let `φ_∅ = 0`. Let `b` be a bound for all heights and `κ = b/C`. Three facts:

1. `C0 |z|_1 - b <= φ_L(z) <= C0 |z|_1`, since the corners of the box are faces and all `p_σ` lie in the box. So `φ_{L'}(z restricted) <= φ_L(z) + b` for `L'` inside `L`. Also `φ_L` is `C0`-Lipschitz in `|.|_1`.
2. If `z_y > κ`, every `σ` with slack 0 at `z` has `(p_σ)_y > C`; if `z_y < -κ`, then `(p_σ)_y < -C`. For `C0|z|_1 - b <= φ_L(z) <= <p_σ, z>`, so `(C0 - (p_σ)_y) z_y <= b` in the first case, as all other terms `C0|z_x| - (p_σ)_x z_x` are nonnegative; the second is symmetric.
3. If `0 <= u_y <= U` for all `y` and `σ` has slack 0 at `z + u` or at `z - u`, then its slack at `z` is at most `2 C0 M U = B`.

For a condition `<p, u> >= c_q` or `<p, u> <= c_q`: if it holds at `p_τ`, it holds at `p_σ` for all `σ <= τ`. If it fails at `p_τ`, the opposite weak inequality holds at `p_σ` for all `σ <= τ`. If `u = 0` on `L`, the condition does not depend on `p`. This is why chains matter.

## Preliminaries on the rate

As in the earlier note, `n_λ(s) = floor(λs) + 1` on an open set `L` and 0 outside, for real `s >= 0` on `L`, and `G_L(s) = lim D(n_λ(s))/λ`. We use: `G_L` is nonnegative, nondecreasing, homogeneous of degree 1 and `C`-Lipschitz in `|.|_1`; the convergence is uniform on bounded sets; `G_{L'}(s restricted) <= G_L(s)` for open `L'` inside `L`; and `ϱ(r) = G_L(r)` for a state with live set `L`. Put `G_K = 0` if `K` is not open. For the upper bound the lower limit would suffice in place of the limit, so that half does not depend on the earlier existence proof.

## Upper bound

For open `L` and `r` in `R^L` let `w_L(r) = min over s >= 0 of G_L(s) + φ_L(r - s)`. The minimum exists by fact 1. `w_L` is `C0`-Lipschitz: for `r, r'` use the same `s`.

**Lemma 2.** Let `r >= 0`. There are a minimiser `s` and a question `q` such that every reply `a` lowers some `y` with `s_y = 0`, or has `w_L(r - u_{q,a}) <= w_L(r) - c_q`. Every minimiser has `|r_y - s_y| <= κ` for all `y`.

*Proof.* *The bound.* Let `z = r - s`. If `z_y > κ`, raise `s_y` by a small `h`: `G_L` grows by at most `Ch`, and `φ_L` falls by more than `Ch` by fact 2, because for small `h` only faces with slack 0 at `z` matter. If `z_y < -κ`, then `s_y > r_y >= 0`; lower `s_y` by `h`: `G_L` does not grow and `φ_L` falls. Both contradict minimality. So the set of minimisers is compact.

*Choice of `s`.* Let `t_σ(s)` be the slack of `σ` at `r - s`. Among the minimisers take those with the largest `Ψ(s) = sum_σ min(t_σ(s), B)`, and among these one with the fewest `σ` with `t_σ(s) = B`. Let `J` be the chain of all `σ` with `t_σ(s) <= B`, and `τ` its largest element. Call a reply *good* if it lowers some `y` with `s_y = 0` or has `<p_τ, u_{q,a}> >= c_q`.

*Some question has only good replies.* Suppose not. Then every `q` has a reply `a(q)` that lowers no `y` with `s_y = 0` and has `<p_τ, u> <= c_q - η`, with one `η > 0`; and `<p_σ, u> <= c_q` for all `σ` in `J`. From `n_λ(s)` let an optimal strategy play against the replies `a(q)` until its cost first reaches `cλ`, for a small constant `c > 0`. Nobody in `L` dies, so the game is not over by then. The state reached is `n_λ(s - x)`, where `λx` is the integer vector of all hits; `x = 0` where `s = 0`. Along a sequence of `λ` the `x` converge, and in the limit

    G_L(s) >= c + G_L(s - x),   <p_σ, x> <= c for σ in J,   <p_τ, x> <= c - ηc/C,   |x|_1 = O(c).

Let `z = r - s`. For small `c` only faces with slack 0 at `z`, all in `J`, have slack 0 at `z + x`, so `φ_L(z + x) <= φ_L(z) + c`. Hence `G_L(s - x) + φ_L(z + x) <= w_L(r)`. So `s - x` is a minimiser too and `φ_L(z + x) = φ_L(z) + c`. Therefore `t_σ(s - x) = t_σ(s) + c - <p_σ, x>`. This is at least `t_σ(s)` for `σ` in `J`, and larger for `τ`. The slacks of faces outside `J` stay above `B` for small `c`. If `t_τ(s) < B`, then `Ψ(s - x) > Ψ(s)`, a contradiction. If `t_τ(s) = B`, then `Ψ(s - x) >= Ψ(s)`, so equality holds. Then slacks below `B` have not changed, and fewer faces have slack exactly `B`, since `τ` has left. This contradicts the choice of `s`.

*Conclusion.* Let `q` have only good replies, and let `a` lower no `y` with `s_y = 0`. Then `<p_τ, u> >= c_q`, so `<p_σ, u> >= c_q` for all `σ` in `J`. Let `σ` have slack 0 at `z - u`. By fact 3 it is in `J`. So `φ_L(z - u) = <p_σ, z> - β_σ - <p_σ, u> <= φ_L(z) - c_q`, and `w_L(r - u) <= G_L(s) + φ_L(z - u) <= w_L(r) - c_q`. ∎

*Proof of `D(r) <= ϱ(r) + K`.* Ask the question of Lemma 2 for the live set `L` and the current `r`. If a reply lowers no `y` with `s_y = 0`, then `w` falls by at least `c_q`. Otherwise some `y` with `s_y = 0`, hence `1 <= r_y <= κ`, is lowered by at least 1; this happens at most `κ` times for each `y`. Then `w` grows by at most `C0 M U`, and the question costs at most `C`. When hypotheses die, `r - u` is not cut off but their coordinates are dropped: for open `L'` inside `L`, fact 1 and `G_{L'} <= G_L` give `w_{L'}(r restricted) <= w_L(r) + b`. This happens at most `M` times. At the start `w_L(r) <= G_L(r) + φ_L(0) <= ϱ(r)`, and always `w >= -b`. So the total cost is at most `ϱ(r) + b + Mb + Mκ(C0 M U + C)`. In particular the game ends. ∎

## Lower bound

For any set `K` of hypotheses, a subset `Z` of `K` and `r` in `R^K` with `r >= 0` let

    v_{K,Z}(r) = max over s >= 0 on K with s = 0 on Z of  G_K(s) - φ_{K-Z}(s - r),

where `φ_{K-Z}` sees only the coordinates in `K - Z`. Recall that `G_K = 0` when `K` is not open. By fact 1 and `C0 > C` the maximum exists.

**Lemma 3.** Let `K` be open. Every maximiser has `|s_y - r_y| <= κ` on `K - Z`. If `r_y > κ + U` for all `y` in `K - Z`, and `K - Z` is not empty, then at least one of these holds:

1. `v_{K-Z',Z-Z'}(r) >= v_{K,Z}(r)` for some nonempty `Z'` inside `Z`;
2. every question `q` has a reply `a` that lowers nobody in `Z` and has `v_{K,Z}(r - u_{q,a}) >= v_{K,Z}(r) - c_q`.

*Proof.* *The bound.* Let `z = s - r` on `K - Z`. If `z_y > κ`, lower `s_y > 0` by a small `h`: `G_K` falls by at most `Ch`, `φ` by more. If `z_y < -κ`, raise `s_y`: `G_K` does not fall and `φ` falls. So the set of maximisers is compact, and `s_y > U >= 1` on `K - Z`.

Suppose 1 fails. Then `G_{K-Z'}(s) < G_K(s)` for every maximiser `s` and every nonempty `Z'` inside `Z`; otherwise the same `s` would give 1. Choose `s` as in Lemma 2: `t_σ(s)` is the slack of `σ` at `z`, `Ψ` is largest, and then the number of `σ` with `t_σ(s) = B` is smallest. Let `J` and `τ` be as there.

*Every question has a reply that lowers nobody in `Z` and has `<p_τ, u> <= c_q`.* Suppose `q` has none. Then every reply to `q` lowers somebody in `Z`, or has `<p_τ, u> >= c_q + η` and `<p_σ, u> >= c_q` for all `σ` in `J`. From `n_λ(s)` let the questioner ask only `q`, `floor(cλ/c_q)` times, but stop once a reply lowers somebody in `Z`, and then continue optimally. For small `c` nobody in `K - Z` dies during this. If for infinitely many `λ` of a sequence a nonempty `Z'` inside `Z` is lowered, these die at once, having residual 1, and `G_K(s) <= c + G_{K-Z'}(s)` in the limit. That is false for small `c`. Otherwise, in the limit along a sequence,

    G_K(s) <= c + G_K(s - x),   x = 0 on Z,   <p_σ, x> >= c for σ in J,   <p_τ, x> >= c + ηc/C,   |x|_1 = O(c).

For small `c` only faces in `J` have slack 0 at `z - x`, so `φ(z - x) <= φ(z) - c`. Hence `G_K(s - x) - φ(z - x) >= v_{K,Z}(r)`. So `s - x` is a maximiser too, `φ(z - x) = φ(z) - c`, and `t_σ(s - x) = t_σ(s) + <p_σ, x> - c`. This is a contradiction exactly as in Lemma 2.

*Conclusion.* For such a reply, `<p_σ, u> <= c_q` for all `σ` in `J`. If `σ` has slack 0 at `z + u`, it is in `J` by fact 3, so `φ(z + u) <= φ(z) + c_q` and `v_{K,Z}(r - u) >= G_K(s) - φ(s - r + u) >= v_{K,Z}(r) - c_q`. Here `r - u >= 0`. ∎

*Proof of `D(r) >= ϱ(r) - K`.* The adversary keeps a set `K` of live hypotheses that it still counts, and a protected subset `Z`. It starts with the live set and `Z` empty, where `v >= G_K(r) - φ_K(0) >= ϱ(r)`. As long as `v > b`, it does the following before each question.

- If some `y` in `K - Z` has `r_y <= κ + U`, it moves `y` to `Z`. A maximiser `s` has `s_y <= 2κ + U`. Setting `s_y = 0` lowers `G_K` by at most `C(2κ + U)`, and `φ_{K-Z-y} <= φ_{K-Z} + b` by fact 1. So `v` falls by at most `C(2κ + U) + b`. This happens at most `M` times.
- If case 1 of Lemma 3 holds, it replaces `K, Z` by `K - Z', Z - Z'`; `v` does not fall.

These steps end, because each one shrinks `K - Z` or `K`. While `v > b`, some `s` has `G_K(s) > b + φ_{K-Z}(s - r) >= 0`, so `K` is open; its members are live, so the game is not over. Also `K - Z` is not empty: otherwise `s = 0`, and `v = G_K(0) = 0`. So case 2 of Lemma 3 applies. The adversary gives that reply: nobody in `Z` is lowered, the others in `K` had `r_y > U` and stay live, and `v` falls by at most the cost of the question. So the total cost is at least `ϱ(r) - b - M(C(2κ + U) + b)`. ∎

## What stays open

- Whether `ϱ` is always piecewise linear, and whether it is rational at integer states. (Settled for two hypotheses in `20261230_PAIR_RATE.md`.) Theorem 1 only says that `D` stays within a bounded distance of a homogeneous function.
- The size of the best `K`. With unit costs, `2D(r) - D(2r)` had absolute value at most 3 in the exact tables of this note and of `20261224_TWO_SIDED_RATE_THEOREM.md`; with unequal costs it is larger (see Replay).
- The seven- and nine-word rates of `20261224_LIE_SCALING_AND_THIRD_PHASE.md`: Theorem 1 gives no new number.

## Prior work

The step from an error of order `sqrt` to a bounded one, with a hierarchy of scales attached to the faces of an arrangement, has a close relative. Adler, Kitchens, Martens, Pugh, Shub and Tresser, "Convex dynamics and applications" (arXiv math/0402115, 2004; seen only as a fetched summary), prove that greedy error diffusion has bounded invariant sets, also for finitely many polytopes at once, and build them from caps, tubes and strips whose radii shrink from one dimension to the next. In the balancing games of Spencer and Bárány a chooser keeps a sum of vectors in a set (seen only through the introduction of arXiv 2512.03273, as a fetched summary). Those are statements about keeping one walk bounded. Here both players act, the potential contains the unknown and in general nonconvex rate, and hypotheses die at the boundary. Whether Theorem 1 follows from known results on first-order equations or repeated games was not determined.

## Replay

`python3 scripts/cuberev-observation/bounded_rate_error/audit.py` (four and a half minutes; NumPy and SciPy; output in `receipt.txt`).

- Lemma 1: faces, points and heights in exact arithmetic for three games and for every random arrangement; for up to 300 sampled non-nested pairs of faces in each of the three games, an LP gives the smallest value of the larger slack, always above `B`.
- One-step inequalities of `w` and `v` by floating-point LPs in three games with a known rate, among them four hypotheses with the three balanced splits, where `ϱ` is the sum of the three largest residuals, with exact tables of `D`.
- The same at random kinks `max(p1, p2)` and `min(p1, p2)` of the rate, chosen so that the rate itself fails as a potential. 25 kinks of each kind with 12 states in dimension 2, 3 of each kind with 6 states in dimension 3. With the full heights the inequality held at every state. With heights far too small it failed in every game.
- The kinks are local models without a boundary, with unit costs, and the piecewise linear function there is a candidate rate built from its slopes, not the rate of a given game. Arrangements with heights above `10^7` are skipped, as they are beyond the accuracy of the LPs. The dropping and protection steps are not tested here.

Another AI agent of the same model family tried to refute the statement before reading the proof, then checked every step by hand. It computed exact tables of `2D(r) - D(2r)` for about 6,800 random or adversarially searched games with 2 to 4 hypotheses, hits up to 3 and integer costs up to 100. For unit costs the largest absolute value was 3 and no growth was seen at the last scale. For unequal costs it reached 195 with costs up to 100, and in 486 games it was still growing at the end of the small tables. Seven games were extended to larger tables; all seven stopped growing. The others were not extended, and that code is not in the repository. It found no fatal gap; its corrections (the definition of `v` for sets that are not open, and three sentences) are included. This is not an independent human review.
