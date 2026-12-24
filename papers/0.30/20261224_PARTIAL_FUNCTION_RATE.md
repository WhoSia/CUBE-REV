# The Price of a Lie for Partial Functions

CUBE-REV 0.30 · 2026-12-24 · CR-ERROR-BELIEF

Status: the lower bound is **FORMALLY VERIFIED** in Lean in its stronger form, Theorem 2; no human review. That it is also the upper bound is a **CONJECTURE**; in every computed case `D_E - R*(E+1)` stayed between -1 and 1. The same formula for unequal starting residuals is **REFUTED**; Theorem 2 gives a better lower bound (see The last rival), but the corrected formula is also **REFUTED** at some unequal states by `20261224_LIE_SCALING_AND_THIRD_PHASE.md`. The computations are **COMPUTATIONALLY VERIFIED** for the listed finite ranges only. Novelty has not been checked.

## Setting

`X` is a finite set of hypotheses and `f` a nonconstant function on `X`. A question `q` has the answer `q(y)` when the truth is `y`; hypotheses with different values of `f` are separated by some question. Questions may be repeated, at most `E` answers are wrong, and wrong answers may change between repetitions. `D_E(f)` is the adaptive worst-case number of questions after which `f` of the truth is known. A partial function on words is the case where `q` reads a letter. Identification is the case where `f` is injective.

This is the open item of `20261223_FAULT_TOLERANT_FUNCTIONS.md`: the rate `lim D_E/E` lies between `FC(f)+1` and `R_all`, and neither is right in general.

## The formula

An answer word `w` fixes one answer `w_q` per question. A *target* is a pair `(A, v)`: a class `A` of `f` and a hypothesis `v` outside `A`. Let

    L(w; A, v) = max sum_y x_y   over x >= 0 on X with, for every q,
                 sum { x_y : q(y) != w_q } <= 1   and   sum { x_y : y in A, q(y) != q(v) } <= 1,

    R*(f) = max over w of min over (A, v) of L(w; A, v).

`L` is infinite when some `y` outside `A` agrees with `w` everywhere. For each `w` some target is finite, because all hypotheses that agree with `w` lie in one class. By duality `L(w; A, v)` is the least `|t| + |s|` such that `t` questions answered by `w` eliminate everything outside `A`, and `t` answered by `w` together with `s` answered by `v` eliminate `A`.

**Theorem.** `D_E(f) >= R*(f)(E+1) - 1` for every `E >= 0`.

**Conjecture.** `D_E(f) <= R*(f)(E+1) + O(1)`. So `R*(f)` would be the exact rate.

## Proof

Fix `w`. Let `r_y = E + 1 - (errors of y)`, and call `y` live if `r_y >= 1`. The strategy cannot stop while two classes are live.

*Phase 1.* The adversary answers `w_q` as long as two classes stay live afterwards. If this never ends, there is nothing to prove. Otherwise let `q` be the first question at which `w_q` would leave live hypotheses in at most one class, and let `t` be the number of questions before it. If live hypotheses would remain, let `A` be their class. If none would remain, let `A` be the class of any live hypothesis. Two classes are live now, so choose a live `v` outside `A`. Every live hypothesis outside `A` would be eliminated, so it has residual 1 and disagrees with `w_q`.

Take `x` attaining `L = L(w; A, v)`. It is finite for this target: a `y` outside `A` that agrees with `w` everywhere would survive `w_q`. The first family of constraints says that `sum x_y r_y^+` has dropped by at most `t`. By the same constraint at `q`, the live hypotheses outside `A` now contribute at most 1. Hence `sum_{y in A} x_y r_y^+ >= L(E+1) - t - 1`.

*Phase 2.* From `q` on, the adversary answers `q(v)`. Then `v` stays live, so the strategy cannot stop before all of `A` is eliminated. By the second family of constraints each question lowers `sum_{y in A} x_y r_y^+` by at most 1. So at least `L(E+1) - t - 1` further questions are asked, and the total is at least `L(E+1) - 1 >= (min over targets)(E+1) - 1`. ∎

The target is chosen by the course of the game and not by the adversary, which is why the minimum over targets stands inside. The same proof from any state `r` with at least two live classes gives `D(r) >= max_w min_{(A,v)} max <x, r> - 1`, with targets and hypotheses restricted to live ones. For unequal residuals this bound is not sharp; see the next section.

## The last rival

In Phase 1 the hypothesis `v` stays live until the end, so it is the last one outside `A` to die. The formula above ignores this: it lets the strategy name a `v` that would have died earlier.

For a state `r` and live hypotheses only, let `L+(w; A, v)` be the supremum of `<x, r>` under the same constraints as `L`, except that `x_v` may have any sign, and

    V(r)  = max over w of min over (A, v) of L(w; A, v),      so V(1,...,1)  = R*,
    V+(r) = max over w of min over (A, v) of L+(w; A, v),     so V+(1,...,1) =: R+.

`V+ >= V`, because the constraints are weaker. In the dual, a free `x_v` says that the questions answered by `w` use up `v` exactly, and do not overshoot.

**Theorem 2.** `D(r) >= V+(r) - 1` for every state `r` with two live classes. In particular `D_E(f) >= R+ (E+1) - 1`.

*Proof.* The proof above works with any feasible `x` for the target that occurs. The weight of `v` always counts, because `v` is live during all of Phase 1. All other weights are nonnegative, so hypotheses that are already dead only make the constraints stronger than needed. Hence the live weights that miss an answer `w_q` add up to at most 1, the potential falls by at most 1 per question, and at the critical question the live hypotheses outside `A` contribute at most 1. Phase 2 uses only weights in `A`. If `L+` is unbounded, the argument would give arbitrarily long games, so such a target does not occur. ∎

**Lean.** `formal/030/PartialFunctionLower.lean`, theorem `last_rival`: for any types of questions, answers, hypotheses and values, a finite list `l` of hypotheses, an answer word `w`, and any state with two possible values of `f`, every strategy of depth `d` that resolves `f` against `e` changing lies has a target `(A, v)`, with `v` and a member of `A` possible, such that every feasible integer `x` with common denominator `s` satisfies `sum x_y r_y <= s(d+1)`. Weights of hypotheses that are already excluded may be taken as 0, which gives the bound over live hypotheses only. That a rational linear program has a rational optimum, which turns this into the stated maximum, is standard and not formalized. Lean 4.34.1, no Mathlib, no `sorry`, no `native_decide`; axioms `propext`, `Classical.choice`, `Quot.sound`. Build with `lake build` in `formal/030`. The first Theorem is the case `x_v >= 0`.

**The state version of the conjecture is REFUTED.** Take the words `0000, 0101, 0110, 1001, 1010, 1100, 1111` with values `0, 0, 1, 0, 1, 1, 1` and residuals `k(1, 1, 2, 1, 2, 2, 2)`. Then `V = 4k` and `V+ = 9k/2`, so `D(r) - V(r) >= k/2 - 1` is unbounded. The exact values for `k = 1..6` are `4, 9, 13, 18, 22, 27`, against `V = 4, 8, 12, 16, 20, 24`.

The reason is visible at `w = 0100`. The value 4 comes from the rival `1001`. But `1001` and `0101` have equal residuals, and wherever they differ `0101` agrees with `w`. So `1001` never outlives `0101` and cannot be the last rival. Against the possible last rivals `0000` and `0101` the weights on the seven words, in the order above,

    (1/2, 1, 1/2, 0, 1/2, 1/2, 0)   and   (1, 1/2, 1/2, 0, 0, 1/2, 1/2)

have value `9k/2`. The bound `D(r) >= 9k/2 - 1` for every `k >= 1` is **FORMALLY VERIFIED** (`seven_words`), with one integer weight vector for each last rival. The value `V = 4k` comes from the exact rational programs and is not formalized.

The same defect shows as a failure of monotonicity. Giving a hypothesis one more residual cannot help the strategy, so `D` is monotone. `V` is not: when a rival dies the minimum runs over fewer targets, and `V` can jump up. A formula that is not monotone cannot be exact. In all computed states `V+` was monotone.

**Corrected conjecture: REFUTED** by Theorem 3 of `20261224_LIE_SCALING_AND_THIRD_PHASE.md`. It said `D(r) = V+(r) + O(1)` for every state. Whether `R+` is the exact rate from the uniform start is still OPEN.

**OPEN: is `R+ = R*` for every function?** The conjecture `D_E <= R*(E+1) + O(1)` needs it, since `R+ > R*` for a single function would refute it by Theorem 2. No such function was found. The example above has `R+ = R* = 3`.

## Relation to the known rates

- **Always `R* >= FC(f)+1`.** Let `x0` attain `FC(f)`, with an optimal packing on the other classes, and put `w = x0`. If `x0` is outside `A`, then `L` is infinite. If `x0` is in `A`, add weight 1 on `x0` to the packing. The first constraints do not see `x0`. In the second, only `x0` has weight in `A`.
- **Total functions: `R* = FC(f)+1`.** The theorem with the upper bound of the companion note gives `R* <= FC(f)+1`.
- **Identification: `R* = R`** of `20261223_RESTRICTED_LIAR_RATE.md`. With `A = {y}` the second constraint is `x_y <= 1`, and the dual program is `R_1` there.
- **Partial functions:** `R* <= R_all` by the theorem and the upper bound there. The conjecture is therefore proved whenever `R* = R_all`.
- **The gap `R* - FC(f) - 1` is unbounded.** Identifying one of `n` unit words has `FC = 1` and, with `w = 0`, `R* >= n`.

For the function on the words `1001, 1111, 0100, 0011, 1010` with values `1, 0, 0, 1, 0` the companion note measured slope 3 against `FC+1 = 5/2`. The word `w = 1011` has `min L = 3`, so `D_E >= 3E + 2` for all `E`. **PROVED**, given the exact rational programs. Equality holds for `E <= 14` by exact computation. The matching upper bound for all `E` follows from `D_0 = 2` (Corollary 2 of `20261224_LIE_SCALING_AND_THIRD_PHASE.md`), so `D_E = 3E + 2`.

## Computation

`bash scripts/cuberev-observation/partial_function_rate/replay.sh` (about 4 minutes). Game values come from dynamic programming over all residual vectors, and the programs are solved in exact rational arithmetic.

| functions | largest `E` | `D_E - R*(E+1)` | `R* > FC+1` |
|---|---|---|---|
| all 125 partial boolean functions on 3 letters, up to permuting letters, flipping letters and exchanging the two values | 5 to 12 | in `[-1, 0]` | 0 |
| 150 random, 3 letters over 3 symbols, 6 words, up to 3 values | 9 | in `[-1, 0]` | 9 |
| 150 random, 5 binary letters, 6 words, 2 values | 9 | in `[-1, 0]` | 1 |
| 80 random, 4 letters over 3 symbols, 7 words, 2 values | 6 | in `[-1, 0]` | 5 |

For two functions the state version was compared with the game value at all 32,193 states with residuals up to 7. The difference is again in `[-1, 0]`. The offset can be larger with more words. The partial function with value 0 on `0110, 1111, 1100, 1010` and 1 on `0111, 0100, 1000, 1011` has `R* = FC + 1 = 3` and `D_E = 3(E+1) + 1` for `E <= 4`.

Both formulas were compared with exact game values at every state in a box of residuals. "Lowered" counts pairs of states where one more residual lowers the formula.

| functions | residuals up to | states | `D - V` | `D - V+` | `V` lowered | `V+` lowered |
|---|---|---|---|---|---|---|
| the seven words above | 3 | 16,065 | `[-1, 1/2]` | `[-1, 0]` | 15 | 0 |
| 40 random, 4 binary letters, 5 words | 4 | 111,840 | `[-1, 0]` | `[-1, 0]` | 0 | 0 |
| 40 random, 3 letters over 3 symbols, 6 words | 3 | 157,428 | `[-1, 0]` | `[-1, 0]` | 0 | 0 |
| 40 random, 5 binary letters, 7 words | 2 | 76,576 | `[-1, 0]` | `[-1, 0]` | 0 | 0 |

The random rows do not separate the formulas: such states are rare, which is why the earlier searches missed them. `R+ = R*` held in exact arithmetic for 6,000 random functions with 8 or 9 words. Floating-point searches outside the replay found no exception in about 870,000 random functions with 9 or 10 words, nor in about 530,000 functions built around the example above.

For Theorem 2 and the example, another AI agent of the same model family checked the proof and used its own code. It found no error, confirmed the example, and found `D - V+` in `[-1, 0]` at 2,768 random states. It also found `R+ = R*` for all 2,997 boolean functions on at least 3 words of 3 binary letters. This is not an independent human review.

Before that, a second AI agent of the same model family reviewed the first proof with its own code (floating-point programs). It found no error in the Theorem and no counterexample to the conjecture in about 3,700 systematically enumerated or random families with 3 to 12 hypotheses, up to 4 classes and up to 5 answers, and in about 45,000 unequal starting states. It missed the refuting states above. The ranges are short for 7 or more hypotheses (`E <= 6`), so a small excess in the slope would not show there. The corrections it asked for are included. This is not an independent human review.

## Why the known upper bound proof does not apply

The potential argument of the companion notes uses a value that is a maximum of linear functions of `r`. Here it is a maximum over words of a minimum over targets of such maxima, and it need not be convex.

A repair would show that an adversary who mixes two answers to one question gains nothing. For a single word this is **REFUTED**. For the words `0210, 0211, 1002, 1102, 0001, 1110` with values `0, 1, 0, 1, 0, 0` and the answers `0, 1, 0` to questions 2, 3 and 4, the minimum over targets is `7/4` for both pure answers to the first question and `2` for the equal mixture. Other pure words do better here. In a separate hill-climbing search (about 8.9 million evaluated functions or states, floating point, not in the replay) no mixture of two answers at one question, with shares 1/3, 1/2 or 2/3, beat the best pure word. So a proof has to compare different words.

## Next

1. The upper bound with `V+` fails at some states (`20261224_LIE_SCALING_AND_THIRD_PHASE.md`): there the adversary gains by changing its word more than once. For the uniform start it is open.
2. Decide whether `R+ = R*` always.
