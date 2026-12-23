import LiePotential
import FaultTolerantFunction

/-
  CUBE-REV 0.30: strategies that attain the price of a lie, up to a constant that does not depend on the number of lies.

  `identify_upper` : identifying a hypothesis with a fixed separating family of questions.
  `function_upper` : evaluating a function defined on all answer words.

  No Mathlib, no `sorry`, no `native_decide`.
-/

namespace LieUpperBound
open Strategy LiePotential FaultTolerantFunction
set_option linter.unusedSectionVars false

variable {Q A S Z : Type} [DecidableEq A] [DecidableEq S] [DecidableEq Q]
variable (US : List S) (LQ : List Q) (LA : List A) (ans : Q → S → A)

def lie (y : S) (q : Q) (b : A) : Nat := if ans q y = b then 0 else 1

/-- The part of the constant that comes from the potential: `n · (n k)` for `n` questions and `k` answers. -/
def C0 : Rat := (LQ.length : Rat) * ((LQ.length : Rat) * (LA.length : Rat))

theorem psi_nonneg (x : S → Rat) : 0 ≤ psi US LQ LA ans x :=
  sum_nonneg fun _ _ => sum_nonneg fun _ _ => abs'_nonneg _

theorem G_zero (C H : Rat) (err : S → Nat) :
    G US LQ LA ans C H err (fun _ => 0) = -(C * ((LQ.length : Rat) * (LA.length : Rat))) := by
  have h1 : ∀ q b, ell US ans q b (fun _ => 0) = -1 := fun q b => by
    unfold ell; rw [sum_congr (g := fun _ => 0) fun y _ => by grind, sum_zero]; grind
  have h2 : psi US LQ LA ans (fun _ => 0) = (LQ.length : Rat) * (LA.length : Rat) := by
    unfold psi
    rw [sum_congr (g := fun _ => (LA.length : Rat)) fun q _ => by
      rw [sum_congr (g := fun _ => 1) fun b _ => by rw [h1]; unfold abs'; split <;> grind, sum_const]; grind, sum_const]
  unfold G
  rw [h2, sum_congr (g := fun _ => 0) fun y _ => by grind, sum_zero]; grind

theorem G_step (C H : Rat) (err : S → Nat) (q : Q) (b : A) (x : S → Rat) :
    G US LQ LA ans C H (fun y => err y + lie ans y q b) x = G US LQ LA ans C H err x - ell US ans q b x - 1 := by
  unfold G ell
  rw [sum_congr (f := fun y => (H - ((err y + lie ans y q b : Nat) : Rat)) * x y)
    (g := fun y => (H - (err y : Rat)) * x y + (-1) * (ms ans q b y * x y)) fun y _ => by
      unfold lie ms; push_cast; split <;> simp <;> grind, sum_add, sum_mul]; grind

theorem ell_zero (q : Q) (b : A) : ell US ans q b (fun _ => 0) = -1 := by
  unfold ell; rw [sum_congr (g := fun _ => 0) fun y _ => by grind, sum_zero]; grind

/-- Resolving the identity is the identification problem of `Strategy`. -/
theorem identifies_iff (miss : S → Q → A → Nat) (e : Nat) (t : Tree Q A) : ∀ err,
    Identifies (fun _ => True) miss e t err ↔ Resolves id miss e t err := by
  induction t with
  | stop => intro err; simp [Identifies, Resolves]
  | ask q k ih => intro err; simp only [Identifies, Resolves]; exact forall_congr' fun a => ih a _

def Unresolved (f : S → Z) (e : Nat) (err : S → Nat) : Prop := ∃ y z, f y ≠ f z ∧ err y ≤ e ∧ err z ≤ e

/-- Weights can be raised at a live hypothesis whenever the game is not over and every question has slack `d`. -/
def Raisable (f : S → Z) (e : Nat) (B : (S → Rat) → Prop) : Prop :=
  ∀ err, Unresolved f e err → ∀ x d, B x → 0 < d → (∀ q ∈ LQ, ∃ b ∈ LA, ell US ans q b x ≤ -d) →
    ∃ z ∈ US, err z ≤ e ∧ B (raise x z d)

theorem exists_strategy (f : S → Z) (e : Nat) (B : (S → Rat) → Prop) (hB : Convex (Q := Q) B) (h0 : B fun _ => 0)
    (hn : US.Nodup) (hLQ : LQ ≠ []) (hLA : ∀ b : A, b ∈ LA) (hr : Raisable US LQ LA ans f e B)
    (C H : Rat) (hC : C = LQ.length) (hH : H = e + 1 + (C * (LQ.length * LA.length) + 2 * C)) :
    ∀ (d : Nat) (err : S → Nat) (T : Rat), (∀ x, B x → G US LQ LA ans C H err x ≤ T) →
      T + C * (LQ.length * LA.length) < d + 1 →
      ∃ t : Tree Q A, Bounded t d ∧ Resolves f (lie ans) e t err := by
  intro d
  induction d with
  | zero =>
    intro err T hT hd
    refine ⟨.stop, trivial, fun y z hy hz => Classical.byContradiction fun hne => ?_⟩
    obtain ⟨q, _, hq⟩ := step US LQ LA ans B hB hn hLQ e err T (hr err ⟨y, z, hne, hy, hz⟩) C H hC hH hT
    have h1 := hq (ans q y) (hLA _) _ h0
    have h2 := G_step US LQ LA ans C H err q (ans q y) (fun _ => 0)
    rw [G_zero] at h2
    simp at hd; grind
  | succ d ih =>
    intro err T hT hd
    by_cases hu : Unresolved f e err
    · obtain ⟨q, _, hq⟩ := step US LQ LA ans B hB hn hLQ e err T (hr err hu) C H hC hH hT
      have h1 : ∀ b, ∃ t : Tree Q A, Bounded t d ∧ Resolves f (lie ans) e t (fun y => err y + lie ans y q b) := fun b =>
        ih _ (T - 1) (fun x hx => by have := hq b (hLA b) x hx; rw [G_step]; grind) (by push_cast at hd; grind)
      obtain ⟨k, hk⟩ := Classical.axiomOfChoice h1
      exact ⟨.ask q k, fun a => (hk a).1, fun a => (hk a).2⟩
    · exact ⟨.stop, trivial, fun y z hy hz => Classical.byContradiction fun hne => hu ⟨y, z, hne, hy, hz⟩⟩

theorem upper (f : S → Z) (e d : Nat) (B : (S → Rat) → Prop) (hB : Convex (Q := Q) B) (h0 : B fun _ => 0)
    (hn : US.Nodup) (hLQ : LQ ≠ []) (hLA : ∀ b : A, b ∈ LA) (hr : Raisable US LQ LA ans f e B)
    (R : Rat) (hR : ∀ x, B x → sum US x ≤ R)
    (hd : R * (e + 1) + (R * (C0 LQ LA + 2 * LQ.length) + C0 LQ LA) < d + 1) :
    ∃ t : Tree Q A, Bounded t d ∧ Resolves f (lie ans) e t (fun _ => 0) := by
  have hc : (0 : Rat) ≤ LQ.length := by exact_mod_cast Nat.zero_le _
  have hk : (0 : Rat) ≤ LA.length := by exact_mod_cast Nat.zero_le _
  have he : (0 : Rat) ≤ e := by exact_mod_cast Nat.zero_le _
  have h1 := Rat.mul_nonneg hc (Rat.mul_nonneg hc hk)
  refine exists_strategy US LQ LA ans f e B hB h0 hn hLQ hLA hr _ _ rfl rfl d _
    ((e + 1 + ((LQ.length : Rat) * (LQ.length * LA.length) + 2 * LQ.length)) * R) (fun x hx => ?_) ?_
  · have h2 := Rat.mul_nonneg hc (psi_nonneg US LQ LA ans x)
    have h3 := Rat.mul_le_mul_of_nonneg_left (hR x hx)
      (show 0 ≤ (e : Rat) + 1 + ((LQ.length : Rat) * (LQ.length * LA.length) + 2 * LQ.length) by grind)
    unfold G
    rw [sum_congr (g := fun y => (e + 1 + ((LQ.length : Rat) * (LQ.length * LA.length) + 2 * LQ.length)) * x y)
      fun y _ => by simp; grind, sum_mul]
    grind
  · unfold C0 at hd; grind

/-! ### The closed convex hull, described by linear inequalities -/

def Hull (P : (S → Rat) → Prop) (x : S → Rat) : Prop :=
  ∀ (a : S → Rat) (β : Rat), (∀ p, P p → sum US (fun y => a y * p y) ≤ β) → sum US (fun y => a y * x y) ≤ β

theorem hull_of {P : (S → Rat) → Prop} {x : S → Rat} (h : P x) : Hull US P x := fun _ _ H => H x h

theorem hull_convex (P : (S → Rat) → Prop) : Convex (Q := Q) (Hull US P) := by
  intro I p x hp h1 hx a β H
  rw [lin_comb]
  have : sum I (fun i => p i * sum US (fun y => a y * x i y)) ≤ sum I fun i => β * p i :=
    sum_le fun i hi => by have := Rat.mul_le_mul_of_nonneg_left (hx i hi a β H) (hp i hi); grind
  rw [sum_mul, h1] at this; grind

theorem hull_total {P : (S → Rat) → Prop} {R : Rat} (hR : ∀ p, P p → sum US p ≤ R) {x : S → Rat} (hx : Hull US P x) :
    sum US x ≤ R := by
  have := hx (fun _ => 1) R fun p hp => by rw [sum_congr (g := p) fun y _ => by grind]; exact hR p hp
  rwa [sum_congr (g := x) fun y _ => by grind] at this

theorem hull_nonneg (hn : US.Nodup) {P : (S → Rat) → Prop} (h : ∀ p, P p → ∀ y, 0 ≤ p y) {x : S → Rat} (hx : Hull US P x)
    {y : S} (hy : y ∈ US) : 0 ≤ x y := by
  have key : ∀ g : S → Rat, sum US (fun z => (if z = y then -1 else 0) * g z) = - g y := fun g => by
    rw [sum_congr (g := fun z => if z = y then - g z else 0) fun z _ => by split <;> grind]
    exact sum_single hn hy fun z => - g z
  have := hx (fun z => if z = y then -1 else 0) 0 fun p hp => by rw [key]; have := h p hp y; grind
  rw [key] at this; grind

theorem ms_nonneg (q : Q) (b : A) (y : S) : 0 ≤ ms ans q b y := by unfold ms; split <;> grind

theorem ell_raise (hn : US.Nodup) {z : S} (hz : z ∈ US) (q : Q) (b : A) (x : S → Rat) {d : Rat} (hd : 0 < d)
    (h : ell US ans q b x ≤ -d) : ell US ans q b (raise x z d) ≤ 0 := by
  unfold ell at h ⊢; rw [lin_raise hn hz]; unfold ms at h ⊢; split <;> grind

/-! ### Identification -/

/-- The polytope `P` of the paper: weights in `[0,1]` such that every question has an answer
whose opponents weigh at most one. -/
def PI (p : S → Rat) : Prop := (∀ y, 0 ≤ p y ∧ p y ≤ 1) ∧ ∀ q ∈ LQ, ∃ b ∈ LA, ell US ans q b p ≤ 0

theorem raise_nonneg {x : S → Rat} {z : S} {d : Rat} (hd : 0 < d) (h : ∀ y, 0 ≤ x y) (y : S) : 0 ≤ raise x z d y := by
  have := h y; unfold raise; split <;> grind

/-- **Identification, upper bound.** If every weight vector in `P` has total at most `R`, then `d` questions suffice against
`e` changing lies as soon as `d + 1 > R (e + 1) + const`. The constant is explicit and free of `e`. -/
theorem identify_upper (hU : ∀ y : S, y ∈ US) (hn : US.Nodup) (hLQ : LQ ≠ []) (hLA : ∀ b : A, b ∈ LA)
    (hsep : ∀ y z : S, y ≠ z → ∃ q ∈ LQ, ans q y ≠ ans q z)
    (R : Rat) (hR : ∀ p, PI US LQ LA ans p → sum US p ≤ R) (e d : Nat)
    (hd : R * (e + 1) + (R * (C0 LQ LA + 2 * LQ.length) + C0 LQ LA) < d + 1) :
    ∃ t : Tree Q A, Bounded t d ∧ Identifies (fun _ => True) (lie ans) e t (fun _ => 0) := by
  by_cases hS : Nonempty S
  case neg => exact ⟨.stop, trivial, fun y => absurd ⟨y⟩ hS⟩
  obtain ⟨y0⟩ := hS
  have hP0 : PI US LQ LA ans fun _ => 0 := by
    refine ⟨fun _ => by grind, fun q _ => ⟨ans q y0, hLA _, ?_⟩⟩
    rw [ell_zero]; grind
  have hr : Raisable US LQ LA ans id e (Hull US (PI US LQ LA ans)) := by
    intro err ⟨y, z, hyz, hy, hz⟩ x δ hx hδ hs
    have hx0 : ∀ u, 0 ≤ x u := fun u => hull_nonneg US hn (fun p hp y => (hp.1 y).1) hx (hU u)
    have room : ∃ u, err u ≤ e ∧ x u + δ ≤ 1 := by
      refine Classical.byContradiction fun hno => ?_
      have h1 : ¬ x y + δ ≤ 1 := fun h => hno ⟨y, hy, h⟩
      have h2 : ¬ x z + δ ≤ 1 := fun h => hno ⟨z, hz, h⟩
      obtain ⟨q, hq, hqne⟩ := hsep y z hyz
      obtain ⟨b, _, hb⟩ := hs q hq
      have h3 := fun u => le_sum (f := fun y => ms ans q b y * x y)
        (fun y _ => Rat.mul_nonneg (ms_nonneg ans q b y) (hx0 y)) (hU u)
      unfold ell at hb
      by_cases hyb : ans q y = b
      · have h4 := h3 z
        have : ms ans q b z = 1 := by unfold ms; rw [ite_eq_right fun h => hqne (hyb.trans h.symm)]
        simp only [this] at h4; grind
      · have h4 := h3 y
        have : ms ans q b y = 1 := by unfold ms; rw [ite_eq_right hyb]
        simp only [this] at h4; grind
    obtain ⟨u, hu, hu1⟩ := room
    refine ⟨u, hU u, hu, ?_⟩
    -- the raised point satisfies the inequalities of `P`, except that `x ≤ 1` has to be read off the hull
    have hx1 : ∀ v, x v ≤ 1 := fun v => by
      have key : ∀ g : S → Rat, sum US (fun z => (if z = v then 1 else 0) * g z) = g v := fun g => by
        rw [sum_congr (g := fun z => if z = v then g z else 0) fun z _ => by split <;> grind]
        exact sum_single hn (hU v) g
      have := hx (fun z => if z = v then 1 else 0) 1 fun p hp => by rw [key]; exact (hp.1 v).2
      rwa [key] at this
    refine hull_of US ⟨fun v => ⟨raise_nonneg hδ hx0 v, ?_⟩, fun q hq => ?_⟩
    · have := hx1 v
      by_cases h : v = u
      · subst h; unfold raise; simp; exact hu1
      · unfold raise; simp [h]; grind
    · obtain ⟨b, hb, h⟩ := hs q hq
      exact ⟨b, hb, ell_raise US ans hn (hU u) q b x hδ h⟩
  obtain ⟨t, hb, ht⟩ := upper US LQ LA ans id e d _ (hull_convex US _) (hull_of US hP0) hn hLQ hLA hr R
    (fun x hx => hull_total US hR hx) hd
  exact ⟨t, hb, (identifies_iff (lie ans) e t _).2 ht⟩

/-! ### Functions on all answer words -/

variable [DecidableEq Z] (f : S → Z)

/-- `a` on the class of `u`, zero elsewhere. -/
def on (u : S) (a : S → Rat) (y : S) : Rat := if f y = f u then a y else 0

/-- Residual weights on the class of `u` that a hypothesis `v` outside the class allows. -/
def PV (u v : S) (p : S → Rat) : Prop :=
  (∀ y, 0 ≤ p y) ∧ ∀ q ∈ LQ, sum US (fun y => on f u (ms ans q (ans q v)) y * p y) ≤ 1

/-- The polytope of the function problem: one answer word for all questions, and on every class the weights
satisfy each linear inequality that holds for all residual weights of that class. -/
def PF (p : S → Rat) : Prop :=
  (∀ y, 0 ≤ p y) ∧ (∃ w, ∀ q ∈ LQ, ell US ans q (ans q w) p ≤ 0) ∧
  ∀ (u : S) (a : S → Rat) (β : Rat), (∀ v, f v ≠ f u → ∀ p', PV US LQ ans f u v p' → sum US (fun y => on f u a y * p' y) ≤ β) →
    sum US (fun y => on f u a y * p y) ≤ β

/-- **`R ≤ Φ + 1`.** `cert w` is a fractional certificate of `f` at `w` of size at most `Φ`. -/
theorem total_le (Φ : Rat) (cert : S → Q → Rat) (h0 : ∀ w q, 0 ≤ cert w q) (hΦ : ∀ w, sum LQ (cert w) ≤ Φ)
    (hcert : ∀ w y, f y ≠ f w → 1 ≤ sum LQ fun q => cert w q * ms ans q (ans q w) y)
    (p : S → Rat) (hp : PF US LQ ans f p) : sum US p ≤ Φ + 1 := by
  obtain ⟨hp0, ⟨w, hw⟩, hG⟩ := hp
  let h := fun y => sum LQ fun q => cert w q * ms ans q (ans q w) y
  have hh : ∀ y, 0 ≤ h y := fun y => sum_nonneg fun q _ => Rat.mul_nonneg (h0 w q) (ms_nonneg ..)
  let g := fun y => if h y ≤ 1 then 1 - h y else 0
  -- weights by distance from `w`
  have h1 : sum US (fun y => h y * p y) ≤ Φ := by
    have e1 : sum US (fun y => h y * p y) = sum LQ fun q => cert w q * sum US fun y => ms ans q (ans q w) y * p y := by
      rw [sum_congr (g := fun y => sum LQ fun q => cert w q * (ms ans q (ans q w) y * p y)) fun y _ => by
        rw [sum_congr (g := fun q => p y * (cert w q * ms ans q (ans q w) y)) fun q _ => by grind, sum_mul]
        simp only [h]; grind]
      rw [sum_comm]; exact sum_congr fun q _ => sum_mul ..
    rw [e1]
    refine Rat.le_trans (sum_le fun q hq => ?_) (hΦ w)
    have h2 := hw q hq; unfold ell at h2
    have := Rat.mul_le_mul_of_nonneg_left (show sum US (fun y => ms ans q (ans q w) y * p y) ≤ 1 by grind) (h0 w q)
    grind
  have h2 : sum US (fun y => on f w g y * p y) ≤ 1 := by
    refine hG w g 1 fun v hv p' hp' => ?_
    let τ := sum LQ fun q => cert w q * ms ans q (ans q w) v
    have hτ : 1 ≤ τ := hcert w v hv
    have e1 : sum US (fun y => sum LQ (fun q => cert w q * ms ans q (ans q w) v * (on f w (ms ans q (ans q v)) y * p' y))) ≤ τ := by
      rw [sum_comm]
      refine sum_le fun q hq => ?_
      rw [sum_mul]
      have := Rat.mul_le_mul_of_nonneg_left (hp'.2 q hq) (Rat.mul_nonneg (h0 w q) (ms_nonneg ans q (ans q w) v))
      grind
    have e2 : ∀ y, τ * (on f w g y * p' y) ≤
        sum LQ (fun q => cert w q * ms ans q (ans q w) v * (on f w (ms ans q (ans q v)) y * p' y)) := fun y => by
      by_cases hy : f y = f w
      · have e3 : τ - h y ≤ sum LQ fun q => cert w q * ms ans q (ans q w) v * ms ans q (ans q v) y := by
          have : τ - h y = sum LQ fun q => cert w q * ms ans q (ans q w) v + (-1) * (cert w q * ms ans q (ans q w) y) := by
            rw [sum_add, sum_mul]; simp only [τ, h]; grind
          rw [this]
          refine sum_le fun q _ => ?_
          have h5 := h0 w q
          unfold ms
          by_cases c1 : ans q v = ans q w
          · simp only [c1, ite_true]; split <;> grind
          · by_cases c2 : ans q y = ans q w
            · have c3 : ¬ ans q w = ans q v := fun h => c1 h.symm
              simp only [c1, c2, c3, ite_true, ite_false]; grind
            · simp only [c1, c2, ite_false]; split <;> grind
        have e4 : τ * g y ≤ sum LQ fun q => cert w q * ms ans q (ans q w) v * ms ans q (ans q v) y := by
          simp only [g]
          split
          · have := Rat.mul_nonneg (show 0 ≤ τ - 1 by grind) (hh y); grind
          · have : 0 ≤ sum LQ fun q => cert w q * ms ans q (ans q w) v * ms ans q (ans q v) y :=
              sum_nonneg fun q _ => Rat.mul_nonneg (Rat.mul_nonneg (h0 w q) (ms_nonneg ..)) (ms_nonneg ..)
            grind
        have e5 := Rat.mul_le_mul_of_nonneg_left e4 (hp'.1 y)
        rw [sum_congr (g := fun q => p' y * (cert w q * ms ans q (ans q w) v * ms ans q (ans q v) y)) fun q _ => by
          simp only [on, hy, ite_true]; grind, sum_mul]
        simp only [on, hy, ite_true]; grind
      · simp only [on, hy, ite_false]
        rw [sum_congr (g := fun _ => 0) fun q _ => by grind, sum_zero]; grind
    have e3 := sum_le (l := US) fun y _ => e2 y
    rw [sum_mul] at e3
    have e4 : τ * sum US (fun y => on f w g y * p' y) ≤ τ * 1 := by grind
    exact Rat.le_of_mul_le_mul_left e4 (by grind)
  have h3 : sum US p ≤ sum US fun y => h y * p y + on f w g y * p y := sum_le fun y _ => by
    have hy0 := hp0 y
    by_cases hy : f y = f w
    · simp only [on, hy, ite_true, g]
      split
      · grind
      · have := Rat.mul_nonneg (show 0 ≤ h y - 1 by grind) hy0; grind
    · have := Rat.mul_nonneg (show 0 ≤ h y - 1 by have := hcert w y hy; simp only [h]; grind) hy0
      simp only [on, hy, ite_false]; grind
  rw [sum_add] at h3; grind

/-- **Functions, upper bound.** If every answer word is realized by some input and `f` has fractional certificates of
size at most `Φ` at every input, then `d` questions evaluate `f` against `e` changing lies
as soon as `d + 1 > (Φ + 1)(e + 1) + const`. -/
theorem function_upper (hU : ∀ y : S, y ∈ US) (hn : US.Nodup) (hLQ : LQ ≠ []) (hLA : ∀ b : A, b ∈ LA)
    (hall : ∀ w : Q → A, ∃ y, ∀ q ∈ LQ, ans q y = w q)
    (Φ : Rat) (cert : S → Q → Rat) (h0 : ∀ w q, 0 ≤ cert w q) (hΦ : ∀ w, sum LQ (cert w) ≤ Φ)
    (hcert : ∀ w y, f y ≠ f w → 1 ≤ sum LQ fun q => cert w q * ms ans q (ans q w) y) (e d : Nat)
    (hd : (Φ + 1) * (e + 1) + ((Φ + 1) * (C0 LQ LA + 2 * LQ.length) + C0 LQ LA) < d + 1) :
    ∃ t : Tree Q A, Bounded t d ∧ Resolves f (lie ans) e t (fun _ => 0) := by
  by_cases hS : Nonempty S
  case neg => exact ⟨.stop, trivial, fun y => absurd ⟨y⟩ hS⟩
  obtain ⟨y0⟩ := hS
  by_cases hconst : ∀ y z, f y = f z
  · exact ⟨.stop, trivial, fun y z _ _ => hconst y z⟩
  have zero : ∀ a : S → Rat, sum US (fun y => a y * 0) = 0 := fun a => by
    rw [sum_congr (g := fun _ => 0) fun y _ => by grind, sum_zero]
  have hP0 : PF US LQ ans f fun _ => 0 := by
    refine ⟨fun _ => Rat.le_refl, ⟨y0, fun q _ => by rw [ell_zero]; grind⟩, fun u a β H => ?_⟩
    have : ∃ v, f v ≠ f u := Classical.byContradiction fun h => hconst fun y z => by
      have h1 : f y = f u := Classical.byContradiction fun h2 => h ⟨y, h2⟩
      have h2 : f z = f u := Classical.byContradiction fun h2 => h ⟨z, h2⟩
      rw [h1, h2]
    obtain ⟨v, hv⟩ := this
    exact H v hv (fun _ => 0) ⟨fun _ => Rat.le_refl, fun q _ => by rw [zero]; grind⟩
  have hr : Raisable US LQ LA ans f e (Hull US (PF US LQ ans f)) := by
    intro err ⟨y, z, hyz, hy, hz⟩ x δ hx hδ hs
    have hx0 : ∀ u, 0 ≤ x u := fun u => hull_nonneg US hn (fun p hp y => hp.1 y) hx (hU u)
    have hs' : ∀ q, ∃ b, q ∈ LQ → ell US ans q b x ≤ -δ := fun q => by
      by_cases hq : q ∈ LQ
      · obtain ⟨b, _, hb⟩ := hs q hq; exact ⟨b, fun _ => hb⟩
      · exact ⟨ans q y0, fun h => absurd h hq⟩
    obtain ⟨w, hw⟩ := Classical.axiomOfChoice hs'
    obtain ⟨v, hv⟩ := hall w
    have : ∃ u, err u ≤ e ∧ f v ≠ f u := by
      by_cases h : f v = f y
      · exact ⟨z, hz, fun h2 => hyz (h.symm.trans h2)⟩
      · exact ⟨y, hy, h⟩
    obtain ⟨u, hu, hvu⟩ := this
    have hx' := raise_nonneg (z := u) hδ hx0
    have hell : ∀ q ∈ LQ, ell US ans q (ans q v) (raise x u δ) ≤ 0 := fun q hq => by
      rw [hv q hq]; exact ell_raise US ans hn (hU u) q (w q) x hδ (hw q hq)
    refine ⟨u, hU u, hu, hull_of US ⟨hx', ⟨v, hell⟩, fun u' a β H => ?_⟩⟩
    by_cases hc : f u = f u'
    · refine H v (fun h => hvu (h.trans hc.symm)) _ ⟨hx', fun q hq => ?_⟩
      have h1 := hell q hq; unfold ell at h1
      refine Rat.le_trans (sum_le (g := fun y => ms ans q (ans q v) y * raise x u δ y) fun y _ => ?_) (by grind)
      unfold on; split
      · exact Rat.le_refl
      · have := Rat.mul_nonneg (ms_nonneg ans q (ans q v) y) (hx' y); grind
    · rw [lin_raise hn (hU u)]
      have h1 := hx (on f u' a) β fun p hp => hp.2.2 u' a β H
      have h2 : on f u' a u = 0 := by unfold on; rw [ite_eq_right hc]
      rw [h2]; grind
  exact upper US LQ LA ans f e d _ (hull_convex US _) (hull_of US hP0) hn hLQ hLA hr (Φ + 1)
    (fun x hx => hull_total US (total_le US LQ ans f Φ cert h0 hΦ hcert) hx) hd

/-! ### The hypotheses can be met: one bit, read directly -/

example (e : Nat) : ∃ t : Tree Unit Bool, Bounded t (2 * e + 12) ∧ Identifies (fun _ => True) (lie fun _ y => y) e t (fun _ => 0) := by
  refine identify_upper [true, false] [()] [true, false] (fun _ y => y) (by decide) (by decide) (by decide) (by decide)
    (fun y z h => ⟨(), by simp, h⟩) 2 (fun p hp => ?_) e _ ?_
  · have h1 := (hp.1 true).2; have h2 := (hp.1 false).2; simp only [sum, List.foldr]; grind
  · simp [C0]; push_cast; grind

example (e : Nat) : ∃ t : Tree Unit Bool, Bounded t (2 * e + 12) ∧ Resolves (id : Bool → Bool) (lie fun _ y => y) e t (fun _ => 0) := by
  refine function_upper [true, false] [()] [true, false] (fun _ y => y) id (by decide) (by decide) (by decide) (by decide)
    (fun w => ⟨w (), by simp⟩) 1 (fun _ _ => 1) (fun _ _ => by grind) (fun _ => by simp only [sum, List.foldr]; grind)
    (fun w y h => ?_) e _ ?_
  · simp only [sum, List.foldr, ms, id] at h ⊢; simp [h]; grind
  · simp [C0]; push_cast; grind

end LieUpperBound

#print axioms LieUpperBound.identify_upper
#print axioms LieUpperBound.function_upper
