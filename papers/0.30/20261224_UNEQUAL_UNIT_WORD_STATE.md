# Exact State Values For Partitioned Unit Words With Unequal Residuals

CUBE-REV 0.30 | 2026-12-24 | CR-ERROR-BELIEF

Status: PROVED (written proof, not independently reviewed or formalized). COMPUTATIONALLY VERIFIED for the finite replay below. Novelty unchecked. This extends 20261224_PARTITIONED_UNIT_WORDS.md beyond uniform starts and supplies a sharp finite stationary rounding effect. It is not a general partial-function rate formula.

## Setting

The live hypotheses are binary unit words indexed by i=1,...,n, n>=2. Each has an output class c(i) and positive integer residual r_i: the hypothesis is excluded after r_i further disagreements. At least two classes are present. Query i reads bit i: answer 0 hits i only; answer 1 hits every other hypothesis. D(r) is changing-adversary minimax depth. S(r) is the *fresh* stationary game: each coordinate has an unknown fixed binary reply, every disagreeing read costs one residual, and no earlier fixed replies are presumed known. This is not the state of a stationary game with previously revealed reply bits unless those are included separately.

Write T=sum_i r_i, B for a class, R_B=sum_{i in B}r_i, m_B=max_{i in B}r_i, K_B=n-|B|, L=T-max_B R_B, and H=max_i r_i.

## Theorem 1: exact changing-state value

    D(r) = min_B (T-R_B+m_B) - 1.

Thus the rate rho(r)=D(r)+1 exactly on every integer ray of this family.

Lower: follow the all-zero replies until the first question that would close the game. Immediately before it the remaining rival v outside the surviving class B has residual 1, and all other outside hypotheses have died. If t is the elapsed count and r'_i the residuals there (including 0), then

    t >= T-R_B-1 + sum_{i in B}(r_i-r'_i).

Answer henceforth as v, keeping v live. To finish, all members of B must die, taking at least max_{i in B} r'_i further queries. Since the sum of consumed residuals in B plus that maximum is at least m_B, the claimed lower bound follows.

Upper: fix B and use potential P(s)=sum_{i outside B}s_i + max_{i in B}s_i, with dead residuals zero and the maximum zero if B is dead. While open, query any live i outside B. With reply 0 the sum drops by 1. With reply 1, if B has a live member the maximum drops by 1; otherwise there are at least two live outside hypotheses and the sum drops by at least 1. Thus P falls by at least 1 each step. Any open state has P>=2, so at most P(r)-1 queries are needed. Choose B minimizing P(r).

## Theorem 2: exact fresh stationary-state value

For a class B and a permutation pi of the K_B coordinates outside B, define

    C(B,pi) = max( T-R_B,
        max_{t=0,...,K_B-1} [t + max_{j: c(j)!=c(pi[t])}
                                  (r_j - 1{j in pi[0:t]})] ).

The inner maximum is nonempty (there are two classes), and prefix subtraction never makes a negative residual. Then

    S(r)=min_{B,pi} C(B,pi).

Upper: ask the coordinates outside B once each in order pi. At the first positive answer, on coordinate i=pi[t], repeat i until every live hypothesis outside c(i) is excluded. Its fixed 1 answer reduces all those residuals each time; at most the maximum remaining outside residual queries are required, including the first positive answer. If this maximum were zero, the game would already have stopped. If all initial replies are zero, finish by repeating each outside coordinate until its initial r_i reads have occurred. The two branches give C.

Lower: take any correct deterministic stationary strategy. Follow all-zero replies until its first closed state, with surviving class B. All outside coordinates must have been asked at least r_i times; the all-zero worst case is at least T-R_B. For each i outside B, consider its first query, after t_i prior zero replies. Instead use the fixed word with a single 1 on i. It agrees with every earlier reply and keeps i live; all outside c(i) must be excluded. Since each further query can reduce any individual residual by at most 1, the resulting cost is at least t_i + max_{j outside c(i)} max(0,r_j-a_j), where a_j is the number of prior reads of j. The first-occurrence order pi of outside-B coordinates contains K_B entries. At index t, removing every earlier read except the first read of earlier outside coordinates removes exactly t_i-t reads. Therefore each compressed residual r_j-1{j in pi[0:t]} is at most max(0,r_j-a_j)+(t_i-t). The compressed cost at t is no larger than the actual adversarial bound. Taking the maximum gives C(B,pi), and hence the lower bound after minimizing. The zero path remains valid until closure since it always has a live stationary realization; the last state cannot eliminate all hypotheses at once.

This proof does not assume a particular first-read order is optimal: the formula reduces optimization over all stationary decision trees to an ordering of distinct coordinates and a choice of omitted class.

## Corollary: stationary rate and finite gap

    max(L,H) <= S(r) <= max(L,H)+n-2,
    lim_{k->infinity} S(kr)/k = max(L,H).

The lower L follows from the all-zero path; H follows from a stationary word with its unique 1 on an index of a class different from a maximum-residual hypothesis (that maximum hypothesis must die). For the upper, choose B maximizing R_B, any permutation; each t<=n-2 and all residuals <=H. Along a ray the same additive bound applies.

The n-2 term is sharp as a uniform-in-state bound: take identity output on n unit words, r=(1,...,1,k) with k>=n-1. Then L=n-1, H=k. If the omitted class is not the large coordinate, the zero path costs k+n-2; if it is, the last of n-1 first reads may return 1, costing (n-2)+k. Hence S=k+n-2. D=k+n-2 as well. Scaling the ray gives a stationary asymptotic slope k, not the single finite value k+n-2.

For uniform r_i=h, the previous exact stationary result (n-M)h is obtained by processing each queried coordinate to completion before proceeding; the ordering formula also proves it since T-R_B=(n-|B|)h and t+max residual <= n-|B|-1+h <= (n-|B|)h. The changing formula gives (n-M+1)h-1.

## Replay

Use g++ -std=c++17 -O2 -Wall -Wextra scripts/cuberev-observation/audit_r030_unequal_unit_state.cpp -o /tmp/unit-state && /tmp/unit-state. The verifier compares both formulas to separate exact minimax recurrences: changing states track residuals only; stationary states also track unknown/known-0/known-1 reply commitments. It enumerates integer partitions of n and all positive residual vectors in the reported ranges, quotienting only class labels by relabeling. The stationary formula enumerates all permutations. No general theorem is inferred from the finite checks.
