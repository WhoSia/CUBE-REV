# A Single Separating Coordinate for Near-Legal Colour Graphs

CUBE-REV 0.30 | 2026-12-23 | CR-ERROR-BELIEF

Status: PROVED (written derivation, not independently reviewed or formalized).
This extends the S1 finish in 20261223_CHANGING_ERRORS_ASYMPTOTIC_OPTIMUM.md (AO)
and the switch policy in 20261223_CHANGING_ERRORS_EXACT_OPTIMUM.md (EO).
No novelty or physical-sensor claim.

## Separator lemma

Let G be any simple colour graph with n >= 3 edges, and use the ordered
endpoint code with known label permutation sign and even orientation sum.
For a word w at distance at most one from a legal word u, all legal words
within distance two of w can be distinguished by one coordinate, provided
there are at least two such words.

Proof. The minimum distance is at least three. By the distance-three
classification in AO, two legal words at distance three differ by a
three-cycle of distinct edges incident with a common colour; triangles
would violate orientation parity. If w=u there are no rivals. Otherwise
write i for the coordinate changed in u to obtain w. Every rival v is
at distance exactly two from w and exactly three from u. Triangle equality
forces v_i=w_i. In the row containing i, let the unchanged endpoint be c,
the old edge a={c,u_i} and the new edge b={c,w_i}. Each rival is therefore
a three-cycle a -> b -> x -> a around c, where x is a third edge incident
with c. In the original row of b the non-c coordinate j carries the other
endpoint of x in v, and the other endpoint of b in u. Since G is simple,
these symbols are pairwise distinct. Thus j separates every rival and u,
even if u has already been eliminated. This is independent of the number
of neighbours of c. QED.

## Quantitative consequence

Set N=2n, k=floor(e/2), and use the smallest-margin reading rule of AO
with the switch of EO for e=2 or e>=4. At S1 latch the separating coordinate
from the lemma and repeat it until recovery. S2 and the switch are unchanged.

At sigma, the instant before the final reading-phase query, use the
notation of AO: B is the total nonlead count, m_1 <= ... <= m_N the
sorted margins, and K the largest margin seen by sigma.
The smallest-margin policy implies m_2,m_3 >= K-1 and B+m_1 >= K-1.
The switch implies K <= k. As in the S1 accounting of AO,
m_1+m_2+m_3 <= e-B at sigma, including when the final read changes the
lead (the previous minimum margin is then zero).
Consequently T <= e+B+(N-3)K before the final read.

For any two distinct live candidates at the S1 stop, their combined
contradiction count is at least 2B+m_1+m_2+m_3, evaluated at sigma.
Indeed they differ in at least three coordinates and at each of these
at least one candidate differs from the lead at sigma. Contradiction
counts cannot decrease on the final read. The sum of their two residual
error budgets is therefore at most 2e-2B-m_1-m_2-m_3. The separating
coordinate ensures every further answer contradicts at least one of
any two eventual survivors. After at most 2e-2B-m_1-m_2-m_3+1 more
reads there cannot be two survivors. Including the last reading-phase
query, total cost is at most

    3e+2+(N-3)K-(B+m_1+m_2+m_3)
    <= 3e+5+(N-6)K.

If only one candidate is live, stop immediately; T+1 is at most
(N-5)K+2e+3 using B<=e-2K+2, no greater than the displayed bound.
This matches the EO S2 bound and removes the maximum-degree-dependent
S1 term for the graph code. The proof does not require a new arbitrary-code
theorem or any physical pairing of corner addresses.

Combining with EO's switch analysis gives D_G(e) <= Nk+max(tau,5)
for even e and D_G(e) <= max(N(k+1),Nk+8) for odd e, where tau is the
worst closing-graph cover parameter defined in EO. In particular for
every simple graph with n>=4, D_G(e) <= n(e+1) for odd e>=5, and
D_G(e) <= n(e+2)-2 for even e>=2 because tau<=N-2.

For minimum nonisolated degree >=4 use EO's closing lemma
tau<=2n-v-1 and its stationary lower bound. Since n>=10, the S1 and S2
terms fit. Hence the exact formula

    D_G(e) = n(e+1)+(n-v-1)*((e+1) mod 2)

holds for e=2 and every e>=4, without EO's degree-dependent budget
threshold. The e=1,3 cases and exact low-degree formulas are not
established here. For n=3 the general max formulas remain valid.

## Controls

Run python scripts/cuberev-observation/audit_r030_s1_graph_separator.py
and compare with r030_s1_graph_separator_receipt.json in the same directory.
Enumerates all simple labelled graphs on 3--5 vertices with 3--5 edges
and a six-edge star. One fixed legal word suffices for each graph by row
permutations and even row reversals; graph colour relabeling is not needed.
The test enumerates legal words at distance three, then every one-symbol
change of the reference word and checks that the complete near candidate
set has a separator. Finite structure check, not a minimax proof.

## Separate scope correction

AO Theorem 2's slope N/2 is a slope of its universal upper bound, not
necessarily of the optimum of every code. For example the length-eight
binary code {00000000,11111111} has Lambda=0 and exact cost 2e+1:
every coordinate reveals the same bit, a transcript with e zeros and e
ones leaves both possibilities, and majority resolves after 2e+1 reads.
The later restricted-question rate theorem supplies a separate route
to the exact general asymptotic rate.
