import Strategy

/-
  CUBE-REV 0.30: lower bound for partial functions with the last-rival formula
  (Theorem 2 of `papers/0.30/20261224_PARTIAL_FUNCTION_RATE.md`).

  Hypotheses `S`, a function `f` on them, and questions with answers `ans q y`. A reply that differs from
  `ans q y` costs `y` one error; at most `e` errors are allowed and they may change between repetitions.
  The state is `err`. Weights are integers over a common denominator `s`. The weight of the last rival `v`
  may be negative. No Mathlib, no `sorry`, no `native_decide`.
-/

namespace PartialFunctionLower
open Strategy

variable {Q A S Z : Type} [DecidableEq A] [DecidableEq Z]

/-- When `t` stops, all hypotheses with at most `e` errors have the same value of `f`. -/
def Resolves (ans : Q → S → A) (f : S → Z) (e : Nat) : Tree Q A → (S → Nat) → Prop
  | .stop, err => ∀ x y, err x ≤ e → err y ≤ e → f x = f y
  | .ask q k, err => ∀ a, Resolves ans f e (k a) (fun x => err x + if ans q x = a then 0 else 1)

/-- Errors that `y` can still make, plus one; zero when `y` is excluded. -/
def res (e : Nat) (err : S → Nat) (y : S) : Int := ((e + 1 - err y : Nat) : Int)

def sum (l : List S) (g : S → Int) : Int := l.foldr (fun y t => g y + t) 0

theorem sum_le {l : List S} {g h : S → Int} (H : ∀ y, g y ≤ h y) : sum l g ≤ sum l h := by
  induction l with
  | nil => simp [sum]
  | cons a l ih => have := H a; simp only [sum, List.foldr_cons] at ih ⊢; omega

theorem sum_zero (l : List S) : sum l (fun _ => 0) = 0 := by
  induction l with
  | nil => rfl
  | cons a l ih => simp only [sum, List.foldr_cons] at ih ⊢; omega

theorem sum_add (l : List S) (g h : S → Int) : sum l (fun y => g y + h y) = sum l g + sum l h := by
  induction l with
  | nil => simp [sum]
  | cons a l ih => simp only [sum, List.foldr_cons] at ih ⊢; omega

/-- `x` is feasible for the answer word `w` and the target `(c, v)`: at every question the weight that misses
`w` is at most `s`, and so is the weight inside the class `c` that disagrees with `v`. -/
structure Feasible (ans : Q → S → A) (f : S → Z) (l : List S) (w : Q → A) (c : Z) (v : S)
    (x : S → Int) (s : Int) : Prop where
  scale : 0 ≤ s
  nonneg : ∀ y, y ≠ v → 0 ≤ x y
  word : ∀ q, sum l (fun y => x y * if ans q y = w q then 0 else 1) ≤ s
  rival : ∀ q, sum l (fun y => if f y = c then x y * (if ans q y = ans q v then 0 else 1) else 0) ≤ s

/-- One question lowers `x * res` by at most `x` times the error, if `x ≥ 0` or the hypothesis survives. -/
theorem term_drop (e n m : Nat) (x : Int) (h : 0 ≤ x ∨ n + m ≤ e) :
    x * ((e + 1 - n : Nat) : Int) ≤ x * ((e + 1 - (n + m) : Nat) : Int) + x * (m : Int) := by
  rw [← Int.mul_add]
  rcases h with h | h
  · exact Int.mul_le_mul_of_nonneg_left (by omega) h
  · rw [show ((e + 1 - n : Nat) : Int) = ((e + 1 - (n + m) : Nat) : Int) + (m : Int) by omega]
    exact Int.le_refl _

/-- Phase 2: with replies that are right for the live `v`, the whole class `c` has to be excluded. -/
theorem phase_two (ans : Q → S → A) (f : S → Z) (e : Nat) (l : List S) (w : Q → A) (c : Z) (v : S)
    (x : S → Int) (s : Int) (hv : f v ≠ c) (hx : Feasible ans f l w c v x s) (t : Tree Q A) :
    ∀ err d, Resolves ans f e t err → Bounded t d → err v ≤ e →
      sum l (fun y => if f y = c then x y * res e err y else 0) ≤ s * d := by
  induction t with
  | stop =>
    intro err d h _ hve
    refine Int.le_trans (Int.le_trans (sum_le (h := fun _ => 0) fun y => ?_) (Int.le_of_eq (sum_zero l)))
      (Int.mul_nonneg hx.scale (by omega))
    by_cases hy : f y = c
    · have : ¬ err y ≤ e := fun hl => hv ((h v y hve hl).trans hy)
      simp only [hy, ite_true, res]; rw [show e + 1 - err y = 0 by omega]; simp
    · simp [hy]
  | ask q k ih =>
    intro err d h hb hve
    cases d with
    | zero => exact hb.elim
    | succ d =>
      have h1 := ih (ans q v) _ d (h _) (hb _) (by simpa using hve)
      have h2 := hx.rival q
      have h3 := Int.le_trans (sum_le (l := l) (g := fun y => if f y = c then x y * res e err y else 0)
        (h := fun y => (if f y = c then x y * res e (fun z => err z + if ans q z = ans q v then 0 else 1) y else 0)
          + (if f y = c then x y * (if ans q y = ans q v then 0 else 1) else 0)) fun y => by
          by_cases hy : f y = c
          · simp only [hy, ite_true]
            have := term_drop e (err y) (if ans q y = ans q v then 0 else 1) (x y)
              (Or.inl (hx.nonneg y fun h' => hv (h' ▸ hy)))
            unfold res; split at this <;> simp_all
          · simp [hy]) (Int.le_of_eq (sum_add l _ _))
      have h4 : s * ((d + 1 : Nat) : Int) = s * d + s := by push_cast; rw [Int.mul_add, Int.mul_one]
      omega

/-- **Theorem.** From a state in which two values of `f` are possible, every strategy of depth `d` admits a
target `(c, v)`, with `v` possible, `f v ≠ c` and `c` the value of a possible hypothesis, such that every
feasible `x` for `w` and this target satisfies `∑ x * res ≤ s (d + 1)`. Hence
`d ≥ min over targets of max over feasible x of ⟨x / s, res⟩ - 1`, for every answer word `w`. -/
theorem last_rival (ans : Q → S → A) (f : S → Z) (e : Nat) (l : List S) (w : Q → A) (t : Tree Q A) :
    ∀ err d, Resolves ans f e t err → Bounded t d →
      (∃ y z, err y ≤ e ∧ err z ≤ e ∧ f y ≠ f z) →
      ∃ c v, err v ≤ e ∧ f v ≠ c ∧ (∃ y, err y ≤ e ∧ f y = c) ∧
        ∀ x s, Feasible ans f l w c v x s → sum l (fun y => x y * res e err y) ≤ s * (d + 1) := by
  induction t with
  | stop => intro err d h _ ⟨y, z, hy, hz, hne⟩; exact absurd (h y z hy hz) hne
  | ask q k ih =>
    intro err d h hb two
    by_cases two' : ∃ y z, (err y + if ans q y = w q then 0 else 1) ≤ e ∧
        (err z + if ans q z = w q then 0 else 1) ≤ e ∧ f y ≠ f z
    · cases d with
      | zero => exact hb.elim
      | succ d =>
        obtain ⟨c, v, hve, hvc, ⟨y0, hy0, hyc⟩, H⟩ := ih (w q) _ d (h _) (hb _) two'
        refine ⟨c, v, by omega, hvc, ⟨y0, by omega, hyc⟩, fun x s hx => ?_⟩
        have h1 := H x s hx
        have h2 := hx.word q
        have h3 := Int.le_trans (sum_le (l := l) (g := fun y => x y * res e err y)
          (h := fun y => x y * res e (fun z => err z + if ans q z = w q then 0 else 1) y
            + x y * (if ans q y = w q then 0 else 1)) fun y => by
            have := term_drop e (err y) (if ans q y = w q then 0 else 1) (x y) (by
              by_cases hy : y = v
              · subst hy; exact Or.inr hve
              · exact Or.inl (hx.nonneg y hy))
            unfold res; split at this <;> simp_all) (Int.le_of_eq (sum_add l _ _))
        have h4 : s * (((d + 1 : Nat) : Int) + 1) = s * ((d : Int) + 1) + s := by
          push_cast; rw [Int.mul_add _ ((d : Int) + 1), Int.mul_one]
        omega
    · -- the reply `w q` would leave at most one value: name the class of the survivors
      have pick : ∃ c, (∃ y, err y ≤ e ∧ f y = c) ∧
          ∀ y, f y ≠ c → err y ≤ e → ans q y ≠ w q ∧ err y = e := by
        have dead : ∀ y, ¬ (err y + if ans q y = w q then 0 else 1) ≤ e → err y ≤ e →
            ans q y ≠ w q ∧ err y = e := fun y h1 h2 => by
          by_cases h3 : ans q y = w q
          · simp [h3] at h1; omega
          · simp [h3] at h1; exact ⟨h3, by omega⟩
        by_cases hs : ∃ y, (err y + if ans q y = w q then 0 else 1) ≤ e
        · obtain ⟨y, hy⟩ := hs
          exact ⟨f y, ⟨y, by omega, rfl⟩, fun z hz hze => dead z (fun h' => two' ⟨z, y, h', hy, hz⟩) hze⟩
        · obtain ⟨y, _, hy, _⟩ := two
          exact ⟨f y, ⟨y, hy, rfl⟩, fun z _ hze => dead z (fun h' => hs ⟨z, h'⟩) hze⟩
      obtain ⟨c, hc, out⟩ := pick
      obtain ⟨v, hve, hvc⟩ : ∃ v, err v ≤ e ∧ f v ≠ c := by
        obtain ⟨y, z, hy, hz, hne⟩ := two
        by_cases hyc : f y = c
        · exact ⟨z, hz, fun h' => hne (hyc.trans h'.symm)⟩
        · exact ⟨y, hy, hyc⟩
      refine ⟨c, v, hve, hvc, hc, fun x s hx => ?_⟩
      have h1 := phase_two ans f e l w c v x s hvc hx _ err d h hb hve
      have h2 := hx.word q
      have h3 := Int.le_trans (sum_le (l := l) (g := fun y => x y * res e err y)
        (h := fun y => (if f y = c then x y * res e err y else 0)
          + x y * (if ans q y = w q then 0 else 1)) fun y => by
          by_cases hy : f y = c
          · have := hx.nonneg y fun h' => hvc (h' ▸ hy)
            simp only [hy, ite_true]; split <;> omega
          · by_cases hl : err y ≤ e
            · obtain ⟨h5, h6⟩ := out y hy hl
              simp [hy, h5, res, h6]
            · have := hx.nonneg y fun h' => hl (h' ▸ hve)
              simp only [hy, ite_false, res]; rw [show e + 1 - err y = 0 by omega]
              split <;> simp <;> omega) (Int.le_of_eq (sum_add l _ _))
      have h4 : s * ((d : Int) + 1) = s * d + s := by rw [Int.mul_add, Int.mul_one]
      omega

/-! ### The state that refutes the earlier formula -/

/-- The words 0000, 0101, 0110, 1001, 1010, 1100, 1111. -/
def word (q : Fin 4) (y : Fin 7) : Bool :=
  ([[false, false, false, false], [false, true, false, true], [false, true, true, false],
    [true, false, false, true], [true, false, true, false], [true, true, false, false],
    [true, true, true, true]].getD y.val []).getD q.val false

def value (y : Fin 7) : Bool := [false, false, true, false, true, true, true].getD y.val false

/-- The words with value `false` have used `k` of the `2k - 1` errors: residuals `k (1,1,2,1,2,2,2)`. -/
def start (k : Nat) (y : Fin 7) : Nat := if value y then 0 else k

/-- Weights with `s = 2` for the answer word 0100, one row for each last rival. -/
def weight (v y : Fin 7) : Int :=
  ([[1, 2, 1, 0, 1, 1, 0], [2, 1, 1, 0, 0, 1, 1], [1, 0, 2, 0, 0, 2, 0], [2, 5, 0, -4, 1, 1, 1],
    [0, 0, 6, 0, -6, 3, 2], [0, 1, 2, 0, 0, 2, 0], [0, 0, 6, 0, 0, 3, -4]].getD v.val []).getD y.val 0

theorem weight_feasible (v : Fin 7) (c : Bool) (hc : value v ≠ c) :
    Feasible word value (List.finRange 7) (fun q => q == 1) c v (weight v) 2 := by
  refine ⟨by omega, ?_, ?_, ?_⟩ <;> revert v c <;> decide

/-- **Counterexample.** From residuals `k (1,1,2,1,2,2,2)` every strategy needs at least `9k/2 - 1` questions.
The earlier formula gives `4k`. -/
theorem seven_words (k d : Nat) (hk : 0 < k) (t : Tree (Fin 4) Bool)
    (h : Resolves word value (2 * k - 1) t (start k)) (hb : Bounded t d) : 9 * k ≤ 2 * (d + 1) := by
  obtain ⟨c, v, _, hvc, _, H⟩ := last_rival word value (2 * k - 1) (List.finRange 7) (fun q => q == 1) t
    (start k) d h hb ⟨0, 2, by simp [start, value]; omega, by simp [start, value], by decide⟩
  have h1 := H _ _ (weight_feasible v c hvc)
  have h2 : ∀ y, res (2 * k - 1) (start k) y = (if value y then 2 else 1) * (k : Int) := fun y => by
    unfold res start; split <;> omega
  have h3 : ∀ v : Fin 7, (9 : Int) ≤ sum (List.finRange 7) (fun y => weight v y * if value y then 2 else 1) := by
    decide
  have h4 : ∀ (l : List (Fin 7)) (g : Fin 7 → Int), sum l (fun y => g y * (k : Int)) = sum l g * k := by
    intro l g; induction l with
    | nil => simp [sum]
    | cons a l ih => simp only [sum, List.foldr_cons] at ih ⊢; rw [ih, Int.add_mul]
  simp only [h2, ← Int.mul_assoc] at h1
  rw [h4] at h1
  have h5 := Int.mul_le_mul_of_nonneg_right (h3 v) (show (0 : Int) ≤ k by omega)
  omega

end PartialFunctionLower

#print axioms PartialFunctionLower.last_rival
#print axioms PartialFunctionLower.seven_words
