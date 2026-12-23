# CUBE-REV 0.30 — Error-Budget Parity-Factored Beliefs

**Date:** 2026-12-13 KST
**Status:** exact algebraic factorization + deterministic micro-model audit + full-cube sector-DP controls. Not a Lean theorem, CI certificate, global adaptive policy, sensor trial, or human-cognition result.

## 1. Question and model lock

Given a fixed-center legal 3×3×3 cube, each observation frame reads one edge sticker and one corner sticker. The observer may choose the next edge/corner addresses adaptively from the previous replies. Legal turns are free. The current hidden state is the initial cube state.

Two adversarial substitution metrics are kept distinct:

- **Individual-sticker budget** `e`: at most `e` returned sticker symbols are substituted over the complete transcript. If both symbols in one frame are wrong, that consumes two units.
- **Paired-frame budget** `e`: at most `e` frames are corrupted. A frame consumes one unit if either or both of its two returned symbols are wrong.

This is not an erasure model, persistent sensor failure model, unknown-move model, stochastic sensor model, or model of human cognition.

The 3×3 legal state space factors into an edge sector and a corner sector. Each sector has its own permutation parity and orientation constraint; legality couples the sectors only by equality of their permutation parity. The coordinate conventions use the edge and corner type arrays in [`sticker-cube.mjs`](https://github.com/WhoSia/CUBE-REV/blob/357ca444688b0188c41fb1afac8059cf89db397b/scripts/cube/sticker-cube.mjs). The corner orientation coordinate in this DP is the additive inverse of the `toCubieState` orientation index; negation preserves the zero-sum twist constraint and gives the same legal state set.

## 2. Exact error-budget factorization

Let a realized history be

`H = ((i_t,j_t,y^E_t,y^C_t))_{t=0}^{T-1}`,

where `i_t` is the queried edge sticker address, `j_t` is the queried corner sticker address, and `y^E_t,y^C_t` are the reported symbols. The query sequence may be adaptive; once a history is fixed, the realized addresses are fixed data.

For a legal edge assignment `E`, define its edge mismatch set

`M_E(E;H) = { t : E[i_t] != y^E_t }`.

For a legal corner assignment `C`, define

`M_C(C;H) = { t : C[j_t] != y^C_t }`.

For permutation parity `p`, define the disjoint sector fibres:

- `E[p,a]`: edge assignments of parity `p` with `|M_E| = a`;
- `C[p,b]`: corner assignments of parity `p` with `|M_C| = b`;
- for frame errors, `E[p,A]` and `C[p,B]` instead use the exact mismatch masks `A=M_E`, `B=M_C`.

### Theorem 1 — individual-sticker budget

The exact legal-state belief after `H` is the disjoint union

\[
\mathcal B_e^{\rm sticker}(H)
=\bigsqcup_{p\in\{0,1\}}
\bigsqcup_{a,b\ge0:\ a+b\le e}
E[p,a]\times C[p,b].
\]

**Proof.** Every legal full state has a unique edge assignment, corner assignment, and common permutation parity `p`. Its total number of substituted sticker replies is exactly `|M_E|+|M_C|`. Thus it is consistent with budget `e` iff its unique pair of sector fibres satisfies `a+b<=e`. Conversely, every pair in a displayed product has matching parity and total mismatch count at most `e`, hence is a legal state consistent with the history. Uniqueness of parity and mismatch counts makes the union disjoint.

The exact posterior cardinality is therefore

\[
N_e^{\rm sticker}(H)=
\sum_{p=0}^1\sum_{a+b\le e}
|E[p,a]|\,|C[p,b]|.
\]

### Theorem 2 — paired-frame budget

For paired-frame substitutions, the exact belief is

\[
\mathcal B_e^{\rm frame}(H)
=\bigsqcup_{p\in\{0,1\}}
\bigsqcup_{A,B:\ |A\cup B|\le e}
E[p,A]\times C[p,B].
\]

**Proof.** A frame is corrupted iff its index belongs to at least one of the sector mismatch sets. The number of corrupted frames is therefore `|M_E union M_C|`. The same parity and uniqueness argument as Theorem 1 proves both inclusions and disjointness.

Its exact cardinality is

\[
N_e^{\rm frame}(H)=
\sum_{p=0}^1\sum_{|A\cup B|\le e}
|E[p,A]|\,|C[p,B]|.
\]

These are exact identities for arbitrary fixed or adaptive realized query histories. They do not approximate the posterior by a product that forgets the shared parity or the global error budget.

## 3. Exact sector dynamic program

For a sector with `n` cubies and orientation modulus `r` (`r=2` for edges, `r=3` for corners), process spatial cubie slots in order. A DP state records:

`(used-label mask, permutation parity, orientation residue, error signature)`.

When assigning unused cubie label `j` with orientation `o` to the next slot:

- update permutation parity by the number of already-used labels greater than `j`, modulo two;
- add `o` to the orientation residue modulo `r`;
- add the number of local mismatching observations for the individual-sticker metric, or OR the local mismatching-frame mask for the paired-frame metric;
- prune signatures already exceeding `e`.

Only terminal states with every label used and zero total orientation residue are accepted. The edge and corner terminal fibres are combined only within equal permutation parity, using Theorem 1 or 2.

For individual-sticker errors, the sector signature has only `e+1` possible values. For paired-frame errors, only masks with at most `e` bits need be retained, so there are

\[
\sum_{k=0}^{e}\binom{T}{k}
\]

possible signatures. The DP counts sector assignments; it does not enumerate the full cube state space.

A query's exact successor partition is obtained by refining each sector fibre by the predicted symbol at the proposed address, then taking the same parity/error-budget product. The micro-court verifies this partition, not merely the parent cardinality.

## 4. Executed validation

### 4.1 Exhaustive 3-edge / 3-corner micro-court

The independent finite model has 648 legal parity-coupled states. A deterministic adaptive query rule generated 72 histories: 2 error metrics × budgets `e=0,1,2` × 12 seeded histories.

For every history:

- direct complete-state filtering equals the exact edge/corner fibre product;
- sector-DP fibre counts equal explicit sector enumeration;
- all 54 possible next paired queries have exactly matching direct and factored response partitions.

Results: 72 scenario-level dual-sector DP checks, 72 exact candidate-set checks, and 3,888 successor-query partition checks; all passed.

### 4.2 Cardinality-only compression is still invalid

Two different histories can have identical complete per-parity, per-error-signature fibre cardinalities and the same total posterior size, yet have different next-query branch profiles. The executable negative controls find this for both metrics at `e=1`:

- individual-sticker metric: 72 candidates in each history; for next query `(edge 0, corner 3)`, branch profiles differ;
- paired-frame metric: 120 candidates in each history; the same next query has branch profiles `(40,28,26,14,12)` and `(40,26,26,14,14)`.

Therefore neither total belief size nor the histogram of sector error-fibre sizes is a sufficient adaptive-policy state. Exact candidate structure or an equivalent successor-preserving representation must be retained.

### 4.3 Full 3×3 sector-DP controls

The full coordinate factors have:

- edge states per permutation sign: `12!/2 × 2^11 = 490,497,638,400`;
- corner states per permutation sign: `8!/2 × 3^7 = 44,089,920`;
- total legal full-cube states: `43,252,003,274,489,856,000`.

A solved state `A` and a legal same-corner edge 3-cycle `B` differ at exactly three edge stickers. A transcript is constructed to be at distances `(2,1)` from `(A,B)` in the 24-frame one-pass schedule. Exact sector DP returns candidate counts `0,1,3` at budgets `e=0,1,2` for both error metrics.

The same transcript is extended to the 46-frame fixed schedule: each edge and corner sticker is read twice, except two stickers in one edge cubie and two stickers in one corner cubie, which are read once. The transcript is at distances `(2,3)` from `(A,B)`. Exact sector DP returns candidate counts `0,0,1` at budgets `e=0,1,2` for both metrics.

An independent C++20 frame-mask DP also tested eight seeded legal full-cube states, each with two corrupted paired frames (both edge and corner replies changed in each frame), under the 46-frame schedule. All eight posteriors were singletons.

These are exact posterior counts for the specified transcripts and schedule. They are not an exhaustive proof of the global fixed-schedule theorem; that proof remains in the earlier physical paired-noise record. They do not construct a global adaptive `e=2` policy.

## 5. Relation to existing work and scope

This extends the noiseless parity-factored belief and successor-partition work in [R14-P6](https://github.com/WhoSia/CUBE-REV/blob/357ca444688b0188c41fb1afac8059cf89db397b/scripts/cuberev-observation/audit_r14_p6_symbolic_belief_branch_court.py) by adding a global adversarial error budget and two distinct error metrics. It also builds on the fixed physical paired-noise theorem and the opposite-sign phantom lower-bound record:

- [fixed physical paired-noise proof package](https://drive.google.com/file/d/1T8kDNXjDCp1sIUt_ETWZGE0l273i3eNW/view)
- [opposite-sign phantom and adaptive lower-bound package](https://drive.google.com/file/d/11RPt8XFxvnhmxzEDasTjzUPYEpK7Xyf6/view)

The Hellerstein et al. (2022) SBFE paper is a methodological donor only. Its independent Bernoulli input bits, Boolean-function evaluation objective, and expected query cost are not the same model as structured cube-state identification under adversarial substitutions. No SBFE adaptivity-gap theorem is transferred. It motivates keeping expected-cost optimization as a separate, explicitly prior-dependent objective.

The noise subtrack is an enabling formal sensing model. It does not establish a claim about human cognition, human observation behavior, physical sensor reliability, or general reversible systems.

## 6. Current claim ceiling and next gate

**Established here:** exact parity-factored posterior identities for both error metrics; an exact sector DP; exhaustive micro-model checks; full-cube exact posterior counts for specified transcripts; and a counterexample to error-fibre-cardinality-only policy compression.

**Not established:** a global adaptive optimum for `e=2`; a global mean-optimal policy; Lean formalization; a new GitHub CI pass; a physical sensor trial; human-subject evidence; novelty against all prior literature.

The next algorithmic gate is to implement color-refined sector fibres for all 24 edge and 24 corner addresses, compute exact successor partitions without enumerating full states, and then run a bounded minimax / expected-cost search. The expected-cost lane must state its prior and error-generation law explicitly. After this enabling step, reconnect to `CR-ORIGIN` / `CR-HUMAN`; do not let the sensing subtrack silently replace the original behavior question.
