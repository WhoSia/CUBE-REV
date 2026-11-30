# Parallel channel threshold and coupled deadline obstructions

Date: 2026-11-30. Status: written mathematical proofs, not Lean-checked or novelty-certified. Follows the heterogeneous capacity theorem already present in the current branch (1b1fe48a3f6d1117aae1b761aa1d4c684ab8c896). Do not duplicate that result.

## 1. A sharp parallelism threshold for unit conditional work

Model: finite static exact identification, intrinsic label i in a nonempty set I of k labels; conditional primary depth d_i in {0,1} using one primary query at a time. An arbitrary fixed separating auxiliary menu consists of label-only tests with at most b outcomes, b>=2. Per unit frame select one auxiliary query and at most p primary queries, all before receiving any reply; no-op permitted, no physical routing costs, all queries repeatable. Recover both label and state. Study universal extrema over primary systems with the given d_i and fixed auxiliary menu. The exclusive instance (i,x) with x a bit for d_i=1 and empty for d_i=0 has primary query for label j returning its bit if i=j and zero otherwise. All-zero states exist in every fiber.

For an admissible auxiliary tree, prune all nonsplitting nodes, and let V_A be the union of internal ancestors of leaves in a nonempty set A. The induced subtree has |V_A|+|A|-1 edges. There are at most b|V_A| child edges, and if A is proper then at least one of those possible child edges is absent: some path to an excluded leaf diverges from the induced subtree at an ancestor of an included leaf. Thus
    (b-1)|V_A| >= |A|   (A proper nonempty),
    (b-1)|V_I| >= k-1.
Equality in the second bound holds iff every internal node has exactly b children (the singleton tree is vacuously full). Clone each internal node into p service slots and connect to its descendant leaves. Hall's marriage theorem shows that when p=b-1, every proper subset of leaves can be assigned one distinct ancestral slot per leaf. For all leaves the assignment is possible iff (b-1)|V_I|>=k, equivalently the tree is not full. In a full tree any prescribed one leaf can be left unmatched. This is an actual assignment, not an expectation.

Every d_i=1 label needs at most one primary query chosen knowing that label. Execute the assigned query in its ancestral frame simultaneously with the auxiliary test. On the true path, the useful response can be decoded once the label is identified; responses for other labels are immaterial. All d_i=0 states are unique within their fibers. If the one unmatched label is positive, one final frame suffices. No adaptive dependence inside a parallel batch is assumed.

**Sharp universal threshold.** If at least one d_i=0 and p>=b-1, the optimal universal deterministic worst cost and zero-error randomized worst expected cost are exactly the corresponding label-only optima, even for restricted auxiliary menus. In fact every pruned auxiliary tree can be executed with no extra frame. The exclusive instance supplies the lower bound: on its all-zero inputs the primary replies contain no label information. This threshold is sharp over all menus and unit-work profiles with a zero label: take k=b, a complete b-outcome test, one zero label and b-1 positive labels. Label identification alone costs one frame; if p<b-1, not all own primary bits can be queried on that frame, so no deterministic one-frame policy works. Also a zero-error randomized worst expected cost of one is impossible: every input requires >=1 frame, and each seed misses at least one positive label, yielding worst expected cost >=1+(b-1-p)/(b-1). This latter lower bound follows by summing first-frame own-bit omissions across the b-1 positive all-zero states. It is a bound, not an exact optimum for arbitrary smaller p.

## 2. Exact saturated-tree penalty for all-positive unit work

For p=b-1 and all d_i=1, write r_i for depths in an arbitrary pruned admissible auxiliary tree T. If T is not full, all leaves get a slot, so its completion vector is r. If T is full, any single leaf j can be the unmatched one, giving vector r+e_j, and at least one unmatched leaf is unavoidable on the exclusive all-zero inputs. More generally any policy on those inputs induces a pruned tree, with nonsplitting auxiliary frames outside it; the actual completion vector dominates one of these vectors. The reason is that an unmatched own bit needs at least one other frame. This applies per random seed too, with correctness on all states almost surely by finiteness. Consequently the extrema over primary systems with all d_i=1 are exactly the minima over these tree vectors, or distributions over them.

In particular let a distribution over admissible trees have mean depth vector ell and probability alpha of a full tree. Conditional on a full tree, an arbitrary label can be the unmatched leaf, independently of its shape. Thus the attainable additional expected penalty is any nonnegative vector q with sum q=alpha. The minimum possible max_i(ell_i+q_i) equals
    max(max_i ell_i, (sum_i ell_i+alpha)/k).
Take the minimum of this expression over tree distributions for the exact universal zero-error randomized worst expected cost. This water-filling step follows by allocating q_i<=t-ell_i with total alpha; the two displayed lower bounds are also sufficient. Restricted menus influence only the attainable joint depth/fullness statistics. No claim that computing the best restricted-menu tree is easy.

For complete auxiliary menus, put h=ceil(log_b k), W(k)=k h-(b^h-1)/(b-1), I_min=ceil((k-1)/(b-1)), E_min=W(k)+I_min. E_min is the least sum of label-only leaf depths: W=sum depths-I is minimized by breadth-first expansion, and I>=I_min; both attained by a breadth-first tree with at most one partially expanded internal node. Uniformly random label permutations realize uniform worst expected cost in the complete menu.

- At least one zero label: deterministic universal optimum h; randomized optimum E_min/k.
- All unit-work labels: deterministic optimum h+1 if k=b^h, else h. At k=b^h any height-h tree is full and all leaves have depth h, so one misses service. Otherwise choose the breadth-first tree, either not full or with a shallow leaf to leave unmatched. For k=1 all-positive this yields 1.
- All unit-work labels: randomized optimum (E_min+epsilon)/k where epsilon=1 if k-1 is divisible by b-1, and 0 otherwise. For the congruent case a full tree pays one missed slot; a nonfull tree has I>=I_min+1 and W>=W(k), so costs at least E_min+1 even without penalty. The breadth-first full tree realizes equality. In the noncongruent case the breadth-first tree is nonfull and no penalty is needed. Uniform relabeling makes the lower bound on the uniform all-zero mean a worst-expected equality.

For b=2 this completely resolves the d_i in {0,1} low-depth randomized case, including arbitrary restricted binary tests via the first two results. For larger b this is a multi-primary-channel model, NOT a solution of the original one-primary-channel mixed-depth problem. The threshold theorem concerns unit work, not general adaptive d_i>1: multiple queries chosen before replies cannot automatically simulate multiple sequential adaptive steps of one tree.

## 3. Infinite obstruction to decoupled variable deadlines

Return to b=2, one primary slot per frame, complete auxiliary menu and arbitrary nonnegative depths. The heterogeneous capacity theorem gives overhead subset inequalities and common deadline optima. For variable per-label deadlines T_i, both
    sum_i 2^(-T_i)<=1
and
    sum_{i in A}(T_i-d_i)>=W(|A|)
are necessary (Kraft and overhead majorization). They are NOT jointly sufficient.

For any integer h>=2 let k=2^h+1. Give 2^h-1 zero-work labels deadline h. Give the remaining two labels deadline h+1 and primary depths h and 2 respectively. Kraft sum is exactly 1. Sorted slacks are (1,h-1,h,...,h); for j>=2 their prefix sum is h(j-1). For j<=2^h, W(j)=sum_{l<=j}ceil(log_2 l)<=h(j-1). At j=k, W(k)=2^h(h-1)+h+2<=h*2^h since 2^h>=h+2. The singleton inequality holds as well.

Nevertheless no schedule works on the exclusive all-zero block instance. Any admissible auxiliary tree with depth caps T_i must meet Kraft equality; every depth must equal its cap because decreasing any depth strictly increases the Kraft sum. The two unique deepest leaves at depth h+1 must be siblings in a full binary tree. Their ancestor-slot sets coincide and contain exactly h+1 nodes. They need h+2 distinct own-bit services altogether, since their deadlines leave no post-disclosure frame. Hall fails. This holds for every h>=2, so the obstruction is structural rather than a small enumeration artifact. The smallest instance is k=5, d=(0,0,0,2,2), T=(2,2,2,3,3).

This establishes a genuine coupling between depth constraints and service assignment: neither a Kraft condition nor a separate majorization condition (even taken together) captures it. The previous variable-deadline sufficiency when every T_i>=H(k) is not contradicted; here the shallow deadlines are h<H(k)=h+1.

## 4. Research frontier and targeted checks

A useful candidate for the original p=1 mixed-depth randomized common deadline is
    R_max = max(L, E_min/k),
where L=max_j (sum of j largest d_i+W(j))/j.
Both terms are rigorous lower bounds, by the prior subset argument and uniform all-zero label-only mean respectively. Equality holds for the previously solved L>=H(k) region and for binary d_i in {0,1} by Sections 1-2. A local Python Pareto-vector recursion over all admissible partitions and one service choice, followed by numerical LP over mixtures, checked 63 low-L sorted profiles with b=2,3,4, k=2..6, integer d_i in [0,H(k)], and L<H(k); no numerical counterexample at 1e-7 tolerance. This is exploratory floating-point evidence, not an exact proof or novelty claim. The general variable-deadline counterexample above rules out a naive proof via rounding all deadlines independently using only Kraft and slack inequalities. Seek a coupled rounding theorem or a counterexample for the diagonal randomized claim, rather than a larger census.

Related literature: Hall's classical matching theorem is already part of the project. Bellala/Bhavnani/Scott (NeurIPS 2010) treats restricted group identification and coding objectives. Erlebach/Hoffmann/de Lima (STACS 2021; Algorithmica journal DOI 10.1007/s00453-022-01035-6) treats bounded parallel queries per round with uncertainty problems and competitive analysis, not the label-only auxiliary/service threshold. Jeffery/Magniez/de Wolf (arXiv:1309.6116) studies p-parallel quantum query algorithms, with classical comparisons; no quantum claim is made here. Bibliographic/abstract review only in this loop, not full text or priority certification.

Next problems: (i) coupled Kraft-service feasibility under per-label deadlines, beyond the common-height theorem; (ii) sharp parallelism thresholds when conditional work requires multiple adaptive steps, explicitly separating batch and sequential semantics; (iii) diagonal randomized conjecture for original p=1; (iv) shared-work effects and intra-label auxiliary leakage, to reconnect abstract results to physical cube identification. Independent cube certificate remains a separate unresolved verification task. No new physical/human experiment, version promotion or Lean build.
