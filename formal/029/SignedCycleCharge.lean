import Lean

/-! Algebraic kernel of parity-neutral cycle exchanges.
    The graph-to-cycle decomposition and cube transfer are written proofs,
    not theorems of this module. -/
namespace CubeRev030.SignedCycle

inductive Charge where
  | zero | perm | flip | both
  deriving DecidableEq

def Charge.add : Charge → Charge → Charge
  | .zero, x => x
  | x, .zero => x
  | .perm, .perm => .zero
  | .flip, .flip => .zero
  | .both, .both => .zero
  | .perm, .flip => .both
  | .flip, .perm => .both
  | .perm, .both => .flip
  | .both, .perm => .flip
  | .flip, .both => .perm
  | .both, .flip => .perm

theorem double_neutral (a : Charge) : a.add a = .zero := by
  cases a <;> rfl

theorem pair_neutral_iff_equal (a b : Charge) :
    a.add b = .zero ↔ a = b := by
  cases a <;> cases b <;> decide

theorem triple_has_neutral_subfamily (a b c : Charge) :
    a = .zero ∨ b = .zero ∨ c = .zero ∨
    a.add b = .zero ∨ a.add c = .zero ∨ b.add c = .zero ∨
    (a.add b).add c = .zero := by
  cases a <;> cases b <;> cases c <;> decide

theorem one_bit_two_cycles (a b : Nat) :
    a % 2 = 0 ∨ b % 2 = 0 ∨ (a + b) % 2 = 0 := by omega

theorem six_colors_one_duplicate_bound (a b c d e f : Nat)
    (ha : a ≤ 2) (hb : b ≤ 1) (hc : c ≤ 1)
    (hd : d ≤ 1) (he : e ≤ 1) (hf : f ≤ 1) :
    a + b + c + d + e + f ≤ 7 := by omega

#print axioms double_neutral
#print axioms pair_neutral_iff_equal
#print axioms triple_has_neutral_subfamily
#print axioms one_bit_two_cycles
#print axioms six_colors_one_duplicate_bound
end CubeRev030.SignedCycle
