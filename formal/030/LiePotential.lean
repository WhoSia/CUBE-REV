import Strategy

/-
  CUBE-REV 0.30: upper bound for the price of a lie, by a concave potential over the rationals.

  `ans q y` is the true answer to question `q` under hypothesis `y`; a wrong answer costs one lie and lies may
  change between repeated questions. `B` is a convex set of rational weight vectors with total at most `R`.
  If weights in `B` can always be raised at a live hypothesis as long as every question still has slack,
  then `(e+1) R + const` questions suffice, and the constant does not depend on `e`.

  No Mathlib, no `sorry`, no `native_decide`.
-/

namespace LiePotential
set_option linter.unusedSectionVars false
open Strategy

/-! ### Sums over lists -/

def sum {α : Type} (l : List α) (f : α → Rat) : Rat := l.foldr (fun a s => f a + s) 0

section
variable {α : Type}

theorem sum_cons (a : α) (l : List α) (f : α → Rat) : sum (a :: l) f = f a + sum l f := rfl

theorem sum_congr {l : List α} {f g : α → Rat} (h : ∀ a ∈ l, f a = g a) : sum l f = sum l g := by
  induction l with
  | nil => rfl
  | cons a l ih => rw [sum_cons, sum_cons, h a (by simp), ih fun b hb => h b (by simp [hb])]

theorem sum_le {l : List α} {f g : α → Rat} (h : ∀ a ∈ l, f a ≤ g a) : sum l f ≤ sum l g := by
  induction l with
  | nil => exact Rat.le_refl
  | cons a l ih =>
    have h1 := h a (by simp); have h2 := ih fun b hb => h b (by simp [hb])
    rw [sum_cons, sum_cons]; grind

theorem sum_add (l : List α) (f g : α → Rat) : sum l (fun a => f a + g a) = sum l f + sum l g := by
  induction l with
  | nil => exact (Rat.add_zero 0).symm
  | cons a l ih => simp only [sum_cons, ih]; grind

theorem sum_mul (l : List α) (c : Rat) (f : α → Rat) : sum l (fun a => c * f a) = c * sum l f := by
  induction l with
  | nil => simp [sum]
  | cons a l ih => simp only [sum_cons, ih]; grind

theorem sum_zero (l : List α) : sum l (fun _ => 0) = 0 := by
  induction l with
  | nil => rfl
  | cons a l ih => rw [sum_cons, ih]; grind

theorem sum_nonneg {l : List α} {f : α → Rat} (h : ∀ a ∈ l, 0 ≤ f a) : 0 ≤ sum l f := by
  have := sum_le (f := fun _ => 0) h; rwa [sum_zero] at this

theorem sum_const (l : List α) (c : Rat) : sum l (fun _ => c) = l.length * c := by
  induction l with
  | nil => simp [sum]
  | cons a l ih => rw [sum_cons, ih, List.length_cons]; push_cast; grind

theorem sum_comm {β : Type} (l : List α) (k : List β) (f : α → β → Rat) :
    sum l (fun a => sum k (f a)) = sum k (fun b => sum l (fun a => f a b)) := by
  induction l with
  | nil => simp only [sum, List.foldr_nil]; exact (sum_zero k).symm
  | cons a l ih => simp only [sum_cons, ih, sum_add]

theorem le_sum {l : List α} {f : α → Rat} (h : ∀ a ∈ l, 0 ≤ f a) {a : α} (ha : a ∈ l) : f a ≤ sum l f := by
  induction l with
  | nil => simp at ha
  | cons b l ih =>
    have h0 := h b (by simp)
    have h1 := sum_nonneg (l := l) (f := f) fun c hc => h c (by simp [hc])
    rw [sum_cons]
    rcases List.mem_cons.1 ha with rfl | ha
    · grind
    · have := ih (fun c hc => h c (by simp [hc])) ha; grind

theorem sum_single [DecidableEq α] {l : List α} (hn : l.Nodup) {a : α} (ha : a ∈ l) (f : α → Rat) :
    sum l (fun b => if b = a then f b else 0) = f a := by
  induction l with
  | nil => simp at ha
  | cons b l ih =>
    rw [List.nodup_cons] at hn
    rw [sum_cons]
    by_cases hb : b = a
    · subst hb
      rw [sum_congr (g := fun _ => 0) fun c hc => by
        by_cases h : c = b
        · exact absurd (h ▸ hc) hn.1
        · simp [h]]
      rw [sum_zero]; simp; grind
    · rw [ih hn.2 (by simpa [Ne.symm hb] using ha)]; simp [hb]; grind
end

def abs' (x : Rat) : Rat := if 0 ≤ x then x else -x

theorem abs'_nonneg (x : Rat) : 0 ≤ abs' x := by unfold abs'; split <;> grind
theorem abs'_add (x y : Rat) : abs' (x + y) ≤ abs' x + abs' y := by unfold abs'; split <;> split <;> split <;> grind
theorem le_abs' (x : Rat) : x ≤ abs' x := by unfold abs'; split <;> grind
theorem abs'_mul {c : Rat} (hc : 0 ≤ c) (x : Rat) : abs' (c * x) = c * abs' x := by
  unfold abs'
  by_cases hx : 0 ≤ x
  · have := Rat.mul_nonneg hc hx; simp [hx, this]
  · have h1 : 0 ≤ c * (-x) := Rat.mul_nonneg hc (by grind)
    by_cases h2 : 0 ≤ c * x
    · have : c * x = 0 := by grind
      simp only [hx, h2, ite_true, ite_false]; grind
    · simp only [hx, h2, ite_false]; grind

theorem abs'_sum {α : Type} (l : List α) (f : α → Rat) : abs' (sum l f) ≤ sum l (fun a => abs' (f a)) := by
  induction l with
  | nil => simp [sum, abs']
  | cons a l ih => rw [sum_cons, sum_cons]; have := abs'_add (f a) (sum l f); grind

/-! ### The potential -/

variable {Q A S : Type} [DecidableEq A] [DecidableEq S]
variable (US : List S) (LQ : List Q) (LA : List A) (ans : Q → S → A)

def ms (q : Q) (b : A) (y : S) : Rat := if ans q y = b then 0 else 1
/-- Weight of the hypotheses that disagree with answer `b`, minus one. -/
def ell (q : Q) (b : A) (x : S → Rat) : Rat := sum US (fun y => ms ans q b y * x y) - 1
def psi (x : S → Rat) : Rat := sum LQ fun q => sum LA fun b => abs' (ell US ans q b x)
def G (C H : Rat) (err : S → Nat) (x : S → Rat) : Rat :=
  sum US (fun y => (H - err y) * x y) - C * psi US LQ LA ans x

def comb {ι : Type} (I : List ι) (p : ι → Rat) (x : ι → S → Rat) : S → Rat := fun y => sum I fun i => p i * x i y

theorem lin_comb {ι : Type} (I : List ι) (p : ι → Rat) (x : ι → S → Rat) (a : S → Rat) :
    sum US (fun y => a y * comb I p x y) = sum I fun i => p i * sum US (fun y => a y * x i y) := by
  unfold comb
  rw [sum_congr (g := fun y => sum I fun i => p i * (a y * x i y)) fun y _ => by
    rw [← sum_mul]; exact sum_congr fun i _ => by grind]
  rw [sum_comm]; exact sum_congr fun i _ => sum_mul ..

theorem ell_comb {ι : Type} (I : List ι) (p : ι → Rat) (hp : sum I p = 1) (x : ι → S → Rat) (q : Q) (b : A) :
    ell US ans q b (comb I p x) = sum I fun i => p i * ell US ans q b (x i) := by
  unfold ell
  rw [lin_comb, sum_congr (f := fun i => p i * (sum US (fun y => ms ans q b y * x i y) - 1))
    (g := fun i => p i * sum US (fun y => ms ans q b y * x i y) + (-1) * p i) fun i _ => by grind,
    sum_add, sum_mul, hp]; grind

/-- A set of weight vectors that is closed under finite convex combinations. -/
def Convex (B : (S → Rat) → Prop) : Prop :=
  ∀ (I : List Q) (p : Q → Rat) (x : Q → S → Rat), (∀ i ∈ I, 0 ≤ p i) → sum I p = 1 → (∀ i ∈ I, B (x i)) → B (comb I p x)

def raise (x : S → Rat) (z : S) (d : Rat) : S → Rat := fun y => x y + if y = z then d else 0

theorem lin_raise {US : List S} (hn : US.Nodup) {z : S} (hz : z ∈ US) (x a : S → Rat) (d : Rat) :
    sum US (fun y => a y * raise x z d y) = sum US (fun y => a y * x y) + a z * d := by
  unfold raise
  rw [sum_congr (g := fun y => a y * x y + if y = z then a y * d else 0) fun y _ => by split <;> grind,
    sum_add, sum_single hn hz (fun y => a y * d)]

theorem abs'_slack {a b η : Rat} (h : a ≤ b + η) (h2 : b ≤ a + η) : abs' a ≤ abs' b + η := by
  unfold abs'; split <;> split <;> grind

theorem kink {s l κ : Rat} (h1 : s - l ≥ κ - -κ) (h2 : -(κ/2) ≤ l) (hκ : 0 < κ) : abs' l + κ ≤ s := by
  unfold abs'; split <;> grind

/-- **Main step.** `C` is the number of questions. If `G ≤ T` on `B` and the state is not resolved, some question
keeps `G ≤ T - 1` on `B` after every answer. `live` is the set of hypotheses at which weights may be raised. -/
theorem step (B : (S → Rat) → Prop) (hB : Convex (Q := Q) B) (hn : US.Nodup) (hLQ : LQ ≠ []) 
    [DecidableEq Q] (e : Nat) (err : S → Nat) (T : Rat)
    (hraise : ∀ x d, B x → 0 < d → (∀ q ∈ LQ, ∃ b ∈ LA, ell US ans q b x ≤ -d) →
      ∃ z ∈ US, err z ≤ e ∧ B (raise x z d))
    (C H : Rat) (hC : C = LQ.length) (hH : H = e + 1 + (C * (LQ.length * LA.length) + 2 * C))
    (hT : ∀ x, B x → G US LQ LA ans C H err x ≤ T) :
    ∃ q ∈ LQ, ∀ b ∈ LA, ∀ x, B x → G US LQ LA ans C H err x - ell US ans q b x ≤ T := by
  refine Classical.byContradiction fun hcon => ?_
  have hcon' : ∀ q, ∃ bx : A × (S → Rat), q ∈ LQ → bx.1 ∈ LA ∧ B bx.2 ∧
      T < G US LQ LA ans C H err bx.2 - ell US ans q bx.1 bx.2 := by
    intro q
    by_cases hqL : q ∈ LQ
    · refine Classical.byContradiction fun h => hcon ⟨q, hqL, fun b hb x hx => ?_⟩
      refine Classical.byContradiction fun h2 => h ⟨(b, x), fun _ => ⟨hb, hx, by grind⟩⟩
    · obtain ⟨q0, h0⟩ := List.exists_mem_of_ne_nil _ hLQ
      by_cases hA : ∃ b : A, True
      · obtain ⟨b, _⟩ := hA; exact ⟨(b, fun _ => 0), fun h => absurd h hqL⟩
      · exact absurd ⟨q0, h0, fun b _ => absurd ⟨b, trivial⟩ hA⟩ hcon
  obtain ⟨sel, hsel⟩ := Classical.axiomOfChoice hcon'
  let bb := fun q => (sel q).1
  let xx := fun q => (sel q).2
  let a := fun q => - ell US ans q (bb q) (xx q)
  have ha : ∀ q ∈ LQ, 0 < a q := fun q h => by
    have h1 := hsel q h; have h2 := hT _ h1.2.1; simp only [a, bb, xx]; grind
  let W := sum LQ fun q => (a q)⁻¹
  have hWi : ∀ q ∈ LQ, 0 ≤ (a q)⁻¹ := fun q h => Rat.le_of_lt (Rat.inv_pos.2 (ha q h))
  have hW : 0 < W := by
    obtain ⟨q0, h0⟩ := List.exists_mem_of_ne_nil _ hLQ
    have h1 := le_sum hWi h0; have h2 := Rat.inv_pos.2 (ha q0 h0)
    show 0 < sum LQ fun q => (a q)⁻¹
    grind
  let κ := W⁻¹
  have hκ : 0 < κ := Rat.inv_pos.2 hW
  let p := fun q => κ * (a q)⁻¹
  have hp : ∀ q ∈ LQ, 0 ≤ p q := fun q h => Rat.mul_nonneg (Rat.le_of_lt hκ) (hWi q h)
  have hp1 : sum LQ p = 1 := by
    show sum LQ (fun q => κ * (a q)⁻¹) = 1
    rw [sum_mul]; exact Rat.inv_mul_cancel _ (by grind)
  have hpa : ∀ q ∈ LQ, p q * a q = κ := fun q h => by
    have h1 := ha q h
    have : (a q)⁻¹ * a q = 1 := Rat.inv_mul_cancel _ (by grind)
    show κ * (a q)⁻¹ * a q = κ
    grind
  let c := comb LQ p xx
  have hc : B c := hB LQ p xx hp hp1 fun q h => (hsel q h).2.1
  have hC0 : 0 < C := by
    rw [hC]; have : 0 < LQ.length := List.length_pos_iff.2 hLQ
    exact_mod_cast this
  -- `psi` of the combination
  let ψ := psi US LQ LA ans
  have term : ∀ q b, abs' (ell US ans q b c) ≤ sum LQ fun i => p i * abs' (ell US ans q b (xx i)) := fun q b => by
    rw [ell_comb US ans LQ p hp1 xx q b]
    refine Rat.le_trans (abs'_sum _ _) (sum_le fun i hi => ?_)
    rw [abs'_mul (hp i hi)]; exact Rat.le_refl
  have psum : sum LQ (fun i => p i * ψ (xx i)) =
      sum LQ fun q => sum LA fun b => sum LQ fun i => p i * abs' (ell US ans q b (xx i)) := by
    show sum LQ (fun i => p i * psi US LQ LA ans (xx i)) = _
    unfold psi
    rw [sum_congr (g := fun i => sum LQ fun q => sum LA fun b => p i * abs' (ell US ans q b (xx i))) fun i _ => by
      rw [← sum_mul]; exact sum_congr fun q _ => (sum_mul ..).symm]
    rw [sum_comm]; exact sum_congr fun q _ => sum_comm ..
  have hψ : ψ c ≤ sum LQ fun i => p i * ψ (xx i) := by
    rw [psum]; exact sum_le fun q _ => sum_le fun b _ => term q b
  -- average of `G`
  let S0 := sum LQ fun i => p i * sum US (fun y => (H - err y) * xx i y)
  have hS0 : sum US (fun y => (H - err y) * c y) = S0 := lin_comb US LQ p xx _
  have hav : T - LQ.length * κ < S0 - C * sum LQ (fun i => p i * ψ (xx i)) := by
    have e1 : S0 - C * sum LQ (fun i => p i * ψ (xx i)) = sum LQ fun i => p i * G US LQ LA ans C H err (xx i) := by
      show sum LQ _ - C * sum LQ _ = _
      rw [sum_congr (f := fun i => p i * G US LQ LA ans C H err (xx i))
        (g := fun i => p i * sum US (fun y => (H - err y) * xx i y) + (-C) * (p i * ψ (xx i))) fun i _ => by
          show p i * (_ - C * ψ (xx i)) = _
          grind, sum_add, sum_mul]
      grind
    have e2 : sum LQ (fun i => p i * T + (-1) * κ) = T - LQ.length * κ := by
      rw [sum_add, sum_const, sum_congr (g := fun i => T * p i) fun i _ => by grind, sum_mul, hp1]; grind
    have hpp : ∀ q ∈ LQ, 0 < p q := fun q h => Rat.mul_pos hκ (Rat.inv_pos.2 (ha q h))
    have hlt : ∀ q ∈ LQ, 0 < p q * G US LQ LA ans C H err (xx q) - (p q * T + (-1) * κ) := fun q h => by
      have h1 := (hsel q h).2.2
      have h2 : 0 < G US LQ LA ans C H err (xx q) + a q - T := by simp only [a, bb, xx]; grind
      have h3 := Rat.mul_pos (hpp q h) h2
      have h4 := hpa q h
      grind
    obtain ⟨q0, h0⟩ := List.exists_mem_of_ne_nil _ hLQ
    have h5 := le_sum (fun q h => Rat.le_of_lt (hlt q h)) h0
    have h6 := hlt q0 h0
    have h7 : sum LQ (fun q => p q * G US LQ LA ans C H err (xx q) - (p q * T + (-1) * κ)) =
        sum LQ (fun i => p i * G US LQ LA ans C H err (xx i)) - sum LQ (fun i => p i * T + (-1) * κ) := by
      rw [sum_congr (g := fun q => p q * G US LQ LA ans C H err (xx q) + (-1) * (p q * T + (-1) * κ)) fun q _ => by grind,
        sum_add, sum_mul]; grind
    rw [e1, ← e2]; grind
  have hGc : G US LQ LA ans C H err c = S0 - C * ψ c := by
    show sum US (fun y => (H - err y) * c y) - C * ψ c = _
    rw [hS0]
  by_cases hcase : ∃ q ∈ LQ, -(κ/2) ≤ ell US ans q (bb q) c
  · -- some question has almost no slack at `c`: the kink of `psi` there is too expensive
    obtain ⟨q, hqL, hqc⟩ := hcase
    have gain1 : abs' (ell US ans q (bb q) c) + κ ≤ sum LQ fun i => p i * abs' (ell US ans q (bb q) (xx i)) := by
      have h1 : sum LQ (fun i => p i * abs' (ell US ans q (bb q) (xx i)) - p i * ell US ans q (bb q) (xx i))
          ≥ p q * abs' (ell US ans q (bb q) (xx q)) - p q * ell US ans q (bb q) (xx q) :=
        le_sum (f := fun i => p i * abs' (ell US ans q (bb q) (xx i)) - p i * ell US ans q (bb q) (xx i)) (fun i hi => by
          have := Rat.mul_nonneg (hp i hi) (show 0 ≤ abs' (ell US ans q (bb q) (xx i)) - ell US ans q (bb q) (xx i) by
            have := le_abs' (ell US ans q (bb q) (xx i)); grind)
          grind) hqL
      have h2 : sum LQ (fun i => p i * abs' (ell US ans q (bb q) (xx i)) - p i * ell US ans q (bb q) (xx i)) =
          sum LQ (fun i => p i * abs' (ell US ans q (bb q) (xx i))) - ell US ans q (bb q) c := by
        rw [sum_congr (g := fun i => p i * abs' (ell US ans q (bb q) (xx i)) + (-1) * (p i * ell US ans q (bb q) (xx i)))
          fun i _ => by grind, sum_add, sum_mul, ell_comb US ans LQ p hp1 xx q (bb q)]; grind
      have h3 : abs' (ell US ans q (bb q) (xx q)) = a q := by
        have := ha q hqL; simp only [a] at this ⊢; unfold abs'; split <;> grind
      have h4 := hpa q hqL
      have h5 : p q * ell US ans q (bb q) (xx q) = -κ := by simp only [a] at h4; grind
      rw [h3, h4, h5, h2] at h1
      exact kink h1 hqc hκ
    have gain : ψ c + κ ≤ sum LQ fun i => p i * ψ (xx i) := by
      rw [psum]
      let D := fun q' b => sum LQ (fun i => p i * abs' (ell US ans q' b (xx i))) - abs' (ell US ans q' b c)
      have hD : ∀ q' b, 0 ≤ D q' b := fun q' b => by have := term q' b; simp only [D]; grind
      have h1 : κ ≤ sum LQ fun q' => sum LA fun b => D q' b := by
        have h2 := le_sum (f := fun b => D q b) (fun b _ => hD q b) (hsel q hqL).1
        have h3 := le_sum (f := fun q' => sum LA fun b => D q' b) (fun q' _ => sum_nonneg fun b _ => hD q' b) hqL
        have h4 : κ ≤ D q (bb q) := by simp only [D]; grind
        exact Rat.le_trans h4 (Rat.le_trans h2 h3)
      have h5 : (sum LQ fun q' => sum LA fun b => D q' b) =
          (sum LQ fun q' => sum LA fun b => sum LQ fun i => p i * abs' (ell US ans q' b (xx i))) - ψ c := by
        show _ = _ - sum LQ (fun q' => sum LA fun b => abs' (ell US ans q' b c))
        rw [sum_congr (g := fun q' => sum LA (fun b => sum LQ fun i => p i * abs' (ell US ans q' b (xx i)))
          + (-1) * sum LA (fun b => abs' (ell US ans q' b c))) fun q' _ => by
            rw [← sum_mul, ← sum_add]; exact sum_congr fun b _ => by simp only [D]; grind]
        rw [sum_add, sum_mul]; grind
      grind
    have h1 := Rat.mul_le_mul_of_nonneg_left gain (Rat.le_of_lt hC0)
    have h2 := hT c hc
    rw [hGc] at h2
    rw [← hC] at hav
    grind
  · -- every question has slack at `c`: raise a live hypothesis
    obtain ⟨z, hzU, hzl, hzB⟩ := hraise c (κ/2) hc (by grind) fun q h => ⟨bb q, (hsel q h).1, by
      refine Classical.byContradiction fun h2 => hcase ⟨q, h, by grind⟩⟩
    have h1 := hT _ hzB
    have hψ2 : ψ (raise c z (κ/2)) ≤ ψ c + LQ.length * LA.length * (κ/2) := by
      show psi US LQ LA ans _ ≤ psi US LQ LA ans c + _
      have : LQ.length * LA.length * (κ/2) = sum LQ (fun _ => sum LA fun _ => κ/2) := by
        rw [sum_const, sum_const]; grind
      rw [this]; unfold psi; rw [← sum_add]
      refine sum_le fun q _ => ?_
      rw [← sum_add]
      refine sum_le fun b _ => ?_
      have : ell US ans q b (raise c z (κ/2)) = ell US ans q b c + ms ans q b z * (κ/2) := by
        unfold ell; rw [lin_raise hn hzU]; grind
      rw [this]
      apply abs'_slack <;> unfold ms <;> split <;> grind
    have h2 : G US LQ LA ans C H err (raise c z (κ/2)) =
        S0 + (H - err z) * (κ/2) - C * ψ (raise c z (κ/2)) := by
      show sum US (fun y => (H - err y) * raise c z (κ/2) y) - C * ψ _ = _
      rw [lin_raise hn hzU, hS0]
    have h3 := Rat.mul_le_mul_of_nonneg_left hψ2 (Rat.le_of_lt hC0)
    have h3' := Rat.mul_le_mul_of_nonneg_left hψ (Rat.le_of_lt hC0)
    have hz' : (err z : Rat) ≤ e := by exact_mod_cast hzl
    have h4 : (C * (LQ.length * LA.length) + 2 * C) * (κ/2) ≤ (H - err z) * (κ/2) :=
      Rat.mul_le_mul_of_nonneg_right (by rw [hH]; grind) (by grind)
    rw [h2] at h1
    rw [← hC] at hav h3 h4
    grind

end LiePotential
