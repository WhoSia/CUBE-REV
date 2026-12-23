# A Universal Unit Gap Between Changing and Stationary Lie Rates

CUBE-REV 0.30 | 2026-12-23 | CR-ERROR-BELIEF

Status: PROVED (written proof, not independently reviewed; conditional on
the changing-rate theorem in 20261223_RESTRICTED_LIAR_RATE.md for the
comparison). No novelty or formalization claim.

## Setting

M >= 2 fixed hypotheses and a finite separating family Q of partitions.
A stationary adversary uses one fixed answer block w_q per question.
Each conflicting reply, including repeats, counts against e. Set h=e+1.
Write A_w(q,y)=1 when y is outside w_q, otherwise 0.

For each answer word w and omitted hypothesis z define

    s(w,z) = min sum_q t_q
             subject to t >= 0, A_w^T t >= 1 on y != z.

An infeasible program has value infinity. Define S_w=min_z s(w,z),
S=max_w S_w. Separating questions ensure at most one hypothesis matches
every answer in w, so S_w is finite.

## Stationary rate

Let I_h(w) be the analogous minimum over z and integer t>=0, with
right-hand side h. Then h S_w <= I_h(w) <= h S_w+|Q|: take ceilings of
an optimal fractional solution for a minimizing z.

Any identifying strategy must leave at most one live hypothesis on a
transcript of repeated w answers. Follow w until the first read that
would leave at most one hypothesis live. At every preceding step at
least two hypotheses are compatible with the stationary replies so far.
That read produces a count vector feasible for I_h(w), even if no
hypotheses survive. The strategy therefore has worst-case depth at least
I_h(w)-1. This accounts explicitly for infeasible final replies.
Conversely read every question once, learn w, then issue the I_h(w)
prescribed repetitions (early stopping is harmless). Thus the stationary
minimax cost D_stat satisfies

    h S - 1 <= D_stat(e) <= h S + 2|Q|.

In particular D_stat(e)/e tends to S.

## Comparison and equality criterion

The changing-rate theorem gives R=max_w R_w, where

    R_w = max sum_y x_y, 0 <= x_y <= 1, A_w x <= 1.

If w is incompatible with every full hypothesis, each column of A_w
has a 1 somewhere. Then x_y<=1 is redundant. LP duality gives
s(w,z)=max(sum x) subject to the same constraints and x_z=0.
If w matches a hypothesis z0, all others have a nonzero column;
s(w,z) is infinite for z!=z0, whereas s(w,z0)=R_w-1.
In the incompatible case, deleting coordinate z from an optimum x
preserves feasibility and loses at most 1, so

    R_w - 1 <= S_w <= R_w.

The same holds in the compatible case. Taking maxima yields

    0 <= R - S <= 1.

This bound concerns rates; finite-budget offsets can differ.

Equality R=S holds exactly when an incompatible w attaining R has
the following property: for every hypothesis z, the optimal face of
its packing polytope contains a point with x_z=0. Necessity follows
from S_w<=R_w<=R and the strict compatible-word gap; sufficiency follows
from LP duality for each omission. Different z may use different optima.

## Counterexample to a natural guess

An incompatible maximizing answer word alone does not suffice for
equality, as suggested in the preceding rate paper. Take three
hypotheses and questions "is the hypothesis i?" for i=1,2,3.
The all-no word is incompatible, its A_w is the identity, and R_w=3,
which attains the maximum possible value 3. However omitting any z
costs exactly 2, and every answer word has S_w<=2 (ask a mismatching
question for each non-omitted hypothesis). Hence R=3, S=2 and the
unit gap is attained.

For the previous cube family equality is inherited from its exact
recovery theorem. The incompatible-word optimal-face test explains which
maximizers matter; checking only the existence of a phantom is too weak.

## Reproduction

python scripts/cuberev-observation/audit_r030_stationary_rate_gap.py
compares exact rational LP vertex enumeration for all eight words
in the three-hypothesis example and a two-hypothesis compatible-word control.
Receipt in the same directory. This finite check illustrates the
criterion, not a proof of the general LP argument.
