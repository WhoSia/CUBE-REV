# Exact Asymptotic Stationary Rate For Weighted Elimination Games

CUBE-REV 0.30 | 2026-12-24 | CR-ERROR-BELIEF

Status: PROVED (written proof; no independent review or Lean). Finite integer-cover bounds COMPUTATIONALLY VERIFIED for the ranges below. Novelty unchecked. Builds on the stationary partition identification note 20261223_STATIONARY_RATE_GAP.md and extends to the arbitrary reply-hit sets of 20261224_GENERAL_ELIMINATION_GAMES.md. It does not assert a corresponding weighted changing-rate theorem.

## Model

Finite hypotheses Y with output classes, finite nonempty question set Q, finite nonempty allowed reply sets A_q. Query q costs c_q>0. Reply a consumes a fixed nonnegative integer amount u(q,a,y) of residual r_y. Residuals are positive integers for live hypotheses and clipped at zero. Game closes when at most one output class is live (including empty). The stationary adversary chooses a fixed reply word w in product_q A_q; repeated questions retain that reply. A query is charged when issued, even if it closes the game. This is the fresh stationary game (no known earlier fixed replies). Assume every open subset L admits a question whose every reply consumes a positive amount for at least one y in L, as in the general elimination setting. In particular, for every w, the hypotheses with u(q,w_q,y)=0 for every q occupy at most one class. Thus the optimization below is finite.

For a fixed word w, define A_w(q,y)=u(q,w_q,y). For each class B, let

    F(w,B;r) = min sum_q c_q x_q
             subject to x_q>=0, sum_q A_w(q,y) x_q >= r_y for y outside B.

Use infinity for infeasibility. Put F(w;r)=min_B F(w,B;r), F(r)=max_w F(w;r). Define I(w;r) with the same minimization but x integer, and I(r)=max_w I(w;r). Let S_c(r) be true adaptive stationary cost from r. Set C=sum_q c_q and c_min=min_q c_q.

## Theorem

    F(r) <= I(r) <= S_c(r) <= I(r) + C - c_min,
    S_c(r) <= F(r) + C,
    lim_{k->infinity} S_c(kr)/k = F(r).

The first finite upper bound follows by scanning all questions once, then fulfilling the optimal integer cover, crediting the scanned queries. A nonempty cover has at least one positive coefficient, so scan overhead is at most C-c_min.

The real-cover bound is independent of r and of magnitudes of positive hits. It requires no changing-adversary scaling. The finite integer-cover lower bound strengthens the earlier stationary identification bound, which lost one final query.

## Proof

For each w, if the algorithm follows its fixed replies until the live set is closed, the consumed query counts form a feasible integer cover outside the surviving class (choose any class if none survives). At every earlier prefix the game is open. The algorithm must issue the closing query: it cannot know its output while different live classes remain. Thus its cost is at least I(w;r); if the closing reply happens to invalidate every hypothesis in a physical deterministic model, the *query itself* still costs the same on a valid continuation from the preceding prefix. Taking the largest fixed-word lower bound proves I(r)<=S_c(r).

To upper bound, ask each q once, stopping if already closed. The fixed w is now known. Choose an optimal integer cover for that w. Ask each q additional max(0,x_q-1) times. Its cost, including the scan, is sum c_q max(1,x_q), at most I(w;r)+C-c_min. This produces a closed state. There is at least one positive cover count since the initial state is open. For a fractional optimum instead take x'_q=max(1,ceil(x_q)). It is a feasible integer cover, and x'_q<=x_q+1; the same scan-and-fulfill algorithm costs at most F(w;r)+C. Homogeneity F(kr)=kF(r) follows by rescaling fractional vectors. Divide the finite lower and upper bounds by k.

This also gives an explicit stationary-rate procedure: enumerate the finite reply words and output classes; solve a linear program for each. Its dual maximizes sum_{y outside B}r_y z_y subject to z_y>=0 and sum_y A_w(q,y) z_y <= c_q. No single common output class needs to minimize the programs for distinct w. No stochastic or independence assumption enters.

For unit costs and 0/1 hits, the changing game admits every stationary word, so its asymptotic rate (whose existence is established in 20261224_GENERAL_ELIMINATION_GAMES.md) is at least F(r). An arbitrary weighted changing rate is not established by this argument; its existence is proved in 20261224_TWO_SIDED_RATE_THEOREM.md. Non-additive pose/routing costs also fall outside this theorem.

## Example: rigorous finite correction is necessary

Partitioned unit words with all distinct classes and r=(1,...,1,k), k>=n-1, are a unit-cost subclass. From 20261224_UNEQUAL_UNIT_WORD_STATE.md, S=k+n-2. The fixed-word real/integer optimum has max value k: for the all-zero word the value is n-1, and if there is a 1 at coordinate i, repeat it max_{j!=i}r_j times, choosing i's class. The word with its sole 1 on a small coordinate forces the largest residual k to be consumed, so the maximum is exactly k. Thus S-I=n-2, showing scan overhead may be of order |Q| on finite states, even for deterministic bits. This does not contradict equality of asymptotic slopes.

## Finite replay and literature screening

The C++ replay uses arbitrary hit amounts 0,1,2, positive integer costs, two or three answers per question, two to five hypotheses, and all stationary commitments reachable from each generated starting state. Independently enumerates fixed words and integer covers, and checks I<=S<=I+C-c_min. It also checks the sharp-order example separately. The generated examples are not the proof.

MCP-Hub telegram RT-20261224-003: tested find_citations on the existing 2002 survey DOI 10.1016/s0304-3975(01)00303-6: returned 264 citing records, latest 25 listed, with repository uploads dominating (5 journal records in this window; no journals_only argument exposed at this endpoint). The search was title-level screening only; no new paper read, cited as mathematical evidence or claimed as a novelty comparison. Next use journal-filtered citation trail and targeted bibliographic searches for stationary lies, weighted covers and game limits. No new literature used in the proof.
