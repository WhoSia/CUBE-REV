import Lean

/-! Generic finite separability of optimal second-block action selection.
Scores are natural numbers after clearing common denominators. Zero represents
an available nonnegative fallback. The orbit/conditional incidence identity and
cube-specific counts are separate written proofs, not claims of this module. -/
namespace CubeRev030.BlockChoice

def rowMax : List Nat → Nat
  | [] => 0
  | x :: xs => max x (rowMax xs)

theorem rowMax_allowed (xs : List Nat) :
    rowMax xs = 0 ∨ rowMax xs ∈ xs := by
  induction xs with
  | nil => exact Or.inl rfl
  | cons x xs ih =>
    by_cases h : x ≤ rowMax xs
    · rw [rowMax, Nat.max_eq_right h]
      rcases ih with hz | hm
      · exact Or.inl hz
      · exact Or.inr (by simp [hm])
    · rw [rowMax, Nat.max_eq_left (by omega : rowMax xs ≤ x)]
      exact Or.inr (by simp)

theorem mem_le_rowMax {n : Nat} {xs : List Nat} (h : n ∈ xs) :
    n ≤ rowMax xs := by
  induction xs with
  | nil => simp at h
  | cons x xs ih =>
    rcases List.mem_cons.mp h with he | ht
    · subst n
      exact Nat.le_max_left _ _
    · exact Nat.le_trans (ih ht) (Nat.le_max_right _ _)

inductive Feasible : List (List Nat) → List Nat → Prop where
  | nil : Feasible [] []
  | cons {row : List Nat} {rows : List (List Nat)} {v : Nat} {vs : List Nat} :
      (v = 0 ∨ v ∈ row) → Feasible rows vs → Feasible (row :: rows) (v :: vs)

theorem best_feasible (rows : List (List Nat)) :
    Feasible rows (rows.map rowMax) := by
  induction rows with
  | nil => exact .nil
  | cons row rows ih =>
    exact .cons (rowMax_allowed row) ih

theorem feasible_le_best {rows : List (List Nat)} {values : List Nat}
    (h : Feasible rows values) : values.sum ≤ (rows.map rowMax).sum := by
  induction h with
  | nil => simp
  | @cons row rows v vs hv _ ih =>
    have hvle : v ≤ rowMax row := by
      rcases hv with hz | hm
      · omega
      · exact mem_le_rowMax hm
    simp only [List.sum_cons, List.map_cons]
    omega

theorem exact_max_sum (rows : List (List Nat)) :
    ∃ values : List Nat, Feasible rows values ∧
      values.sum = (rows.map rowMax).sum ∧
      ∀ other : List Nat, Feasible rows other → other.sum ≤ values.sum := by
  refine ⟨rows.map rowMax, best_feasible rows, rfl, ?_⟩
  intro other h
  exact feasible_le_best h

#print axioms rowMax_allowed
#print axioms mem_le_rowMax
#print axioms best_feasible
#print axioms feasible_le_best
#print axioms exact_max_sum
end CubeRev030.BlockChoice
