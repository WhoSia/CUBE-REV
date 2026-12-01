# Synchronous scrambling, physical observability and history loss

Date: 2026-12-01. Research manuscript extension; no Lean verification or global novelty claim. Preserve the accepted 0.29 theorem and distinguish known-support random scrambles from the all-legal-state problem.

## 1. Synchronous random walk and a correlation not implied by legality

Start with the solved fixed-centre cube. Independently choose each of the 18 HTM face turns (6 faces times 90, 180, 270 degrees) uniformly; inverse turns and repeated faces are permitted. Let W_t be the ordered word, G_t its group value, E_t,C_t its edge and corner factors, and K_t their shared permutation parity. This is the iid walk, not WCA random-state generation or a model of human scramble behavior.

The exact parity law is P(K_t=0)=(1+(-1/3)^t)/2, since a quarter-turn is odd (12 choices) and a half-turn even (6 choices). This parity marginal converges quickly; it does not imply that the two factors are conditionally independent.

For any distribution P on the legal fiber product, let Q be its conditional-product projection, preserving the parity weights and each conditional marginal: Q(e,c)=P(k)P(e|k)P(c|k). Then D(P||Q)=I(E;C|K). With uniform legal law U, whose conditional factors are uniform, the chain rule gives (in bits)

    D(P||U)=D(P_K||U_K)
             +sum_k P(k)[D(P_E|k||U_E|k)+D(P_C|k||U_C|k)]
             +I_P(E;C|K).

The last term measures synchronization beyond legality, not the legal parity constraint itself. Proof: expand the log likelihood ratio and take expectations. It is the unique minimum relative entropy to the family of conditional products with arbitrary label weights and marginals on the same legal fibers (the difference is the nonnegative sum of KL divergences of the corresponding marginals). On support S of P, TV(P,Q)>=1-Q(S), and D(P||Q)>=-log Q(S) because conditioning Q on S subtracts log Q(S) from the divergence. These are classical information identities and bounds; their relevance here is the specific physical factorization.

At t=1, each of the 18 moves induces distinct edge arrangements and distinct corner arrangements: the moved four labels determine the face and the cyclic permutation determines its power. Thus either complete factor determines the move and full cube. Conditional on parity, each factor is uniform over 6 or 12 equally likely arrangements, coupled by a bijection. Consequently

    I(E_1;C_1|K_1)=(1/3)log2 6+(2/3)log2 12,
    TV(P_1,Q_1)=8/9.

Indeed Q_1 gives the diagonal relation mass (1/3)/6+(2/3)/12=1/9, and its probabilities on that support are no larger than P_1. The remaining 8/9 are LEGAL but impossible under the stipulated one-step process. This is an exact analytic separation between legality and history-induced constraints.

For finite irreducible aperiodic HTM random walk, P_t converges to uniform U: generators reach all states, and return cycles of lengths 2 and 3 make the period 1. By finite-space entropy continuity, I(E_t;C_t|K_t) tends to zero. It starts at zero at t=0, becomes positive at t=1, and eventually returns arbitrarily close to zero. Thus cross-channel synchronization is neither monotonically decreasing nor monotonically increasing over the entire walk. No time of maximum or mixing-time upper bound is established.

## 2. Exact physical observation theorem at one move

Suppose the observer KNOWS there was exactly one iid HTM move from solved, and must recover the resulting state for all 18 possible moves. Use the original-address query semantics: known turns between reads are free, and all 576 paired addresses are jointly realizable. The three observation channels (edge alone, corner alone, simultaneous pair with both addresses chosen before either reply) have exact worst depths 6, 4, 3 respectively.

Proof. A sticker on an edge has its own normal face and one other incident face. A single initial turn changes its original-address color precisely when it is on that other incident face. The 3 turn powers then give 3 distinct colors (the normal's opposite and two transverse directions). A corner sticker has two other incident faces; each of these 3 turn powers changes its color. The two half-turns both give the opposite of the sticker's original normal color, while the four quarter-turn outcomes are all distinct. These facts follow directly from rotating a solved coloring around the incident coordinate axes; turns on its normal face do not change that face color. Other moves leave the queried color at its solved value.

Edge lower: after any five queries with solved-color replies at most five faces have been tested; three possible powers of an untested face remain. Edge upper: test each of the six faces once, with a sensitive edge sticker. The first changed color gives the face and power. Corner lower: after two solved-color replies at least two faces remain untested. Any third query either fails to test one of them (leaving all three powers indistinguishable) or tests two and merges their half-turns. Thus three reads are insufficient. Corner upper: partition the six faces into three perpendicular pairs, e.g. {R,U},{L,F},{D,B}; test each pair with the corner sticker normal to the remaining axis. A non-solved response determines the move except for a possible ambiguity between the two half-turns. One additional query sensitive to one but not the other resolves it. Worst at most four.

Paired lower: after the first paired solved-color response, at least three faces remain untested (one edge-sensitive face plus two corner-sensitive faces per frame). For a second frame to distinguish every surviving move, it must test all those faces, since even one untested face leaves three powers indistinguishable. If more than three remain this is impossible. If exactly three remain, covering them requires disjoint edge-sensitive and corner-sensitive face sets, so the two corner-tested half-turns are indistinguishable on both sensors. Two frames cannot suffice. Paired upper: partition faces into perpendicular pairs {R,U} and {L,D} and singleton faces F and B. In the first frame test the first corner pair and edge-sensitive F; in the second, the second corner pair and edge-sensitive B. A changed reply identifies face/power except for the corner-half-turn ambiguity, which is resolved in one subsequent frame. Both chosen addresses in each frame are selected before its responses. Thus three frames suffice. These arguments identify the resulting cube because a single move is injective in the legal state space; they are not a 19-frame proof or a human timing measurement.

## 3. Discontinuity of exact observability when support changes

Let P_1 be the one-step prior and U the uniform legal law. Define P_delta=(1-delta)P_1+delta U for 0<=delta<=1. The physical query system is identical. The guarantee is exact recovery of every state of POSITIVE prior probability. At delta=0 the minimax cost is 3 by section 2; at every delta>0 it is 19 by the accepted 0.29 all-legal-state theorem. Thus exact minimax observability is discontinuous under arbitrarily small TV perturbations when the prior determines the required support. Since TV(P_delta,P_1)=delta TV(U,P_1)<=delta, the discontinuity is not a large-distribution effect.

The expected-cost problem under that same changing-support guarantee is also discontinuous: at delta=0 the optimal mean is 31/18 (literal-state decision tree computation below), whereas for delta>0 every correct all-state physical policy needs at least 17 frames on every state by the earlier statewise analytic edge ambiguity lemma (even with compatible corners free). Thus liminf of the mean at delta down to 0 is >=17. This expected-cost assertion inherits the non-kernel-verified 17 lower and the finite one-step recurrence, not a new Lean result. The minimax jump uses the accepted 19 theorem and the analytic one-step proof above. There is no contradiction with previous Lipschitz bounds, which REQUIRE a fixed feasible policy class. If a zero-error guarantee on all legal states is stipulated at delta=0 too, the policy class is unchanged and that jump does not occur.

This separates three notions: legality, history-conditioned support, and probability weights on a fixed support. A rare out-of-model state is consequential for an exact guarantee; it need not imply a similar jump in an allowed-error model. Do not interpret this as a practical model of human confidence or insist on an exact guarantee in real sensor noise.

## 4. Exact short-walk calculations and information lost about history

Code: scripts/cuberev-observation/audit_r030_synchronous_scramble.mjs, commit fed60529c7405a0196434981bf0f492926925996. Independently generate the 48 integer position/normal coordinates and all 18 face permutations. Aggregate exact integer counts of words reaching each literal color array. This is not random sampling. Project each array to edges/corners; parity by XOR of move powers, consistency asserted on every collision. The conditional-product Q support mass is computed by sum over actually reachable states, using products of exact integer marginal counts divided by the sector mass times 18^t. Entropies and reported TV are floating-point evaluations of these counts.

| t | words | states | edge projections | corner projections | I(E;C|K) bits | Q outside support | H(W|G) bits |
|---:|---:|---:|---:|---:|---:|---:|---:|
|0|1|1|1|1|0|0|0|
|1|18|18|18|18|3.2516291674|8/9|0|
|2|324|262|262|262|6.8393336652|0.9868312757|0.5094402779|
|3|5832|3502|3502|3136|9.9313008482|0.9974110252|1.4066243790|
|4|104976|46741|46309|31136|12.4301120339|0.9993179118|2.4693999619|

At t=2 the two projections are both injective on the full support (finite check). At t=3 the edge projection is still injective but the corner projection has 330 ambiguous fibers, largest size4. At t=4 both projections have collisions. Not an assertion about all t or minimal observation counts at t>=2. For t=1 literal-state Bellman recurrence over the 18 inputs gives individual worst and mean optima: edge 6 and 63/18; corner 4 and 42/18; paired 3 and 31/18. The worst and mean minima are computed separately; simultaneous attainment not asserted. The exact analytic worst proof is independent of the Bellman recurrence.

History is a different target. For the iid walk, H(W_t|G_t)=t log2 18-H(G_t), since G_t is a deterministic function of W_t. For concatenated independent word blocks of lengths a,b, the group value of the whole is a function of the two block values, so H(G_(a+b))<=H(G_a)+H(G_b). Hence history loss is superadditive: H(W_(a+b)|G_(a+b))>=H(W_a|G_a)+H(W_b|G_b). It is also nondecreasing. In particular t>=2 implies history uncertainty >=floor(t/2)*0.5094402779 bits (using the computed two-step value). As t tends to infinity, H(G_t) tends to log2 |G|, so the exact history loss grows as t log2 18-log2 |G|+o(1), even though the state law approaches uniform and extra cross-factor correlation tends to zero. Recovering state therefore need not recover the action word; this does not prevent finding an inverse transformation or a shortest route to solved, which are different targets. There is no inference about human working memory.

## 5. Literature and paper decision

Qu, Rokicki and Yang, Rubik's Cube Scrambling Requires at Least 26 Random Moves, arXiv:2410.20630 (2024), uses the SAME iid 18-turn walk, with a sample-based lower bound on mixing time through distance-to-solved, not a cross-factor conditional-independence or exact-observation theorem. HTML §§1–3 inspected. Fernique, How not to scramble a Rubik's cube, arXiv:2509.12134 (2025), adjacent work on strong uniform times; bibliographic record checked, not full text. The standard finite Markov-chain limit and entropy identities are not novelty claims. Original PDF custody and comprehensive prior-art search remain open; no mixing-time claim beyond classical convergence, no formal proof build, no version promotion or human/hardware observations.

Main manuscript direction: exact physical observability (19), fiber product and delayed invariant, history-conditioned correlation, and discontinuity under support uncertainty form one coherent question: how do a reversible physical system's legality and generation history control what partial observations can determine? The new one-step theorem demonstrates a strong, exact effect, not a numerical fit. Do not fill the paper with arbitrary extra graph examples. Next high-value question: formulate bounded-error or posterior credible-set identification between the discontinuous exact-support and fixed-all-state regimes, with explicit decision-theoretic error guarantees. Also preserve the independent certificate gate for the original 19-frame theorem.
