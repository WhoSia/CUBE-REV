/-
  CUBE-REV 0.30: games in which a reply may be wrong for any set of hypotheses
  (`papers/0.30/20261224_GENERAL_ELIMINATION_GAMES.md`).

  `wrong q a y = 1` when the reply `a` to the question `q` costs the hypothesis `y` one unit, else 0.
  Unlike `LieScaling`, a question need not have exactly one correct reply for each hypothesis.
  `raise_one`: one more residual of a live hypothesis costs at most one question.
  `scaling_fails`: `D(r) = 3` and `D(2r) = 8` in a game with 4 hypotheses, so `D(m r) ≤ m (D(r) + 1) - 1`
  is false here. No Mathlib, no `sorry`, no `native_decide`.
-/

namespace EliminationGame

variable {Q A S Z : Type} (wrong : Q → A → S → Bool) (f : S → Z)

def Closed (r : S → Nat) : Prop := ∀ y z, 1 ≤ r y → 1 ≤ r z → f y = f z

def step (r : S → Nat) (q : Q) (a : A) : S → Nat := fun y => r y - if wrong q a y then 1 else 0

def Win : (S → Nat) → Nat → Prop
  | r, 0 => Closed f r
  | r, d + 1 => Closed f r ∨ ∃ q, ∀ a, Win (step wrong r q a) d

variable {wrong f}

theorem Closed.mono {r r' : S → Nat} (h : Closed f r) (hr : ∀ y, r' y ≤ r y) : Closed f r' :=
  fun y z hy hz => h y z (Nat.le_trans hy (hr y)) (Nat.le_trans hz (hr z))

theorem Closed.win {r : S → Nat} (h : Closed f r) : ∀ d, Win wrong f r d
  | 0 => h
  | _ + 1 => Or.inl h

theorem Win.mono : ∀ {d : Nat} {r r' : S → Nat}, Win wrong f r d → (∀ y, r' y ≤ r y) → Win wrong f r' d
  | 0, _, _, h, hr => Closed.mono h hr
  | _ + 1, _, _, .inl h, hr => .inl (h.mono hr)
  | _ + 1, _, _, .inr ⟨q, h⟩, hr => .inr ⟨q, fun a => (h a).mono fun y => Nat.sub_le_sub_right (hr y) _⟩

/-- **One more residual costs at most one question**, if the hypothesis `y` is live. -/
theorem raise_one : ∀ {d : Nat} {r r' : S → Nat} {y : S}, Win wrong f r d → 1 ≤ r y → r' y ≤ r y + 1 →
    (∀ z, z ≠ y → r' z ≤ r z) → Win wrong f r' (d + 1) := by
  have cl : ∀ {r r' : S → Nat} {y : S}, Closed f r → 1 ≤ r y → (∀ z, z ≠ y → r' z ≤ r z) → Closed f r' :=
    fun {r r' y} h hy hz u v hu hv => by
      have live : ∀ x, 1 ≤ r' x → 1 ≤ r x := fun x hx => by
        by_cases h1 : x = y
        · exact h1 ▸ hy
        · exact Nat.le_trans hx (hz x h1)
      exact h u v (live u hu) (live v hv)
  intro d
  induction d with
  | zero => intro r r' y h hy _ hz; exact (cl h hy hz).win _
  | succ d ih =>
    intro r r' y h hy hy' hz
    rcases h with h | ⟨q, h⟩
    · exact (cl h hy hz).win _
    refine .inr ⟨q, fun a => ?_⟩
    by_cases hs : 1 ≤ step wrong r q a y
    · exact ih (h a) hs (by simp only [step] at hs ⊢; omega) fun z hne => Nat.sub_le_sub_right (hz z hne) _
    · -- the reply `a` excluded `y` in the game from `r`: ask `q` again
      refine .inr ⟨q, fun b => ?_⟩
      have hya : wrong q a y = true := by
        cases hw : wrong q a y
        · exact absurd (by simp [step, hw, hy]) hs
        · rfl
      have hry : r y = 1 := by simp only [step, hya, ite_true] at hs; omega
      cases hyb : wrong q b y
      · refine (h b).mono fun z => ?_
        by_cases hne : z = y
        · rw [hne]; simp only [step, hya, hyb, ite_true, Bool.false_eq_true, ite_false]; omega
        · have := hz z hne; simp only [step]; omega
      · refine (h a).mono fun z => ?_
        by_cases hne : z = y
        · rw [hne]; simp only [step, hya, hyb, ite_true]; omega
        · have := hz z hne; simp only [step]; omega

/-! ### The scaling inequality fails -/

/-- Three questions with two replies each, four hypotheses. -/
def cost (q : Fin 3) (a : Fin 2) (y : Fin 4) : Bool :=
  (([[[1, 2], [0, 2]], [[0, 2, 3], [1]], [[3], [3]]].getD q.val []).getD a.val []).contains y.val

def value (y : Fin 4) : Bool := y == 1

/-- The same game on lists of four residuals, so that the kernel can evaluate it. -/
def winB : Nat → List Nat → Bool
  | d, r =>
    let closed := (List.finRange 4).all fun y => (List.finRange 4).all fun z =>
      r.getD y.val 0 == 0 || r.getD z.val 0 == 0 || value y == value z
    match d with
    | 0 => closed
    | d + 1 => closed || (List.finRange 3).any fun q => (List.finRange 2).all fun a =>
        winB d ((List.finRange 4).map fun y => r.getD y.val 0 - if cost q a y then 1 else 0)

def vec (l : List Nat) (y : Fin 4) : Nat := l.getD y.val 0

theorem closed_iff (r : Fin 4 → Nat) :
    ((List.finRange 4).all fun y => (List.finRange 4).all fun z =>
      r y == 0 || r z == 0 || value y == value z) = true ↔ Closed value r := by
  simp only [List.all_eq_true, List.mem_finRange, forall_const, Bool.or_eq_true, beq_iff_eq]
  constructor
  · intro h y z hy hz
    rcases h y z with (h | h) | h
    · omega
    · omega
    · exact h
  · intro h y z
    by_cases hy : r y = 0
    · exact .inl (.inl hy)
    by_cases hz : r z = 0
    · exact .inl (.inr hz)
    exact .inr (h y z (by omega) (by omega))

theorem vec_map (g : Fin 4 → Nat) : vec ((List.finRange 4).map g) = g := by
  funext y; unfold vec; revert y
  intro y
  match y with
  | 0 => rfl
  | 1 => rfl
  | 2 => rfl
  | 3 => rfl

theorem winB_iff : ∀ (d : Nat) (r : List Nat), winB d r = true ↔ Win cost value (vec r) d := by
  intro d
  induction d with
  | zero => intro r; exact closed_iff (vec r)
  | succ d ih =>
    intro r
    have st : ∀ q a, vec ((List.finRange 4).map fun y => r.getD y.val 0 - if cost q a y then 1 else 0)
        = step cost (vec r) q a := fun q a => vec_map _
    show (_ || _) = true ↔ Closed value (vec r) ∨ _
    rw [Bool.or_eq_true]
    refine or_congr (closed_iff (vec r)) ?_
    simp only [List.any_eq_true, List.all_eq_true, List.mem_finRange, forall_const, true_and]
    exact exists_congr fun q => forall_congr' fun a => by rw [ih, st]

set_option maxHeartbeats 4000000 in
/-- **The scaling inequality is false** when replies are arbitrary sets of costs. -/
theorem scaling_fails :
    Win cost value (vec [1, 3, 2, 1]) 3 ∧ ¬ Win cost value (vec [1, 3, 2, 1]) 2 ∧
    Win cost value (vec [2, 6, 4, 2]) 8 ∧ ¬ Win cost value (vec [2, 6, 4, 2]) 7 := by
  refine ⟨?_, ?_, ?_, ?_⟩ <;> rw [← winB_iff] <;> decide

end EliminationGame

#print axioms EliminationGame.raise_one
#print axioms EliminationGame.scaling_fails
