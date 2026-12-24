# Exact Lie Costs for Radius-One Phantoms and Matching Colour Graphs

CUBE-REV 0.30 | 2026-12-23 | CR-ERROR-BELIEF

Status: PROVED (written proof, not independently reviewed or formalized);
finite exact DP controls. No novelty claim. All hypotheses are finite words
and every coordinate can be read repeatedly; every wrong reply counts,
even if repeated. Stationary means one fixed reply symbol per coordinate.

## A general distance bound

Let C have length N, at least two words, minimum Hamming distance d>=1,
and finite alphabets. Put h=e+1. The changing minimax cost obeys

    D(e) <= Nh-d+1       if d>=2,
    D(e) <= Nh+e         if d=1.

Proof. Maintain per-coordinate symbol counts, a most frequent symbol
w_i, its count L_i, second-largest count S_i (zero if absent), margin
m_i=L_i-S_i, and non-lead count b_i. Write B=sum b_i. A query at i
increases its margin by at most one. For any candidate word v,

    errors(v) >= B + sum_{i:v_i!=w_i} m_i.
    T = sum_i (L_i+b_i) <= sum_i m_i + 2B.

The first inequality is exact at matching coordinates and a lower
bound at mismatching coordinates. In particular B<=e on feasible
transcripts. As long as two distinct candidates survive, their
mismatch supports relative to w have union size at least d, and every
coordinate in that union has m_i<=e-B. Choose a coordinate of globally
smallest margin and query it, stopping immediately when one candidate
remains. Before every continuing read the d smallest margins are
<=e-B, and no margin can ever exceed h, since the smallest is <=e
before each read and can increase by at most one. Thus before each read

    T <= d(e-B) + (N-d)h + 2B.

For d>=2 this is <=Nh-d; adding the last read proves the first bound.
For d=1 it is <=Nh-1+B<=Nh+e-1. The finite pre-read bound itself proves
termination for every feasible transcript. If an answer symbol is
outside the true alphabet it still counts in the empirical histogram;
the proof is unchanged. This gives a simple universal bound without
a near-neighbour case split. It is not asserted optimal in general.

## Exact costs from a full radius-one phantom

Assume d>=2 and there exists an illegal answer word w with N legal
words v^(i), each differing from w at just coordinate i (one for every
i). Then necessarily d=2, and for all integer e>=0,

    D_changing(e) = Nh-1,
    D_stationary(e) = (N-1)h.

Stationary upper: read any N-1 coordinates h times each. Because
the response to each coordinate is fixed and h>e, all these replies
must be true. Distance >=2 makes the projection injective.

Stationary lower: answer w. Each read contradicts exactly one of the
N distinguished words, and each needs h contradictions to be excluded.
At least N-1 must be excluded to identify the state. Before reaching
that threshold at least two truths are consistent, and each such
prefix is feasible in the stationary model. Therefore (N-1)h reads
are necessary.

Changing lower: start by answering w until exactly two distinguished
candidates are live; each read removes at most one, so this point
cannot be skipped. If never reached, identification fails. Their
residual budgets r_1,r_2 (positive remaining contradictions needed
for elimination) satisfy T+r_1+r_2>=Nh: each eliminated candidate
required h contradictions, and any extra reads of eliminated
candidates only increase T. From here answer in agreement with both if
possible, otherwise disagree with the larger residual budget, agreeing
with the other. Each effective read subtracts one from their sum.
Both survive until the sum reaches 2, and another read is required.
Hence total depth is >=Nh-1. The general d=2 upper bound gives equality.

This is a direct finite-budget argument, independent of the general LP
rate theorem. It includes q-ary parity-check codes (any finite cyclic
alphabet with q>=2), and binary even-parity codes for N>=2. In contrast,
a repetition code need not have a full radius-one phantom and can have
a strictly smaller changing cost than the universal upper bound.

## Application to matching colour graphs

Let G be a matching with n>=2 edges, meaning that all 2n endpoint
colours are distinct. In each row, either endpoint uniquely specifies
the full oriented label. Thus query one fixed address per row and
regard the code as length n over oriented labels. Its constraints are
a known label permutation sign and an even orientation sum.
The row code has minimum distance two: a single row cannot change
label without violating label uniqueness, or flip orientation without
violating parity. Flipping two rows is legal. Take a legal word and
flip one row to obtain w. Flipping any of the n rows of w yields a
legal word, giving the full radius-one phantom.

The physical graph model also allows reading the other endpoint.
Its truthful answer is a bijective transform of the row symbol.
For upper bounds we only use the chosen address. For lower bounds
the adversary uses coherently transformed replies to both addresses
of each row, which is allowed in both models, and each read is still
one row query. Therefore exactly

    D_G(e) = n(e+1)-1,
    S_G(e) = (n-1)(e+1),
    D_G(e)-S_G(e) = e

for every n>=2 and e>=0. In particular the low-degree branch achieves
the unit asymptotic gap with no hidden finite offset in the stationary
cost. For n=1 the legal state is unique, a separate trivial case.
This is a theorem about the matching colour graph model, not the
physical cube graph (whose colours are shared across rows).

## Reproduction

python scripts/cuberev-observation/audit_r030_radius_one_phantom.py

Exact residual-state DP, including fixed-response memory in the
stationary game. Finite checks: binary parity of lengths 2,3,4, ternary
parity of length 3, signed matching of length 3, 19 budgets combined.
Negative controls: a distance-one full product falsifies a distance-two
bound without the premise, and a repetition code has a strict gap
below the universal upper bound. No external packages.
