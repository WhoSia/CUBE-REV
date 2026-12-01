# Core Preservation Note — Physical Paired Identification and the Delayed Shared Invariant

**Date:** 2026-12-01  
**Purpose:** research compass and scope control. This is not a new theorem, a version promotion, or a replacement for the accepted 0.29 proof.

## 1. Founding object: why the cube matters

The original project name, given in the founding conversation on 2026-07-24, was **CUBE-REV: Cognitive Reversibility on Finite Transformation Groups**. The initial question concerned when people cease to be able to reverse increasingly complex Rubik's-Cube transformations. The project explicitly separated undoing a known scramble, finding a shortest route to a target, reconstructing the current state, and inferring the hidden historical action sequence.

The cube is valuable because its legal state space and action grammar can be specified exactly. It is a controlled small universe for separating:

1. physical/current state;
2. observation and the information it reveals;
3. history and the route by which the state was reached;
4. representation or viewpoint;
5. admissible actions, which can themselves depend on history or representation.

These objects must not be silently identified. In particular, exact ideal-observer results do not establish human visual difficulty, working-memory limits, gaze strategy, or motor performance. The original cognitive question remains a separate world-contact programme; no such claim follows from the mathematical observation results below.

## 2. The physical paired-observation problem

The current 0.29 mainline studies the fixed-centre legal 3x3x3 cube. A charged frame returns the colors at one edge-sticker address and one corner-sticker address. Both addresses are chosen **before either response**. The controller may choose a known legal face-turn word between frames; those turns are free in this model, and their word length is not the objective. The target is the initial coloring of all 48 moving stickers, not a shortest solve word.

All 24x24=576 ordered edge/corner address pairs are jointly realizable by legal turns. That joint-routing fact is a load-bearing premise of the paired-channel composition, not a generic property of arbitrary two-sensor systems.

The legal state space factors as a fiber product:

~~~
G ≅ E_0 ×_{C_2} C_0
~~~

Here E_0 is the edge-permutation/orientation factor with total edge flip zero in C_2, C_0 is the corner-permutation/orientation factor with total corner twist zero in C_3, and the two factors are joined by equality of their permutation signs in C_2. The edge and corner coordinates are otherwise independent subject to that shared sign. This is the structural heart of the paired-observation theorem.

## 3. Accepted 0.29 result and its trust boundary

The exact adaptive minimax result is **19 paired frames**. The 0.29 manuscript also establishes the preset comparison at 21 frames. The adaptive theorem is compiled in formal/029/PairedCornerClock.lean as physical_paired_optimum_nineteen, at commit 1a720ad9937db08274874b33ea049e473613eae7; read-only CI #45803745408 completed successfully with 159 Lake build jobs.

The lower bound reduces to the edge factor after disclosing a compatible corner state. Even with the full corner arrangement and its sign known, 18 edge-sticker queries cannot identify every compatible edge state.

The upper bound is a delayed-invariant construction. Eleven initial edge reads reduce the problem to 52 color-symmetry representatives. Each certified continuation uses at most eight more edge reads and ends with at most one edge completion in each permutation-sign sector. The corner channel supplies the actual sign by the end of the paired schedule. The two channels therefore combine without granting the edge controller an unobserved parity bit.

The theorem is accepted within a disclosed computational trust boundary, not as a native-free proof. Its five finite native evaluations are:
- Eighteen.checked;
- fifty_two_frozen_roots_semantically_accepted;
- representative_prefixes_covered_source;
- joint_routes_checked;
- pair_actions_match.

The ordinary Lean proof uses propext, Classical.choice, and Quot.sound; the five finite checks additionally use native evaluation. Independent certificate, route, mutation-negative-control and physical-action audits were connected to the read-only workflow in commit 905df27 and reported successful in CI #45997189889.  Those audits strengthen the evidence but do not erase the declared native-evaluation boundary. Publication acceptance, exhaustive prior-art priority, and independent human mathematical review remain separate.

**CUBE-REV45 lineage reconciliation.** The 2026-11-21 AU/AT stage correctly recorded the tagged first-11/continuation-8 abstraction, fail-closed frozen-root selection, and a 60-module Lean success, while leaving the ordered-prefix gauge, physical route, and full paired theorem open at that date. Those historical OPEN labels were superseded by the later 0.29 acceptance at 1a720ad; they must not be copied forward as the current status. Abadi–Lamport refinement mappings are relevant to semantic refinement and auxiliary history variables, but prophecy variables do not authorize the controller to use a future color before the simultaneous frame response arrives. Non-anticipativity remains part of the physical model.

## 4. What the 0.30 cube-derived branch adds

The following are substantive extensions of the same physical factorization, but their authority must be kept distinct from the accepted 0.29 theorem.

- **Target-relative cost.** The paired common permutation-sign target has an adaptive value of 13 frames and a preset value of 14 in the current computer-assisted analysis. Full-state recovery remains 19. A sign is a nontrivial target, but it is not the same target as the complete cube state.
- **Corner channel.** The current exact recurrence gives root values 13 for corner-sign identification, 13 for full-corner identification, and 12 when the sign is supplied only at termination. A Hall-tight schedule certificate supplies the corresponding finite upper construction; analytic transversal arguments supply lower bounds. The upper schedule and recurrence are not yet a native-free Lean theorem.
- **Delayed-sign clock and mean cost.** Under the uniform legal-state prior and a worst-case cap of 19, the current computer-assisted edge calculation gives mean depth 17.58777533637153. The release-clock analysis finds no expected-cost penalty through frame 16 and a positive penalty beginning at frame 17. These are prior-specific expected-cost results, not new worst-case bounds, not physical turn-time measurements, and not kernel-certified results.
- **Analytic adversaries.** The two-reserve, fixed-sign cover lower bound is a promising structural explanation for the 19-frame obstruction on K(2,2,2). It remains distinct from the accepted 0.29 finite-certificate lower and has not replaced that theorem's formal dependency.

## 5. Abstractions that must not be mistaken for the cube

The 0.30 branching-capacity and heterogeneous-deadline theorems study a different static model: intrinsic labels, conditional query depths, and auxiliary tests whose responses depend only on the label (with a complete menu of permitted partitions in the relevant theorem). They are useful extremal results within that model.

The physical corner channel is not a label-only auxiliary oracle. It reveals information about the corner state *within* a permutation-sign fiber, and its queries must be paired with edge addresses under the simultaneous-before-response rule and the 576-address joint-routing condition. Consequently the heterogeneous tree theorem does not by itself prove a cube bound or explain the 19-frame result. Any transfer must state and prove the additional fiber, leakage, timing, and routing assumptions.

Likewise, the following optimization problems remain distinct:
- M-star: a fixed experiment dictionary covering source requirements;
- b_r: a radius-restricted tagged-sensor identification problem;
- h: an adaptive paired-color frame horizon.

Their numerical values are not directly comparable until state domains, observation channels, admissible actions, and charged resources have been harmonized.

## 6. The research essence to preserve

The core is not “find a formula for every decision tree.” It is:

**How do physical constraints, observation fibers, reversible interventions, and global legality invariants jointly determine what can be reconstructed, for which target, and at what cost?**

The cube gives a concrete instance in which:
- local edge and corner observations have different information content;
- a global sign couples otherwise independent factors;
- feedback changes which original sticker address is queried next;
- a target can become identifiable before the full state does;
- candidate cardinality alone is not a sufficient representation of a posterior;
- a valid quotient must preserve every feasible query successor set and its parity correction.

Any proposed state compression must preserve actual observation responses, query addresses, sign/flip/twist corrections, and the causal timing of both simultaneous replies. Equality of candidate counts, parity histograms, or abstract labels alone is not a policy equivalence.

## 7. Next research gate: prior-sensitive invariant release

The most consequential next question is not another unconstrained tree-capacity formula. It is:

**Which symmetry conditions make delayed disclosure of the shared permutation sign lossless, and how does that answer change when the prior over legal cube states is nonuniform?**

The current uniform-prior result uses observation-preserving odd row automorphisms that fix each available query and transport future query costs. Such stabilizers can make the two sign sectors have identical conditional continuation values until the stabilizer structure disappears. The next step is to characterize this condition at the level of a prior, not merely a support set:

1. State a sufficient condition: the prior and all future query/cost structures are invariant under the relevant sign-reversing query stabilizers on every reachable posterior.
2. Test necessity by constructing the smallest prior-breaking counterexample in which the same support and query family have positive disclosure regret.
3. Identify cube-relevant prior families: uniform legal states, bounded random-turn distributions, and explicitly biased but symmetry-preserving distributions. Do not treat a random-turn prior as uniform without proof.
4. Derive the release-time regret from the exact observation fibers, keeping worst-case depth, expected depth, and physical turn cost separate.
5. Only then decide whether new physical or human observations would distinguish competing operational models. No additional sensor census is justified merely to enlarge a table.

This direction keeps the actual cube, its coupled edge/corner invariant, and its observation process at the center while allowing a precise general theorem to emerge from the physical structure.

## 8. Stop conditions

- Do not promote an abstract theorem to a cube theorem without an explicit physical-state, query, and routing map.
- Do not give the edge policy corner parity before the corner response that actually reveals it.
- Do not infer human cognition from ideal noiseless observers or uniform-state calculations.
- Do not conflate observation frames, HTM turns, solving moves, runtime, or human time.
- Do not repeat a finite census unless it tests a stated theorem, a proof obligation, or a falsifier.
- Keep the 0.29 accepted result immutable while optional 0.30 extensions are independently checked.


## 9. Prior-sensitive theorem and a physical counterexample (2026-12-01)

### Conditional factorization under adaptive observations

Let the legal state set be A x_K B = {(a,b): k(a)=k(b)}. Suppose the prior has the form P(a,b)=w_k u_k(a)v_k(b) within each common-label fiber. At a fixed feasible transcript h of a deterministic paired controller, the query addresses are fixed by earlier replies. Its consistency event is exactly (A_h x B_h) intersected with the legal state set: all local replies are predicates on their own factor. This holds even when both selected addresses depend on both previous response streams, by induction along the transcript. With private randomized choices, condition on the controller's realized random seed. Therefore, given k and h, the posterior remains a product of the two truncated conditional priors. The posterior weight of label k is proportional to w_k u_k(A_h) v_k(B_h). In particular the other factor's transcript affects the marginal through its label likelihood, not through an additional within-label correlation.

This proves a sufficient representation for Bayesian inference, not that separately greedy policies are optimal. The same rectangle argument applies to the actual cube once the known turns are pulled back to original addresses. For a random-turn distribution, conditional factorization is not automatic. Let Q be the conditionally independent prior with P's label weights and conditional marginals. Then D_KL(P||Q)=I_P(A;B|K), with natural logarithms, by expanding the ratio in each fiber. This isolates cross-factor correlation from the legal shared invariant. Conversely, if every complete observation of B gives no extra information about A conditional on k, then the conditional joint law factors (assuming the local queries separate full states).

### Lossless release and quantitative robustness

At an ambiguous posterior with neither label sector terminal, assume that for each candidate first query q a bijection exchanges sectors, fixes q, transports all future feasible queries and costs, and carries the normalized conditional prior of one sector to the other. A known-label policy forced to begin with q transports to a policy with equal expected cost in the other sector. Hence the two forced-cost functions agree, and their minimizers coincide. If this holds at every reachable pre-release posterior with both sectors nonterminal, backward induction gives zero delay regret. Arbitrary sector mixture weights are allowed; invariance of the support alone is insufficient.

For any fixed finite zero-error policy class (all legal inputs must be recovered, including zero-prior states), with path costs in [l,H], each expected policy cost is (H-l)-Lipschitz in total variation. Taking the infimum over policies preserves this Lipschitz constant. Let V_early and V_delayed be optimal means for nested feasible policy classes with the same bounds. Their nonnegative difference R satisfies

    |R(P)-R(Q)| <= 2(H-l) TV(P,Q).

In particular, near any prior Q with zero delay regret, R(P)<=2(H-l) TV(P,Q). Proof: subtract the two optimal-value inequalities; the elementary expectation inequality follows by separating the positive and negative parts of P-Q. For the actual noiseless full-cube or early-sign edge comparison restricted to cap19, every successful path has length at least17 (previous statewise lemma), so H-l=2, yielding 4 TV. For the full physical policy class alone, the optimal cost difference between P and its conditional-product projection Q is at most 2 TV(P,Q) <= sqrt(2 I_P(A;B|K)) by Pinsker. These are bounds, not an exact optimal correlated-prior policy or a claim that all random-turn priors factor.

### Exact arbitrarily small prior perturbation breaks losslessness

Use the four actual U-layer edge labels UR, UF, UL, UB, with eight other labels and orientations already resolved in their fixed positions. Choose consistent residual sign and flip conventions (the remaining flip sum is zero). The four blank rows admit 4! * 2^3 = 192 states, 96 per residual permutation parity. Each state is represented by its eight ordered sticker colors; the query is one of these eight physical addresses. A parity disclosure is modeled as a free label before any query (early) or immediately after the first edge query (delayed). All 192 inputs remain feasible and require exact reconstruction, even with a reweighted prior. This is a genuine residual edge subproblem; no assertion about the timing of the corner channel of a full physical policy is made.

Weight each state 1, except the following four in each sector, which have weight 1+epsilon:

- even: FURUBULU, LUUBURFU, LURUUFUB, LUBURUFU;
- odd: ULUFRUBU, RUUFBUUL, URUFUBUL, ULFURUUB.

For each first address q=0,...,7 the exact minimum unnormalized conditional-sector cost, including that first read, is 348 + epsilon times the corresponding entry of

    even: [12,14,12,13,13,12,12,13]
    odd:  [13,12,13,12,12,13,13,12].

This holds for every 0<=epsilon<=1, with hard cap5, and also without that cap (cap8 suffices for all distinct reads). The direct bitset oracle enumerates literal states and partitions by literal sticker colors, without the large K222 quotient. For a fixed forced root it computes the optimal total at epsilon=0 via lexicographic minimization of (base total, extra weighted total), and at epsilon=1 via scalar minimization of their sum. The lexicographic optimizer attains both endpoint optima. Every policy has affine cost in epsilon, so its cost is at least the line joining the endpoint optima; the common optimizer attains the line throughout [0,1]. Repeated or constant queries can be omitted after disclosure; the first query splits both sectors. No sector is initially terminal.

The minimizing first-address sets are disjoint at every epsilon>0. Early total is 696+24epsilon; delayed total is 696+25epsilon, using one common first address and then separately optimal sector continuations. The prior has normalizer 192+8epsilon. Hence the exact gap is

    R(epsilon)=epsilon/(192+8epsilon).

At epsilon=0 both means are 3.625; at epsilon=1 early mean 3.600 and delayed mean 3.605. The total variation from the uniform prior is 23epsilon/[24(24+epsilon)], so losslessness is not an open property in the full-support prior simplex even at a uniform symmetric physical residual. The regret nevertheless vanishes continuously with the perturbation. This is a counterexample to support-only losslessness, not to the prior-invariant sufficient theorem, and not a minimality claim.

Executable raw JavaScript oracle: scripts/cuberev-observation/audit_r030_prior_release_residual.mjs, commit bed36fd4389fb6cf98c253a82c8e4f9317ee4b09. Local Python literal-state bitset DP independently written in this turn gave identical tables for both caps; both versions use the same elementary recurrence, no independent human review or Lean verification. Exploratory three-edge star tests found no conflict in tested priors; no general three-edge impossibility or global minimality claimed.

### Paper direction and prior-art boundary

The paper should organize the physical 19-frame result, conditional factorization, symmetry of information timing and prior sensitivity around one question: when can physically coupled partial observations be combined without losing decision value? The finite four-edge example is a falsifier for a tempting generalization of the uniform cube result, not the paper's only contribution. Conditional-product updating, total-variation expectation bounds, Pinsker and decision-theoretic value of information are classical. Golovin, Krause and Ray (2010), Near-Optimal Bayesian Active Learning with Noisy Observations, arXiv:1010.3091, develops equivalence-class active learning and an expected-cost approximation criterion. Simchowitz et al. (2021), Bayesian decision-making under misspecified priors with applications to meta-learning, arXiv:2107.01509, addresses prior sensitivity in sequential Bayesian algorithms, not this exact zero-error delayed parity witness. Abstract/introduction and relevant extracted passages reviewed, not complete original-paper custody or novelty review. No new global cube optimum under a nonuniform prior, no new Lean build, no version promotion.
