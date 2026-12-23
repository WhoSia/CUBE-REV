# Changing Errors: The Adaptive Cost Is 12e + O(1)

CUBE-REV 0.30 · 2026-12-23 · CR-PHYSICAL-NOISE / CR-ERROR-BELIEF / CR-CYCLE

Status: **PROVED (written derivation, not independently reviewed)**, with finite controls listed at the end. No Lean proof, no novelty claim.

Update: the gaps of 2 and 6 below are closed in `20261223_CHANGING_ERRORS_EXACT_OPTIMUM.md`, where `D(e)=L(e)`. The analysis here is still used there.

## Results

`D(e)` is the deterministic worst-case adaptive number of paired frames that identifies a legal cube state when at most `e` replies are wrong and wrong replies may change between repeated reads of the same address. `L(e) = 12(e+1) + 5((e+1) mod 2)` is the inherited phantom lower bound for `e >= 1`.

**Theorem 1.** For every `e >= 4`, in both the individual-sticker and the paired-frame error model,

    L(e) <= D(e) <= L(e) + 2   (e odd),      L(e) <= D(e) <= L(e) + 6   (e even).

Equivalently `D(e) <= 12e+14` for odd `e` and `D(e) <= 12e+23` for even `e`. Hence `lim D(e)/e = 12`. This replaces the inherited upper `24(floor(e/2)+1)+e`, whose slope is 13. For example `e=8` goes from 113..128 to **113..119**, and `e=9` from 120..129 to **120..122**. Exact equality with `L(e)` for `e >= 8` stays OPEN. The exact values for `e <= 7` are better than Theorem 1 and are unchanged; Theorem 1 does not use them or their finite two-error certificate.

**Theorem 2 (codes).** Let `C` be a code of length `N >= 6` and minimum Hamming distance at least 3 over any finite alphabet. Suppose that for every word `w` having a codeword within distance 1, at most `Lambda` codewords are at distance exactly 2 from `w`. Put `k = floor(e/2)`. Coordinate queries with at most `e` changing errors identify the codeword within

    max( N(k+1) + 2 - 3[e even],  max_{1<=K<=floor(e/3)+1} (N-3-2Lambda)K + 2e + 2 + Lambda(e+3) )

reads. If `Lambda < N/2 - 3` the first term dominates for all large `e`, and the slope is `N/2`.

**Theorem 3 (colour graphs).** Let `G` be a simple colour graph with `n` edges, `v` non-isolated vertices and all non-isolated degrees at least 4, with known permutation sign and even orientation sum. For all sufficiently large `e` the adaptive cost satisfies

    S_G(e) <= D_G(e) <= S_G(e) + 2 (e odd),   S_G(e) + v (e even),

where `S_G(e) = n(e+1) + (n-v-1)((e+1) mod 2)` is the inherited stationary optimum. So `D_G(e)/e -> n`. The inherited fixed-schedule optimum `F_G(e) = 2[k'+(n-3)ceil(k'/3)]`, `k'=2e+1`, has slope `4n/3`, so the asymptotic adaptivity ratio is exactly **4/3** for every such graph.

## Policy

For each coordinate keep the reply counts. The lead symbol is a most frequent reply, changed only when another symbol becomes strictly more frequent. `w` is the lead word, `m_i >= 0` is the lead count minus the second largest count, `b_i` is the number of non-lead replies, `B = sum b_i`, `r = e - B`. Write `m_1 <= m_2 <= ...` for the sorted margins. While reading, always read a coordinate of smallest margin. Before each read test:

- **S1**: some codeword is within distance 1 of `w`, and `m_1+m_2+m_3 > r`.
- **S2**: no codeword is within distance 1 of `w`, and `m_2+m_3 > r`.

Finish after S1: while two candidates are alive, read a coordinate where two of them differ. Finish after S2: keep reading the smallest-margin coordinate `c` fixed at the stop.

## Proof of Theorem 2

**Accounting.** A word that differs from `w` on a set `S` has at least `B + sum_{i in S} m_i` errors. The number of reads satisfies `T <= sum m_i + 2B`, since reads at `i` equal `(lead - second) + b_i + second` and `second <= b_i`. Each read either raises one margin by 1 with `B` unchanged, or raises `B` by 1 and lowers that margin by at most 1. In particular `B + m_1` and `B + m_1 + m_2` never decrease.

**The reading phase.** Let `sigma` be the state before its last read. Its margins and `B` are meant below. Let `K` be the largest margin seen up to `sigma`.

1. `m_2 >= K-1`. When margin `K` first appeared, the coordinate read had the smallest margin `K-1`, so all margins were at least `K-1`. Afterwards only a smallest margin is read, so at most one margin is ever below `K-1`.
2. `B + m_1 >= K-1`, because each unit by which a margin fell below `K-1` cost one unit of `B`.
3. `sigma` did not stop, so `m_2 + m_3 <= e - B` (if that failed, S1 or S2 would hold). With item 1, `B <= e - 2K + 2` and `K <= k+1`.
4. `T <= m_1 + (m_2+m_3) + (N-3)K + 2B <= m_1 + e + B + (N-3)K`.

This also shows termination: `T` is bounded at every state that does not stop.

**After S2.** Every live codeword is at distance exactly 2 from `w`: distance at least 3 costs at least `m_1+m_2+m_3 > r`. Its support contains `c`, since any pair avoiding `c` costs at least `m_2+m_3 > r`. Two live codewords with the same symbol at `c` would be within distance 2 of each other, so their symbols at `c` are distinct. Each has at most `rho <= e-B-m_1-m_2` errors left (values at `sigma`, by monotonicity). After `2rho+1` further reads of `c`, two survivors would each need `rho+1` replies equal to their own symbol, which is impossible. The total is at most

    T + 1 + 2rho + 1 <= (N-3)K + 3e + 2 - (B+m_1) - 2m_2 <= (N-6)K + 3e + 5.

With `N >= 6` and `K <= k+1` this is `N(k+1)+2` for odd `e` and `N(k+1)-1` for even `e`. If only one codeword is live, the total is at most `T+1 <= (N-4)K+2e+2`, using `B+m_1 <= e-m_3 <= e-K+1`; this is no larger.

**After S1.** Live codewords are within distance 2 of `w`. At most one, `u`, is within distance 1. At most `Lambda` are at distance 2. If `sigma` already had a codeword within distance 1 of its lead word, then `m_1+m_2+m_3 <= e-B`. Otherwise the last read changed the lead word, which needs `m_1 = 0`, and item 3 gives the same inequality. So `T <= e + B + (N-3)K`, and items 1 and 2 give `3(K-1) <= e`. In the finish each read contradicts at least one live candidate, and a candidate with residual `rho` is contradicted at most `rho+1` times. The residual of `u` is at most `e-B-m_1`, that of a distance-2 word at most `e-B-m_1-m_2`. The total is at most

    T + 1 + (e-B-m_1+1) + Lambda(e-B-m_1-K+2)
      <= (N-3)K + 2e + 2 + Lambda(e-2K+3).

If no distance-2 word is live, drop the `Lambda` term. This is the second term of the theorem. ∎

## Proof of Theorems 1 and 3

Fix a bijective pairing of the 24 edge and 24 corner addresses. The paired words form a code with `N=24` and minimum distance 3. All distance-3 pairs are common-colour edge 3-cycles, with at most two neighbours for a given address and replacement symbol (inherited, and re-enumerated here). If `u` is within distance 1 of `w` and `v` at distance 2, then `d(u,v)=3`, so `d(u,w)=1`; at the address where `u` and `w` differ, `v` agrees with `w`. Hence `Lambda <= 2`. The second term is at most `17(floor(e/3)+1)+4e+8`, which is at most the first for `e >= 4`: it is below `12e+14` for odd `e >= 5` and below `12e+23` for even `e >= 4`. The lower bound is the inherited opposite-sign phantom bound. A paired-frame policy also handles individual-sticker errors, and the lower bound corrupts edge replies only, so both models follow.

For a graph, `N = 2n`. Words of equal sign differ by an even label permutation or by an even number of flips. Two flips change 4 addresses. A label permutation that changes only 3 addresses is a 3-cycle in which consecutive labels share a colour. Three distinct pairwise-meeting edges of a simple graph form a triangle or a star. The triangle case changes the orientation sum by 1, so it is illegal. The star case replaces `a` by `b` next to the common colour `c`, and the third edge can be chosen in `deg(c)-2` ways. So the minimum distance is 3 and `Lambda <= maxdeg-2`. All non-isolated degrees being at least 4 gives `maxdeg-2 < n-3`, which is the domination condition of Theorem 2. Then `N(k+1)+2 = n(e+1)+2` for odd `e`, and `N(k+1)-1 = n(e+2)-1 = S_G(e)+v` for even `e`. The lower bound is the inherited clique phantom. ∎

## Why the obvious version stops at 12.5

Stopping only when `m_1+m_2 > r` leaves at most one candidate. In exploratory dynamic programming of that abstract game (`N` from 3 to 24, small `e`) the exact values had slope `(N+1)/2`, that is 12.5 for the cube (COMPUTATIONALLY VERIFIED on those cases only; not part of the replay). Near the end the adversary spends errors on one coordinate, which keeps `m_1 - r` constant while each error costs a read. S2 stops earlier. The remaining candidates then share that coordinate and carry different symbols there, so reading it separates them at no extra slope.

## Controls

`bash scripts/cuberev-observation/dynamic_error_margin/replay.sh` (g++ with C++20, Python 3; about 15 s) reproduces `receipt.txt`.

- `margin_policy_dp`: exact worst case of the policy in the abstract S2 game, `N=24`, `e=1..60`. For `e` from 2 to 60 it equals the bound, so the analysis of this policy is tight in that abstraction.
- `exhaustive_small_codes`: every adversarial reply sequence on 42 explicit codes (`N=6..8`, alphabets 2 and 3, `e=2..5`). All are within the bound, and the claimed structure of the live set holds at every stop. A minimum-distance-2 control must fail, and does.
- `cube_adversary`: 48 distance-3 neighbours and at most two per address and symbol, by enumeration; 3,000 complete paired-cube runs against five heuristic adversaries for ten budgets between 4 and 17, all decoded correctly within the bound. This is a stress test, not an exhaustive search.
- `graph_rivals`: minimum distance and `Lambda = maxdeg-2` for K5, K6, K222, K44, with K3 as a no-star control.

## Limits and next question

Computation and legal turns are free, addresses are freely routable, and errors are adversarial. Nothing here concerns physical sensors or people. Repetition with coherent answers is a known idea in search with lies; the literature has not been checked for this result.

Open: close the gap of 2 for odd `e` and 6 for even `e`. For even `e` the stationary policy saves reads because only the pairs inside six disjoint K4 blocks matter, while S2 asks for all pairs. A stopping rule that uses the actual repair supports is the natural next step.
