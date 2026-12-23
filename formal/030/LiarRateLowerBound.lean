import Strategy
import SwitchPolicy

/-
  Lower bound for identification with changing lies and an arbitrary fixed family of questions.

  `M` hypotheses, questions of type `Qn`, and `ans q y` is the answer to question `q` when the truth is `y`.
  A wrong answer costs one lie, and lies may differ between repetitions. Let `a : Fin M → Nat` and `N` satisfy
  `a y ≤ N` and, for a fixed answer word `w`, `∑_{y : ans q y ≠ w q} a y ≤ N` for every question `q`.
  In the notation of the paper, `x = a / N` lies in `P`. Then every strategy that identifies the truth in spite
  of `e` lies asks at least `(e+1) ∑ a / N - 1` questions on some branch.

  No Mathlib, no `sorry`, no `native_decide`.
-/

namespace LiarRateLowerBound
open Strategy SwitchPolicy

variable {M : Nat} {Qn A : Type} [DecidableEq A] (ans : Qn → Fin M → A)

/-- One lie when the answer differs from the answer of hypothesis `y`. -/
def lie (y : Fin M) (q : Qn) (b : A) : Nat := if ans q y = b then 0 else 1

/-- Answers still affordable for `y`, plus one. -/
def res (e : Nat) (err : Fin M → Nat) (y : Fin M) : Nat := e + 1 - err y

theorem res_pos {e : Nat} {err : Fin M → Nat} {y : Fin M} : 0 < res e err y ↔ err y ≤ e := by unfold res; omega

/-- **Duel.** Two hypotheses that are still possible need `res y + res z - 1` further questions. -/
theorem duel (e : Nat) : ∀ (t : Tree Qn A) (d : Nat) (err : Fin M → Nat) (y z : Fin M),
    Bounded t d → Identifies (fun _ => True) (lie ans) e t err → y ≠ z → err y ≤ e → err z ≤ e →
    res e err y + res e err z ≤ d + 1 := by
  intro t
  induction t with
  | stop => intro d err y z _ hi hne hy hz; exact absurd (hi y z trivial trivial hy hz) hne
  | ask q k ih =>
    intro d err y z hb hi hne hy hz
    cases d with
    | zero => exact absurd hb (by simp [Bounded])
    | succ d =>
      have step := fun (b : A) => ih b d (fun x => err x + lie ans x q b) y z (hb b) (hi b) hne
      unfold res at *
      by_cases hsame : ans q y = ans q z
      · have := step (ans q y) (by simp [lie]; omega) (by simp [lie, hsame]; omega)
        simp [lie, hsame] at this; omega
      · by_cases hge : e + 1 - err z ≤ e + 1 - err y
        · -- answer as `z`: `y` loses one
          by_cases hy' : err y + 1 ≤ e
          · have := step (ans q z) (by simp [lie, hsame]; omega) (by simp [lie]; omega)
            simp [lie, hsame] at this; omega
          · omega
        · by_cases hz' : err z + 1 ≤ e
          · have := step (ans q y) (by simp [lie]; omega) (by simp [lie, Ne.symm hsame]; omega)
            simp [lie, Ne.symm hsame] at this; omega
          · omega

variable (a : Fin M → Nat) (N : Nat) (w : Qn → A)

/-- The weighted potential `∑ a_y res_y`. -/
def pot (e : Nat) (err : Fin M → Nat) : Nat := S fun y => a y * res e err y

theorem S_single (y : Fin M) (v : Nat) : S (fun x => if x = y then v else 0) = v := by
  have h := S_upd (fun _ : Fin M => 0) y v
  have h0 : S (fun _ : Fin M => 0) = 0 := by rw [S_const]; rfl
  have : upd (fun _ : Fin M => 0) y v = fun x => if x = y then v else 0 := funext fun x => rfl
  rw [this, h0] at h; omega

/-- Answering `w q` lowers the potential by at most the weight outside the block `w q`. -/
theorem pot_drop (e : Nat) (err : Fin M → Nat) (q : Qn) :
    pot a e err ≤ pot a e (fun x => err x + lie ans x q (w q)) + S (fun x => if ans q x = w q then 0 else a x) := by
  unfold pot; rw [← S_add]
  refine S_le fun x => ?_
  unfold res lie
  by_cases h : ans q x = w q
  · simp [h]
  · simp only [h, ite_false]
    have : e + 1 - err x ≤ e + 1 - (err x + 1) + 1 := by omega
    calc a x * (e + 1 - err x) ≤ a x * (e + 1 - (err x + 1) + 1) := Nat.mul_le_mul_left _ this
      _ = a x * (e + 1 - (err x + 1)) + a x := by rw [Nat.mul_add, Nat.mul_one]

/-- **Main lemma.** From a state with two possible hypotheses, `pot ≤ N (d + 1)`. -/
theorem main (e : Nat) (haN : ∀ y, a y ≤ N) (hw : ∀ q, S (fun x => if ans q x = w q then 0 else a x) ≤ N) :
    ∀ (t : Tree Qn A) (d : Nat) (err : Fin M → Nat),
      Bounded t d → Identifies (fun _ => True) (lie ans) e t err →
      (∃ y z, y ≠ z ∧ err y ≤ e ∧ err z ≤ e) → pot a e err ≤ N * (d + 1) := by
  intro t
  induction t with
  | stop => intro d err _ hi ⟨y, z, hne, hy, hz⟩; exact absurd (hi y z trivial trivial hy hz) hne
  | ask q k ih =>
    intro d err hb hi two
    cases d with
    | zero => exact absurd hb (by simp [Bounded])
    | succ d =>
      let err' := fun x => err x + lie ans x q (w q)
      have hdrop := pot_drop ans a w e err q
      by_cases two' : ∃ y z, y ≠ z ∧ err' y ≤ e ∧ err' z ≤ e
      · have := ih (w q) d (fun x => err x + lie ans x q (w q)) (hb (w q)) (hi (w q)) two'
        have := hw q
        rw [Nat.mul_succ]; omega
      · -- the answer `w q` would leave at most one possible hypothesis: switch to a duel
        obtain ⟨y0, z0, hne0, hy0, hz0⟩ := two
        have pick : ∃ y, err y ≤ e ∧ (∀ x, x ≠ y → err x ≤ e → ans q x ≠ w q ∧ err x = e) := by
          by_cases hin : ∃ y, err y ≤ e ∧ ans q y = w q
          · obtain ⟨y, hy, hyw⟩ := hin
            refine ⟨y, hy, fun x hx hxe => ?_⟩
            have hy' : err' y ≤ e := by show err y + lie ans y q (w q) ≤ e; simp [lie, hyw]; exact hy
            have hx' : ¬ err' x ≤ e := fun h => two' ⟨x, y, hx, h, hy'⟩
            show ans q x ≠ w q ∧ err x = e
            simp only [err', lie] at hx'
            by_cases h : ans q x = w q
            · simp [h] at hx'; omega
            · simp [h] at hx'; exact ⟨h, by omega⟩
          · have out : ∀ x, err x ≤ e → ans q x ≠ w q := fun x hx h => hin ⟨x, hx, h⟩
            have lv : ∀ x, err x < e → err' x ≤ e := fun x hx => by
              show err x + lie ans x q (w q) ≤ e
              by_cases h : ans q x = w q
              · simp [lie, h]; omega
              · simp [lie, h]; omega
            by_cases hlow : ∃ y, err y < e
            · obtain ⟨y, hy⟩ := hlow
              refine ⟨y, by omega, fun x hx hxe => ⟨out x hxe, ?_⟩⟩
              exact Classical.byContradiction fun h => two' ⟨x, y, hx, lv x (by omega), lv y hy⟩
            · exact ⟨y0, hy0, fun x _ hxe => ⟨out x hxe, by have h2 : ¬ err x < e := fun h => hlow ⟨x, h⟩; omega⟩⟩
        obtain ⟨y, hy, hrest⟩ := pick
        have hz : ∃ z, z ≠ y ∧ err z ≤ e := by
          by_cases h : y0 = y
          · exact ⟨z0, fun h' => hne0 (h.trans h'.symm), hz0⟩
          · exact ⟨y0, h, hy0⟩
        obtain ⟨z, hzy, hz⟩ := hz
        have hd := duel ans e (Tree.ask q k) (d + 1) err y z hb hi (fun h => hzy h.symm) hy hz
        have bound : pot a e err ≤ a y * res e err y + S (fun x => if ans q x = w q then 0 else a x) := by
          unfold pot
          rw [← S_single y (a y * res e err y), ← S_add]
          refine S_le fun x => ?_
          by_cases hxy : x = y
          · subst hxy; simp
          · simp only [hxy, ite_false, Nat.zero_add]
            by_cases hxe : err x ≤ e
            · obtain ⟨h1, h2⟩ := hrest x hxy hxe
              simp only [h1, ite_false]; unfold res; rw [show e + 1 - err x = 1 by omega, Nat.mul_one]; exact Nat.le_refl _
            · unfold res; rw [show e + 1 - err x = 0 by omega, Nat.mul_zero]; exact Nat.zero_le _
        have h1 : a y * res e err y ≤ N * res e err y := Nat.mul_le_mul_right _ (haN y)
        have h2 : res e err y ≤ d + 1 := by have := (res_pos (e := e) (err := err) (y := z)).mpr hz; omega
        have h3 : N * res e err y ≤ N * (d + 1) := Nat.mul_le_mul_left _ h2
        have := hw q
        rw [Nat.mul_succ]; omega

/-- **Lower bound.** With at least two hypotheses, every identifying strategy of depth `d` satisfies
`(e + 1) ∑ a ≤ N (d + 1)`, that is `d ≥ (e + 1) ∑ x - 1` for `x = a / N`. -/
theorem lower_bound (e d : Nat) (haN : ∀ y, a y ≤ N) (hw : ∀ q, S (fun x => if ans q x = w q then 0 else a x) ≤ N)
    (y z : Fin M) (hyz : y ≠ z) (t : Tree Qn A) (hb : Bounded t d) (hi : Identifies (fun _ => True) (lie ans) e t (fun _ => 0)) :
    (e + 1) * S a ≤ N * (d + 1) := by
  have := main ans a N w e haN hw t d (fun _ => 0) hb hi ⟨y, z, hyz, Nat.zero_le _, Nat.zero_le _⟩
  have h : pot a e (fun _ => 0) = (e + 1) * S a := by
    unfold pot res
    have : (fun y => a y * (e + 1 - 0)) = fun y => a y * (e + 1) := rfl
    rw [this]
    clear this
    unfold S
    generalize List.finRange M = l
    induction l with
    | nil => simp [total]
    | cons x l ih => simp only [total, List.foldr_cons] at ih ⊢; rw [ih, Nat.mul_add (e + 1), Nat.mul_comm (a x)]
  omega

end LiarRateLowerBound

#print axioms LiarRateLowerBound.lower_bound
