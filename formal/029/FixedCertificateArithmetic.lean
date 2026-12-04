import Lean

/-! Arithmetic layer for the fixed-mask incidence bound. The graph
classification, group action and incidence regularity are written proofs,
not formalized by these numerical lemmas. -/
namespace CubeRev030.FixedCertificate

theorem typeI_deletion_count : (6624 + 2304 : Nat) = 2 * 4464 := by decide

theorem mask_totals : (101376 + 177408 + 63360 + 3960 : Nat) = 346104 := by decide

theorem certificate_totals : (4464 + 9000 + 1200 : Nat) = 14664 := by decide

theorem typeI_ratio : (4464 * 704 : Nat) = 101376 * 31 := by decide

theorem typeII_III_ratio : (10200 * 7392 : Nat) = 177408 * 425 := by decide

theorem uniform_mask_ratio : (14664 * 14421 : Nat) = 346104 * 611 := by decide

/-- Any nonnegative integer mixture of the four mask strata obeys
the best-stratum bound. Rational mixtures follow by clearing denominators.
The coefficients represent multiplicities of equal-incidence blocks. -/
theorem stratum_mixture_bound (a b c d : Nat) :
    7392 * (4464*a + 10200*b) ≤
      425 * (101376*a + 177408*b + 63360*c + 3960*d) := by omega

theorem adaptive_ratio_exact :
    (188125 * 7392 * 78336 : Nat) = 579425 * 442368 * 425 := by decide

theorem adaptive_ratio_over_seven :
    (188125 * 7392 : Nat) > 7 * 442368 * 425 := by decide

#print axioms typeI_deletion_count
#print axioms mask_totals
#print axioms certificate_totals
#print axioms typeI_ratio
#print axioms typeII_III_ratio
#print axioms uniform_mask_ratio
#print axioms stratum_mixture_bound
#print axioms adaptive_ratio_exact
#print axioms adaptive_ratio_over_seven
end CubeRev030.FixedCertificate
