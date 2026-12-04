import Lean

/-! CUBE-REV 0.30: proof draft, not kernel-checked in the authoring environment.
    A multiway identification counterexample and a binary additive
    Bellman excess lemma. No cube-specific transfer is asserted here. -/
namespace CubeRev030.Compatibility

/-- Query q merges target q with the additional hidden state none.
    Every other target is distinguished immediately. -/
def observe {n : Nat} (q : Fin n) (s : Option (Fin n)) : Option (Fin n) :=
  if s = some q then none else s

def Isolated {n : Nat} (q x : Fin n) : Prop :=
  ∀ s : Option (Fin n), observe q s = observe q (some x) → s = some x

/-- Exactly those targets different from the omitted query index have
    a singleton response fiber. -/
theorem isolated_iff_ne {n : Nat} (q x : Fin n) :
    Isolated q x ↔ x ≠ q := by
  classical
  constructor
  · intro h eq
    subst x
    have impossible : (none : Option (Fin n)) = some q := h none (by simp [observe])
    cases impossible
  · intro h s eq
    cases s with
    | none => simp [observe, h] at eq
    | some y =>
      by_cases hy : y = q
      · subst y
        simp [observe, h] at eq
      · simpa [observe, hy, h] using eq

/-- A family can attain depth one simultaneously iff a root query
    isolates each of its members. The full-identification continuation
    is supplied by a different query (requires n ≥ 2). -/
def RootCompatible {n : Nat} (A : Fin n → Prop) : Prop :=
  ∃ q : Fin n, ∀ x : Fin n, A x → Isolated q x

theorem root_compatible_iff_missing {n : Nat} (A : Fin n → Prop) :
    RootCompatible A ↔ ∃ q : Fin n, ¬ A q := by
  constructor
  · rintro ⟨q, h⟩
    exact ⟨q, fun hq => (isolated_iff_ne q q).mp (h q hq) rfl⟩
  · rintro ⟨q, hq⟩
    refine ⟨q, ?_⟩
    intro x hx
    apply (isolated_iff_ne q x).mpr
    intro e
    subst x
    exact hq hx

theorem full_family_incompatible (n : Nat) :
    ¬ RootCompatible (fun _ : Fin n => True) := by
  intro h
  obtain ⟨q, hq⟩ := (root_compatible_iff_missing _).mp h
  exact hq True.intro

theorem omit_one_compatible {n : Nat} (q : Fin n) :
    RootCompatible (fun x : Fin n => x ≠ q) := by
  apply (root_compatible_iff_missing _).mpr
  exact ⟨q, fun h => h rfl⟩

theorem compatible_downward {n : Nat} {A B : Fin n → Prop}
    (h : RootCompatible B) (sub : ∀ x, A x → B x) : RootCompatible A := by
  obtain ⟨q, hq⟩ := h
  exact ⟨q, fun x hx => hq x (sub x hx)⟩

/-- A binary audit tree with an arbitrary integer potential at each node.
    Leaves charge their terminal potential, allowing terminal rewards. -/
inductive AuditTree where
  | leaf (potential : Int)
  | node (potential charge : Int) (left right : AuditTree)

def AuditTree.potential : AuditTree → Int
  | .leaf p => p
  | .node p _ _ _ => p

def AuditTree.total : AuditTree → Int
  | .leaf p => p
  | .node _ c l r => c + l.total + r.total

def AuditTree.excess : AuditTree → Int
  | .leaf _ => 0
  | .node p c l r => (c + l.potential + r.potential - p) + l.excess + r.excess

def AuditTree.localNonnegative : AuditTree → Prop
  | .leaf _ => True
  | .node p c l r =>
      0 ≤ c + l.potential + r.potential - p ∧ l.localNonnegative ∧ r.localNonnegative

def AuditTree.localZero : AuditTree → Prop
  | .leaf _ => True
  | .node p c l r =>
      c + l.potential + r.potential - p = 0 ∧ l.localZero ∧ r.localZero

theorem telescoping (t : AuditTree) : t.total - t.potential = t.excess := by
  induction t with
  | leaf p => simp [AuditTree.total, AuditTree.potential, AuditTree.excess]
  | node p c l r ihl ihr =>
      change c + l.total + r.total - p =
        (c + l.potential + r.potential - p) + l.excess + r.excess
      omega

theorem excess_nonnegative (t : AuditTree) (h : t.localNonnegative) : 0 ≤ t.excess := by
  induction t with
  | leaf p => simp [AuditTree.excess]
  | node p c l r ihl ihr =>
      obtain ⟨h0, hl, hr⟩ := h
      have el := ihl hl
      have er := ihr hr
      simp only [AuditTree.excess]
      omega

theorem zero_excess_iff_local_zero (t : AuditTree) (h : t.localNonnegative) :
    t.excess = 0 ↔ t.localZero := by
  induction t with
  | leaf p => simp [AuditTree.excess, AuditTree.localZero]
  | node p c l r ihl ihr =>
      obtain ⟨h0, hl, hr⟩ := h
      have el := excess_nonnegative l hl
      have er := excess_nonnegative r hr
      simp only [AuditTree.excess, AuditTree.localZero]
      constructor
      · intro z
        exact ⟨by omega, (ihl hl).mp (by omega), (ihr hr).mp (by omega)⟩
      · rintro ⟨z, zl, zr⟩
        have eql := (ihl hl).mpr zl
        have eqr := (ihr hr).mpr zr
        omega

#print axioms root_compatible_iff_missing
#print axioms full_family_incompatible
#print axioms omit_one_compatible
#print axioms telescoping
#print axioms zero_excess_iff_local_zero
end CubeRev030.Compatibility
