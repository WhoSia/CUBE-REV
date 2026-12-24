# Exact Changing And Stationary Lie Costs For Partitioned Unit Words

Status: PROVED (written proof, no independent review or Lean formalization); finite changing-game audit COMPUTATIONALLY VERIFIED. Novelty unchecked. Extends the radius-one identification example to genuinely many-to-one, even Boolean, partial functions.

## Model and theorem

Let X = {u_1,...,u_n} be the binary unit words of length n >= 2. Query i reads bit i, repetitions allowed. A nonconstant f partitions the indices into output classes; M is the maximum class size. Set h=E+1. D_E counts queries against at most E changing lies along the transcript; S_E counts queries against stationary wrong answers (a fixed answer per coordinate, each wrong read charged). Both are worst-case adaptive costs, and only a valid transcript must be resolved.

For every E >= 0,
    
    S_E = (n-M)h,
    D_E = (n-M+1)h - 1.

Consequently D_E-S_E=E. The maximum local fractional certificate complexity FC(f) is 1: reading the unique 1 certifies the output at each input, and some other output exists. Even with two output values and balanced classes, the changing rate is floor(n/2)+1, whereas FC+1=2. The stationary rate is n-M. This is an unbounded domain-hole penalty with a Boolean output, not merely identification.

## Proof

Choose a class A of size M. In the stationary model, read each coordinate outside A h times (stop if a 1 has been certified). A repeated stationary answer must be truthful when read h times. A positive result determines its class; if all are zero the true word belongs to A. Cost at most (n-M)h. For a lower bound, answer zero as long as the transcript can still have two live classes. Each read spends one residual unit of exactly one hypothesis; eliminating all but one class costs at least (n-M)h. Formally, if a strategy stops sooner on the zero path, at least two classes still have a valid stationary realization, contradicting correctness. This path stays valid at every prefix shorter than the lower bound.

Changing upper bound: for each coordinate outside A, read until either bit has occurred h times. A bit reaching h must be truthful. If it is 1, return that coordinate's class; otherwise proceed. At most n-M coordinates are processed; each finished coordinate costs h plus its wrong answers. All extra reads are charged to the single global E budget. Thus cost <= (n-M)h+E. If an observation alphabet includes other symbols, ignore them for the two counters but charge every one to the same E budget.

Changing lower bound: answer zero until just before the first query whose zero answer would leave at most one live class. If a correct finite strategy never reaches this point, it already fails. Write t for queries so far, and r_i=max(0,h-count_i) for residuals. Take B to be the class that survives the critical zero answer. It exists: a query eliminates at most one hypothesis, and two classes are live before the query. Exactly one live hypothesis v outside B remains just before this query, and it has residual 1. Therefore
    
    t >= (n-|B|)h-1 + sum_{i in B}(h-r_i).
    
From the critical query onward give the truthful answers of v. This keeps v valid; the strategy must eliminate all of B to determine the output. Every subsequent query decreases each r_i by at most 1, so at least max_{i in B} r_i additional queries are necessary. The sum of the consumed residuals in B plus this maximum is at least h (use an index attaining the maximum). Hence D_E >= (n-|B|+1)h-1 >= (n-M+1)h-1.

The proof works also when E=0, when all queries are truthful. It does not apply to arbitrary radius-one subfamilies with different alphabets or multi-coordinate queries without an explicit isomorphism.

## Relation to the general partial-function rate

The lower and upper bounds coincide in this family, so it gives another exact benchmark for the R* and R+ conjectures from 20261224_PARTIAL_FUNCTION_RATE.md. In fact at the zero answer word each first-stage constraint is x_i <=1. For any target (B,v), the second stage at query v requires sum_{i in B} x_i <=1; no other second-stage restriction is stronger. Thus L(0;B,v)=n-|B|+1, and R* >= n-M+1. The general lower-bound theorem and our exact upper bound imply R*=R+=n-M+1. It is not a proof of their equality in general.

## Replay

Compile and run scripts/cuberev-observation/audit_r030_partitioned_unit_words.cpp with g++ -std=c++17 -O2. The independent minimax recurrence enumerates all residual vectors for each integer partition of n=2..7 with at least two parts, E=0..3. Query i with answer 0 decreases residual i; answer 1 decreases all other residuals. Impossible branches are ignored. A no-progress branch makes that query useless. Values are exact integers. Stationary formula is shown by proof, not by this changing-game audit.
