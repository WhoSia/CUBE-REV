# Polyhedral Fixed-Schedule Rates And A Growing Adaptivity Gap

CUBE-REV 0.30 | 2026-12-30 | CR-ERROR-BELIEF

Status: PROVED (written proof, no independent review or Lean); exact finite tests COMPUTATIONALLY VERIFIED. Novelty unchecked. This treats *changing* adversarial answers under nonadaptive questions, not stationary answers. It complements the general adaptive-rate theorem and the two-hypothesis result, without asserting piecewise linearity of the general adaptive rate.

## Model

Use the finite elimination game of 20261224_TWO_SIDED_RATE_THEOREM.md: live hypotheses indexed by i, output labels f(i), strictly positive integer residuals r_i, finite queries q with costs c_q>0, finite allowed nonnegative integer hit vectors u_(q,a). At least two output labels live. For every open pair (different labels) P={i,j}, assume some query has no zero projected hit on P. This is equivalent to the usual termination assumption on every open live set. Remove already dead hypotheses before applying the theorem.

Let A(r) be the adaptive minimax cost (called D in the prior notes). Let F_int(r) be the minimum cost of a predetermined finite query multiset which is guaranteed to close the game for all reply sequences. Order does not matter because hits add and are nonnegative. Early stopping may be allowed: the worst-case cost of a minimum successful multiset is the full cost, since otherwise a proper prefix already succeeds and costs less. We charge positive query costs only.

## A finite rational polyhedral program

Normalize a nonnegative pair price vector to p=(lambda,1-lambda), lambda in [0,1]. Define

    h_(q,P)(lambda) = min_a [lambda u_(q,a,i)+(1-lambda)u_(q,a,j)].

Let Lambda_P include 0, 1, and every intersection in [0,1] of two distinct affine functions inside the same q in this expression (ignore identical or parallel lines). Each h is piecewise linear on the resulting common subdivision.

Define F(r) as the minimum of sum_q c_q t_q over real t_q>=0 such that for every open pair P, one may pick its own lambda_P in Lambda_P with

    sum_q t_q h_(q,P)(lambda_P) >= lambda_P r_i+(1-lambda_P)r_j.       (1)

Each choice of one lambda per pair is an ordinary LP in t. This finite union of polyhedra is not one convex program. Termination makes F finite (for each pair, repeat a query with a positive minimum in the direction lambda=1/2; a maximizing breakpoint also works). Positive costs ensure attainment. For strictly positive r and a fixed live support, F is piecewise linear, homogeneous and continuous; rational at rational r and rational costs.

**Theorem 1.** Writing C_sum=sum_q c_q,

    F(r)-C_sum <= F_int(r) <= F(r)+C_sum,
    lim_{k->infinity} F_int(kr)/k = F(r).

The error bound is independent of hit cap U, even though there may be many different replies.

### Pair separation and rounding proof

For a nonnegative real count vector t, the possible *fractional* aggregate hits on P are the Minkowski sum K_t=sum_q t_q conv{(u_i,u_j):a}. Write K_t^+=K_t+R_+^2. This is a closed convex upper set. Separation by a linear functional implies

    b in K_t^+ iff sum_q t_q h_(q,P)(lambda) <= lambda b_i+(1-lambda)b_j
                    for every lambda in [0,1].

Indeed a separating functional with finite lower support on the upper set must be nonnegative and can be normalized. The difference of the two sides is affine on each subdivision interval, so testing the breakpoints suffices. If every breakpoint inequality is strict, then b-epsilon(1,1) is in K_t^+ for some epsilon>0, by finiteness.

Upper: choose an optimal fractional t, round each count up, and issue that fixed multiset. For each pair, condition (1) implies its aggregate weighted hits are at least p dot r in every actual reply word. If both residuals are positive at the end, both aggregate hits are strictly below their respective r_i, and their p-weighted sum is strictly below p dot r, a contradiction. The rounded schedule costs at most F+C_sum.

Lower: suppose a predetermined integer multiset n costs strictly less than F(r)-C_sum. Then t_q=n_q+1 costs strictly less than F, so some open pair fails (1) at *all* breakpoints, strictly. By separation there are fractional reply mixes on that pair with total hits strictly below both residuals. For each query separately, a mean hit vector in its convex hull can be replaced by a coordinatewise no-larger Pareto-minimal point (minimize coordinate sum among dominated points of the convex hull). That point is on the lower boundary of a convex polygon and is a convex combination of at most two reply points; a degenerate line or singleton also has such a representation.

Use these mixes to realize precisely n_q integer replies. For a two-point mix p u+(1-p)v with 0<p<1, take k=floor((n_q+1)p) copies of u and n_q-k of v. Since k is between 0 and n_q and the signed count error belongs to (p-1,p], coordinatewise aggregate hits are at most (n_q+1) times the mean (the biased rounding lemma of 20261230_PAIR_DEFICIT_SHARP_N.md; also follows from k<=(n_q+1)p and n_q-k<=(n_q+1)(1-p)). For one-point mixes simply repeat that point. The query-wise rounded aggregates therefore lie below the original fractional totals for t, hence strictly below both residuals. Both hypotheses survive, so the schedule fails. This proves the lower bound and homogeneity gives the rate limit.

For piecewise linearity: omit witness assignments with an identically zero constraint row, which are infeasible on strictly positive r. Each remaining assignment has a bounded dual feasible polytope: every row has a positive coefficient in some query, and all coefficients are nonnegative. The optimal LP value is the maximum of finitely many homogeneous linear forms (dual vertices). Taking the minimum over a finite set of witness assignments is again piecewise linear and continuous on the fixed positive live support. Rational coefficients give rational vertices and values. This claim is not continuity across changes of live support.

## Relation to adaptive rates

For each open pair P let G_P(r_i,r_j) be the two-hypothesis adaptive rate in 20261230_PAIR_RATE.md. Since a general strategy must eliminate at least one member of every open pair,

    max_P G_P <= rho_adaptive <= F <= sum_P G_P.

The last bound follows by concatenating each pair's single-query optimum using its fractional count G_P/c_q. The dual pair certificate gives (1) for that pair (normalize the feasible dual price, and choose a maximizing breakpoint). Costs sum, and all coefficients are nonnegative, so every pair remains covered. In particular, as long as r is positive, the adaptive gap F/rho_adaptive is at most the number of initially open pairs. This is only a coarse universal upper bound.

## Theorem 2: a linearly growing adaptivity gap

For M>=2 hypotheses of distinct outputs, include one unit-cost query q_(i,j) for every unordered pair. Its two possible replies hit only i or only j, each by exactly one. No other hypotheses are hit. For every strictly positive integer vector r, writing T=sum_i r_i,

    A(r)=T-1,
    F_int(r)=sum_{i<j}(r_i+r_j-1)=(M-1)T-binomial(M,2).

Proof of adaptive upper: choose any two live hypotheses. Every reply lowers the total live residual by exactly 1. At least one hypothesis remains when the game closes, so T-1 queries suffice. Lower: for a query whose one reply would close the game, the adversary can choose the other reply unless exactly two hypotheses are live, each residual one. If the query includes a dead index, the adversary may do nothing. For a query with both live, if there are more than two live, neither single hit can close; if two live and one has residual>1, choose that one to avoid closure. Thus the adversary keeps the game open until total live residual is 2 and must consume at least T-1 queries, regardless of useless queries.

Fixed: for each pair (i,j), all other queries admit a reply hitting neither i nor j. Thus an adversary can protect that pair unless q_(i,j) occurs at least r_i+r_j-1 times. Conversely that many occurrences force at least one member dead regardless of all replies. Requirements on different queries are independent; summing proves equality.

At r_i=h this gives rho_adaptive=Mh, F=M(M-1)h, exactly

    F/rho_adaptive=M-1.

Thus the fixed-schedule penalty relative to adaptive observation is unbounded with the hypothesis count, even with unit costs and unit single-coordinate hits. This is the general elimination model, not necessarily deterministic truthful partition observations. The example has N=binomial(M,2). It supplies a lower growth order Omega(M) for the general adaptivity gap; the coarse upper order O(M^2) above is not claimed sharp.

The same proof also works with an arbitrary nonconstant output partition if queries are included for each cross-class pair only: A=T-1 and fixed cost is the sum of r_i+r_j-1 over cross-class pairs. In the adaptive lower proof, both replies can close only if exactly two live hypotheses of distinct outputs remain and both residuals are 1. If another member shares one live endpoint's output, killing that endpoint cannot close, so the adversary chooses it. If a query has a dead endpoint, it admits a no-progress response.

## Replay

    python3 scripts/cuberev-observation/bounded_rate_error/fixed_schedule_rate.py

The verifier enumerates rational polyhedral vertices for F and separately enumerates integer schedules with exact attainable pair-hit sets. It checks the finite bounds, the single-query case, and the pair-query family with exact adaptive dynamic programming and independent fixed schedule enumeration at small sizes. No external paper is newly cited or used.

## Independent replay of Theorems 1 and 2 (Claude, 2027-01-01)

Status: COMPUTATIONALLY VERIFIED on a finite sample; no failure found. A separate script (scipy HiGHS LP over the same breakpoint choices, own integer reachability search, not kept in the repository) tested `F - C_sum <= F_int <= F + C_sum` on 400 random games with M<=4, 2 or 3 questions, 2 to 5 replies, hit entries up to 9 and residuals up to 11; `(F_int - F)/C_sum` ranged over [-0.75, 0.445]. The GPT verifier above was also rerun and passed. Reading the rounding proof found no gap. This is not a human review.

## Addendum: truthful observations with a metric noise cost (2027-01-01)

Status: CONJECTURE pending independent review (the argument below is short and complete as far as its author can tell, but this run does not promote general statements to PROVED); finite instances COMPUTATIONALLY VERIFIED. Novelty unchecked.

Restriction of the model: hypothesis i has a true reply x_i(q) to question q, and reply a adds d_q(x_i(q),a) hits to i, where d_q is a nonnegative integer symmetric function with d_q(x,x)=0 and the triangle inequality. The discrete metric gives ordinary changing adversarial errors. Every open pair is assumed separable.

Assumptions, each needed (see the counterexamples below): (A1) finitely many queries with costs c_q>0, so A is finite and F_int is attained; (A2) each hypothesis i has one deterministic global true answer x_i(q), fixed before the run; (A3) d_q is a nonnegative integer function, symmetric, with d_q(x,x)=0 and the triangle inequality; (A4) residuals r_i>0, and hypothesis i is dead when its hits reach r_i, so survival needs hits strictly below r_i.

**Claim.** `F_int(r) <= M * A(r)`, where M is the number of live hypotheses. With the discrete metric and unrestricted reply alphabets this order is best possible, so the worst adaptivity gap in this model is Theta(M). It does not bound the general elimination model, where the order between M and M^2 remains open.

Argument. Fix an optimal adaptive strategy. For each i, answer every question by x_i(q) and let S_i be the multiset of questions asked. Hypothesis i receives no hit, so the game closes only after every j with another label has `sum_{S_i} d_q(x_j,x_i) >= r_j`. Play the multiset sum (disjoint union) of all S_i as a fixed schedule: for each q it contains sum_i mult_{S_i}(q) copies, not the maximum and not the set union. Its cost is at most M A(r), since each S_i costs at most A(r). For any replies a and any pair with different labels, symmetry and the triangle inequality give total hits on i plus total hits on j at least `sum_{S_i} d_q(x_i,x_j) + sum_{S_j} d_q(x_i,x_j) >= r_j + r_i`. Hence i and j cannot both survive.

Lower family (discrete metric). Take hypotheses (k,b), k<m, b in {0,1}, M=2m, all residuals h. One m-ary question returns k. Question b_t returns b on address t and 0 elsewhere. Adaptively, ask the address question 2h-1 times, after which at most one address is alive, then its b_k at most 2h-1 times: A<=4h-2. A fixed schedule needs 2h-1 copies of every b_t, because against the pair (t,0),(t,1) every other question can be answered without hitting either. So F_int >= m(2h-1) and `F_int/A >= M/4`. With two-valued questions only, replacing the address question by ceil(log2 m) address bits gives the weaker Omega(M/log M).

Counterexamples (each checked by `metric_gap.py`, each breaks the union schedule, so the assumptions are not removable):
- (i) Maximum instead of sum. One query, replies {0,1,2} with d(0,1)=d(1,2)=1, d(0,2)=2, answers x=(0,2), r=(2,2). Adaptive A=2 with S_0=S_1=[q]. Two copies close the game; the maximum schedule with one copy does not.
- (ii) Asymmetric d. One query, replies {0,1,2}, rows of d (0,3,1), (3,0,1), (2,1,0), answers x=(0,1), r=(3,3). The sum schedule does not close.
- (iii) Triangle inequality violated. Rows of d (0,3,1), (3,0,1), (1,1,0) (symmetric, but d(0,1)=3>d(0,2)+d(2,1)=2), answers x=(0,1), r=(3,3). The sum schedule does not close.
- Not used: the two-reply quasi-metric d(0,1)=2, d(1,0)=1 gives no failure for any residuals in 1..4.

Replay: `python3 scripts/cuberev-observation/bounded_rate_error/metric_gap.py` (2000 random metric games, exact adaptive values and exact survivor sets; without symmetry and the triangle inequality the union schedule fails on 59 of 2000 games; lower family for M=4,6,8 and h=1,2,3).

## Independent replay of the pair-axis family (Claude, 2027-01-01)

Status: COMPUTATIONALLY VERIFIED on a finite sample; no failure found. A separate standard-library script (not kept in the repository) used unit costs and cross-class pair queries, and computed exact minimal fixed schedules by exhaustive search. On 228 cases the minimum equaled the sum of `r_i + r_j - 1` over cross-class pairs: M=2 with residuals up to 6, M=3 up to 4 and M=4 up to 2, with distinct and merged outputs. With distinct outputs the exact adaptive value was `T - 1` in every case. The sandwich `max_P G_P <= rho_adaptive <= F <= sum_P G_P` was not tested here.

## Sharpened lower bound for the metric-noise gap (2027-01-02)

Status: PROVED in this section (short written proofs, no independent review, not in Lean); finite instances COMPUTATIONALLY VERIFIED by `metric_gap_sharp.py`. Novelty unchecked. This refines the addendum's lower family from `M/4` to a limit `M/2`; the upper bound `M * A` is not improved.

### Scaled-distance family S(m, h)

For `m >= 2` and `h >= 1` there are `M = 2m` hypotheses `(k, b)`, `k = 0..m-1`, `b in {0,1}`, all with residual `r = h`, and unit-cost queries of two kinds:

- `A` (address): replies `0..m-1`, true answer `x_(k,b)(A) = k`, and `d_A(a,z) = h` for `a != z`, `d_A(a,a) = 0`. This is the discrete metric scaled by `h`; it is an integer metric (symmetric, `d(x,x)=0`, and `h <= 2h`).
- `B_t` for each `t = 0..m-1`: replies `{0,1}`, true answer `b` when `k = t` and `0` otherwise, unit discrete metric.

Every open pair is separable (`B_k` separates `(k,0),(k,1)`; `A` has distance `h` between addresses), and the addendum's assumptions (A1) to (A4) hold. Compared with the earlier family only the address distance changes from `1` to `h`.

**Theorem.** For `m >= 2` and `h >= 1`: `A(r) = 2h` and `F_int(r) = 1 + m(2h-1)`. Hence `F_int(r)/A(r) = m - (m-1)/(2h)`, which tends to `m = M/2` as `h` tends to infinity.

*Adaptive upper.* Ask `A` once; reply `a` gives `h` hits to every hypothesis with `k != a`, killing them, so only `(a,0),(a,1)` remain at residual `h`. Ask `B_a` `2h-1` times; each reply `1` hits `(a,0)` and each reply `0` hits `(a,1)`, so one takes at least `h` hits and dies. Cost `1 + (2h-1) = 2h`.

*Adaptive lower.* Against any strategy of cost `<= 2h-1` answer `A` by `0`, every `B_t` (`t != 0`) by `0`, and `B_0` by `0,1,0,1,...` (after `n` copies of `B_0` the replies `1` and `0` number `floor(n/2)` and `ceil(n/2)`). Hypothesis `(0,0)` takes `floor(n/2) <= h-1` hits from `B_0` and no hit elsewhere, so it stays alive. If some query other than `B_0` occurred then `n <= 2h-2` and `(0,1)` takes `ceil(n/2) <= h-1` hits and stays alive; if all queries were `B_0` then `n <= 2h-1` and both `(0,0)` and `(1,0)` (`floor(n/2) <= h-1` hits each) stay alive. So no strategy of cost `<= 2h-1` closes.

*Fixed lower.* For each `t`, every query other than `B_t` gives `(t,0)` and `(t,1)` identical hits (`A`: same true answer `t`; `B_s`, `s != t`: same true answer `0`). If a fixed schedule has `n_t <= 2h-2` copies of `B_t`, answer `A` by `t`, each `B_s` (`s != t`) by `0`, and the `B_t` copies `0,1,0,1,...`; then `(t,0),(t,1)` take at most `h-1` hits each and stay alive. So `n_t >= 2h-1` for every `t`. Also `n_A >= 1`: without `A`, answering every `B_t` by `0` leaves all `m` hypotheses `(k,0)` alive (`m >= 2`). Thus `F_int >= 1 + m(2h-1)`.

*Fixed upper.* Take one copy of `A` and `2h-1` copies of every `B_t`. After `A` replies `a`, only `(a,0),(a,1)` survive. Let `W` be the number of `1` replies among all `B` copies and `c` the number of `1` replies among the `2h-1` copies of `B_a`. Then `(a,0)` has `W` hits and `(a,1)` has `W + 2h - 1 - 2c` hits. If `W >= h` the first is dead; if `W <= h-1` then `c <= h-1` and the second has at least `2h-1-c >= h` hits. So at most one survives under every reply word, at cost `1 + m(2h-1)`.

### What changes and what stays open

- The addendum's family is the case `D = 1`; its recorded analysis (`A <= 4h-2`, `F_int >= m(2h-1)`, giving `M/4`) is loose. In the checked cases (`m <= 4`, `h <= 3`) the same family takes `A = 3h-1` and `F_int = (m+1)(2h-1)`, ratio tending to `(M+2)/3`; those two formulas are computed, not proved here.
- Scaling the address distance to `h` costs nothing adaptively (one address query already kills every wrong address) but is forced inside every fixed schedule, which is what raises the constant from about `M/3` (or the recorded `M/4`) to `M/2`.
- Any universal constant `c` with `F_int(r) <= c M A(r)` must satisfy `c >= 1/2`. The recorded upper bound `M * A` therefore sits within a factor 2 of this family. **OPEN:** whether `F_int <= (M/2) A` holds for even `M`; an exploratory random search over small metric games (not kept) found no ratio above `M/2` for `M = 2, 4` (worst `1`, `2`; the `M = 2` value is wrong, see the correction at the end), and `5/3` for `M = 3`.
- `M/2` is not a universal bound for odd `M`: the 3-hypothesis metric game in `metric_gap_sharp.py` (residuals `(1,1,3)`, two queries) has `A = 3` and `F_int = 5`, ratio `5/3 > 3/2`.
- Replay: `python3 scripts/cuberev-observation/bounded_rate_error/metric_gap_sharp.py`, receipt `metric_gap_sharp_receipt.txt` (`m = 2..4`, `h = 1..3` at `D = h`; `D = 1` controls; `m = 1` edge; the `M = 3` probe). A separate re-implementation (not kept in the repository) recomputed `A` by value iteration and `F_int` by exhaustive schedule and reply-word enumeration and reproduced every listed value. This is not a human review.

## Odd-M worst ratios for the metric-noise gap and a Lean proof of S(m,h) (2027-01-02)

Status: the `S(m,h)` theorem of the previous section is formalised in Lean (`formal/030/MetricNoiseGap.lean`, no Mathlib, axioms `propext`, `Classical.choice`, `Quot.sound`, no `sorry` or `native_decide`). The ratio counterexamples below are exact finite computations (COMPUTATIONALLY VERIFIED); the search summaries are computational evidence, not upper-bound proofs. Novelty unchecked.

### Finite counterexamples to every proposed upper bound on F_int / A

All games satisfy the addendum's assumptions (A1)-(A4) (truthful answers, integer pseudometric `d_q`, residuals `r`, dead at hits `>= r`). Each line lists `M`, residuals `r`, queries as `(cost: reply hit vectors)`, then the exact adaptive value `A` and exact minimum fixed cost `F` from `metric_odd_search.py`.

- `M=3` probe `r=(1,1,3)` (previous section): `A=3`, `F=5`, ratio `5/3`. It is not the maximum for `M=3`: `r=(5,4,1)`, `q1=(2: 001, 110)`, `q2=(1: 010, 101)` gives `A=10`, `F=18`, ratio `9/5`. With `r=(a,a-1,1)` the same two queries give `A=2a`, `F=4a-2`, ratio `2-1/a -> 2 = M-1` (`a=9`: `34/18 = 17/9`).
- `M=4` (so `M/2 = 2` fails, answering the previous section's question on even `M`): `r=(6,1,1,6)`, `q1=(1: 0101, 1010)`, `q2=(4: 0200, 1111, 2022)`, `q3=(2: 0010, 1101)`, `q4=(2: 0100, 1011)` gives `A=13`, `F=35`, ratio `35/13 ≈ 2.692 > 2`. Also `r=(3,1,4,2)` gives `A=11`, `F=25`, ratio `25/11`.
- `M=5` (so `(M+2)/3 = 7/3` fails): `r=(3,1,1,3,1)`, `q1=(1: 01210, 10101, 21012)`, `q2=(2: 01000, 10111)`, `q3=(2: 00001, 11110)` gives `A=7`, `F=17`, ratio `17/7 ≈ 2.429 > 7/3`. Also `r=(4,1,4,1,1)` gives `A=13`, `F=39`, ratio `3 = ceil(M/2)`.
- Isolate family `I(M,a)`: hypotheses `0..M-1`, unit-cost queries `q_j` (`j=1..M-1`) with replies `e_j` and `1-e_j` (unit discrete metric), residuals `r=(a,1,...,1)`. Then `A=a+M-2`, `F=(M-1)a` (computed: `I(3,5): A=6, F=10`; `I(4,5): A=7, F=15`; `I(4,9): A=11, F=27`; `I(5,10): A=13, F=40`). The ratio `(M-1)a/(a+M-2)` tends to `M-1` as `a` grows, so `I(4,5)` gives `15/7 > 2 = M/2` and `I(5,10)` gives `40/13 ≈ 3.077 > 3 = ceil(M/2)`. No bound below `M-1` can hold asymptotically.

### What the search does and does not show

- Exhaustive enumeration of two-query games for `M=3` (pseudometrics on 3 points with distances `<= hmax`, residuals `<= rmax`, unit or split cost tuples with parts `<= 4`, gcd 1): `hmax=2..3, rmax=3` best `5/3`; `hmax=2..3, rmax=5` best `9/5`. Hill climbing up to `rmax=9` reaches `17/9` (the family above).
- Random and hill-climb search for `M=4` (residuals `<= 6`) reached `35/13`; for `M=5` (residuals `<= 5`) reached `3` at `(4,1,4,1,1)`. These are lower bounds found by search; no completeness is claimed beyond the stated ranges. The ratio is NOT shown bounded by `M-1`: the cited upper bound is still `F_int <= M*A` from the addendum (ratio `<= M`). Whether `sup F_int/A = M-1` is OPEN.
- In the exhaustive `M=3` range no game above `2` appears; an earlier statement here that the `M=2` ratio is `1` is REFUTED (see below).

### Lean formalisation (`formal/030/MetricNoiseGap.lean`)

The file is self-contained (no imports). It defines hypotheses `(k,b) : Fin m x Bool`, queries `A` and `B_t` as score functions, the winning predicate `Win`, invariant sets `S1`, `S2` and the potential `V` (`r(z0,false)+r(z0,true)-1` on type I, minus `deficit` on type II), and proves the adversary step `step_exists`, the potential bound `win_le_V` and `not_win_allH : not Win m h (allH m h) (2h-1)`; with `win_allH : Win m h (allH m h) (2h)` this gives `A = 2h`. For fixed schedules it defines `Hits` and `FixedCloses`, proves `fixed_upper` (one `A` plus `2h-1` copies of every `B_t` close the game) and `fixed_lower : FixedCloses h nA nB -> 1 + m(2h-1) <= nA + sumF nB`; `metric_noise_gap` collects all four statements. Axioms of `metric_noise_gap`: `propext`, `Classical.choice`, `Quot.sound`; no `sorry`, no `native_decide`.

Checking note: the file was compiled locally with Lean 4.19.0 (`lake env lean MetricNoiseGap.lean` with the `#print axioms` lines at the end); the repository toolchain is 4.34.1 and its binary could not start on the machine that ran this, so the file avoids 4.34-only lemmas. No CI workflow builds `formal/030`.

Replay: `python3 scripts/cuberev-observation/bounded_rate_error/metric_odd_search.py`, receipt `metric_odd_search_receipt.txt` (9 games). An independent re-implementation (not kept in the repository) reproduced every listed value.

## Correction: two hypotheses already have a ratio above 1 (2027-01-02)

Status: REFUTED for "the ratio is 1 when `M=2`", and therefore for `sup F_int/A = M-1` at `M=2`; exact finite computations (COMPUTATIONALLY VERIFIED). Novelty unchecked. Random search over small games had missed these instances.

Take two hypotheses with true answers `0` and `1` to every query, so each reply to query `q` adds `d_q` hits to exactly one of them. This satisfies (A1)-(A4). With residuals `(3,4)` and three queries `(d, cost) = (1,1), (2,2), (3,3)`, the adaptive value is `A=5` and the cheapest fixed schedule costs `F=6`.

The family with residuals `(k+1, 2k)` and `(d, cost)` equal to `(1,1), (k,k), (2k-1,2k-1)` has `A=2k+1` and `F=3k` for every `k=2..40` (computed, not proved). If the formulas hold for all `k`, the ratio tends to `3/2` (CONJECTURE). The proved upper bound `F_int <= M*A` gives `2` here, so `sup F_int/A` for `M=2` lies between the computed values (up to `40` in `k`: `120/81`) and `2`; its exact value was left open here; the next section gives a family approaching `2`. No conclusion for `M>=3` follows.

Replay: `python3 scripts/cuberev-observation/bounded_rate_error/metric_two_point.py`, receipt `metric_two_point_receipt.txt`. The script checks `k=2..4` a second way, by enumerating every reply word.

## Two hypotheses: a three-point line metric approaches ratio 2 (2027-01-02)

Status: COMPUTATIONALLY VERIFIED for `n=2..40` (`metric_line_point.py`). The statement for every `n>=2` is a CONJECTURE pending independent review: a short written argument follows. Not in Lean, novelty unchecked.

Family, for `n>=2`: residuals `(n+1, n)`, true answers at points `x0=0` and `x1` of a line, metric `|p-q|`.

| query | cost | `x1` | replies as hits `(h0, h1)` |
|---|---|---|---|
| `U` | `1` | `1` | `(1,0)`, `(0,1)` |
| `B` | `n-1` | `n` | `(n,0)`, `(0,n)` |
| `E` | `n-1` | `n+1` | `(n+1,0)`, `(0,n+1)`, `(2,n-1)` (reply at point `2`) |

Claim: `A = n` and `F_int = 2n-2`, so `F_int/A = 2 - 2/n`.

- `A <= n`: ask `U`. After `(1,0)` the residuals are `(n,n)` and either reply to `B` kills one. After `(0,1)` they are `(n+1,n-1)` and every reply to `E` kills one.
- `A >= n`: within cost `n-1` one can ask at most `n-1` copies of `U` (total hits `n-1 < 2n`), or exactly one `B` or `E`, which has a surviving reply (`(n,0)` and `(2,n-1)`).
- `F_int <= 2n-2`: ask `E` and `B`. If `E` replies `(2,n-1)`, then `h1` needs one more hit and `h0` needs `n-1`; both replies to `B` give one of them `n`.
- `F_int >= 2n-2`: a multiset of cost at most `2n-3` holds at most one of `B`, `E`. With neither it has at most `2n-3` unit hits, fewer than `r0+r1-1 = 2n`. With one `E` and `t <= n-2` copies of `U`, answer `E` by `(2,n-1)` and every `U` by `(1,0)`. With one `B` and `t <= n-2` copies of `U`, answer `B` by `(n,0)` and every `U` by `(0,1)`. Both hypotheses survive.

Consequences, with the same statuses as above:

- The third reply is what matters: without it `A = F_int`, and without `U` also `A = F_int` (negative controls at `n=10`). With two-point queries only, the searches of the previous section and of this run found nothing above `3/2`.
- Together with the upper bound `F_int <= M*A` of the addendum, `sup F_int/A = 2 = M` at `M=2`, not `M-1`. This rests on that bound, which is itself pending independent review.
- OPEN: whether `sup F_int/A = M` for `M>=3`.

Replay: `python3 scripts/cuberev-observation/bounded_rate_error/metric_line_point.py`, receipt `metric_line_point_receipt.txt`. The script also enumerates every reply word for `n=2..7`.

## Written proof of the two-hypothesis family: A = 2k+1 and F_int = 3k for every k >= 2 (2027-01-02)

Status: PROVED in this section (written proof, no independent review and no Lean); finite instances COMPUTATIONALLY VERIFIED by `metric_two_point_proof.py`. This upgrades the previous section's computation for `k = 2..40` to a theorem for every integer `k >= 2`, so `sup_{M=2} F_int/A >= 3/2` rigorously. The supremum itself is `2`, reached by the three-point line-metric family of the section above (ratio `2 - 2/n`, computed for `n = 2..40`, its all-`n` argument pending review) against the addendum's upper bound `F_int <= M * A`, i.e. `2 A` at `M = 2`. Whether two-reply `M = 2` games stay at or below `3/2` is not proved; the family here attains `3/2` in the limit with two replies and cost equal to distance. Novelty unchecked.

### Setting and statement

Two hypotheses whose true answer to every query is `0` (hypothesis 1) respectively `1` (hypothesis 2). Each query `q` is the two-point integer metric `d_q(0,1) = D_q >= 1` with cost `c_q > 0`, so reply `0` adds `D_q` hits to hypothesis 2 and reply `1` adds `D_q` hits to hypothesis 1. Assumptions (A1)-(A4) hold and every query separates the pair because `D_q >= 1`.

**Theorem.** For every integer `k >= 2` take residuals `(a,b) = (k+1, 2k)` and the three queries `(D,c) = (1,1), (k,k), (2k-1, 2k-1)`. Then `A = 2k+1` and `F_int = 3k`. Hence `F_int/A = 3k/(2k+1) = 3/2 - 3/(2(2k+1))`, which increases to `3/2`, and `sup_{M=2} F_int/A >= 3/2`.

### Adaptive upper bound: A <= 2k+1

Ask `(1,1)`. If its reply hits hypothesis 2 the residual is `(k+1, 2k-1)`; ask `(2k-1, 2k-1)` once: a reply hitting hypothesis 2 brings its hits to `2k` (dead), and a reply hitting hypothesis 1 brings its hits to `2k-1 >= k+1` (dead because `k >= 2`). Total cost `1 + (2k-1) = 2k`. If instead the first reply hits hypothesis 1 the residual is `(k, 2k)`; ask `(k,k)`: a hit on hypothesis 1 kills it at total cost `1+k`; a hit on hypothesis 2 leaves residual `(k,k)`, and a second `(k,k)` query adds `k` hits to one of the two hypotheses, killing it. Total cost at most `1 + k + k = 2k+1`.

### Adaptive lower bound: A >= 2k+1

Every reply adds exactly its cost in hits (`c_q = D_q`) to exactly one hypothesis, so cumulative hits `h_1, h_2` satisfy `h_1 + h_2 = (total cost spent)` at all times. The game is closed iff `h_1 >= k+1` or `h_2 >= 2k`.

Adversary rule: on a query of distance `D`, put its `D` hits on hypothesis 1 if `h_1 + D <= k`, and on hypothesis 2 otherwise.

Lemma: under this rule `h_1 <= k` and `h_2 <= 2k-1` hold after every prefix whose total cost is at most `2k`.

Proof: `h_1 <= k` holds by construction. Suppose the rule puts `D` on hypothesis 2, so `h_1 + D >= k+1`, and assume for contradiction `h_2 + D >= 2k`. The total cost after this query is `h_1 + h_2 + D <= 2k`, so `h_1 = 0` and `h_2 + D = 2k`. Because `h_1 = 0`, every earlier query was placed on hypothesis 2, hence by the rule every earlier query had distance `D' >= k+1` (a query with `D' <= k` would have been placed on hypothesis 1 while `h_1 = 0`). If an earlier query exists then `h_2 >= k+1`, so `D = 2k - h_2 <= k-1`, contradicting `h_1 + D >= k+1`. If none exists then `h_2 = 0` and `D = 2k`, impossible because `D <= 2k-1`. End of proof.

Both hypotheses therefore stay alive through every play of total cost at most `2k`, so `A >= 2k+1`; with the strategy above, `A = 2k+1`.

### Fixed upper bound: F_int <= 3k

Every reply word splits the total distance `T` of the multiset between the two hypotheses (`h_1 + h_2 = T`). If `T >= a+b-1 = 3k`, both surviving would mean `h_1 <= a-1 = k` and `h_2 <= b-1 = 2k-1`, giving `T <= 3k-1`, impossible. So any multiset of total distance `3k` closes, for instance three copies of `(k,k)` or `3k` copies of `(1,1)`; its cost is `3k`.

### Fixed lower bound: F_int >= 3k

Let a multiset contain `x` copies of distance `2k-1`, `y` copies of `k` and `z` copies of `1`. Its total distance equals its cost, `T = (2k-1)x + ky + z`. The reachable hit pairs `(h_1, h_2)` are the splits `(s, T-s)` over subset sums `s` of the multiset, so the multiset closes iff no subset sum lies in the integer interval `[T-2k+1, k]` (survival needs `s <= k` and `T-s <= 2k-1`).

Take `T <= 3k-1`, so `T-2k+1 <= k`. We exhibit a subset sum in that interval, i.e. a reply word leaving both hypotheses alive.

- `y >= 1`: `s = k` from one `k`-query; then `T - s <= 3k-1-k = 2k-1`.
- `y = 0, x = 0`: only unit queries. If `T <= k` take `s = T` (`T-s = 0`); if `T > k` take `s = k` (`T-s = T-k <= 2k-1`).
- `y = 0, x = 1`: `T = 2k-1+z <= 3k-1` gives `z <= k`; take `s = z` (all unit queries), so `s <= k` and `T-s = 2k-1`.
- `y = 0, x >= 2`: `T >= 2(2k-1) = 4k-2 > 3k-1` because `k >= 2`, impossible.

So no multiset of cost at most `3k-1` closes and `F_int >= 3k`. With the upper bound, `F_int = 3k`. End of proof.

### Remarks and checks

- Every one of the three queries matters: dropping any single query gives `A = F_int = 3k` (ratio 1) for `k = 2..10` (computed). In particular the two-query set `{(1,1),(k,k)}` alone has `A = 3k`.
- In this cost-equals-distance two-reply model `h_1 + h_2 = cost` always, so adaptive play is online placement of items of sizes in `{1,k,2k-1}` into bins of capacities `k` and `2k-1`, and `F_int <= a+b-1` holds for every such game. The family attains the maximal fixed cost `a+b-1 = 3k` while `A = 2k+1 < 3k`.
- On the box `1 <= a <= k+1`, `1 <= b <= 2k` the family's query set has `A = F_int` at every cell except the corner `(k+1, 2k)` (computed for `k = 2..7`): the gap is a single-corner effect.
- The family has two replies per query. The line-metric family above needs its third reply `(2, n-1)` on `E` (dropping it gives `A = F_int`), so the two-reply restriction is what caps this family at `3/2`.
- Replay: `python3 scripts/cuberev-observation/bounded_rate_error/metric_two_point_proof.py`, receipt `metric_two_point_proof_receipt.txt`. It checks `k = 2..40` by residual dynamic programming and subset-sum search; recomputes `k = 2..8` with the independent `metric_gap.solve` for `A` and a multiset search using `metric_gap.closes` for `F_int`; enumerates raw reply words for `k = 2..4` and confirms that no closing multiset of cost at most `3k-1` exists for `k = 2..5`; runs the negative controls and the box check; and certifies a three-reply metric game of ratio exactly `3/2`. No independent human review and no Lean formalisation.

## Search for M = 2 games above 3/2 and the two-reply frontier (2027-01-02)

Status: exact finite sweeps (COMPUTATIONALLY VERIFIED) of the ranges listed below. The general `M = 2` question is settled by the three-point line-metric family of the section above together with the addendum's `F_int <= M * A`: `sup_{M=2} F_int/A = 2`. In particular the earlier guess `sup_{M=2} F_int/A = 3/2` is REFUTED. Among two-reply games no ratio above `3/2` was found in the ranges below; the line family uses three replies (the point `2` on `E`) with distances `n, n+1` and costs `n-1` growing with `n`, outside the bounded ranges swept here. Novelty unchecked.

### What was swept (`metric_two_point_search.py`, exact values)

Every game satisfies (A1)-(A4): query cost `c > 0`; integer pseudometric reply space with truthful replies `(0, D)` and `(D, 0)`, `D >= 1`, and any other reply vector `(u, v)` obeying `|u-v| <= D <= u+v`. The sup pseudometric `d(p,q) = max(|du|, |dv|)` on reply hit vectors is a metric realising exactly such sets, and both scripts validate the listed witnesses that way. `A` comes from a dynamic programme; `F_int` from an exhaustive multiset search (count vectors with a subset-sum avoidance test for two-reply games, Dijkstra over sets of surviving aggregate hit pairs for multi-reply games).

- (1) two replies, `c_q = d_q`: every coin set `S` contained in `{1..9}` with `1 in S`, slacks `1 <= p <= q <= 12` (residuals `p+1, q+1`), 19968 pairs: max `15/11`, the proven family at `k = 5`; the records `6/5, 9/7, 4/3, 15/11` are the family at `k = 2,3,4,5`.
- (2) two replies, arbitrary `(d,c)` in `{1..6}^2`, every 3-query game, residuals `<= 10`: 7140 games, max `9/7` (family `k = 3`).
- (3) two replies, arbitrary `(d,c)` in `{1..5}^2`, every 4-query game, residuals `<= 9`: 12650 games, max `9/7`.
- (4) multi-symbol replies, `D <= 2` with every extra reply vector, `c <= 3`, every 1-, 2- and 3-query game, residuals `<= 7`: 26289 games, max `1`.
- (5) seeded random two-reply games, 2..5 queries, `d, c <= 16`, residuals `<= 14`: 4000 games, max `8/7`.
- (6) seeded random multi-symbol games, 2..3 queries, `D <= 3` with at most one extra reply vector, `c <= 4`, residuals `<= 8`: 800 games, max `1`.
- (7) the three-point line-metric family of the section above, recomputed independently here with the general dynamic programme, the Dijkstra fixed-cost solver and the metric guard: `n = 2..10` gives `A = n`, `F_int = 2n-2`, ratio `2 - 2/n` (so `n >= 3` already exceeds `3/2`).

Exploratory runs not kept in the repository (same exact methods) found nothing above `3/2` among two-reply games either: every 4-query game with `(d,c)` in `{1..7}^2` and residuals `<= 12` (211876 games, max `4/3`, family `k = 4`); every 5-query game with `(d,c)` in `{1..5}^2` and residuals `<= 10` (53130 games, max `9/7`); hill climbing over two-reply games with `d, c <= 36`, residuals `<= 80` (no value above `1.45`). A multi-symbol sweep with `D <= 3` (all extras for `D <= 2`, at most one extra for `D = 3`), `c <= 3`, residuals `<= 8` reached `3/2` but not beyond, because the line family's `D = n+1` and cost `n-1` exceed those bounds.

### Games reaching 3/2 exactly

Three-reply metric games reach `3/2` with tiny numbers. With residuals `(3,5)` and two unit-cost queries `q1 = (1: (0,3), (1,2), (3,0))` and `q2 = (1: (0,3), (2,1), (3,0))` (three points on a geodesic of length 3), the exact values are `A = 2` and `F_int = 3`. Adaptive: ask `q1`; reply `(3,0)` closes immediately, after `(0,3)` the state is `(3,2)` and `q1` closes it (`(0,3)` gives `(3,-1)`, `(1,2)` gives `(2,0)`, `(3,0)` gives `(0,2)`), after `(1,2)` the state is `(2,3)` and `q2` closes it (`(0,3)`, `(2,1)`, `(3,0)` give `(2,0)`, `(0,2)`, `(-1,3)`). Fixed: every 2-copy multiset fails (`q1 q1` and `q2 q2` admit the reply `(1,2)+(1,2)` or `(2,1)+(0,3)` giving hits `(2,4)`; `q1 q2` admits `(0,3)+(2,1)` giving `(2,4)`), and three copies of `q1` close at cost 3. Dropping either query gives `A = F_int = 3`, ratio 1.

A second witness with residuals `(3,7)` and three queries `(2: (0,4), (1,3), (4,0))`, `(2: (0,4), (2,2), (4,0))`, `(3: (0,3), (3,0), (3,3))` has `A = 4` and `F_int = 6`, again ratio `3/2`. The line family gives `3/2` at `n = 4` (`A = 4`, `F_int = 6`).

### Structural notes and the two-reply frontier

- Two-reply cost-equals-distance games are online two-bin placement: capacities `(p, q) = (a-1, b-1)`, items of size `D` from a fixed coin set `S`, costs equal to sizes. `F_int` is the least total `C` of a multiset of coins from `S` whose subset sums avoid `[C-q, p]`, and `C >= p+q+1` always closes. The proven family has the maximal fixed cost `F_int = p+q+1` with `p = k`, `q = 2k-1` and `A = 2k+1`, giving ratio `3k/(2k+1) -> 3/2`.
- `A` alone is not bounded below by `(2/3)(p+q+1)`: coins `{1, k}` with `p = q = k-1` give `A = F_int = k`. So `F_int <= (3/2) A` cannot follow from `F_int <= p+q+1` and a lower bound on `A` alone.
- The addendum's union-of-truthful-paths bound `F_int <= c_1 + c_2 <= 2 A` is attained in the limit by the line family, so no universal bound below `2` holds for `M = 2`; and the two paths alone do not explain the `3/2` family (for `{(1,1),(2,2)}` with residuals `(2,2)`, `A = F_int = 2` while `c_1 + c_2 = 4`).
- CONJECTURE (not proved): two-reply `M = 2` games satisfy `F_int <= (3/2) A`. Every two-reply instance in ranges (1)-(3), (5) and the exploratory sweeps stays at or below `3/2`, the family above attains the limit, and the only `M = 2` families known to exceed `3/2` use a third reply point.
- Replay: `python3 scripts/cuberev-observation/bounded_rate_error/metric_two_point_search.py`, receipt `metric_two_point_search_receipt.txt`.
