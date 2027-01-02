# CUBE-REV 0.30

## Exact Adaptive Identification under Delayed Invariants: End-to-End Formal Verification & Structural Generalization

CUBE-REV studies exact query complexity for finite hidden states under restricted adaptive observations, with the fixed-center Rubik's Cube as its first fully specified physical instance. The project combines combinatorial reductions, certificate-producing search, executable policies, and Lean verification.

## Verified baseline — 0.29

**Exactly 19 paired observation frames are necessary and sufficient** in the following model: deterministic noiseless observations, one fixed edge sticker probe and one fixed corner sticker probe, both queried simultaneously after a legal face-turn word selected from prior replies. Legal turns are free; only frames are charged. The output is the original 48-moving-sticker coloring, not a shortest solution word.

- Final theorem: [`physical_paired_optimum_nineteen`](formal/029/PairedCornerClock.lean).
- Lower bound: [`physical_eighteen_impossible`](formal/029/PhysicalEighteen.lean), even with solved corners.
- Exact verified commit: [`1a720ad9937db08274874b33ea049e473613eae7`](https://github.com/WhoSia/CUBE-REV/commit/1a720ad9937db08274874b33ea049e473613eae7).
- [Read-only CI #45803745408](https://github.com/WhoSia/CUBE-REV/actions/runs/45803745408): success, 159 Lake build jobs, no `sorryAx` occurrences in the retrieved log.
- Trust boundary: `propext`, `Classical.choice`, `Quot.sound`, plus native evaluation of `fifty_two_frozen_roots_semantically_accepted`, `representative_prefixes_covered_source`, `joint_routes_checked`, `pair_actions_match`, and `Eighteen.checked`. These five finite checks are not native-free kernel proofs.

This is a computer-assisted exact theorem with disclosed evaluation dependencies. It is not a theorem about move-optimal solving, randomized expected cost, noisy sensors or larger cubes. Submission readiness remains separate from proof acceptance.

## Draft baseline — 0.30 (not submitted)

The 0.30 draft, [manuscript.tex](papers/0.30/changing_errors_manuscript/manuscript.tex), gives exact worst-case
costs for identifying a Rubik's Cube from single-sticker readings with at most e adversarial errors, and for
edge-labelled graph codes: the cube cost is 12(e+1) + 5((e+1) mod 2) readings for every e >= 1, both for
changing and for stationary errors. It also proves a general upper bound for codes of minimum distance 3 and
the fixed-schedule optimum, whose ratio to the adaptive cost tends to 4/3.

Status: draft with written proofs and independent programs; the written proofs have not yet been checked by
an independent human reader. The cube theorem for changing errors is formalised in Lean 4.34.1 in
`formal/030/CubeOptimum.lean` (`cube_optimum`); no external library, axioms `propext`, `Classical.choice`,
`Quot.sound`, no `sorry` or `native_decide`.

Reproduce the 0.30 checks:

```sh
cd scripts/cuberev-observation/exact_changing_errors
python3 check_manuscript_claims.py     # closed forms, Table 1, citation keys, Lean tokens, receipt milestones
python3 -I fixed_schedule.py
bash replay.sh                        # about 90 s; needs g++ and Node
cd ../../../formal/030 && lake build   # Lean 4.34.1
```

Related 0.30 theory: for every finite elimination game with changing errors that can always be finished, the exact worst-case cost stays within
a constant (depending on the game only) of a homogeneous rate
([note](papers/0.30/20261228_BOUNDED_RATE_ERROR.md); written proof, no human review, not in Lean). The constant that proof produces for the three named games is explicit but loose, K = 325,818 / 5.45e7 / 9.41e8 against a worst exact defect of 1 ([constant](papers/0.30/20261229_BOUNDED_RATE_CONSTANT.md)). For two hypotheses the rate is a minimum of finitely many linear programs, hence piecewise linear, ([pair rate](papers/0.30/20261230_PAIR_RATE.md)); the lower deficit is at most min(sum c_q, C(2+U^3)), and the upper excess at most C ([sharp question-count order](papers/0.30/20261230_PAIR_DEFICIT_SHARP_N.md)). An explicit unit-cost family with N=U=32B gives rho-D>=B ([unbounded deficit](papers/0.30/20261230_UNBOUNDED_PAIR_DEFICIT.md)), so the worst lower deficit for at most N unit-cost questions is Theta(N) when U is unrestricted. Fixed-N and fixed-U boundedness follow, but optimal U-only order remains open. Written proofs and finite checks, no independent review or Lean. For three hypotheses the pair argument does not extend by concavity: a preregistered small-state court falsifies the concave-function bound, with 31,560 violating lines in 40 of 240 games (336,806 in 116 before the 2026-12-31 boundary-guard erratum), and exhibits a convex kink of the rate ([M = 3 court](papers/0.30/20261230_M3_RATE.md); computation, no review). For a single question the three-hypothesis rate is the maximum of the three pair rates, `|D(kr) - k rho(r)| <= c`, hence piecewise linear and rational but not concave; the three-hypothesis yes/no identification game has `D(r) = sum r_i - 1` exactly and rate `sum r_i`, strictly above its pair maximum at `(1,1,1)` ([single-question rate](papers/0.30/20261231_M3_SINGLE_QUESTION_RATE.md); written proofs and finite checks, no review).

For predetermined schedules under changing errors, the rate is a finite minimum of rational LPs, with uniform additive rounding error at most the sum of query costs; a pair-axis-only game has a fixed/adaptive rate ratio of M−1 for M distinct equal-budget hypotheses ([fixed schedule rate](papers/0.30/20261230_FIXED_SCHEDULE_RATE.md); written proof and exact finite checks, no independent review or Lean). This does not establish polyhedrality for the general adaptive rate. For truthful observations with a metric noise cost, the predetermined cost is at most M times the adaptive cost, a scaled-discrete metric family attains a ratio tending to M/2, and for odd M explicit metric-noise counterexamples exceed (M+2)/3, ceil(M/2) and M/2 (an isolate family tends to M-1; for M=2 a three-point line-metric family has ratio 2-2/n (computed for n=2..40, written argument for all n pending review), approaching the upper bound 2, and a two-reply discrete family has A=2k+1, F_int=3k for every k>=2 (written proof), reaching 3/2 in the limit; the S(m,h) theorem is formalised in [MetricNoiseGap.lean](formal/030/MetricNoiseGap.lean)) ([addendum](papers/0.30/20261230_FIXED_SCHEDULE_RATE.md); finite checks, Lean 4 proof of S(m,h), no independent review).

Two-hypothesis metric component (2027-01-02): the written proof gives `A = 2k+1` and `F_int = 3k` for the family with residuals `(k+1, 2k)` and queries `(1,1), (k,k), (2k-1, 2k-1)` for every `k >= 2`, so `sup_{M=2} F_int/A >= 3/2`; with the addendum's `F_int <= M*A` and the three-point line-metric family (`2 - 2/n`), `sup_{M=2} F_int/A = 2` (the earlier guess of `3/2` is refuted). The conjecture that two-reply `M = 2` games satisfy `F_int <= (3/2)A` is not proved; exact sweeps found none above `3/2`. Reproduce: `python3 scripts/cuberev-observation/bounded_rate_error/metric_two_point_proof.py` · `metric_two_point_search.py` (receipts beside them; registered in the [P7 active-set manifest](g7/p7/active-set-manifest.json)).

## 0.30 research program

1. Preserve and independently reproduce the exact 0.29 result; reconcile active-set custody and the manuscript with the final theorem and its actual trust boundary.
2. Develop a finite-state framework for delayed invariant information: posterior fibers, restricted query complexity, side-information timing, and simultaneous auxiliary observations.
3. Extract structural explanations and simpler certificates or strategies from the Hall/Burnside/sign reductions; benchmark against the existing immutable certificates.
4. Generalize only when a precise theorem or counterexample supports the extension.

The 0.30 manuscript above states the draft theorems; the broader program below is not a claimed general
optimality theorem beyond what that draft states.

## Reproduce

Use Lean 4.34.1 (pinned by the package) and Python 3:

```sh
cd formal/029
python3 restore_pinned_data.py
python3 validate_19_corner_schedule.py
lake build
```

See the [formal package](formal/029/README.md), the 0.29 [working manuscript](papers/0.29/20261122_AX_LEAN_FIRST_PHYSICAL_IDENTIFICATION_WORKING.md), the 0.30 [draft manuscript](papers/0.30/changing_errors_manuscript/manuscript.tex), and [repository policy](REPOSITORY_POLICY.md). The pinned source bytes are restored from committed compressed data and verified against their digests.

## Research custody

- Single active branch: `research/current`. No bot-authored commits.
- [Notion research ledger](https://app.notion.com/p/422ef561cf92811c8d5dea6e254222db?pvs=204) records scientific decisions and evidence status.
- [Drive archive](https://drive.google.com/drive/folders/1xpUKiXclYvGGPMpE9dVDhp2lOc_YJzRS) preserves exact retired bytes and manifests. No removal without verified custody and dependency review.
- [Historical README at the pre-transition commit](https://github.com/WhoSia/CUBE-REV/blob/ad79a52ecbff844553ec8b89696aead6bc3d0711/README.md) retains the earlier research lineage.
- [P7 active-set manifest](g7/p7/active-set-manifest.json) is a strict inventory; the audit is not relaxed to hide unregistered changes.

## Map

[`core/`](core) · [`crates/`](crates) · [`data/`](data) · [`docs/`](docs) · [`formal/`](formal) · [`g7/`](g7) · [`papers/`](papers) · [`scripts/`](scripts)

## Start here

[AGENTS.md](AGENTS.md) · [CLAUDE.md](CLAUDE.md) · [REPOSITORY_POLICY.md](REPOSITORY_POLICY.md) · [archive_pointer.json](archive_pointer.json)

## Earlier README

The full chronology that used to be on this page is unchanged in [README at bde725ee](https://github.com/WhoSia/CUBE-REV/blob/bde725ee0dafcef721d68d18a2325ded7c5f8561/README.md). "Current" labels there describe their own dates.
