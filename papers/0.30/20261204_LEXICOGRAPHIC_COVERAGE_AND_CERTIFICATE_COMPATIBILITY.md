# Exact lexicographic coverage endpoints and compatible-family obstructions

Date: 2026-12-04. Model unchanged from 0.29/0.30: fixed-center legal 3x3x3, paired noiseless edge/corner sticker reads, both addresses selected before replies, legal turns free, target original 48 moving colors. Status: written constructive reduction and exact finite computation; not a newly accepted Lean theorem. Preserve the 0.29 accepted physical minimax theorem and its disclosed dependencies.

## 1. Endpoints of the mean-optimal face

Let P be the deterministic globally correct cap-19 policies with uniform mean M=2593423/147456. The statewise lower bound 17 and cap19 restrict termination depths to 17,18,19. For pi in P, define A(pi) as the number (or mass) of states ending at depth17.

At a feasible nonterminal belief B at absolute time t, the unnormalized lexicographic objective is (C(B,t), sigma A(B,t)), where sigma=+1 minimizes depth17 count and sigma=-1 maximizes it. Primary C is total remaining queries over the belief. For any query q, the action value is (|B|,0)+sum_r V(B[q,r],t+1). At a singleton leaf the value is (0,sigma 1[t=17]); empty beliefs have (0,0); infeasible non-singleton beliefs at the deadline have infinite primary cost. At a free sign-disclosure node the value is the sum of separately optimized sector values. Lexicographic order is translation invariant, so optimal continuations can be chosen separately in all branches. A guided path is extendible to an endpoint policy if its reached actions attain BOTH coordinates of the optimal value, and all preferred paths agree at their common histories. Graft minimizing continuations on the other branches.

Exact JS computations with known-sign unrestricted edge root (relaxation) and the physical first11 distinct-row prefix / sign release14 construction give identical endpoints:
    edge state count N = 980995276800
    total cost S = 17253524534400
    A_min = 415766736000
    A_max = 417186000000
    alpha_min = 62495/147456
    alpha_max = 188125/442368
Each sign has N/2 states, S/2 total cost, A_min/2 or A_max/2 endpoint count. All 1362 feasible prefix histograms are weighted by 11!/prod_c h_c!. Row-removal counting and independent polynomial/determinant candidate-mass counting agree. Their action enumeration and normalized value recurrence remain shared.

Physical transfer: fix the actual corners, provide them for free, simulate the physical policy, and delete repeated edge reads. This relaxes the model and cannot increase any state's cost. Under the full-support uniform law the original mean equals the known-sign lower optimum, so no positive-mass state can be strictly shortened; the depth histogram is preserved. The relaxed endpoints thus bound physical policies. For the converse, use the earlier causal first11 orientation gauge (compensating flip on the blank row), real corner sign at14, and optimal continuations. The weighted prefix equals the relaxed value in both coordinates. More explicitly, for each fixed corner, its sector's optimal primary value is a lower bound and equality in the sum forces equality in each sector. Conditional on that equality, its signed secondary optimum is a lower bound too; equality of the secondary sum forces equality sector by sector. The construction therefore attains the bounds for the physical uniform cube, rather than only an oracle allowed to anticipate the corner sign.

With p_j the uniform depth-j probability,
    p19 = p17 + M - 18
    p18 = 1 - p17 - p19.
Hence maximizing the fastest-state fraction ALSO maximizes the slowest-state fraction on this face; minimizing p17 minimizes p19 and variance. Random mixtures of the endpoint policies fill the interval in expectation; no claim every intermediate point is attained deterministically. The fractional covering number from the earlier transitive group argument is 442368/188125. Since |G|(1-alpha_max)^82 < 1, at most 82 translated policies suffice as an existential depth17 cover; this does not provide free policy selection.

## 2. Frozen family survives both endpoints

The 18 paths of the earlier exact triple-optimality verifier are not merely mean-optimal; each guided action also attains the corresponding secondary value under BOTH endpoint objectives. The two optimal fallback policies are distinct, while the preferred paths are shared. The same first4 / proposal / first11 / actual sign release14 physical scaffold therefore yields one policy at each endpoint, each with hard cap19, mean M and depth17 on every one-turn target in F. The original literal enumerator independently checks the sign-sector counts along the guided paths.

For each endpoint, the character oracle replay checks 1362 prefix histograms, 18 paths, 108 guided internal nodes, 364 nonempty reply branches, 93530 literal-state occurrences, and zero lex-nonoptimal guided nodes. See the frozen-path verifier and JSON receipt. This is not an independently verified proof of every normalized action or a new physical/human experiment. In particular, do not conflate the conditional uniform edge prior family with arbitrary correlated walk priors.

## 3. Unbounded minimal incompatible family in general identification

For n>=2, take n targets x_1,...,x_n and dummy z. There are n queries: q_i merges x_i with z into one reply and identifies each other target by a distinct reply. Each target has individual certificate1 (choose any other query). For any correct policy, the first query leaves n-1 singleton states and the unresolved pair; the latter needs at least one more query. A different query isolates the pair. Thus cap2 and uniform total cost n+3 are simultaneously attained and optimal. On such a tree, all targets except its root index attain depth1. A favored family A is compatible iff A is a proper subset of the n targets. Every proper subset is attained by choosing a root outside A; the full target set is impossible. This gives minimal forbidden family size n, with no uniform bound for arbitrary multiway observation systems. Pairwise compatibility does not suffice; fixed alphabet and cube-specific restrictions remain open. The independent C++20 raw response-partition DP enumerated 8188 target subsets for n=2..12, confirming the finite instances, not replacing the general construction.

The Lean draft CertificateCompatibility.lean formalizes singleton root compatibility, downward closure and integer binary tree telescoping: nonnegative local Bellman excesses sum to the root excess; the sum is zero iff every local excess is zero. It does NOT yet formalize the entire cube model, all arities or the exact endpoint recurrence. The authoring environment had no Lean compiler; no kernel acceptance or new axiom audit is claimed. Keep the draft outside the default build until verified, rather than weakening the existing manifest audit.

## 4. Reproduce

From scripts/cuberev-observation, using Node:
    node audit_r030_alpha_extrema.mjs audit_r030_certificate_gaps.mjs
    node audit_r030_alpha_extrema.mjs audit_r030_certificate_gaps.mjs --character
    node audit_r030_alpha_extrema.mjs audit_r030_certificate_gaps.mjs --min
    node audit_r030_alpha_extrema.mjs audit_r030_certificate_gaps.mjs --character --min
    node audit_r030_lexicographic_frozen_paths.mjs audit_r030_certificate_gaps.mjs audit_r030_exact_triple_optimum.mjs
    node audit_r030_lexicographic_frozen_paths.mjs audit_r030_certificate_gaps.mjs audit_r030_exact_triple_optimum.mjs --min
    g++ -std=c++20 -O2 -Wall -Wextra -Werror audit_r030_certificate_obstruction.cpp -o /tmp/cuberev-obstruction
    /tmp/cuberev-obstruction

The wrappers patch only the pinned solver's source in memory, fail on missing expected anchors, and do not mutate upstream. Pinned original inputs: f951297abe25b90bfdfbc4c1541e97db52e93d82. This is a reproducibility bridge; a separately implemented recurrence is still required. Lean draft target v4.34.1: from formal/029, lake env lean CertificateCompatibility.lean; do not promote to default target until successful compilation and dependency inspection.

## 5. Literature positioning and custody

Van der Linden, de Weerdt & Demirovic (2023), Necessary and Sufficient Conditions for Optimal Decision Trees using Dynamic Programming, NeurIPS 2023, arXiv:2305.19706. The previous session checked the published Theorems 4.6 and 4.7 (separability and Pareto-front DP); this is general prior art, not our novelty. https://arxiv.org/abs/2305.19706 ; https://proceedings.neurips.cc/paper_files/paper/2023/file/1d5fce9627e15c84db572a66e029b1fc-Paper-Conference.pdf . Prior PDF acquisition failed DNS and title lookup did not establish custody. Do not equate online access with held PDF. Preserve the single Drive missing-literature ledger, which was read on 2026-12-04 as 30 entries; no safe replacement handoff had been established. Cicalese/Laber/Saettler simultaneous worst/mean approximation, Saettler/Laber/Cicalese tradeoff and correction, Grossman/Komargodski/Naor instance complexity, Liu/Mande Boolean instance complexity all provide adjacent theory. Exact cube-specific compatibility and delayed invariants are the proposed research target, not a claim of priority for standard lexicographic DP or telescoping.

Next: structure of compatible families in signed matching and physical symmetry; bounded response alphabet obstruction; independent Lean/native validation. Prefer Lean for proofs and Rust/C++ for independent algorithms; maintain JS regression oracle and stable Python helpers. No release promotion.
