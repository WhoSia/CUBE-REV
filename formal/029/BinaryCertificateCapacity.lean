import Lean

/-! Capacity lemmas for binary identification. Draft pending kernel run.
The finite-field construction is a separate written proof. -/
namespace CubeRev030.BinaryCapacity

/-- Tree with an optional unoccupied leaf. A node consumes one binary reply. -/
inductive Tree where
  | leaf (occupied : Bool)
  | node (left right : Tree)

def Tree.slots : Nat → Tree → Nat
  | h, .leaf true => 2 ^ h
  | _, .leaf false => 0
  | 0, .node _ _ => 0
  | h+1, .node l r => l.slots h + r.slots h

theorem slots_le_capacity (h : Nat) (t : Tree) : t.slots h ≤ 2 ^ h := by
  induction h generalizing t with
  | zero =>
    cases t with
    | leaf b => cases b <;> simp [Tree.slots]
    | node l r => simp [Tree.slots]
  | succ h ih =>
    cases t with
    | leaf b => cases b <;> simp [Tree.slots]
    | node l r =>
      simp only [Tree.slots, Nat.pow_succ]
      have hl := ih l
      have hr := ih r
      omega

/-- If N base states require k or k+1 reads, each short base leaf
occupies two slots at depth k+1, each long one occupies one. A dummy
leaf consumes w additional slots. Capacity 2*N forces at least w long
base states. This lemma does not itself establish the rank lower bound. -/
theorem forced_long_count (N short long w : Nat)
    (count : short + long = N)
    (capacity : 2 * short + long + w ≤ 2 * N) :
    w ≤ long := by omega

theorem forced_total_cost (N k d short long w total : Nat)
    (count : short + long = N)
    (capacity : 2 * short + long + w ≤ 2 * N)
    (cost : total = k * N + long + d) :
    k * N + d + w ≤ total := by
  have h := forced_long_count N short long w count capacity
  omega

/-- At the first reply-one branch, all capacity is already occupied
by favored targets if there are N short targets and only N slots.
A positive additional dummy mass contradicts feasibility. -/
theorem saturated_branch_obstruction (N w : Nat) (positive : 0 < w) :
    ¬ N + w ≤ N := by omega

#print axioms slots_le_capacity
#print axioms forced_long_count
#print axioms forced_total_cost
#print axioms saturated_branch_obstruction
end CubeRev030.BinaryCapacity
