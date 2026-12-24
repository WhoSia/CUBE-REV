import Strategy
import PartialFunctionLower

/-
  CUBE-REV 0.30: scaling the number of lies
  (Theorem 1 of `papers/0.30/20261224_LIE_SCALING_AND_THIRD_PHASE.md`).

  A state gives every hypothesis `y` a residual `r y`; `y` is live while `1 ≤ r y` and loses 1 with every reply
  that is wrong for it. The game is closed when all live hypotheses have the same value of `f`.
  `Win r d`: from `r` some strategy closes the game within `d` questions, that is `D(r) ≤ d`.
  Results: `Win r d` gives `Win (m r) (m (d + 1) - 1)`, for every state, every `m`, and arbitrary types of
  questions, replies, hypotheses and values; and `D(r + e_y) ≤ D(r) + 1` for a live `y`
  (Lemma 1 of `papers/0.30/20261224_LIE_RATE_SQUARE_ROOT_BOUND.md`). No Mathlib, no `sorry`, no `native_decide`.
-/

namespace LieScaling
open Strategy PartialFunctionLower

variable {Q A S Z : Type} [DecidableEq A] (ans : Q → S → A) (f : S → Z)

def Closed (r : S → Nat) : Prop := ∀ y z, 1 ≤ r y → 1 ≤ r z → f y = f z

/-- The state after the reply `a` to the question `q`. -/
def step (r : S → Nat) (q : Q) (a : A) : S → Nat := fun y => r y - if ans q y = a then 0 else 1

def Win : (S → Nat) → Nat → Prop
  | r, 0 => Closed f r
  | r, d + 1 => Closed f r ∨ ∃ q, ∀ a, Win (step ans r q a) d

variable {ans f}

theorem Closed.mono {r r' : S → Nat} (h : Closed f r) (hr : ∀ y, r' y ≤ r y) : Closed f r' :=
  fun y z hy hz => h y z (Nat.le_trans hy (hr y)) (Nat.le_trans hz (hr z))

theorem Closed.win {r : S → Nat} (h : Closed f r) : ∀ d, Win ans f r d
  | 0 => h
  | _ + 1 => Or.inl h

theorem Win.mono : ∀ {d : Nat} {r r' : S → Nat}, Win ans f r d → (∀ y, r' y ≤ r y) → Win ans f r' d
  | 0, _, _, h, hr => Closed.mono h hr
  | _ + 1, _, _, .inl h, hr => .inl (h.mono hr)
  | _ + 1, _, _, .inr ⟨q, h⟩, hr => .inr ⟨q, fun a => (h a).mono fun y => Nat.sub_le_sub_right (hr y) _⟩

/-- Part (b) of the Lemma: two live hypotheses with different values need `r y + r z - 1` questions. -/
theorem duel : ∀ {d : Nat} {r : S → Nat} {y z : S}, Win ans f r d → f y ≠ f z → 1 ≤ r y → 1 ≤ r z →
    r y + r z ≤ d + 1
  | 0, _, y, z, h, hne, hy, hz => absurd (h y z hy hz) hne
  | _ + 1, _, y, z, .inl h, hne, hy, hz => absurd (h y z hy hz) hne
  | d + 1, r, y, z, .inr ⟨q, h⟩, hne, hy, hz => by
    by_cases hz2 : 2 ≤ r z
    · have := duel (h (ans q y)) hne (by simp [step]; omega) (by simp only [step]; split <;> omega)
      simp only [step, ite_true] at this; split at this <;> omega
    · by_cases hy2 : 2 ≤ r y
      · have := duel (h (ans q z)) hne (by simp only [step]; split <;> omega) (by simp [step]; omega)
        simp only [step, ite_true] at this; split at this <;> omega
      · omega

/-- Part (a) of the Lemma: one residual less for everybody saves two questions. -/
theorem lower_one : ∀ {d : Nat} {r : S → Nat}, Win ans f r (d + 2) → Win ans f (fun y => r y - 1) d
  | 0, r, h => fun y z hy hz => Classical.byContradiction fun hne => by
      simp only at hy hz
      have := duel h hne (by omega) (by omega); omega
  | _ + 1, _, .inl h => .inl (h.mono fun _ => Nat.sub_le _ _)
  | _ + 1, _, .inr ⟨q, h⟩ => .inr ⟨q, fun a => (lower_one (h a)).mono fun y => by simp only [step]; omega⟩

theorem lower (j : Nat) : ∀ {d : Nat} {r : S → Nat}, Win ans f r (d + 2 * j) → Win ans f (fun y => r y - j) d := by
  induction j with
  | zero => intro d r h; exact h
  | succ j ih =>
    intro d r h
    exact (ih (lower_one (d := d + 2 * j) h)).mono fun y => by omega

/-- **One more residual costs at most one question**, if the hypothesis `y` is live:
`D(r + e_y) ≤ D(r) + 1`. When a reply would exclude `y` in the game from `r`, the question is asked again. -/
theorem raise_one : ∀ {d : Nat} {r r' : S → Nat} {y : S}, Win ans f r d → 1 ≤ r y → r' y ≤ r y + 1 →
    (∀ z, z ≠ y → r' z ≤ r z) → Win ans f r' (d + 1) := by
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
    by_cases hs : 1 ≤ step ans r q a y
    · exact ih (h a) hs (by simp only [step] at hs ⊢; omega) fun z hne => Nat.sub_le_sub_right (hz z hne) _
    · refine .inr ⟨q, fun b => ?_⟩
      have hya : ans q y ≠ a := fun h' => hs (by simp [step, h', hy])
      by_cases hb : ans q y = b
      · subst hb
        refine (h (ans q y)).mono fun z => ?_
        by_cases hne : z = y
        · rw [hne]; simp only [step, hya, ite_true, ite_false]; omega
        · have := hz z hne; simp only [step]; omega
      · refine (h a).mono fun z => ?_
        by_cases hne : z = y
        · rw [hne]; simp only [step, hya, hb, ite_false] at hs ⊢; omega
        · have := hz z hne; simp only [step]; omega

/-- `c a` replies `a` among `s` replies: all that the proof uses about the counts. -/
structure Counts (c : A → Nat) (s : Nat) : Prop where
  one : ∀ a, c a ≤ s
  two : ∀ a b, a ≠ b → c a + c b ≤ s

theorem Counts.add {c : A → Nat} {s : Nat} (h : Counts c s) (a : A) :
    Counts (fun b => c b + if b = a then 1 else 0) (s + 1) := by
  refine ⟨fun b => ?_, fun b b' hb => ?_⟩
  · have := h.one b; split <;> omega
  · have := h.two b b' hb
    by_cases h1 : b = a
    · have h2 : b' ≠ a := fun h' => hb (h1.trans h'.symm)
      simp only [h1, h2, ite_true, ite_false] at *; omega
    · simp only [h1, ite_false]; split <;> omega

/-- `k < r` from `L < m r`, for `k = L / m`. -/
theorem div_lt' {L m r : Nat} (h : L < m * r) : L / m + 1 ≤ r :=
  Nat.div_lt_of_lt_mul h

/-- The induction claim: `D(ρ) ≤ m (D(r) + 1) - 2 w - 1` when `ρ ≤ m r - w` and `w < m`. -/
theorem scaling_aux (m : Nat) : ∀ (d : Nat) (r : S → Nat), Win ans f r d → ∀ w, w < m → ∀ ρ : S → Nat,
    (∀ y, ρ y ≤ m * r y - w) → ∀ N, m * (d + 1) ≤ N + 2 * w + 1 → Win ans f ρ N := by
  intro d
  induction d using Nat.strongRecOn with
  | ind d IH =>
  intro r hr w hw ρ hρ N hN
  have live : ∀ {k : Nat} {x : Nat}, 1 ≤ m * x - k → 1 ≤ x := fun {k x} h => by
    rcases Nat.eq_zero_or_pos x with h0 | h0
    · subst h0; simp at h
    · exact h0
  have close : Closed f r → Win ans f ρ N := fun h =>
    Closed.win (fun y z hy hz => h y z (live (Nat.le_trans hy (hρ y))) (live (Nat.le_trans hz (hρ z)))) N
  cases d with
  | zero => exact close hr
  | succ d =>
  rcases hr with hr | ⟨q, hq⟩
  · exact close hr
  have hr : Win ans f r (d + 1) := .inr ⟨q, hq⟩
  -- ask `q` again and again; `s` replies so far, `c a` of them equal to `a`
  have main : ∀ n s (c : A → Nat), Counts c s → (∀ b, 2 * c b ≤ s + m) → s + n = N →
      Win ans f (fun y => ρ y - (s - c (ans q y))) n := by
    intro n
    induction n with
    | zero => ?_
    | succ n ih => ?_
    all_goals
      intro s c hc hle hs
      by_cases hlead : ∃ a, 2 * c a = s + m
      · -- the reply `a` leads by `m`: continue from `step r q a`, lowered by `j`
        obtain ⟨a, ha⟩ := hlead
        have ca := hc.one a
        have hdm := Nat.div_add_mod (w + s - c a) m
        have hmod := Nat.mod_lt (w + s - c a) (show 0 < m by omega)
        generalize hj : (w + s - c a) / m = j at hdm
        generalize hw' : (w + s - c a) % m = w' at hdm hmod
        have bound : ∀ y, ρ y - (s - c (ans q y)) ≤ m * (step ans r q a y - j) - w' := fun y => by
          have h1 := hρ y
          rw [Nat.mul_sub]
          by_cases hy : ans q y = a
          · simp only [step, hy, ite_true, Nat.sub_zero]; omega
          · have h2 := hc.two _ _ hy
            simp only [step, hy, ite_false, Nat.mul_sub, Nat.mul_one]; omega
        by_cases hcl : Closed f (fun y => step ans r q a y - j)
        · exact Closed.win (fun y z hy hz =>
            hcl y z (live (Nat.le_trans hy (bound y))) (live (Nat.le_trans hz (bound z)))) _
        · have hj2 : 2 * j ≤ d := Classical.byContradiction fun hlt => hcl fun y z hy hz =>
            Classical.byContradiction fun hne => by
              simp only at hy hz
              have := duel (hq a) hne (by omega) (by omega); omega
          obtain ⟨d', hd'⟩ := Nat.exists_eq_add_of_le hj2
          have hwin : Win ans f (fun y => step ans r q a y - j) d' :=
            lower j (by rw [show d' + 2 * j = d by omega]; exact hq a)
          refine IH d' (by omega) _ hwin w' hmod _ bound _ ?_
          have e1 : m * (d + 1 + 1) = m * (d' + 1) + 2 * (m * j) + m := by
            rw [hd', show 2 * j + d' + 1 + 1 = (d' + 1) + 2 * j + 1 by omega, Nat.mul_add, Nat.mul_add,
              Nat.mul_one, Nat.mul_left_comm m 2 j]
          omega
      · by_cases hcl : Closed f (fun y => ρ y - (s - c (ans q y)))
        · exact Closed.win hcl _
        · -- open and no lead: there is still a question left
          have hlt : ∀ b, 2 * c b + 1 ≤ s + m := fun b => by
            have := hle b
            rcases Nat.lt_or_ge (2 * c b) (s + m) with h | h
            · exact h
            · exact absurd ⟨b, by omega⟩ hlead
          have hrem : s + 1 ≤ N := Classical.byContradiction fun hN' => hcl fun y z hy hz =>
            Classical.byContradiction fun hne => by
              simp only at hy hz
              have cy := hc.one (ans q y)
              have cz := hc.one (ans q z)
              have py := hρ y
              have pz := hρ z
              have ry := div_lt' (L := w + s - c (ans q y)) (m := m) (r := r y) (by omega)
              have rz := div_lt' (L := w + s - c (ans q z)) (m := m) (r := r z) (by omega)
              have dy := Nat.div_add_mod (w + s - c (ans q y)) m
              have dz := Nat.div_add_mod (w + s - c (ans q z)) m
              have my := Nat.mod_lt (w + s - c (ans q y)) (show 0 < m by omega)
              have mz := Nat.mod_lt (w + s - c (ans q z)) (show 0 < m by omega)
              generalize (w + s - c (ans q y)) / m = i at ry dy
              generalize (w + s - c (ans q z)) / m = j at rz dz
              have key : ∀ i j D, i + j ≤ D → m * i + m * j ≤ m * D := fun i j D h => by
                rw [← Nat.mul_add]; exact Nat.mul_le_mul_left _ h
              by_cases hyz : ans q y = ans q z
              · have h1 := duel (hq (ans q z)) hne (by simp [step, hyz]; omega) (by simp [step]; omega)
                simp only [step, hyz, ite_true, Nat.sub_zero] at h1
                have h2 := key i j (d - 1) (by omega)
                have h3 : m * (d + 1 + 1) = m * (d - 1) + 3 * m := by
                  rw [show d + 1 + 1 = (d - 1) + 3 by omega, Nat.mul_add, Nat.mul_comm m 3]
                have h4 := hlt (ans q z)
                rw [hyz] at dy my
                omega
              · have h1 := duel hr hne (by omega) (by omega)
                have h2 := key i j d (by omega)
                have h3 : m * (d + 1 + 1) = m * d + 2 * m := by
                  rw [show d + 1 + 1 = d + 2 by omega, Nat.mul_add, Nat.mul_comm m 2]
                have h4 := hc.two _ _ hyz
                omega
          first
          | omega
          | refine .inr ⟨q, fun a => ?_⟩
            refine (ih (s + 1) _ (hc.add a) (fun b => ?_) (by omega)).mono fun y => ?_
            · have := hlt b; split <;> omega
            · have := hc.one (ans q y)
              simp only [step]; split <;> omega
  exact (main N 0 (fun _ => 0) ⟨fun _ => Nat.le_refl _, fun _ _ _ => Nat.le_refl _⟩ (fun _ => by omega)
    (by omega)).mono fun y => by simp

/-- **Theorem 1.** `D(m r) + 1 ≤ m (D(r) + 1)` for every state `r` and every `m ≥ 1`. -/
theorem scaling {r : S → Nat} {d m : Nat} (hm : 1 ≤ m) (h : Win ans f r d) :
    Win ans f (fun y => m * r y) (m * (d + 1) - 1) :=
  scaling_aux m d r h 0 hm _ (fun _ => Nat.le_refl _) _ (by omega)

/-! ### The same statement for strategies -/

/-- `Win` is the existence of a strategy of depth `d` in the model of `PartialFunctionLower`. -/
theorem win_iff (e : Nat) : ∀ (d : Nat) (err : S → Nat),
    Win ans f (fun y => e + 1 - err y) d ↔ ∃ t : Tree Q A, Resolves ans f e t err ∧ Bounded t d := by
  have cl : ∀ err : S → Nat, Closed f (fun y => e + 1 - err y) ↔ Resolves ans f e (.stop : Tree Q A) err :=
    fun err => ⟨fun h y z hy hz => h y z (by simp only; omega) (by simp only; omega),
      fun h y z hy hz => h y z (by simp only at hy; omega) (by simp only at hz; omega)⟩
  have st : ∀ (err : S → Nat) q a, step ans (fun y => e + 1 - err y) q a =
      fun y => e + 1 - (err y + if ans q y = a then 0 else 1) := fun err q a => funext fun y => by
    simp only [step]; omega
  intro d
  induction d with
  | zero =>
    intro err
    refine ⟨fun h => ⟨.stop, (cl err).1 h, trivial⟩, fun ⟨t, h, hb⟩ => ?_⟩
    cases t with
    | stop => exact (cl err).2 h
    | ask q k => exact hb.elim
  | succ d ih =>
    intro err
    constructor
    · rintro (h | ⟨q, h⟩)
      · exact ⟨.stop, (cl err).1 h, trivial⟩
      · have h' := fun a => (ih _).1 (st err q a ▸ h a)
        exact ⟨.ask q fun a => (h' a).choose, fun a => (h' a).choose_spec.1, fun a => (h' a).choose_spec.2⟩
    · rintro ⟨t, h, hb⟩
      cases t with
      | stop => exact .inl ((cl err).2 h)
      | ask q k => exact .inr ⟨q, fun a => by rw [st err q a]; exact (ih _).2 ⟨k a, h a, hb a⟩⟩

omit [DecidableEq A] in
theorem bounded_mono : ∀ (t : Tree Q A) {d d' : Nat}, Bounded t d → d ≤ d' → Bounded t d'
  | .stop, _, _, _, _ => trivial
  | .ask _ _, 0, _, h, _ => h.elim
  | .ask _ _, _ + 1, 0, _, h => absurd h (by omega)
  | .ask _ k, _ + 1, _ + 1, h, hd => fun a => bounded_mono (k a) (h a) (by omega)

/-- `D_e ≤ d` gives `D_{m(e+1)-1} ≤ m (d + 1) - 1`. -/
theorem scaling_budget {e d m : Nat} (hm : 1 ≤ m)
    (h : ∃ t : Tree Q A, Resolves ans f e t (fun _ => 0) ∧ Bounded t d) :
    ∃ t : Tree Q A, Resolves ans f (m * (e + 1) - 1) t (fun _ => 0) ∧ Bounded t (m * (d + 1) - 1) := by
  refine (win_iff _ _ _).1 ((scaling hm ((win_iff e d _).2 h)).mono fun y => ?_)
  have : 1 ≤ m * (e + 1) := Nat.mul_pos hm (by omega)
  simp only [Nat.sub_zero]; omega

/-! ### One game value fixes the cost for every number of lies -/

/-- The words 1001, 1111, 0100, 0011, 1010 with values 1, 0, 0, 1, 0. -/
def word (q : Fin 4) (y : Fin 5) : Bool :=
  ([[true, false, false, true], [true, true, true, true], [false, true, false, false],
    [false, false, true, true], [true, false, true, false]].getD y.val []).getD q.val false

def value (y : Fin 5) : Bool := [true, false, false, true, false].getD y.val false

/-- Without lies two questions are enough: the second letter, then the last one. -/
theorem no_lies : Win word value (fun _ => 1) 2 := by
  refine .inr ⟨1, fun a => .inr ⟨3, fun b => ?_⟩⟩
  show ∀ y z, _ → _ → _
  revert a b; decide

/-- Weights with `s = 1` for the answer word 1011, one row for each last rival. -/
def weight (v y : Fin 5) : Int :=
  ([[1, 0, 0, 1, 1], [0, 1, 0, 1, 1], [1, 1, 0, 0, 1], [1, 0, 0, 1, 1], [0, 1, 0, 1, 1]].getD v.val []).getD y.val 0

theorem weight_feasible (v : Fin 5) (c : Bool) (hc : value v ≠ c) :
    Feasible word value (List.finRange 5) (fun q => q != 1) c v (weight v) 1 := by
  refine ⟨by omega, ?_, ?_, ?_⟩ <;> revert v c <;> decide

/-- **Exact cost.** For every `e`, the least worst-case number of questions is `D_e = 3 e + 2`. -/
theorem five_words (e d : Nat) :
    (∃ t : Tree (Fin 4) Bool, Resolves word value e t (fun _ => 0) ∧ Bounded t d) ↔ 3 * e + 2 ≤ d := by
  constructor
  · rintro ⟨t, h, hb⟩
    obtain ⟨c, v, _, hvc, _, H⟩ := last_rival word value e (List.finRange 5) (fun q => q != 1) t
      (fun _ => 0) d h hb ⟨0, 1, by omega, by omega, by decide⟩
    have h1 := H _ _ (weight_feasible v c hvc)
    have h2 : ∀ (l : List (Fin 5)) (g : Fin 5 → Int) (k : Int), sum l (fun y => g y * k) = sum l g * k := by
      intro l g k; induction l with
      | nil => simp [sum]
      | cons a l ih => simp only [sum, List.foldr_cons] at ih ⊢; rw [ih, Int.add_mul]
    have h3 : ∀ v : Fin 5, sum (List.finRange 5) (weight v) = 3 := by decide
    simp only [res, Nat.sub_zero] at h1
    rw [h2, h3] at h1
    omega
  · intro hd
    have h := (scaling (m := e + 1) (by omega) no_lies).mono (r' := fun _ => e + 1 - 0) fun _ => by simp
    obtain ⟨t, h1, h2⟩ := (win_iff e _ (fun _ => 0)).1 h
    exact ⟨t, h1, bounded_mono t h2 (by omega)⟩

end LieScaling

#print axioms LieScaling.raise_one
#print axioms LieScaling.scaling
#print axioms LieScaling.scaling_budget
#print axioms LieScaling.five_words
