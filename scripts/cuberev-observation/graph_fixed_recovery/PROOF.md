# Fixed robust queries on parity-constrained color graphs
CUBE-REV 0.30 / chat 48 / analytic extension; no external novelty or Lean claim.

## Model and theorem
Let G be finite simple with n>=4 edges and maximum degree >=3. Each edge label is used once, in n ordered rows, each with two ordered endpoints. Legal words have prescribed permutation sign and even XOR of orientation bits relative to a fixed canonical ordering of each label. Queries return one coordinate. A fixed (nonadaptive) schedule may repeat coordinates, with arbitrary changing substitution errors, at most e>=1. Put k=2e+1. Then the exact fixed worst-case number of queries is

F_G(e) = 2[k+(n-3)ceil(k/3)].

Also true in the coupled auxiliary-code model of the ancestor proof: the auxiliary word has length 2n, distinct words have Hamming distance >=4, a sign label specifies the edge sign, any simultaneous edge/auxiliary coordinate pair is admissible, and the auxiliary code is nonempty. Both individual-symbol and frame substitution metrics have the stated fixed optimum. The fixed schedule can repeat a bijective pairing of the 2n addresses, with multiplicity chosen by edge row. This does not assert physical reachability for arbitrary graphs or the adaptive dynamic optimum.

## Lower bound
A fixed repetition schedule assigns weights w_{i,0},w_{i,1}. For e-error recovery every pair of expanded truthful words must have Hamming distance >=k, since if distance <=2e their radius-e balls intersect (split disagreements into two parts). In the paired model keep an auxiliary word fixed; the same obstruction is valid for either error metric because only the edge response changes.

For ANY three distinct rows and chosen side in each, choose three incident edge labels at a degree>=3 vertex. Place them in those rows with common endpoint on the other side. Place the remaining labels in other rows. Adjust permutation sign by exchanging two of the three labels (with the associated orientation recomputed). There is an unused row since n>=4; flip its orientation if necessary to make the total XOR even. Cycle the three non-common endpoint colors on the chosen sides; the three labels cycle by an even permutation, and the orientation XOR is unchanged because the canonical common-endpoint indices have the same XOR before/after and the observed common-endpoint sides stay fixed. The states differ exactly on the three prescribed coordinates.

Thus every triple of row minima a_i=min(w_{i,0},w_{i,1}) sums to at least k. Sort a_1<=...<=a_n. Then a_1+a_2+a_3>=k, a_3>=ceil(k/3), and sum_i a_i>=k+(n-3)ceil(k/3). Total queries >=2 sum a_i. This proof is for each prescribed sign, not a union of sign sectors.

## Upper bound
Write k=3m+r, r=0,1,2. Assign both sides of each row the same multiplicity: all m if r=0; two rows m and remaining m+1 if r=1; one row m and remaining m+1 if r=2. Since e>=1, m>=1. Every three distinct rows have weight sum >=k. Every pair of rows has twice the sum of its weights >=k (r=0:4m>=3m; r=1:4m>=3m+1; r=2:4m+2>=3m+2). Total exactly the lower bound.

Two distinct legal words of the same sign cannot differ on only one row, since labels occur once and orientation parity is even. If they differ on exactly two rows, the labels cannot be transposed (sign), so they differ by two flips, affecting both coordinates of both rows. If they differ on >=3 rows, at least one coordinate differs in each. Both cases have weighted distance >=k. Decode by unique radius-e word. In the auxiliary case if the auxiliary word differs, at least four paired coordinates differ. The four smallest coordinate weights sum to >=k (same three r cases as above); if it agrees, the edge words share sign and the earlier reasoning applies. Frame-distance >=k suffices for either metric. This establishes exact fixed cost without requiring structure of the auxiliary code beyond the stated distance.

## Consequences
For min non-isolated degree>=4, compare ancestor stationary adaptive S_G(e)=n(e+1)+(n-v-1)((e+1) mod2). F_G(e)/S_G(e) tends to 4/3; this compares a fixed dynamic-error schedule to adaptive stationary-error recovery. In fact fixed stationary optimum need NOT equal F_G(e) (constant reply per coordinate changes indistinguishability criterion); no pure adaptivity-gap claim. General dynamic adaptive D_G(e) has lower S_G(e), upper 2n(floor(e/2)+1)+e: full 2n-coordinate scan corrects one dynamic error by min distance 3, then apply inherited threshold repetition lift. Thus asymptotic slopes n<=liminf D/e<=limsup D/e<=n+1; fixed dynamic slope 4n/3. In particular liminf F/D>=4n/[3(n+1)], limsup F/D<=4/3. At n>=4 the lower ratio >1. Cube n=12, fixed formula recovers inherited result. These are derived bounds, not a claim that D/e converges.

## Evidence
Audit uses literal all-pairs supports for n=4,5 and supersets generated from normalized row support profiles for n=6, checking upper bound on stronger set. Construct literal legal witness for every row/side triple in all seven graphs. Negative control cycle4 has minimum Hamming distance 4 and no distance-three supports; max-degree hypothesis cannot just be dropped. No exhaustive all-graph verification, no independent reviewer. Re-run `python3 audit.py` and compare `receipt.json`.

Ancestors: https://drive.google.com/file/d/1Mz4oMi0YVZtPMk8QxdoqL1FI0240ZMgh/view ; https://drive.google.com/file/d/1hQetzkOO1s-RwRYJUmgKXOG3LIVqOpDr/view ; https://drive.google.com/file/d/1T8kDNXjDCp1sIUt_ETWZGE0l273i3eNW/view .
