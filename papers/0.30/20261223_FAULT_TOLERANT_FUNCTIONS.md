# The Price of a Lie When Evaluating a Function

CUBE-REV 0.30 · 2026-12-23 · CR-ERROR-BELIEF

Status: both bounds of the theorem are **FORMALLY VERIFIED** in Lean, for integer packings and rational certificates (see Lean). The written proof has had no human review. Novelty is not established; see Literature.

## Result

`f` is a nonconstant function on all words `x = (x_1..x_n)` over finite alphabets. A question reads one letter and may be repeated. At most `E` answers are wrong, and wrong answers may change between repetitions. `D_E(f)` is the adaptive worst-case number of questions needed to know `f(x)`. This is the `E`-fault-tolerant query complexity of Kenyon and Yao.

`FC(f,x)` is the fractional certificate complexity: the least `sum t_q` with `t >= 0` such that `sum_{q : x_q != y_q} t_q >= 1` for every `y` with `f(y) != f(x)`. `FC(f)` is the maximum over `x`. By linear programming duality it is also the largest total weight on inputs `y` with `f(y) != f(x)` such that, for every `q`, those with `y_q != x_q` weigh at most 1.

**Theorem.** There is a constant `A_f` with, for every `E >= 0`,

    (FC(f)+1)(E+1) - 1 <= D_E(f) <= (FC(f)+1)(E+1) + A_f.

So one more allowed lie costs `FC(f)+1` questions on average. The lower bound is attained for every `E` by `AND_n`, whose known value is `n(E+1)+E`.

The theorem needs `f` to be defined on all words. For a partial function the lower bound still holds with `y` restricted to the domain. The upper bound with slope `FC(f)+1` is **REFUTED** there. Identify `x` in `{100, 010, 001}`: one letter certifies each input, so `FC = 1`, but the exact values are `D_E = 3(E+1) - 1` (checked for `E <= 10`), and the rate theorem of `20261223_RESTRICTED_LIAR_RATE.md` gives slope 3 with the answer word `000`. The proof fails in Step 2, which uses that the answer word is itself an input.

## Lower bound

Take `x` and weights `a_y` attaining `FC(f)`. The adversary answers `x_q` as long as some `y` in the support stays live. The potential `sum a_y r_y`, with `r_y = E+1-` (errors of `y`), starts at `FC(f)(E+1)` and falls by at most 1 per question. Consider the first question after which no `y` would be live. At that moment every live `y` has `r_y = 1` and disagrees with the answer, so the potential is at most 1 and at least `FC(f)(E+1)-1` questions have been asked. From here on the adversary answers `v_q` for one live `v`. The input `x` still has `E+1` errors to use up, so `E+1` more questions are needed. The sum is the bound.

**Lean.** `formal/030/FaultTolerantFunction.lean`, theorem `word_function_lower`. For any question type, any alphabet and any function on words: let `x` be a word, `l` a nonempty list of words with other values, `wt` integer weights and `s` an integer such that at every `q` the words of `l` that disagree with `x` weigh at most `s`. Then every strategy of depth `d` that resolves `f` against `e` changing lies satisfies `(weight + s)(e+1) <= s(d+1)`. Lean 4.34.1, no Mathlib, no `sorry`, no `native_decide`; axioms `propext`, `Classical.choice`, `Quot.sound`. The upper bound is `LieUpperBound.function_upper`: if every answer word is realized by some input and every input has a rational fractional certificate of size at most `Phi`, then depth `d` suffices whenever `(Phi+1)(e+1) + A < d + 1`, with `A = (Phi+1)(n^2 k + 2n) + n^2 k` for `n` letters over `k` symbols. Same Lean version and axioms. It uses the shorter potential argument of `20261223_RESTRICTED_LIAR_RATE.md` and includes the proof of `R <= FC(f)+1`. Linear programming duality, which gives a packing and a certificate of the same size `FC(f)`, is standard and not formalized.

## Upper bound

The proof is the one in `20261223_RESTRICTED_LIAR_RATE.md` with a different polytope. Hypotheses are the inputs, a class is a set of inputs with equal value, and the game ends when the live inputs lie in one class. For an input `v` outside a class `A` let

    P_v^A = { p >= 0 on A : sum_{y in A, y_q != v_q} p_y <= 1 for every q },   G_A = conv of the union of P_v^A over v outside A.

Let `P` be the set of `z >= 0` such that `z` restricted to every class `A` is in `G_A`, and for some word `w` every question `q` has `sum_{y_q != w_q} z_y <= 1`. `P` is a finite union of polytopes and is closed under decreasing coordinates. It is bounded, because `y` differs from every `v` outside its class. Let `mu_q(z)` be the minimum over letters `b` of `sum_{y_q != b} z_y`.

**Potential.** Define `B = conv P`, `V`, `C`, `K`, `F` and `T` as in that note. Steps 1 and 3 and the final count use only that `mu_q <= 1` on `P`, that `0` is in `P`, and that `F` falls by 1. They are unchanged. Step 2 must show: if inputs of two classes are live, the barycentre `c` of `T` has `mu_q(c) >= 1` for some `q`.

Suppose `mu_q(c) < 1` for every `q`, and let `w_q` be a letter attaining it. **The word `w` is an input.** Since two classes are live, there is a live `z0` in a class `A` that does not contain `w`. Raise `c_{z0}` by `d = 1 - max_q mu_q(c)`. The constraints for `w` still hold. On `A` the new point lies in `P_w^A`, because `w` is outside `A`. On the other classes nothing changes, and `c` satisfies their constraints because each `G` is convex. So the new point is in `P`, and the contradiction is the same as before. Hence `D_E(f) <= R(E+1) + A_f` with `R = max { sum z : z in P }`.

**`R <= FC(f)+1`.** Let `z` be in `P` with word `w` in class `A`. Let `t` be an optimal fractional certificate at `w`, so `sum t = FC(f,w)`, and put `t(S) = sum_{q in S} t_q` and `h_y = t({q : y_q != w_q})`. Then `h_y >= 1` for `y` outside `A`. Weighting the constraints of `w` by `t` gives `sum_y z_y h_y <= FC(f,w)`. It remains to show

    sum_{y in A} z_y max(0, 1 - h_y) <= 1.

This is linear in `z` on `A` and monotone, so it is enough to show it for `p` in `P_v^A` with `v` outside `A`. The certificate gives `t({q : v_q != w_q}) >= 1`. Choose `0 <= t' <= t`, supported on that set, with total exactly 1. If `q` is in the support and `y_q = w_q`, then `y_q != v_q`. So `t'({q : y_q != v_q}) >= 1 - t'({q : y_q != w_q}) >= 1 - h_y`. Weighting the constraints of `P_v^A` by `t'` gives `sum_y p_y max(0, 1 - h_y) <= 1`. ∎

## Computation

`bash scripts/cuberev-observation/fault_tolerant_function/replay.sh` (about 2 minutes).

- Exact `D_E(f)` for all nonconstant boolean functions up to symmetry. On 2 variables (3 functions, `E <= 20`) and 3 variables (13 functions, `E <= 6`), `D_E(f) - (FC(f)+1)(E+1)` is `-1` or `0`. On 4 variables (221 functions, `E = 0` only) it reaches `+1`, so `A_f = 0` is false in general. Functions on fewer variables are included.
- `partial_counterexample.py`: exact values for the partial function above.
- `R = FC(f)+1` by linear programming on these 237 functions and on 150 random functions of 4 variables.
- `FC` was an integer in all these cases, so a fractional value has not been tested by exact game values.

A second AI model reviewed the proofs of this note and of the colour-graph note. It found no error in the main theorems and found the partial-function counterexample above, which an earlier draft had listed as open. With its own code it also compared exact values for functions on a 3 by 3 grid with any number of values. This is not a human review.

## Partial functions: a bracket, not a rate

Let `f` be defined on a set of words `X`. In the definition of `G_A` let `v` range over all words outside `A`, including words outside `X`, and call the resulting maximum `R_all`. Then

    (FC(f)+1)(E+1) - 1 <= D_E(f) <= R_all (E+1) + O(1).

**PROVED** (written). Only Step 2 changes. If the answer word `w` is outside `X`, it lies in no class, so any live hypothesis may be raised, and `P_w^A` is among the sets that define `G_A`. The general potential theorem behind this is formal (`LieUpperBound.upper`); this instance is not. For total functions `R_all = FC(f)+1`, and for identification `R_all` is the `R` of the companion note.

In exact data for small `E` both inequalities look strict. For the words `9, 15, 2, 12, 5` (bits of 4 letters) with values `1, 0, 0, 1, 0`, the exact values are `D_E = 3E+2` for `E <= 12`, while `FC(f)+1 = 5/2` and `R_all = 4`. Restricting `v` to `X` gives `R_dom = 5/2` here, which is below the measured slope 3, so `R_dom` does not look like an upper bound. These slopes are measured on finitely many `E`, not proved. In 350 random partial functions the measured slope was always between `FC(f)+1` and `R_all`; it equalled `FC(f)+1` in 346 of them (`partial_rates.py`, slopes over the last 4 to 6 budgets). The exact rate is **OPEN**. `20261224_PARTIAL_FUNCTION_RATE.md` proves a better lower bound that matches all the computed slopes and conjectures that it is the rate.

## Literature

- Kenyon and Yao (1990) introduced the model. Through Maharjan and Watson (2022), whose text was read by an extraction tool and not in full: they prove `D_E(f) = O(n + C(f) E)` with `C(f)` the certificate complexity, and the generic bound `D(f)(E+1)+E` is Lemma 1 there. No exact slope was reported in that extraction. The original of Kenyon and Yao has not been read.
- `FC` and its duality are standard (Tal, ITCS 2013, Definitions 5.1 and 5.3; read through an extraction tool).
- The searches of 2026-12-23 found no statement of the theorem. This does not establish novelty.

## Next

1. The constant `A_f`. Is `D_E(f) <= (FC(f)+1)(E+1) + D(f)` always true? No counterexample in the data above; not proved.
2. The exact rate for partial functions, inside the bracket above.
3. An exact game value for a function with non-integral `FC`.
