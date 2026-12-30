# Explicit Proof Constant of the Bounded-Rate Theorem

CUBE-REV 0.30 · 2026-12-29 · CR-ERROR-BELIEF

Status: pre-registered, then computed (see Result). **Corrected 2026-12-30:** the first version used `B = 4 C0 M U`, twice the `B = 4CMU = 2 C0 M U` of the proof, and took for `U` the largest sum of a reply vector instead of its largest entry. That made `K` too large by factors 2, 6.9 and 7.1. The verdict is unchanged; all numbers below are the corrected ones. Companion to `20261228_BOUNDED_RATE_ERROR.md`.

## Question (pre-registered)

The note `20261228_BOUNDED_RATE_ERROR.md` proves `|D(r) - ϱ(r)| <= K` for every elimination game and leaves the size of the best `K` open. Its proof prescribes a constant from the heights of the layered penalty `φ_L`. For the three named unit-cost games of its replay (`two-kink`, `three-sum`, `top-three`), what constant does the written proof produce, and how does it compare with the exact `D - G` table of the same games?

## Setup

- Games and exact tables as in `scripts/cuberev-observation/bounded_rate_error/audit.py` (`GAMES`, `exact_cost`): `two-kink` (M = 2, 2 questions, replies of size up to 2), `three-sum` (M = 3, 3 questions), `top-three` (M = 4, the three 2|2 pair splits). Unit costs `C = 1`; the largest entry of a reply is `U = 2, 1, 1`.
- Constant of the proof (section "Upper bound", last line): `C0 = 2C = 2`, `B = 4CMU = 2 C0 M U`, `b` = largest height of `φ_L` over every nonempty subset `L` of hypotheses, `κ = b/C`, and

      K = b + M b + M κ (C0 M U + C).

- Heights of `φ_L` are computed by `penalty()` of `audit.py` (exact `Fraction` arithmetic) with box `C0 = 2` and `need = B`: `b_L = max h_L`, `b = max_L b_L`.
- Exact table: `D` from `exact_cost` over residuals up to 60, 24, 12 for M = 2, 3, 4; compare `D(r) - G(r)` only on states with all residuals positive, where `G` is the rate of the full live set (as in the note's receipt).

## Prediction (pre-registered)

1. The assumption check passes (every open set has a question all of whose replies lower a member) for all three games.
2. `b` grows with `|L|` and is attained on the full set; number of heights above `10^4`, below `10^9`.
3. The explicit `K` is finite, `K >=` worst `|D - G|` at every state of the box; `K` is larger than the observed worst by more than a factor `10^4` in each game.
4. The exact ranges reproduce the earlier receipt: `two-kink` `-1 .. -0.5`, `three-sum` `-1 .. -1`, `top-three` `-1 .. -1`.

**FAIL** if the assumption check fails, if some state has `|D - G| > K`, or if the exact ranges differ from the earlier receipt.

## Result — PASS

Replay: `python3 scripts/cuberev-observation/bounded_rate_error/constant.py` (about 12 s; NumPy and SciPy via `audit.py`; output in `constant_receipt.txt`).

| game | M, U | b (largest height) | K (proof) | exact `D - G` (positive states) | worst `\|D - G\|` | K / worst |
|---|---|---|---|---|---|---|
| two-kink | 2, 2 | 512,000/33 ≈ 1.552e4 | 3,584,000/11 ≈ 325,818 | −1 .. −0.5 (3,600 states) | 1 | 3.3e5 |
| three-sum | 3, 1 | 23,961,600/11 ≈ 2.178e6 | 599,040,000/11 ≈ 5.446e7 | −1 .. −1 (13,824 states) | 1 | 5.4e7 |
| top-three | 4, 1 | 33,587,200,000/1463 ≈ 2.296e7 | 1,377,075,200,000/1463 ≈ 9.413e8 | −1 .. −1 (20,736 states) | 1 | 9.4e8 |

- The assumption check passes for all three games; the self-test confirms the arithmetic of `K` on a synthetic M = 2, U = 1 game (`K = 13b`).
- `b_L` increases with `|L|` in every game: two-kink, `|L|` 1: 1,939, `|L|` 2: 1.552e4; three-sum, 1: 291, 2: 1.656e4, 3: 2.178e6; top-three, 1: 388, 2: 2.208e4, 3: 2.904e6, 4: 2.296e7.
- At every state of the boxes `|D - G| <= K`, and the exact ranges reproduce the receipt of `20261228_BOUNDED_RATE_ERROR.md` (`two-kink` −1 .. −0.5; the other two −1 .. −1).

Read plainly: the written proof gives a finite constant, but it exceeds the worst exact defect seen on these boxes by factors of `3.3e5` to `9.4e8`. The constant is produced by the smallest non-nested face gap `γ` and the chained `ε_k`, so it is set by the arrangement's geometry, not by the game value. This says nothing about the smallest `K`; with unit costs `|2D(r) - D(2r)|` stayed at most 3 in all tables so far, and the true bound may be of that order.


## Scope

Computes the constant of one written proof for three games. Claims nothing about the smallest `K`, the rate `ϱ`, or human review of the proof.
