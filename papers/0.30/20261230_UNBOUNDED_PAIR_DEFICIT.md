# An Unbounded Lower Deficit For Two-Hypothesis Elimination Games

CUBE-REV 0.30 | 2026-12-30 | CR-ERROR-BELIEF

Status: PROVED (explicit written proof, not independently reviewed or formalized); local integer certificate checks COMPUTATIONALLY VERIFIED. No novelty claim. Resolves the joint N,U-independent lower-constant question of 20261230_PAIR_RATE.md in the negative. Separate dependence at fixed N or fixed U is not resolved.

## Theorem

For every positive integer B there is a finite two-hypothesis elimination game with all query costs 1, N=32B questions, and integer hit vectors with maximum entry U=32B, and a positive uniform integer state r=(R,R), such that

    rho(r)-D(r) >= B = N/32 = U/32.

Here D is the exact changing-adversary minimax cost, and rho(r)=lim_{k->infinity}D(kr)/k is the homogeneous rate. In particular no absolute K can satisfy D(r)>=rho(r)-K C in all two-hypothesis games, where C is maximum query cost. Both N and U grow in this construction; this does not settle either fixed-parameter question.

## Explicit construction

Take H=16B, L=36B^2+1, T=L+B and R=HT. The questions are:

- for each integer pair (a,b) with 1<=a,b<=H and max(a,b)=H, a question with two replies (H+a,H-b) and (H-a,H+b);
- one question with sole reply (H,H).

There are 2H-1 two-reply questions and one sole-reply question, so N=2H=32B; all hits are nonnegative integers bounded by 2H, and equality is attained. Every question progresses (no zero reply).

For each two-reply question the equal mixture has mean (H,H). At the diagonal state r, the packing LP G_q of 20261230_PAIR_RATE.md is exactly T: a mixture with total weight T is feasible, and the feasible dual p=(b,a)/(H(a+b)) gives cost T. The sole-reply question has G_q=T as well. The existing two-hypothesis theorem therefore predicts rho(r)=min_q G_q(r)=T. For this family the rate also follows directly, without depending on that theorem: at kr the sole-reply question gives D(kr)<=kT. Against any strategy the adversary alternates the two signs separately for each two-reply question, and gives (H,H) for the sole-reply question. On every prefix of t queries each coordinate has total hits at most Ht+(N-1)H, since each question has at most one unmatched deviation. Both hypotheses thus live whenever t<kT-(N-1). This gives D(kr)>=kT-(N-1) for large k, and the limit is T. The primal/dual computation independently identifies the same continuous rate.

## A strategy that saves at least B queries

For t queries, let (X,Y)=total hits on the two hypotheses minus (tH,tH), and put x=X/H, y=Y/H. Before the target max(x,y)>=B is reached, use the potential

    P(x,y)=8B(x+y)+x^2+y^2.

Initially x=y=0 and P=0. We maintain P>=0 and -2B<x,y<B until target crossing. Its gradient g=(8B+2x,8B+2y) has both components in (4B,10B). Choose a tangent direction d=(a/H,-b/H) as follows:

- if g_2>=g_1, set a=H and b=round(H*g_1/g_2);
- otherwise set b=H and a=round(H*g_2/g_1).

Ties may be rounded up. The smaller coordinate is at least round(2H/5)>=1 and at most H. Thus this is always an available question, and replies change (x,y) by +d or -d. Before rounding the gradient dot tangent is zero; after rounding, its absolute value is at most 10B/(2H)=5/16. One component of d has absolute value 1, so ||d||^2>=1. By the exact quadratic identity

    P((x,y) +/- d)-P(x,y) = +/- g dot d + ||d||^2 >= 11/16 > 1/2.

If a reply does not cross the target, both new coordinates are <B. A coordinate could move down by at most 1. If either were <=-2B, the new vector would have both coordinates in [-2B-1,B], one <=-2B. The scalar function f(z)=8Bz+z^2 is strictly increasing on this interval (even for B=1); then P<=f(-2B)+f(B)=-3B^2<0, contradiction. The invariant holds.

If the target has not been crossed after L steps, P>=L/2>18B^2. However in the invariant box P<=2f(B)=18B^2. Contradiction. Hence every reply path crosses the target by step L, unless the game closes sooner.

Once crossed, repeat the sole-reply (H,H) question until the game closes or step L. This preserves (X,Y), so at step L, at least one cumulative hit count is HL+BH=HT=R or larger. That hypothesis is eliminated. Therefore D(r)<=L, while rho(r)=T=L+B, proving the claim.

The sole-reply question is used only to preserve an already attained deviation. No zero-progress query or assumption about randomized adversaries is used. The policy is adaptive and deterministic; both branches of every selected two-reply question satisfy the potential inequality. The construction lives in the general elimination game, not necessarily in the original sticker/frame/partition observation model.

## Quantitative interpretation

For the chosen family N=U=32B, the lower deficit is at least linear in both along the diagonal parameter sequence. The general pair lower bound C(2+NU) remains valid; this example does not prove its product dependence necessary. It disproves every joint uniform constant, including the candidate 2C, by an analytic family rather than a finite hill climb.

The result says finite adaptive policies can exploit rounding even when every single-question continuous game has exactly the same rate at the initial state. In particular the previously proposed globally bounded one-sided online discrepancy strategy cannot work on this set of directions.

## Reproduction

The C++ replay checks the integer potential and both possible replies on every lattice state in the invariant box with P>=0 for B=1..6. It also checks every question's exact diagonal LP primal/dual witness and the terminal arithmetic. This is a finite local strategy-certificate check, not a full minimax table or independent human verification. The analytic proof above is for all B.

    g++ -std=c++17 -O2 -Wall -Wextra scripts/cuberev-observation/bounded_rate_error/pair_unbounded_deficit.cpp -o /tmp/pair-unbounded
    /tmp/pair-unbounded

For B>=3 the analytic certificate alone exceeds the previously found maximum 7/3; no claim is made that these states minimize R or that D=L exactly.
