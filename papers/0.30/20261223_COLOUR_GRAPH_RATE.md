# Colour Graphs: Every Lie Costs n Questions

CUBE-REV 0.30 · 2026-12-23 · CR-ERROR-BELIEF / CR-CYCLE

Status: **PROVED** (written proof, no human review, no Lean). It uses the theorem of `20261223_RESTRICTED_LIAR_RATE.md`.

**Theorem.** Let `G` be a simple colour graph with `n >= 3` edges, known permutation sign and even orientation sum. With at most `e` changing errors and free choice among the `2n` addresses, `n(e+1) - 1 <= D_G(e) <= n e + A_G` for every `e >= 0`, with `A_G` independent of `e`. So `D_G(e)/e -> n`.

There is no degree condition. Stars, matchings and disconnected graphs are included. The exact formula for minimum degree 4 in `20261223_CHANGING_ERRORS_EXACT_OPTIMUM.md` is not replaced.

## Review of the GPT corollary

GPT's report `CUBE-REV_colour-graph-slope_20261223-033051-UTC_gpt.md` states `D_G(e) <= n e + 3n - 4` for maximum degree at most `n-1`, conditional on Theorem 2 of the asymptotic note. Claude rederived it and found it **correct**: the bound of Theorem 2 increases with `Lambda` since `e+3-2K > 0`, the coefficient of `K` at `Lambda = n-3` is 3, and all three resulting inequalities need exactly `n >= 3`. GPT gave no lower bound and excluded stars. The theorem above supplies the lower bound, and extends the slope to stars without an explicit constant.

## Proof

Two distinct legal states differ in at least 3 addresses. States at distance 3 differ by a 3-cycle of labels `{c,p},{c,q},{c,r}` next to a common colour `c`. Both facts are in the asymptotic note.

**Lower bound, `R >= n`.** Let `w` be a legal state with row 1 flipped. For each row `i`, flipping row `i` of `w` gives a legal state. These `n` states miss `w` in disjoint pairs of addresses, so weight 1 on each is allowed. Hence `R >= n` and `D_G(e) >= n(e+1) - 1`.

**Upper bound, `R <= n`.** By duality it is enough to give, for every word `w`, weights `t` on addresses of total at most `n` such that every legal state misses `w` on addresses of total weight at least 1. If `w` is legal, an extra slack of 1 may be spent on `w` itself.

1. `w` is legal: slack 1 and `t = 1/3` everywhere. Cost `1 + 2n/3 <= n`.
2. No legal state is within distance 1 of `w`: `t = 1/2` everywhere. Cost `n`.
3. A legal `u` differs from `w` only at address `a`. Let `c` be the colour next to `a` in `u`. If `u` has a label `{c, w_a}`, let `x` be the address of its colour `w_a`; otherwise let `x` be any other address. Put `t_a = 1`, `t_x = 2/3` and `t = 1/3` elsewhere. Cost `(2n+3)/3 <= n`. A legal `v` with `v_a != w_a` is covered by `a`. Otherwise `v != u` and `d(w,v) = d(u,v) - 1 >= 2`. If `d(w,v) >= 3`, the weight is at least 1. If `d(w,v) = 2`, then `v` is a 3-cycle of `u` that brings `w_a` to `a`. It moves the label `{c, w_a}`, so it changes `x`, and the weight is at least `2/3 + 1/3`. ∎

For the cube, `n = 12` gives the slope 12 without the switch policy.

## Check

`node scripts/cuberev-observation/restricted_liar_rate/graph_rate.mjs` (2 seconds, integers only) enumerates all legal states of 12 graphs with 3 to 6 edges, including stars with 3 to 6 edges. It verifies the lower-bound states and every cover of cases 1 and 3. Two controls are rejected as they must be: odd orientation sums allowed, and a graph with 2 edges.
