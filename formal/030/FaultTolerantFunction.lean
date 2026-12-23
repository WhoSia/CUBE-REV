import Strategy

/-
  CUBE-REV 0.30: lower bound for evaluating a function when at most `e` replies are wrong
  and wrong replies may change between repeated questions. Identification is in `LiarRateLowerBound`.
  Weights are integers over a common denominator `s`. No Mathlib, no `sorry`, no `native_decide`.
-/

namespace FaultTolerantFunction
open Strategy

variable {Q A S Z : Type}

/-- When `t` stops, all hypotheses with total error at most `e` have the same value of `f`. -/
def Resolves (f : S → Z) (miss : S → Q → A → Nat) (e : Nat) : Tree Q A → (S → Nat) → Prop
  | .stop, err => ∀ x y, err x ≤ e → err y ≤ e → f x = f y
  | .ask q k, err => ∀ a, Resolves f miss e (k a) (fun x => err x + miss x q a)

def wsum (l : List S) (g : S → Nat) : Nat := l.foldr (fun y s => g y + s) 0

theorem wsum_le {l : List S} {g h : S → Nat} (H : ∀ y ∈ l, g y ≤ h y) : wsum l g ≤ wsum l h := by
  induction l with
  | nil => simp [wsum]
  | cons a l ih =>
    have h1 := H a (by simp)
    have h2 := ih fun y hy => H y (by simp [hy])
    simp only [wsum, List.foldr_cons] at h2 ⊢; omega

theorem wsum_add (l : List S) (g h : S → Nat) : wsum l (fun y => g y + h y) = wsum l g + wsum l h := by
  induction l with
  | nil => simp [wsum]
  | cons a l ih => simp only [wsum, List.foldr_cons] at ih ⊢; omega

theorem wsum_mul (l : List S) (g : S → Nat) (c : Nat) : wsum l (fun y => g y * c) = wsum l g * c := by
  induction l with
  | nil => simp [wsum]
  | cons a l ih => simp only [wsum, List.foldr_cons] at ih ⊢; rw [ih, Nat.add_mul]

/-- Two live hypotheses with different values: always giving a reply that is right for `v`
costs at least the number of errors `x` has left, plus one. -/
theorem duel (f : S → Z) (miss : S → Q → A → Nat) (e : Nat) (x v : S) (hf : f x ≠ f v)
    (hd : ∀ q, ∃ a, miss v q a = 0 ∧ miss x q a ≤ 1) (t : Tree Q A) : ∀ err d,
    Resolves f miss e t err → Bounded t d → err x ≤ e → err v ≤ e → e + 1 ≤ d + err x := by
  induction t with
  | stop => intro err d h _ hx hv; exact absurd (h x v hx hv) hf
  | ask q k ih =>
    intro err d h hb hx hv
    cases d with
    | zero => exact hb.elim
    | succ d =>
      obtain ⟨a, h0, h1⟩ := hd q
      by_cases hl : err x + miss x q a ≤ e
      · have := ih a _ d (h a) (hb a) hl (by simp [h0, hv]); omega
      · omega

/-- One question answered by `a` lowers the weighted residual by at most `s`. -/
theorem drop (l : List S) (wt : S → Nat) (m err : S → Nat) (e s : Nat)
    (hs : wsum l (fun y => wt y * m y) ≤ s) :
    wsum l (fun y => wt y * (e + 1 - err y)) ≤ wsum l (fun y => wt y * (e + 1 - (err y + m y))) + s := by
  refine Nat.le_trans (wsum_le (h := fun y => wt y * (e + 1 - (err y + m y)) + wt y * m y) ?_) ?_
  · intro y _; simp only [← Nat.mul_add]; exact Nat.mul_le_mul_left _ (by omega)
  · rw [wsum_add]; omega

theorem function_step (f : S → Z) (miss : S → Q → A → Nat) (e s : Nat) (x : S) (w : Q → A)
    (l : List S) (wt : S → Nat) (hx : ∀ q, miss x q (w q) = 0) (hl : ∀ y ∈ l, f x ≠ f y)
    (hd : ∀ y ∈ l, ∀ q, ∃ a, miss y q a = 0 ∧ miss x q a ≤ 1)
    (hs : ∀ q, wsum l (fun y => wt y * miss y q (w q)) ≤ s) (t : Tree Q A) : ∀ err d,
    Resolves f miss e t err → Bounded t d → err x = 0 → (∃ y ∈ l, err y ≤ e) →
    wsum l (fun y => wt y * (e + 1 - err y)) + s * e ≤ s * d := by
  induction t with
  | stop => intro err d h _ h0 ⟨y, hy, hv⟩; exact absurd (h x y (by omega) hv) (hl y hy)
  | ask q k ih =>
    intro err d h hb h0 ⟨v, hv, hve⟩
    have hdl := duel f miss e x v (hl v hv) (hd v hv) _ err d h hb (by omega) hve
    cases d with
    | zero => exact hb.elim
    | succ d =>
      by_cases hc : ∃ y ∈ l, err y + miss y q (w q) ≤ e
      · have h1 := ih (w q) _ d (h _) (hb _) (by simp [h0, hx]) hc
        have h2 := drop l wt (fun y => miss y q (w q)) err e s (hs q)
        simp only [Nat.mul_succ] at h1 ⊢; omega
      · have h1 : wsum l (fun y => wt y * (e + 1 - err y)) ≤ wsum l (fun y => wt y * miss y q (w q)) :=
          wsum_le fun y hy => Nat.mul_le_mul_left _ (by
            have : ¬ err y + miss y q (w q) ≤ e := fun h => hc ⟨y, hy, h⟩
            omega)
        have h2 := hs q
        have h3 : s * e ≤ s * d := Nat.mul_le_mul_left _ (by omega)
        simp only [Nat.mul_succ]; omega

/-- **Functions.** `x` is an input, `w` its replies, `l` inputs with another value and weights `wt` such that
at every question the inputs of `l` that disagree with `x` have weight at most `s`.
Then `s * (d + 1) ≥ (weight + s) * (e + 1)` for every strategy of depth `d`. -/
theorem function_lower (f : S → Z) (miss : S → Q → A → Nat) (e s d : Nat) (x : S) (w : Q → A)
    (l : List S) (wt : S → Nat) (hne : l ≠ []) (hx : ∀ q, miss x q (w q) = 0) (hl : ∀ y ∈ l, f x ≠ f y)
    (hd : ∀ y ∈ l, ∀ q, ∃ a, miss y q a = 0 ∧ miss x q a ≤ 1)
    (hs : ∀ q, wsum l (fun y => wt y * miss y q (w q)) ≤ s) (t : Tree Q A)
    (h : Resolves f miss e t (fun _ => 0)) (hb : Bounded t d) :
    (wsum l wt + s) * (e + 1) ≤ s * (d + 1) := by
  obtain ⟨y, hy⟩ := List.exists_mem_of_ne_nil l hne
  have := function_step f miss e s x w l wt hx hl hd hs t _ d h hb rfl ⟨y, hy, Nat.zero_le _⟩
  simp only [Nat.sub_zero, wsum_mul] at this
  rw [Nat.add_mul, Nat.mul_succ s d, Nat.mul_succ s e]; omega

/-! ### Instance: inputs are words, a question reads one letter -/

/-- One error when the reply differs from the letter. -/
def wordMiss [DecidableEq A] (x : Q → A) (q : Q) (a : A) : Nat := if x q = a then 0 else 1

/-- Fault-tolerant evaluation of a function on words. `s` times the depth is at least
`(weight + s)(e + 1) - s`, where `weight / s` is any fractional packing of the inputs with another value
around `x`; its maximum is the fractional certificate complexity. -/
theorem word_function_lower [DecidableEq A] (f : (Q → A) → Z) (e s d : Nat) (x : Q → A)
    (l : List (Q → A)) (wt : (Q → A) → Nat) (hne : l ≠ []) (hl : ∀ y ∈ l, f x ≠ f y)
    (hs : ∀ q, wsum l (fun y => wt y * wordMiss y q (x q)) ≤ s) (t : Tree Q A)
    (h : Resolves f wordMiss e t (fun _ => 0)) (hb : Bounded t d) :
    (wsum l wt + s) * (e + 1) ≤ s * (d + 1) :=
  function_lower f wordMiss e s d x x l wt hne (by simp [wordMiss]) hl
    (fun y _ q => ⟨y q, by simp [wordMiss], by unfold wordMiss; split <;> omega⟩) hs t h hb

end FaultTolerantFunction

#print axioms FaultTolerantFunction.function_lower
#print axioms FaultTolerantFunction.word_function_lower
