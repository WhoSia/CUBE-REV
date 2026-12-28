# Explicit Proof Constant of the Bounded-Rate Theorem

CUBE-REV 0.30 · 2026-12-29 · CR-ERROR-BELIEF

Status: pre-registered, then computed (see Result). Companion to `20261228_BOUNDED_RATE_ERROR.md`.

## Question (pre-registered)

The note `20261228_BOUNDED_RATE_ERROR.md` proves `|D(r) - ϱ(r)| <= K` for every elimination game and leaves the size of the best `K` open. Its proof prescribes a constant from the heights of the layered penalty `φ_L`. For the three named unit-cost games of its replay (`two-kink`, `three-sum`, `top-three`), what constant does the written proof produce, and how does it compare with the exact `D - G` table of the same games?

## Setup

- Games and exact tables as in `scripts/cuberev-observation/bounded_rate_error/audit.py` (`GAMES`, `exact_cost`): `two-kink` (M = 2, 2 questions, replies of size up to 2), `three-sum` (M = 3, 3 questions), `top-three` (M = 4, the three 2|2 pair splits). Unit costs `C = 1`, `U = 2`.
- Constant of the proof (section "Upper bound", last line): `C0 = 2C = 2`, `B = 4 C0 M U`, `b` = largest height of `φ_L` over every nonempty subset `L` of hypotheses, `κ = b/C`, and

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

Replay: `python3 scripts/cuberev-observation/bounded_rate_error/constant.py` (about 21 s; NumPy and SciPy via `audit.py`; output in `constant_receipt.txt`).

| game | M, U | b (largest height) | K (proof) | exact `D - G` (positive states) | worst `\|D - G\|` | K / worst |
|---|---|---|---|---|---|---|
| two-kink | 2, 2 | 1,024,000/33 ≈ 3.103e4 | 7,168,000/11 ≈ 651,636 | −1 .. −0.5 (3,600 states) | 1 | 6.5e5 |
| three-sum | 3, 2 | 95,846,400/11 ≈ 8.713e6 | 4,121,395,200/11 ≈ 3.747e8 | −1 .. −1 (13,824 states) | 1 | 3.7e8 |
| top-three | 4, 2 | 134,348,800,000/1463 ≈ 9.183e7 | 9,807,462,400,000/1463 ≈ 6.704e9 | −1 .. −1 (20,736 states) | 1 | 6.7e9 |

- The assumption check passes for all three games; the self-test confirms the arithmetic of `K` on a synthetic M = 2, U = 1 game (`K = 13b`).
- `b_L` increases with `|L|` in every game: two-kink, `|L|` 1: 3,879, `|L|` 2: 3.103e4; three-sum, 1: 1,164, 2: 6.625e4, 3: 8.713e6; top-three, 1: 1,552, 2: 8.833e4, 3: 1.162e7, 4: 9.183e7.
- At every state of the boxes `|D - G| <= K`, and the exact ranges reproduce the receipt of `20261228_BOUNDED_RATE_ERROR.md` (`two-kink` −1 .. −0.5; the other two −1 .. −1).

Read plainly: the written proof gives a finite constant, but it exceeds the worst exact defect seen on these boxes by factors of `6.5e5` to `6.7e9`. The constant is produced by the smallest non-nested face gap `γ` and the chained `ε_k`, so it is set by the arrangement's geometry, not by the game value. This says nothing about the smallest `K`; with unit costs `|2D(r) - D(2r)|` stayed at most 3 in all tables so far, and the true bound may be of that order.


## Scope

Computes the constant of one written proof for three games. Claims nothing about the smallest `K`, the rate `ϱ`, or human review of the proof.
