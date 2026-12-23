# Stationary Lie Rates Classified by Small Degrees

CUBE-REV 0.30 | 2026-12-23 | CR-ERROR-BELIEF / CR-CYCLE

Status: PROVED (written derivation, not independently reviewed or
formalized). Uses the stationary LP rate theorem in
20261223_STATIONARY_RATE_GAP.md and the changing graph rate in
20261223_COLOUR_GRAPH_RATE.md. No novelty claim.

## Theorem

Let G be a simple colour graph with n>=3 edges, with isolated vertices
ignored. Use its ordered endpoint code with known label permutation
sign and even orientation sum. Observations are freely chosen
individual addresses. Let l be the number of degree-one vertices and
b_j the number of degree-j vertices. The stationary error rate
S_G=lim D_stat(e)/e is

    n       if l=b_2=b_3=0;
    n-1/2   if b_2=0 and either (l=0,b_3>0) or (l=1,b_3=0);
    n-1     otherwise.

Thus the changing error rate n exceeds the stationary rate by exactly
0, 1/2, or 1. The proof is uniform for n>=5; the n=3,4
cases are finite exact certificates below. Exact finite-budget offsets
remain separate. For n=2 there are just two legal states, giving
D_stat(e)=e+1 and D_changing(e)=2e+1; for n=1 the state is unique.

## Preliminaries

By the stationary rate theorem, for each answer word w we may omit any
one legal word z and fractionally cover all other legal words by their
discrepancy supports relative to w. The cost S_w is the minimum total
coordinate weight over such omissions, and S_G=max_w S_w. Nonnegative
weights are used. Each legal word besides z must have total discrepancy
weight >=1.

Two legal states differ in at least three addresses. The distance-three
classification from the asymptotic graph note says that a legal
distance-three move is a common-colour three-cycle. Relative to any
word assigning every label once, the following additional observations
hold (relative sign and orientation are compared with that word):
- Flipping one unchanged label changes exactly two addresses and
  toggles orientation, preserving sign.
- An exchange of two labels with a common colour can change exactly
  two addresses by retaining the common colour in both rows. It
  toggles sign, preserving orientation. Reversing either resulting
  row toggles orientation and increases the distance by one; reversing
  both gives distance four. Disjoint labels give distance four.
- With sign toggled and orientation preserved there is no distance
  three move. Such a distance-three permutation would have to be a
  transposition (three-cycle is even); changing just one of its
  common-colour-retaining row orientations toggles orientation.
- With sign toggled and orientation preserved a distance-four move
  cannot change exactly three rows: the only odd permutation on up to
  three moved rows is a transposition, so the third row must be a
  single flip. The exchange must then cost exactly two addresses,
  hence preserve orientation, and the extra flip violates parity.

These are local consequences of the simple undirected edge labels and
the orientation parity convention used in the prior graph notes.

## Reduction to parity phantoms

If w contains a nonedge row, weight both addresses of that row by 1.
Every legal word is covered at cost 2. If it contains duplicated edge
labels, weight the four addresses of two duplicate rows by 1, cost 4.
For n>=5 these costs are <=n-1.

If w is within distance one of a legal word u, omit u. All other
legal words are at distance at least two. By the separator lemma of
20261223_SINGLE_COORDINATE_GRAPH_FINISH.md, when there are any
distance-two candidates they all differ from u at a common coordinate
j other than its discrepancy coordinate relative to w. Thus they all
differ from w at j. Give j weight 2/3 and every other address weight
1/3. All distance-two supports contain j, and longer supports are
covered. If there are no distance-two candidates, uniform 1/3 suffices.
The cost is <=(2n+1)/3<=n-1 already for n>=4. This removes the
earlier unnecessary n>=6 threshold from the near-legal case.

Otherwise w assigns all labels once, but is illegal. If both parities
are wrong, there is no legal distance-two word: the only such moves
are a row flip or common-colour exchange. Uniform weight 1/3 covers
all legal words at cost 2n/3<=n-1.

If only orientation is wrong, distance-two supports are the n
disjoint row pairs. Omit the word flipping one row, put zero on that
row, and 1/2 on each other address. Distance-three supports cannot
contain both addresses of the omitted row: an even nonidentity
permutation moving at most three addresses must be a three-cycle,
changing exactly one address in each of three rows. A permutation
identity uses an odd number of row flips, hence has even distance.
Supports of size >=4 also remain covered. The cost is n-1, and is
optimal because n-1 disjoint pairs must be covered for any omission.

It remains to consider a sign phantom: wrong sign, correct orientation.
Its distance-two supports form a disjoint union of cliques K_{d(c)}
on the address blocks V_c, where V_c consists of the addresses whose
partner has colour c. Each pair in V_c is the support of exactly one
legal common-colour exchange. There is no distance-three support.

## Sign phantom covers

Begin with weight 1/2 on every address, cost n.

- If b_2>0, choose the sole pair of a degree-two block and omit its
  word. Give both addresses weight zero. All other distance-two
  supports stay covered; every longer support has at least four
  addresses, at most two zero. Cost n-1.
- If l>=2, give zero weight to two singleton blocks. No pair is
  affected, and longer supports stay covered. Cost n-1.
- If l=0, b_2=0, b_3>0, omit any pair in a degree-three block.
  Give its endpoints zero and its third address weight 1. All
  remaining pairs stay covered, as do supports of size >=4.
  Cost n-1/2.
- If l=1, b_2=b_3=0, give the singleton address weight zero.
  All supports stay covered. Cost n-1/2.
- If l=1, b_2=0, b_3>0, combine the degree-three operation with
  zero weight on the singleton address, choosing the omitted pair
  so neither of its two addresses belongs to the leaf row. Such a
  choice always exists: the triple is in distinct rows, so at most
  one belongs to the leaf row. Cost n-1.

For the final mixed case, only a distance-four support containing all
three zero coordinates could fail. Changing the singleton address
changes the nonleaf colour while its partner is the leaf colour.
Because only one label contains the leaf colour, the partner must
also change when this address changes. Thus a failing support changes
both addresses of the leaf row and one address in each of two other
rows. This is a distance-four move changing exactly three rows,
impossible by the parity observation above. Supports of size >=5 have
at least two positive addresses. This proves the upper bounds.

## Matching lower bounds

An orientation phantom always gives S_G>=n-1 by the disjoint pair
argument. For a sign phantom with all blocks of size >=4, even after
any one pair is omitted, each clique has a Hamiltonian cycle avoiding
that pair (for four vertices use the alternating order of the omitted
endpoints and the other two). Weight 1/2 on its cycle edges in the
dual packing gives total d(c)/2. All blocks together yield n.
If the omitted word is not at distance two, no clique loses an edge.

If l=0, b_2=0 and b_3>0, each degree-three block contributes 3/2
unless one of its pairs is omitted, in which case the two remaining
edges share an endpoint and one edge can carry unit weight. At most
one block loses 1/2, so the packing lower bound is n-1/2.

If l=1 and all other degrees >=4, the singleton contributes zero
and all other cliques retain d(c)/2 after any omission. The lower
bound is n-1/2. Together with the covers this proves the theorem.

## Small graphs, n=3 and n=4

The degree formula always predicts n-1 in these two sizes: the
5 and 11 nonisomorphic graphs, respectively, are enumerated by the
following construction. Starting with the empty graph, add an edge
between old vertices or up to two new vertices, then canonically
relabel within degree classes and deduplicate. Every simple graph
without isolated vertices occurs by deleting an edge and reversing
the construction. Degree classes and their sorted order are invariant
under isomorphism.

For any nonedge row the two addresses of that row give a cover of
cost 2 <= n-1. If the answer word is at distance >=3 from all legal
words, uniform weight 1/3 costs 2n/3 <= n-1. In the remaining case,
a legal word u at distance <=2 is carried to the canonical word by
permuting rows and reversing an even subset of rows, preserving the
code (permutation sign and orientation parity are fixed, relative
to the reference). Thus only valid-row words within distance two of
the canonical word need be checked.

The exact integer-grid audit below enumerates them, and constructs a
nonnegative coordinate cover of total n-1 leaving at most one legal
word uncovered. Weights are multiples of 1/2; every selected
certificate is checked again against the literal code. This is a
complete finite proof of the upper bound in these sizes, conditional
on the symmetry reduction, not a sampled LP estimate. The orientation
phantom supplies the lower bound n-1. No external solver is needed.

    python scripts/cuberev-observation/audit_r030_small_stationary_colour_graphs.py

## Independent finite check

python scripts/cuberev-observation/audit_r030_stationary_graph_rates.py

Enumerates legal words within distance four of canonical sign and
orientation phantoms, using a row-wise search with exact permutation
and orientation parity and a distance bound. Thirteen graphs exercise
all three rates, including K4, K4 with a leaf, K5 with one or two
leaves, a star, a matching, a path, and a degree-two extension.
Checks the constructed half-integer covers, omitted support
uniqueness, the no-distance-three property of sign phantoms, and
the row-flip certificate. The universal reduction and lower bounds
are mathematical arguments, not inferred from finite enumeration.
