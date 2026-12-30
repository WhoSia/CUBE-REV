# A Hit-Magnitude-Free Error Bound And Sharp Question-Count Order

CUBE-REV 0.30 | 2026-12-30 | CR-ERROR-BELIEF

Status: PROVED (written proof, no independent review or Lean). Finite exact audit COMPUTATIONALLY VERIFIED. Novelty unchecked. Together with 20261230_UNBOUNDED_PAIR_DEFICIT.md, this determines the order in question count and resolves the separate fixed-N and fixed-U boundedness questions from 20261230_PAIR_RATE.md.

## Theorem 1: remove U entirely

Use the two-hypothesis changing game of 20261230_PAIR_RATE.md: positive costs c_q, maximum C, N questions, finite nonnegative integer hits, with at least one usable question (no zero reply). Let G=min_q G_q be the packing rate there. At every positive state r,

    G(r) - sum_{usable q} c_q <= D(r) <= G(r)+C.

In particular G(r)-D(r)<=NC uniformly in the maximum hit U. The lower bound proof below even works with arbitrary nonnegative real hits and positive real residuals, provided the stated game terminates; the integer-model upper bound is the previous theorem. No Lipschitz or coordinate shift is needed for the new lower bound.

### Proof

Fix r>0 and write g=G(r)>0. For every usable q choose an optimal basic packing solution of G_q(r). With two packing constraints at most two reply weights are positive. Their masses, normalized to sum 1, give a mean hit vector m_q with

    (m_q)_i <= c_q r_i/G_q(r) <= c_q r_i/g.

If only one reply has positive weight the adversary uses it always; there is no discrepancy. Otherwise the two replies are u,v and the mass of u is p in (0,1). On the nth use of this question the adversary makes the cumulative count of u exactly

    k_n = floor((n+1)p).

This is a realizable online rule: k_0=0, and k_n-k_(n-1) is 0 or 1. The signed count error e_n=k_n-np belongs to (p-1,p]. Cumulative vector hits are n m_q + e_n(u-v). For each coordinate, if e_n>=0 the positive discrepancy is at most p u_i <= (m_q)_i; if e_n<0 it is at most (1-p)v_i <= (m_q)_i. Thus after n uses, hits in either coordinate are <=(n+1)(m_q)_i. The extra one mean hit, rather than half a maximum possible hit, is the key. For unusable questions the adversary replies zero.

Over a prefix of total cost t (counting also unusable questions), cumulative hits in coordinate i are at most

    (t + sum_{usable q} c_q) r_i/g.

For t<g-sum c_q this is strictly less than r_i on both coordinates. No strategy can finish before that threshold, proving the lower bound. The bound can be tightened further by omitting questions whose selected packing has support one (zero rounding overhead), or ones not yet used. This proof is independent of the magnitude of rare replies and of integrality of costs.

## Corollary: sharp worst-case order in N

Restrict to unit costs and define W(N) as the supremum of G(r)-D(r) over two-hypothesis games with at most N questions and arbitrary integer hit caps. Theorem 1 gives W(N)<=N. The explicit family in 20261230_UNBOUNDED_PAIR_DEFICIT.md gives W(N)>=floor(N/32) for N>=32. Consequently W(N)=Theta(N) as N tends to infinity. The coefficient is not sharp. Fixed N cannot cause an unbounded deficit as U grows; there is a genuine linear-in-N obstruction when U may grow.

## Theorem 2: a separate bound independent of N at fixed U

For integer hits bounded by U>=1, let J be the set of primitive positive integer vectors (a,b) with gcd(a,b)=1 and max(a,b)<=U, and h_(a,b)=floor(U/max(a,b)). Define E_1=sum_J a h_(a,b)/2 and E_2=sum_J b h_(a,b)/2. Then

    D(r) >= G(max(r-(1+E_1,1+E_2),0))
         >= G(r) - C(2+E_1+E_2)
         >= G(r) - C(2+U^3).

The final bound is coarse but uniform in N.

Proof: at the shifted state s=max(r-(1+E_1,1+E_2),0), if G(s)=0 the claim is trivial. Otherwise use the same optimal basic packing mean for every usable q. If the two supported replies are comparable coordinatewise, replace all weight by the smaller reply; feasibility and objective remain unchanged. No discrepancy is then needed. For a genuinely incomparable pair orient its difference as l(a,-b) with (a,b) in J and positive integer l<=h_(a,b). Use one shared scalar discrepancy z for each direction, initially zero, kept in [-h/2,h/2]. At a use of a question with mass p on the higher-first-coordinate reply, the two updates are z+l(1-p) and z-lp. They bracket z and differ by l<=h. At least one is in the interval (otherwise their separation would exceed h). Choose that reply. The total discrepancy vector over all questions is a sum z_(a,b)(a,-b), so its coordinate excess is at most E_i. After a prefix of cost t<=G(s), mean hits are at most s_i, hence actual hits at most s_i+E_i<=r_i-1 if s_i>0. If s_i=0, every supported hit on that coordinate is zero and it remains live. This proves D(r)>=G(s). The Lipschitz estimate from 20261230_PAIR_RATE.md yields the next inequality. Since a h<=U and b h<=U and |J|<=U^2, E_1+E_2<=U^3.

Fixed U thus also cannot cause divergence just by adding more questions. The separate two-parameter bound is min(sum c_q, C(2+U^3)). The actual worst-case order in U with N unrestricted lies between Omega(U) along the explicit family and O(U^3); improving it remains open. The two independent bounds are restrictions on the lower deficit, not on the already known upper excess C.

## Replay

Reuse the exact fraction LP and minimax routines in pair_rate.py. pair_rounding.py independently constructs primal basic optima, verifies primal/dual agreement and the biased cumulative counts for actual reply vectors, and checks the U-free bound at all residual states of sampled games. It also stress-tests shared direction rounding on rational reply probabilities. This is a finite check, not a proof of the asymptotic order.

    python3 scripts/cuberev-observation/bounded_rate_error/pair_rounding.py

No new external literature used. Novelty and formal verification remain separate.
