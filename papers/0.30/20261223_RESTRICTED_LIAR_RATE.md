# The Price of a Lie for Restricted Questions

CUBE-REV 0.30 · 2026-12-23 · CR-ERROR-BELIEF (general theory behind CR-PHYSICAL-NOISE)

Status: lower bound **PROVED (written sketch below, not independently reviewed)**; matching upper bound **CONJECTURE**, supported by exact computation on small families. No Lean. Literature not yet checked beyond the sources named at the end.

## Question

`M` hypotheses, a fixed finite family of questions, each question a partition of the hypotheses (its answer is the block that contains the truth). Questions may be repeated, at most `e` answers are wrong, and a wrong answer may differ between repetitions. `D(e)` is the adaptive worst-case number of questions that identifies the truth. For a fixed family, what is `lim D(e)/e`?

For all binary questions and `M >= 3` the answer is 3 (the 1/3 threshold of Spencer and Winkler). The cube result of `20261223_CHANGING_ERRORS_EXACT_OPTIMUM.md` gives 12 for the cube family. Here is a candidate formula for every family.

## The rate

An *answer word* `w` picks one block `w_q` of every question `q`. Hypothesis `y` *misses* `q` if `y` is not in `w_q`. For a set `Z` of hypotheses let

    LP(w, Z) = min  sum_q t_q + sum_{z in Z} s_z
               s.t. sum_{q missed by y} t_q + s_y [y in Z] >= 1   for every hypothesis y,   t, s >= 0,

and `R_k = max_w min_{|Z| = k} LP(w, Z)`.

**Conjecture.** `D(e) = R_1 e + O(1)`.

`t` is a reading schedule per lie. All hypotheses except one, `z`, must be refuted `e+1` times; `z` may be refuted less, but every lie it still has costs one more question at the end. `R_2 <= R_1` always, since more slack is allowed.

## Lower bound: `D(e) >= R_2 e - O(1)`

Fix `w`. The adversary answers `w_q` as long as at least two hypotheses stay consistent with at most `e` wrong answers. Consider the first question `q` at which the answer `w_q` would leave at most one. Let `t` count the questions asked before it, and let `L` be the live set, with `|L| >= 2`.

Every hypothesis outside `L` has missed `w` at least `e+1` times. Every live hypothesis outside the block `w_q` has missed exactly `e` times. Pick a live `z` outside `w_q`, which exists, and answer with the block of `z`.

- If some live `y` lies in `w_q`, the game continues at best as a duel between `y` and `z`. A duel between two candidates with residuals `r_y, r_z` takes `r_y + r_z + 1` questions against the adversary that always contradicts the candidate with more residual.
- `((t + 1_q)/e, r_y/e, r_z/e)` is feasible for `LP(w, {y, z})` up to a factor `1 + O(1/e)`.
- So the total is at least `e LP(w, {y,z}) - O(1) >= e R_2 - O(1)`.
- If no live hypothesis lies in `w_q`, the same holds with `s = 0`.

Maximising over `w` gives the bound. It is the cube phantom argument with the phantom replaced by an arbitrary answer word.

## Evidence for the conjecture

`bash scripts/cuberev-observation/restricted_liar_rate/replay.sh` computes `D(e)` exactly by dynamic programming over residual vectors, together with `R_1` and `R_2` by linear programming over all answer words. Slopes are measured over the last `h` budgets, so they are finite-range estimates.

| hypotheses | families | budgets | slope = `R_1` = `R_2` |
|---|---|---|---|
| 3 | all, up to relabelling | `e <= 24` | 3 of 3 |
| 4 | all families of pairwise non-refining partitions, up to relabelling | `e <= 24` | 42 of 42 |
| 5 | 120 random | `e <= 12` | 120 of 120 |
| 6 | 25 random | `e <= 6` | 25 of 25 |

Observed rates: 2, 5/2, 3, 7/2, 4, 5. The families with 4 hypotheses exclude those in which one question refines another.

## A value function

For a state in which hypothesis `y` has `r_y - 1` errors left (`r_y = 0` if it is dead), let `f(r)` be the same expression with right-hand sides `r_y` instead of 1, over the live hypotheses. On 11 families with 4 hypotheses and about 2,000 sampled states with budgets up to 14, the exact value always satisfied

    f(r) - 1 <= D(state) <= f(r).

**Conjecture (strong form).** This holds for every family and every state. It would give the rate, and the policy that reads according to an optimal LP solution `t` at the maximising answer word is the natural candidate for the upper bound.

### Toward a proof: the potential drops by two in two questions

A proof of `D <= f` by induction needs a question that lowers `f` by 1 whatever the answer. That fails: for the family `{0},{1,2},{3}` and `{1},{2},{0,3}` at the start with `e = 8`, `f = 18`, and each question has an answer that leaves `f = 18`.

Two questions are enough on everything tested so far. From every sampled state the questioner can choose a question, and after any answer a second one, so that `f` drops by at least the number of questions asked. Checked on 668 states (11 families with 4 hypotheses, `e <= 8`) with `potential_steps.py`. This would give `D <= f` by induction. **CONJECTURE**, under wider test.

## Why it matters here

The cube theorem is the instance `R_1 = 12`. If the conjecture holds, every observation problem in this project with repeated noisy readings has a computable asymptotic price per error, and the hard part of each exact result is only the additive constant.

## Next

1. Prove the upper bound: a policy with `R_1 e + o(e)` questions. The switch policy of the cube paper is the case of codes of minimum distance 3, where the cheapest answer word is a phantom.
2. Decide whether `R_1 = R_2` always. No difference in 267 random families with 4 to 7 hypotheses and binary or ternary questions (`python3 -I r1_r2_search.py 1 300`, about 8 minutes, receipt `r1_r2_receipt.txt`; families with more than 400 answer words are skipped).
3. Check Spencer–Winkler, Dumitriu–Spencer (arbitrary channels) and the restricted-question literature for this formula.
