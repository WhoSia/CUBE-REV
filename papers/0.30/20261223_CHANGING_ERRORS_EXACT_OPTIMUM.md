# Changing Errors Cost No More Than Stationary Errors: The Exact Adaptive Optimum

CUBE-REV 0.30 · 2026-12-23 · CR-PHYSICAL-NOISE / CR-ERROR-BELIEF / CR-CYCLE

Status: Theorem 1 is **FORMALLY VERIFIED** in `formal/030` (Lean 4.34.1, no Mathlib, no `sorry`, no `native_decide`; axioms `propext`, `Classical.choice`, `Quot.sound`). `CubeOptimum.cube_optimum` states that for every `e >= 1`, `d` adaptively chosen frames suffice if and only if `d >= 12(e+1)+5((e+1) mod 2)`, for both error models. Theorem 3 for `e = 2` and `e >= 4` is `SwitchPolicy.switch_upper_bound`. Theorem 2 is **PROVED (written derivation, not independently reviewed)**; only its arithmetic (`graph_parameters`) is formal.

What the formal statement assumes: reachable states are given by the standard cubie conditions (`CubeModel.Legal`), any edge address may be paired with any corner address in a frame, and computation and turns are free. `formal/030/check_model.mjs` compares the Lean label tables with a geometric simulator. No novelty claim. Builds on `20261223_CHANGING_ERRORS_ASYMPTOTIC_OPTIMUM.md` (below: AO), whose reading-phase analysis was re-derived line by line here, and closes the gaps of 2 and 6 left open there.

## Results

`D(e)` is the deterministic worst-case adaptive number of paired frames that identifies a legal cube state when at most `e` replies are wrong and wrong replies may change between repeated reads of one address.

**Theorem 1.** For every `e >= 1`, in both the individual-sticker and the paired-frame error model,

    D(e) = 12(e+1) + 5((e+1) mod 2).

So `D(8)=113`, `D(9)=120`, `D(10)=137`. This is also the inherited optimum for stationary wrong answers: letting the errors change does not raise the worst case.

What each case rests on: all cases are proved below and none uses the earlier finite two-error certificate; `e=1` is one full scan, and `e=3` has its own short policy. The lower bound is the opposite-sign phantom bound, re-derived below. The count of at most two distance-3 neighbours per address and symbol is a finite enumeration (AO).

**Theorem 2 (colour graphs).** Let `G` be a simple colour graph with `n` edges, `v` non-isolated vertices and all non-isolated degrees at least 4, with known permutation sign and even orientation sum. For every `e >= 1`,

    D_G(e) = S_G(e) = n(e+1) + (n-v-1)((e+1) mod 2).

**Theorem 3 (codes).** Let `C` have length `N >= 6` and minimum distance at least 3 over any finite alphabet, and let `Lambda` be as in AO. For a word `w` with no codeword within distance 1, let `G_w` be the graph on the coordinates whose edges are the two-element supports of the codewords at distance 2 from `w`. Let `tau` be the maximum over such `w` of `N` minus the size of a largest coordinate set spanning at most one edge of `G_w`. For `e = 2` and `e >= 4`, with `k = floor(e/2)`, the cost is at most the maximum of

- `Nk + max(tau, 5)` for even `e`, or `max(N(k+1), Nk+8)` for odd `e`;
- the near-codeword term `max_{1<=K<=floor(e/3)+1} (N-3-2Lambda)K + 2e + 2 + Lambda(e+3)`.

## Policy

Keep the AO policy: read a coordinate of smallest margin, and test S1 and S2 before each read. Add one rule, tested after them.

- **Switch**: if every margin equals `k`, leave the margin rule. Let `B` be the number of non-lead replies.
  - `e` odd and `B = 0`: read every coordinate once more and decode.
  - otherwise: read the coordinates outside a largest set `U` spanning at most one edge of `G_w`, until one codeword is left.

The AO analysis is tight for the AO policy. It lost its 2 or 6 reads only after this moment, by asking the margin rule to rule out all pairs.

## Proof of Theorem 3

Notation as in AO: lead word `w`, margins `m_1 <= m_2 <= ...`, `B`, `r = e-B`. A word differing from `w` on `S` has at least `B + sum_{i in S} m_i` errors, and `T <= sum m_i + 2B`.

**At the switch.** All margins are `k` and neither S1 nor S2 fired. Since S2 did not fire (or a near codeword exists and S1 did not fire), `2k <= e-B`. So `B = 0` for even `e` and `B <= 1` for odd `e`. For `e = 2` and `e >= 4` we have `3k > e-B`: words at distance 3 or more are dead, and a codeword within distance 1 of `w` would have triggered S1. So every live codeword is at distance exactly 2 from `w`, with at most `e-B-2k` errors left.

- *`e` odd, `B=0`.* `T = Nk`, one error is left. One full scan contains at most one error, and codewords differ in at least 3 places, so the scan leaves one codeword. Total `N(k+1)`.
- *`e` odd, `B=1`.* `T <= Nk+2`, no errors are left, and the closing tail below costs at most `tau <= N-2`. Total at most `N(k+1)`.
- *`e` even.* `T = Nk`, no errors are left. Total at most `Nk + tau`.

**Closing tail.** All further replies are true. If a reply at `c` differs from `w_c`, every live codeword has `c` in its support. Two of them with the same symbol at `c` would be within distance 2 of each other, so the reply leaves one codeword. If all replies outside `U` agree with `w`, the live supports lie inside `U`, and there is at most one.

**Finishing before the switch.** A margin can only become `k+1` by reading a coordinate of smallest margin `k` when all margins are `k`. The switch happens first, so the largest margin before the last read of the reading phase satisfies `K <= k`. AO bounds the S2 branch by `(N-6)K + 3e + 5`, or `(N-4)K + 2e + 2` when one codeword is live. With `N >= 6` and `K <= k` both are at most `Nk+5` for even `e` and `Nk+8` for odd `e`. The S1 branch is bounded in AO by the second term, unchanged. ∎

## The closing graph

**Lemma.** For the edge code of a colour graph as in Theorem 2, every `w` with no codeword within distance 1 has a set of `v+1` addresses spanning at most one edge of `G_w`. Hence `tau <= 2n-v-1`.

*Proof.* A row is the pair of addresses of one edge cubie. All degrees are at least 4, so `2n >= 4v`.

1. If some row of `w` is not an edge of `G`, every support meets that row. The other `2n-2` addresses span no edge.
2. If two rows of `w` carry the same label, every support meets those two rows. The other `2n-4 >= v+1` addresses span no edge.
3. Otherwise `w` assigns each label once. A support inside one row must flip that row: it keeps the permutation sign and changes the orientation sum. A support meeting two rows changes one address in each. Neither row can keep its label, so the two labels are exchanged; they share exactly one colour `c`, which both rows keep. This reverses the permutation sign and keeps the orientation sum. So only one kind can occur for a given `w`.
   - Row flips: `G_w` is contained in a perfect matching, and one address per row gives `n >= 2v >= v+1` addresses spanning no edge.
   - Exchanges: every edge of `G_w` joins two addresses of `V_c`, the addresses whose partner shows `c`. The `v` sets `V_c` partition the addresses. One address from each, plus one more, spans at most one edge. ∎

**Theorem 2** follows: `N = 2n`, `N(k+1) = n(e+1)` for odd `e`, and `2nk + 2n-v-1 = S_G(e)` for even `e`. The terms `Nk+5` and `Nk+8` are smaller, because `n >= 2v >= 10`. AO gives `Lambda <= M-2`, `M` the maximum degree.

*The near-codeword term is never larger, for `e=2` and every `e>=4`.* The degree sum gives `2n >= M+4(v-1)`, and `v >= M+1`, so `2n >= 5M`. Put `r = e+3-2K`; then `r >= 3` and `r >= K`. The claim is `n(r-2) + E >= Mr + K - 4`, where `E = n-v-1` for even `e` and `0` for odd `e`. If `r >= 4`, then `2n(r-2) - 2Mr >= M(3r-10) >= 4(3r-10) >= 2r-8 >= 2K-8`. If `r = 3`, then `e = 2K` with `K <= 3`, and `2n + 2(n-v-1) >= 2M+8v-8-2v-2 >= 6M+2K-8` because `v >= M+1`. (`graph_parameters` in Lean.) The case `e=1` is one full scan, and `e=3` is treated below. The lower bound is next.

**Lower bound, re-derived.** Let `w` come from a legal word by exchanging two labels that share a colour. This keeps the orientation sum and reverses the sign, so by case 3 of the Lemma the legal words at distance 2 have as supports exactly the pairs inside each `V_c`. Answer every read from `w`, and put `h = e+1`. A pair stays live while its two read counts sum to less than `h`; two live pairs make recovery impossible, and the answers can then be completed with a truth of the adversary's choice. In a block of size `d >= 4` ruling out every pair costs at least `d ceil(h/2) - (h mod 2)`. If exactly one pair survives, one of its counts is below `h/2`, so every count outside the pair is at least `ceil(h/2)`. Let `x` be the smallest of these. The two counts in the pair are at least `h-x`, and the cost is at least `2h+(d-4)x`, which saves at most 1 for odd `h` and nothing for even `h`. Only one block may keep a pair, so the total is at least `n(e+1)` for odd `e` and `n(e+2)-v-1` for even `e`, that is `S_G(e)`. This uses only fixed wrong answers, so it holds for stationary errors too. Degree at least 4 is needed in the step `(d-4)x`. For the cube, take `w` with solved corners and answer corner reads truthfully.

**The cube.** Pair the 24 edge and 24 corner addresses bijectively. Two different corner words differ in at least 4 stickers: at least two rows differ, and each differing row differs in at least two. Take `w` with no codeword within distance 1.

- If two codewords at distance 2 have different corner words, both corner words are at distance exactly 2 from that of `w` with disjoint discrepancy sets, and the same holds for any two corner words that occur. A support containing a two-element corner discrepancy set equals it, so `G_w` is a matching and 12 coordinates span no edge.
- If all share one corner word, let `S` be its discrepancy set. For `|S| = 2` there is one support. For `|S| = 1` all supports share a coordinate, and the other 23 span no edge. For `S` empty the permutation sign is fixed and the Lemma applies to the octahedron, `n=12`, `v=6`.

So `tau <= 17` for every pairing. With `Lambda <= 2` the near-codeword term is at most `17(floor(e/3)+1) + 4e + 8`, which is at most the claimed value for `e=2` and every `e>=4`: the values are 33, 58, 62, 83, 87 for `e=2,4,5,6,7` against 41, 65, 72, 89, 96, and for `e>=8` it is at most `(29/3)e + 25 <= 12e+12`. A paired-frame policy also handles individual-sticker errors, and the lower bound corrupts edge replies only. This proves Theorem 1. ∎

## Three errors

For `e=3` the switch argument fails, because a distance-3 word can still be live when all margins are 1. A direct policy needs `2N` reads for every code of minimum distance 3 with `2 Lambda + 2 <= N` in which every codeword `x` has two coordinates that never lie together in the support of a codeword at distance 3 from `x`. Colour graphs satisfy both: `2(M-2)+2 <= 2n`, and the two addresses of one row never lie in such a support. So `D_G(3) <= 4n = S_G(3)`, and 48 for the cube.

Scan every coordinate once and let `w` be the result. A live codeword at distance `d` from `w` has `3-d` errors left. When finitely many candidates remain, read coordinates where two of them differ; candidates with residuals `rho_i` need at most `sum(rho_i+1) - 1` reads.

- *No codeword within distance 1.* Two live codewords have at most 2 errors left together and differ in 3 places, so a second scan decides.
- *`w` is a codeword `x`.* Every rival is at distance 3 with no errors left. Let `p, q` be two coordinates that no rival changes together. Read all coordinates except `p`, `q` and one more. If every reply agrees with `w`, only `x` is left after `N-3` reads. Suppose the reply number `t <= N-3` is the first to differ, say `a` at `i`. Read `i` up to two more times; a reply other than `a` leaves only `x`. After two more `a`, no live word has an error left. Read the unread coordinates except `p` and `q`, which are `N-t-2`. A live rival differs from `x` in two unread coordinates that are not `{p,q}`, and two live rivals differ in at least three unread coordinates, so one of the reads separates each pair. The total is `t+2+(N-t-2) = N`.
  (Correction: the first version, commit `89177b5`, counted at most `floor((N-t)/2)` rivals after the deviation, claiming disjoint supports. That is false for non-binary codes, including the colour graphs. The Lean proof for the cube never used it.)
- *A codeword `x` differs from `w` exactly at `j`.* It has 2 errors left. At most `Lambda` codewords are at distance 2, with 1 error left; they agree with `w` at `j`. Words at distance 3 have none left. Read `j`. If the reply is not `w_j`, at most `2+2 Lambda` further reads follow. If it is `w_j`, read `j` again; if that reply is not `w_j`, at most `2+Lambda` further reads follow. If both replies are `w_j`, then `x` has no error left and all other live words agree with `w` at `j`. Choose `i != j` outside the supports of the distance-2 words, which is possible since `2 Lambda + 1 < N`. Read the remaining `N-2` coordinates once. Any two live words differ there more often than they have errors left: `x` and a distance-2 word differ in 2 places and have 1 error; two distance-2 words differ in 3 places and have 2; the other pairs have at most 1 and differ in at least 2. The total is `N`. ∎

## Controls

`bash scripts/cuberev-observation/exact_changing_errors/replay.sh` (g++ with C++20, Node; about 75 s) reproduces `receipt.txt`.

- `switch_policy_dp`: exact worst case of the policy in the abstract no-near-codeword game, `N=24`, tail 17, for `e=2..80`. It equals `L(e)` every time, and margin `k+1` is never reached.
- `exhaustive_switch_codes`: every adversarial reply sequence on 66 explicit codes (`N=6..8`, alphabets 2 and 3, `e` in 2, 4, 5, 6). All are within Theorem 3, and the claimed structure holds at every switch. Two controls must fail and do: minimum distance 2, and a closing tail one read too short.
  S1 and S2 are latched here, as in the proof: once one fires, its finish runs to the end. Repeating the test after each finishing read, as the AO programs do, gives the same worst case on all 66 codes. That is a finite comparison, not a proof of equivalence.
- `closing_graphs.mjs`: all words at distance 2 from a reference labelling for the octahedron, K5, K6 and K44, which is every relevant `w` up to symmetry. Cliques give exactly `v+1`; every other `w` leaves more room.
- `three_errors`: every reply sequence after the first scan on 56 small codes that satisfy the hypotheses, 29 of them non-binary (bound `2N`, attained), and 10,800 runs on the cube code (bound 48, attained).
- `cube_switch_runs`: 4,160 runs on the full paired cube code, edges and corners, for 13 budgets from 2 to 21. All decode correctly within `L(e)`, and the phantom adversaries reach `L(e)` at each budget. This is a stress test, not an exhaustive search.

## Limits and next questions

Computation and legal turns are free, addresses are freely routable, and errors are adversarial. Nothing here concerns physical sensors, random errors or people. The model is the fault-tolerant decision tree of Kenyon and Yao (1990), applied to identification with non-binary replies; the generic bound there is `D(0)(e+1)+e`.

Low degrees: for any simple graph with `n >= 4` and maximum degree `M <= n-2`, Theorem 3 gives `D_G(e) <= n(e+1)` for all sufficiently large odd `e`, and `D_G(e) <= n(e+2)-2` for all sufficiently large even `e`. This is an upper bound only; the lower bound above needs degrees at least 4.

Open: degrees below 4 in Theorem 2; minimum distance `d > 3`; expected cost; a Lean proof of the closing-graph Lemma for general colour graphs.
