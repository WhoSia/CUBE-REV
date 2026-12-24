/-
  CUBE-REV 0.30: elimination games with weights
  (`papers/0.30/20261224_TWO_SIDED_RATE_THEOREM.md`, Lemma 1).

  The reply `a` to the question `q` costs the hypothesis `y` the amount `hit q a y`; asking `q` costs `c q`.
  `Win r d`: the questioner can close the state `r` at total cost at most `d`, whatever the replies.
  `raise_one`: one more residual of a live hypothesis costs at most the largest question cost.
  `EliminationGame.raise_one` is the case of hits 0, 1 and unit costs. No Mathlib, no `sorry`, no `native_decide`.
-/

namespace WeightedElimination

variable {Q A S Z : Type} (hit : Q → A → S → Nat) (c : Q → Nat) (f : S → Z)

def Closed (r : S → Nat) : Prop := ∀ y z, 1 ≤ r y → 1 ≤ r z → f y = f z

inductive Win : (S → Nat) → Nat → Prop
  | closed {r : S → Nat} (d : Nat) (h : Closed f r) : Win r d
  | ask {r : S → Nat} {d e : Nat} (q : Q) (hc : c q + d ≤ e)
      (h : ∀ a, Win (fun y => r y - hit q a y) d) : Win r e

variable {hit c f}

/-- Smaller residuals and a larger budget do not hurt. -/
theorem Win.mono {r : S → Nat} {d : Nat} (h : Win hit c f r d) :
    ∀ {r' : S → Nat} {e : Nat}, (∀ y, r' y ≤ r y) → d ≤ e → Win hit c f r' e := by
  induction h with
  | closed d h =>
    intro r' e hr _
    exact .closed e fun y z hy hz => h y z (Nat.le_trans hy (hr y)) (Nat.le_trans hz (hr z))
  | ask q hc _ ih =>
    intro r' e hr hd
    exact .ask q (Nat.le_trans hc hd) fun a => ih a (fun y => Nat.sub_le_sub_right (hr y) _) (Nat.le_refl _)

/-- **One more residual costs at most the largest question cost `C`**, if the hypothesis `y` is live. -/
theorem raise_one {C : Nat} (hC : ∀ q, c q ≤ C) {r : S → Nat} {d : Nat} (h : Win hit c f r d) :
    ∀ {r' : S → Nat} {y : S}, 1 ≤ r y → r' y ≤ r y + 1 → (∀ z, z ≠ y → r' z ≤ r z) →
      Win hit c f r' (d + C) := by
  induction h with
  | @closed r d h =>
    intro r' y hy _ hz
    have live : ∀ x, 1 ≤ r' x → 1 ≤ r x := fun x hx => by
      by_cases h1 : x = y
      · exact h1 ▸ hy
      · exact Nat.le_trans hx (hz x h1)
    exact .closed _ fun u v hu hv => h u v (live u hu) (live v hv)
  | @ask r d e q hc h ih =>
    intro r' y hy hy' hz
    refine .ask q (d := d + C) (by omega) fun a => ?_
    by_cases hs : 1 ≤ r y - hit q a y
    · exact ih a hs (by show r' y - hit q a y ≤ r y - hit q a y + 1; omega) fun z hne => Nat.sub_le_sub_right (hz z hne) _
    · -- the reply `a` excluded `y` in the game from `r`: ask `q` again
      refine .ask q (d := d) (by have := hC q; omega) fun b => ?_
      by_cases hb : hit q b y = 0
      · refine (h b).mono (fun z => ?_) (Nat.le_refl _)
        by_cases hne : z = y
        · subst hne; omega
        · have := hz z hne; omega
      · refine (h a).mono (fun z => ?_) (Nat.le_refl _)
        by_cases hne : z = y
        · subst hne; omega
        · have := hz z hne; omega

end WeightedElimination

#print axioms WeightedElimination.raise_one
