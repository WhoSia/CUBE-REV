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

## Result

Pending.

## Scope

Computes the constant of one written proof for three games. Claims nothing about the smallest `K`, the rate `ϱ`, or human review of the proof.
