# Finite-Budget Cross-Distance Bounds for Partial Functions

CUBE-REV 0.30 | 2026-12-24 | CR-ERROR-BELIEF

Status: PROVED (written proof, not independently reviewed or formalized);
exact finite controls. No novelty claim. This is a separate, coarser
finite-budget bound for the partial-function question, not a solution
of the R+ rate conjecture.

## Cross-distance and upper bound

Let X be a finite subset of words of length N, with a nonconstant
output function f on X. Each query reads one coordinate (arbitrary
finite answer alphabet), repeated reads are permitted, and at most
e replies in total can be wrong. The goal is to identify f(x).
Define cross-distance

    d_f = min { Hamming(x,y) : f(x) != f(y) }.

For h=e+1 the deterministic changing-error minimax cost obeys

    D_e(f) <= Nh-d_f+1   if d_f>=2,
    D_e(f) <= Nh+e       if d_f=1.

Proof: apply the histogram accounting and minimum-margin policy of
20261223_RADIUS_ONE_PHANTOM_EXACT_COST.md, with the stopping test
replaced by "the nonempty live set has only one output value."
Before every query, there are two live words of different output
values; their mismatch-support union contains at least d_f coordinates.
Each such coordinate has margin at most e-B, where B is the total
nonlead count. All margins are at most h because only a minimum
margin is read. The pre-query total is bounded by

    d_f(e-B)+(N-d_f)h+2B.

For d_f>=2 this is <=Nh-d_f; for d_f=1 it is <=Nh+e-1.
Adding the final query proves the bound. The argument requires neither
a total domain, nor an injective f, nor that the lead word be legal.

Stationary upper bounds: reading all N coordinates h times costs Nh.
If d_f>=2, every projection onto N-d_f+1 coordinates determines f,
so the corresponding stationary bound is (N-d_f+1)h. More generally
one can use any fixed separating coordinate set for distinct outputs.

## Legal-center star lower bound

Suppose some legal center u has k>=1 distinct coordinates i, each
with a witness v_i differing only at i and with f(v_i)!=f(u).
Then

    D_e(f) >= (k+1)h-1,
    S_e(f) >= kh.

For stationary errors answer u until the strategy can stop. Each
query contradicts at most one witness, and every witness must be
eliminated while u remains viable. Each elimination needs h
contradictions, giving kh.

For changing errors follow the replies of u until just before the
read that would eliminate the last witness. Up to that point u and
at least one opposite-output witness are live. The other k-1
witnesses have accumulated at least h contradictions apiece, and
the last has accumulated h-1. Because the mismatch coordinates are
distinct, at least kh-1 reads have occurred. Switch now to replying
truthfully for the last witness, which stays live. The center u has
not incurred any contradictions yet and requires h additional
contradictions before the strategy can terminate. Total at least
(k+1)h-1. This is a feasible adaptive adversary: the last witness
has incurred only h-1=e errors when the switch occurs. The argument
does not require the other witnesses to have distinct output values.

When k=N, d_f=1 and the changing upper and lower coincide; so do
the stationary bounds:

    D_e(f)=N(e+1)+e, S_e(f)=N(e+1), D_e(f)-S_e(f)=e.

Examples: full product identification, parity on the Boolean cube,
AND at its all-ones input, OR at all zeros, and partial domains that
retain a center and all its opposite-output neighbours. Some familiar
special cases follow from certificate-complexity lower bounds; the
point here is a simple exact finite-budget recognition criterion for
the partial problem, with the stationary model included.

## Relationship to the illegal-center phantom

The preceding note proves D=Nh-1 and S=(N-1)h for a distance-two
identification code having a full illegal-center phantom. Here the
full legal-center star has D=Nh+e and S=Nh. The two mechanisms both
achieve the unit asymptotic gap, at different absolute costs. Legal
and illegal centers cannot be interchanged when using the lower
bound: the former keep a live center until a final duel, whereas the
latter leave two initially displaced candidates to duel.

## Exact computation

Build and run (no dependencies beyond a C++17 compiler):

    g++ -std=c++17 -O2 scripts/cuberev-observation/audit_r030_cross_distance_function.cpp -o /tmp/cuberev_cross_distance
    /tmp/cuberev_cross_distance

The independent residual-state recurrence evaluates all nonconstant
partial Boolean functions on three bits (each of eight input words
is absent, output 0, or output 1), and e=0,1,2. Replies outside the
binary alphabet are included as an all-miss alternative. 18,150
function-budget cases pass, including 696 with cross-distance >=2,
and 2,958 full-star cases attaining the changing bound exactly.
The stationary result is proved above; the C++ audit checks changing
values only. No claim about R+ upper bounds or human cognition.
