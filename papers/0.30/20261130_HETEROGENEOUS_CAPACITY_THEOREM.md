# Heterogeneous capacity for endogenous paired queries

Date: 2026-11-30. Status: mathematical proof and executable construction; not yet Lean-checked or novelty-certified. This resolves the prefix-sum conjecture recorded in commit 84e5120a1e35d510810a01ed5dbb12a53e476fd1, including arities beyond binary and the binding absolute depth constraint.

## 1. Scope

Use the endogenous static paired-query model from README: finite hidden states, intrinsic labels i=1,...,k, conditional deterministic full-recovery depths d_i, one primary and one label-only auxiliary query per unit frame chosen before either response, no-op permitted. The auxiliary menu is complete for partitions into at most b nonempty cells, b>=2. Let r_i denote auxiliary leaf depth. A service assignment maps each internal node to at most one descendant leaf; a_i is the number of assigned ancestor slots at i. The universal envelope from ac2eceb8110093ccc6e8a99fd62f81806d79a469 is the minimum over trees and assignments of max_i(r_i+d_i-a_i), with a_i<=d_i; the exclusive all-zero block witness attains the envelope. Randomized worst expected cost uses distributions over trees and assignments. This document does not assume physical cube observations are label-only.

Define H(j)=ceil(log_b j) for j>=1, B_l=(b^(l+1)-1)/(b-1) for l>=-1 (B_-1=0), W(0)=0, W(j)=j H(j)-B_(H(j)-1). In particular W(j)-W(j-1)=H(j), including j=1 with H(1)=0. Hence W is discretely convex. Write h=H(k).

## 2. Exact structural theorem

**Overhead realization theorem.** For any integer vector s of length k, there is a rooted tree with k labeled leaves, each internal arity in [2,b], and at most one service recipient per internal node, such that r_i-a_i<=s_i for every i, if and only if

    sum_{i in A} s_i >= W(|A|) for every A subset {1,...,k}.

Moreover the tree can have minimum possible height h, and if total slack equals W(k), all internal nodes can be assigned and each leaf realizes r_i-a_i=s_i exactly. In this theorem service is not yet capped by d_i.

**Necessity.** Restrict a tree to A, delete irrelevant branches, suppress unary nodes. On surviving paths each removed node decreases depth by one and removes at most one assigned ancestor slot; removing assignments to discarded leaves does not remove a surviving leaf's own credit. Thus overhead does not increase. The restricted tree's total overhead is at least its external path length minus internal node count. Expanding a leaf at depth j into a children increases this difference by (a-1)(j+1) and increases leaf count by a-1. At depth j at most (b-1)b^j extra leaves can be generated. Filling these capacities from the shallowest levels gives the minimum W(|A|), realized by a breadth-first tree. This gives the subset inequalities.

**Reduction to integral bases.** The function g(A)=W(|A|) is integer supermodular because its cardinality increments are nondecreasing. The feasible set P={x : x(A)>=g(A) for all A} is upward closed. Clamp all s_i to h without losing feasibility: for any A, retain the unchanged coordinates C, and use W(|A|)-W(|C|)<=h*(|A|-|C|). If x in P is integral, x(I)>W(k), and no positive coordinate can be decreased by one, every positive coordinate belongs to an exactly tight subset (integer margins); every zero coordinate has tight singleton. For tight A,B, modularity of x and supermodularity of g imply their union and intersection are tight. The union of these tight sets would make I tight, contradiction. Thus repeated unit decrements reach a base x<=s of total W(k); at most kh decrements after clamping. It suffices to realize every such integral base x exactly.

**Constructive induction on height.** The k=1 base is one leaf and x_1=0. Otherwise h>=1 and N=b^(h-1)<k<=bN. Put a_i=h-x_i. Base feasibility implies 0<=x_i<=h: use the subset omitting i and W(k)-W(k-1)=h. Consequently a_i are nonnegative integers and

    sum a_i = B_(h-1),
    sum of j largest a_i <= hj-W(j).

Because (N-1)h-W(N-1)=B_(h-1)-1 (including N=1), at least N entries of a are positive. Let P be their count and p the number >=2. Then p<=B_(h-1)-P and P+p<=B_(h-1)<=2N-1.

Form N groups as follows:
1. Put each entry >=2 into its own group; fill the other N-p groups with one entry equal to 1. There are enough positives.
2. Distribute the P-N remaining ones into distinct one-seeded groups. This is possible because P+p<=2N-1, so P-N<=N-p.
3. Place all zeros into any remaining group capacity, maximum size b. Total k<=bN guarantees space. No group is empty. Each group now has one positive entry or exactly two entries equal to 1 (and any other entries zero).

For each group G define a'_G=sum_{i in G}a_i-1, x'_G=(h-1)-a'_G. Then a'_G>=0 and sum a'=B_(h-1)-N=B_(h-2), with B_-1=0 when h=1.

We show the j-largest-entry bound for a' needed at height h-1:
    sum of j largest a' <= (h-1)j-W(j), 1<=j<=N.
For h=1 there is only one group and a'=0. For h>=2, every entry of a' >=2 is precisely one original a_i>=3 minus one. Let p3 be their count. When j<=p3, the original largest-j bound implies the desired bound after subtracting j. For p3<j<=N/b, each additional entry of a' is <=1, while the right-hand bound increases by (h-1)-H(j)>=1 for these j. For j>=N/b, the right side is constant B_(h-2), the total of all nonnegative a'. These cases cover all j, proving the bound. In particular a'<=h-1 (also directly true from the groups). Thus x' is a feasible integral base for N leaves.

Inductively construct a tree of height h-1 for the N group labels realizing x'. Since N=b^(h-1), all its leaves have depth exactly h-1. Each group has exactly a'_G assigned ancestor slots. Replace singleton groups by their only original leaf. Replace each group of size>=2 by an internal node whose children are its original members. Transfer all old group slots to its first positive member. Assign the new internal slot to the second positive member if there are two ones; otherwise assign it to the sole positive member. For a singleton the resulting service count is a_i-1 at depth h-1; for an expanded group the service count of each member is a_i at depth h. In both cases overhead is h-a_i=x_i. All nodes receive assignments, every leaf overhead is exactly its given base coordinate, and height h is achieved since k>N. Induction complete.

## 3. Exact deterministic complexity with heterogeneous depths

The tree theorem gives a stronger variable-deadline result: if integer deadlines T_i>=h and s_i=T_i-d_i satisfy the subset inequalities, all states with label i can be recovered by their own deadline T_i. The constructed tree has r_i<=h. Cap each credit count by d_i, ignoring surplus allocated slots; completion <=max(r_i,d_i+x_i)<=T_i. This works even when some d_i=0.

For a COMMON integer deadline T, necessity of T>=h follows from the all-zero block witness, whose auxiliary tree must have k distinct leaves. Necessity of the subset conditions follows from the same witness and Section 2. Sufficiency follows from the construction just given. Therefore for all nonnegative integer d_i, the exact universal deterministic envelope is

    D_max = max(h, max_{1<=j<=k} ceil((sum_{i=1}^j d_[i]+W(j))/j)),

where d_[i] are sorted descending. The expression is evaluated by sorting and prefix sums, not by search over auxiliary trees. For implementation, the tightening procedure is polynomial in k and h (at most kh accepted unit decreases, each tests finitely many coordinates by sorting), and the recursive grouping is explicit. No claim of optimized implementation time or bit-complexity for arbitrary unsafe JavaScript integers.

The nonnegative depth extension is important: the earlier conjecture was stated for positive depths, but capping service at d_i after constructing the tree makes the zero-depth cases valid too. The minimum absolute common deadline h cannot be omitted. Variable deadlines below h are NOT characterized by these inequalities.

## 4. Polyhedral and randomized consequences

At equality x(I)=W(k) the overhead vectors are precisely the integer points of the permutahedron generated by (H(1),...,H(k)), by the classical majorization characterization (Rado). The theorem is stronger than a convex hull statement: each integer point is realized by one tree. A fractional point need not be realized by one tree.

Let L=max_j (sum of j largest d_i + W(j))/j. For randomized zero-error worst expected cost the exclusive block witness and restriction to each subset give R_max>=L (take expectations of the sum inequalities on its fixed all-zero states).

A general upper bound is R_max<=max(h,L). Here is an elementary box-integrality proof that also handles small d_i when L>=h. Put T=max(h,L), y_i=T-d_i, and intersect P with the box [floor(y_i),ceil(y_i)] coordinatewise. This nonempty bounded polytope has integer vertices. Indeed suppose a vertex has a fractional coordinate. No tight integer box constraint fixes a fractional coordinate. If a fractional coordinate lies in no tight subset inequality, perturb it in both directions. Otherwise choose a tight subset containing a minimal positive number of fractional coordinates. Since its sum is integer, it contains at least two fractional coordinates. Intersecting with any other tight subset preserves tightness by supermodularity, so that other tight subset contains either all or none of the chosen fractional coordinates. Perturb two of these in opposite directions; every tight inequality is preserved, and sufficiently small perturbations preserve all the finitely many non-tight inequalities and box bounds. Both cases contradict extremality. Thus y is a convex combination of integer vectors in the box and in P. Sample such a vector z once; use variable deadlines d_i+z_i in {floor T,ceil T}, all >=h. Section 3 supplies a deterministic zero-error policy for each sample, and its expected completion on every fixed state of label i is <=d_i+E[z_i]=T. Consequently

    L <= R_max <= max(h,L), and if L>=h, R_max=L.

In the region L>=h this resolves the entire randomized heterogeneous problem and D_max=ceil(R_max). In the region L<h these bounds alone do not give the exact value. The known equal-depth formulas are still valid there. The pure label-identification uniform mean lower bound may also be combined with L; no general equality with that combined bound is asserted. Further mathematical work should target the attainable completion vectors below the common height threshold rather than expand the already proved deterministic census.

## 5. Implementation and validation

scripts/cuberev-observation/construct_r030_capacity.mjs (commit 6c273f0b7db93a0d689a886ca0723dfc9daa3e99) implements the tightening/grouping construction, independent certificate traversal validating each ancestor recipient, exact base overhead and minimum height, and envelope formula. Executed JavaScript audit: 776 sorted integral base vectors with k<=20, b=2,3,4,5 (590,96,55,35); 200 larger slack vectors, 200 heterogeneous deadline checks for b in {2,3,4,5,8}, k in {31,64,100,257}. An independently written Python constructor/validator gave the same 776 base-vector counts and passed 200 larger checks. These are implementation checks, not the proof of the theorem. No new real-world experiments, Lean build, or independent full cube certificate.

## 6. Literature boundary and new problems

Classical majorization and polymatroid theory are indispensable background, not claimed new. Rado (1952), An Inequality, J. London Math. Soc. 27:1-6, DOI 10.1112/jlms/s1-27.1.1, characterizes the convex hull of permutations; bibliographic/publisher record checked. Dahl (2010), Majorization permutahedra and (0,1)-matrices, Linear Algebra Appl., publisher abstract checked, develops integer majorization permutahedra and matrix line sums. See also prior Fujishige works and Huffman1952. Neither abstract establishes whether the specific ancestor-service tree realization theorem is novel. No original full-text review of Rado or Dahl yet; do not claim exhaustive literature coverage.

High-level consequences: universal decision complexity admits a geometric characterization; one can distinguish exact discrete realizability from fractional mixtures; a structural theorem replaces exponential policy search. Next questions: (A) mixed-depth randomized low-height regime L<h and variable per-label deadlines; (B) partial auxiliary menus and shared-work invariants, where freely chosen grouping may fail; (C) generalization to multiple simultaneous primary slots or unequal action cost, including identifying when an analogous majorization structure survives; (D) original cube certificate independent proof remains a separate verification task. Proposed questions are not certified open in the literature.
