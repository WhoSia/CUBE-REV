# CUBE-REV clean-room VeriPB 3.0 `dom` witness (column dominance)

Independent, std-only Python re-derivation of the VeriPB 3.0 dominance
(`dom`) step for **column dominance** on the hitting-set model, plus an
acyclic deletion-ledger verifier and negative controls.

**Clean-room statement.** The instance comes from the edge12 transducer and
the frozen 1,192-row source family re-derived from sticker geometry in
`../mstar_horizon/cube_model.py`. No code or data from `scripts/cuberev-019/**`
is imported or read.

**Honest boundary (UNVERIFIED).** The official `veripb` binary is **not**
installed or run here (no release binary; `cargo install veripb` cannot
link). The `.pbp` fragments are written against the published VeriPB 3.0
augmented grammar (VeriPB/CakePB documentation, SAT Competition 2026, §5.4.2,
§5.5.1) and are checked by the std-only checker in this directory, which
implements the `dom` obligations and the autoprove rules used. The
`def_order` transitivity/reflexivity lines are emitted in the documented
shape but are not re-checked by `dom_check`; the order used is a linear-form
comparison and is therefore a preorder.

## What is checked

Instance: 1,192 rows (the frozen source family), 1,477 columns = distinct
coverage types of the 18^4 length-4 HTM words on those rows, `Sep(t)` = row
bitmask covered by column `t`. Database: rows 1..1192 are the pair constraints
`sum_{c covers A} x_c >= 1`, ID 1193 is the cardinality bound `K: sum_c ~x_c >= n - k`
(k = 33). A column `t` is dominated when `Sep(t)` is a strict subset of `Sep(tp)`.

* **Legal witness** `sigma = {x_t -> 0, x_t' -> 1}` for the derived constraint
  `C = ~x_t >= 1` (x_t = 0). Obligations of VeriPB 3.0 §5.4.2 without a
  specification (order `O(u,v) = 2u1 + u2 <= 2v1 + v2` on `z = (x_t, x_t')`,
  objective `f = sum_c x_c`, strict because `w1 > w2`):
  - (5.6a) `DB + {~C} |- C|sigma, O(z|sigma, z), f|sigma <= f`
  - (5.6b) `DB + {~C} + O(z, z|sigma) |- bottom`
  The four non-autoproven goals (`#1` order, `#2` negated order, `#3`
  `f|sigma <= f`, `1193` `K|sigma`) are discharged by explicit `pol` lines;
  all 1,192 row goals are autoproven because `x_t'` -> 1 makes every row of
  `Sep(t)` tautological after substitution (`Sep(t) subset Sep(t')`).
* **Rejected weak witness** `sigma = {x_t -> 0}` alone: it fails on exactly
  `|Sep(t)|` row goals (rows of `Sep(t)` lose their only true literal).
* **Acyclic deletion ledger**: every `pin` (the dom step deriving `x_t = 0`)
  completes before the first pair deletion; a row deletion `C_p` by `C_q`
  needs `Sep(p)\Pins subset Sep(q)\Pins` and `q` alive and never deleted
  later, so mutual (cyclic) deletion `p<-q<-p` is rejected.

Measured on the instance (k = 33): 154 dominance pairs (153 with non-empty
`Sep(t)` and one empty column), 154/154 legal-witness checks pass with 1,192
autoproven row goals each, 153/153 weak witnesses rejected with exactly
`|Sep(t)|` failures, ledger: 154 pins + 46 pair-dominance row deletions
(duplicate reduced neighbourhoods `Sep(p)\Pins`), accepted.

## Files

| file | role |
|---|---|
| `pb.py` | pseudo-Boolean literal-normal-form arithmetic (add/cancel, scale, weaken, negate, implies) |
| `pol_run.py` | minimal VeriPB `pol` reverse-Polish evaluator (`+`, `*`, `w`, literal axioms, relative IDs) |
| `hs_instance.py` | clean-room edge12 L=4 instance: partitions -> coverage types -> `Sep(t)`; row neighbourhoods |
| `col_dom.py` | column dominance `Sep(t) subset Sep(t')`, dominance pairs, maximal columns |
| `dom_goals.py` | cores DB, order/objective evaluation, goal constraints, autoprove rules |
| `dom_pbp.py` | `generate` side: witness sigma, `pol` script and VeriPB 3.0 PBP fragment (`def_order`, `load_order`, `dom ... subproof`) |
| `dom_check.py` | independent checker of one `dom` step (obligations 5.6a/5.6b, autoprove subset) |
| `deletion_order.py` | acyclic deletion-ledger verifier (order, soundness, alive, cycle rules) |
| `verify_dom.py` | entry point: all pairs + weak-witness controls + ledger; prints `CUBE_REV_VERIPB_DOM_VERIFY_PASS` |
| `negative_controls.py` | seven controls (A-G), all must be rejected; prints `..._ALL_REJECTED` |

## Run

```bash
cd cleanroom/veripb_dom
python3 verify_dom.py [--out report.json] [--pbp-dir pbp]
python3 negative_controls.py
```

`verify_dom.py` takes about 20 s (instance build 0.6 s; 154 pairs x 2 witnesses).
