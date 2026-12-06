import Lean

/-! Logical layer for certificate/cover equivalence. No claims of a
formalized complexity reduction, graph model, or asymptotic runtime. -/
namespace CubeRev030.CertificateCover

def Certificate {X Q R : Type} (observe : Q → X → R)
    (x : X) (qs : List Q) : Prop :=
  ∀ y : X, (∀ q ∈ qs, observe q y = observe q x) → y = x

def Covers {X Q R : Type} (observe : Q → X → R)
    (x : X) (qs : List Q) : Prop :=
  ∀ y : X, y ≠ x → ∃ q ∈ qs, observe q y ≠ observe q x

theorem certificate_iff_covers {X Q R : Type} (observe : Q → X → R)
    (x : X) (qs : List Q) : Certificate observe x qs ↔ Covers observe x qs := by
  classical
  constructor
  · intro h y hy
    apply Classical.byContradiction
    intro hn
    apply hy
    apply h y
    intro q hq
    apply Classical.byContradiction
    intro hne
    exact hn ⟨q, hq, hne⟩
  · intro h y hy
    apply Classical.byContradiction
    intro hne
    obtain ⟨q, hq, hd⟩ := h y hne
    exact hd (hy q hq)

theorem certificate_mono {X Q R : Type} {observe : Q → X → R}
    {x : X} {qs rs : List Q} (h : Certificate observe x qs)
    (sub : ∀ q ∈ qs, q ∈ rs) : Certificate observe x rs := by
  intro y hy
  exact h y (fun q hq => hy q (sub q hq))

theorem ambiguity_refutes_certificate {X Q R : Type} {observe : Q → X → R}
    {x y : X} {qs : List Q} (hne : y ≠ x)
    (agree : ∀ q ∈ qs, observe q y = observe q x) :
    ¬ Certificate observe x qs := by
  intro h
  exact hne (h y agree)

/-- If an admissible state map is a bijection and a query map preserves
observations, a certificate pulls back along that map. The observation
gauge of the physical cube must separately establish these hypotheses. -/
theorem certificate_pullback {X Y Q R S : Type}
    (f : X → Y) (g : Q → S)
    (obsX : Q → X → R) (obsY : S → Y → R)
    (injective : ∀ a b : X, f a = f b → a = b)
    (commutes : ∀ q x, obsX q x = obsY (g q) (f x))
    (x : X) (qs : List Q)
    (h : Certificate obsY (f x) (qs.map g)) :
    Certificate obsX x qs := by
  intro y hy
  apply injective y x
  apply h (f y)
  intro r hr
  obtain ⟨q, hq, eq⟩ := List.mem_map.mp hr
  subst r
  rw [← commutes q y, ← commutes q x]
  exact hy q hq

/-- Conversely a surjective transport lifts a certificate. -/
theorem certificate_pushforward {X Y Q R S : Type}
    (f : X → Y) (g : Q → S)
    (obsX : Q → X → R) (obsY : S → Y → R)
    (surjective : ∀ y : Y, ∃ x : X, f x = y)
    (commutes : ∀ q x, obsX q x = obsY (g q) (f x))
    (x : X) (qs : List Q)
    (h : Certificate obsX x qs) :
    Certificate obsY (f x) (qs.map g) := by
  intro y hy
  obtain ⟨z, hz⟩ := surjective y
  have eq : z = x := by
    apply h z
    intro q hq
    rw [commutes q z, commutes q x, hz]
    exact hy (g q) (List.mem_map.mpr ⟨q, hq, rfl⟩)
  simpa [eq] using hz.symm

#print axioms certificate_iff_covers
#print axioms certificate_mono
#print axioms ambiguity_refutes_certificate
#print axioms certificate_pullback
#print axioms certificate_pushforward
end CubeRev030.CertificateCover
