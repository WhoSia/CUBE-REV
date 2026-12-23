import Strategy

/-
  CUBE-REV 0.30: the switched margin policy for a code of minimum distance 3.
  Upper bound for identifying a codeword by coordinate reads when at most `e` replies are wrong
  and wrong replies may change between repeated reads. No Mathlib, no `sorry`, no `native_decide`.
-/

namespace SwitchPolicy
open Strategy

set_option linter.unusedSectionVars false

variable {N : Nat} {A : Type} [DecidableEq A]

abbrev Word (N : Nat) (A : Type) := Fin N → A

/-- One error when the reply differs from the codeword at the coordinate that was read. -/
def miss (x : Word N A) (q : Fin N) (a : A) : Nat := if x q = a then 0 else 1

/-- At most `d` further reads identify the codeword, given the errors `err` charged so far. -/
def Win (C : Word N A → Prop) (e : Nat) (err : Word N A → Nat) (d : Nat) : Prop :=
  ∃ t : Tree (Fin N) A, Bounded t d ∧ Identifies C miss e t err

variable {C : Word N A → Prop} {e : Nat}

theorem win_stop {err : Word N A → Nat} {d : Nat}
    (h : ∀ x y, C x → C y → err x ≤ e → err y ≤ e → x = y) : Win C e err d := ⟨.stop, trivial, h⟩

theorem win_ask {err : Word N A → Nat} {d : Nat} (q : Fin N)
    (h : ∀ a, Win C e (fun x => err x + miss x q a) d) : Win C e err (d + 1) :=
  ⟨.ask q (fun a => (h a).choose), fun a => (h a).choose_spec.1, fun a => (h a).choose_spec.2⟩

theorem bounded_mono (t : Tree (Fin N) A) : ∀ {d d' : Nat}, Bounded t d → d ≤ d' → Bounded t d' := by
  induction t with
  | stop => intros; trivial
  | ask q k ih =>
    intro d d' h hd
    cases d with
    | zero => exact absurd h (by simp [Bounded])
    | succ d => cases d' with
      | zero => omega
      | succ d' => exact fun a => ih a (h a) (by omega)

theorem win_mono {err : Word N A → Nat} {d d' : Nat} (h : Win C e err d) (hd : d ≤ d') : Win C e err d' :=
  h.elim fun t ht => ⟨t, bounded_mono t ht.1 hd, ht.2⟩

/-! ### Two finishing moves -/

def diff (l : List (Fin N)) (x y : Word N A) : Nat := l.countP (fun i => decide (x i ≠ y i))

theorem miss_sep (x y : Word N A) (i : Fin N) (a : A) (h : x i ≠ y i) : 1 ≤ miss x i a + miss y i a := by
  unfold miss; by_cases h1 : x i = a <;> by_cases h2 : y i = a <;> simp [h1, h2]
  exact h (h1.trans h2.symm)

/-- Reading a fixed list of coordinates identifies the codeword if every pair of live codewords differs often enough on it. -/
theorem win_scan : ∀ (l : List (Fin N)) (err : Word N A → Nat),
    (∀ x y, C x → C y → x ≠ y → err x ≤ e → err y ≤ e → 2 * e + 1 ≤ err x + err y + diff l x y) →
    Win C e err l.length := by
  intro l
  induction l with
  | nil =>
    intro err h
    refine win_stop fun x y hx hy h1 h2 => Classical.byContradiction fun hne => ?_
    have := h x y hx hy hne h1 h2; simp [diff] at this; omega
  | cons i l ih =>
    intro err h
    refine win_ask i fun a => ih _ fun x y hx hy hne h1 h2 => ?_
    have := h x y hx hy hne (by omega) (by omega)
    simp only [diff, List.countP_cons] at this ⊢
    by_cases hi : x i = y i
    · simp [hi] at this ⊢; omega
    · have h3 := miss_sep x y i a hi
      simp [hi] at this ⊢; omega

def slack (e : Nat) (err : Word N A → Nat) (L : List (Word N A)) : Nat := L.foldr (fun x s => (e + 1 - err x) + s) 0

theorem slack_le {err err' : Word N A → Nat} (h : ∀ x, err x ≤ err' x) (L : List (Word N A)) :
    slack e err' L ≤ slack e err L := by
  induction L with
  | nil => simp [slack]
  | cons a L ih => simp only [slack, List.foldr_cons] at ih ⊢; have := h a; omega

theorem slack_lt {err err' : Word N A → Nat} (h : ∀ x, err x ≤ err' x) (L : List (Word N A)) (z : Word N A)
    (hz : z ∈ L) (h1 : err z < err' z) (h2 : err z ≤ e) : slack e err' L < slack e err L := by
  induction L with
  | nil => cases hz
  | cons a L ih =>
    have h3 := slack_le (e := e) h L
    simp only [slack, List.foldr_cons] at ih h3 ⊢
    have := h a
    rcases List.mem_cons.mp hz with rfl | hz
    · omega
    · have := ih hz; omega

/-- Reading separating coordinates: every read charges at least one live codeword of the list. -/
theorem win_duel : ∀ (n : Nat) (err : Word N A → Nat) (L : List (Word N A)),
    (∀ x, C x → err x ≤ e → x ∈ L) → slack e err L ≤ n → Win C e err n := by
  intro n
  induction n with
  | zero =>
    intro err L hL hs
    refine win_stop fun x y hx hy h1 _ => ?_
    have := slack_lt (e := e) (err := err) (err' := fun z => err z + 1) (fun _ => Nat.le_succ _) L x (hL x hx h1) (Nat.lt_succ_self _) h1
    omega
  | succ n ih =>
    intro err L hL hs
    by_cases h : ∀ x y, C x → C y → err x ≤ e → err y ≤ e → x = y
    · exact win_stop h
    · simp only [Classical.not_forall] at h
      obtain ⟨x, y, hx, hy, h1, h2, hne⟩ := h
      have : ∃ i, x i ≠ y i := Classical.byContradiction fun h => hne (funext fun i => Classical.byContradiction fun h' => h ⟨i, h'⟩)
      obtain ⟨i, hi⟩ := this
      refine win_ask i fun a => ih _ L (fun z hz h => hL z hz (by omega)) ?_
      have hle : ∀ z, err z ≤ err z + miss z i a := fun z => by omega
      have h3 := miss_sep x y i a hi
      by_cases h4 : 1 ≤ miss x i a
      · have := slack_lt (e := e) hle L x (hL x hx h1) (by omega) h1; omega
      · have := slack_lt (e := e) hle L y (hL y hy h2) (by omega) h2; omega

/-! ### Sums over coordinates -/

def total (l : List (Fin N)) (g : Fin N → Nat) : Nat := l.foldr (fun i s => g i + s) 0
def S (g : Fin N → Nat) : Nat := total (List.finRange N) g
def upd (g : Fin N → Nat) (p : Fin N) (v : Nat) : Fin N → Nat := fun i => if i = p then v else g i

theorem total_le {g h : Fin N → Nat} (H : ∀ i, g i ≤ h i) (l : List (Fin N)) : total l g ≤ total l h := by
  induction l with
  | nil => simp [total]
  | cons a l ih => simp only [total, List.foldr_cons] at ih ⊢; have := H a; omega

theorem total_add (g h : Fin N → Nat) (l : List (Fin N)) : total l (fun i => g i + h i) = total l g + total l h := by
  induction l with
  | nil => simp [total]
  | cons a l ih => simp only [total, List.foldr_cons] at ih ⊢; omega

theorem total_const (K : Nat) (l : List (Fin N)) : total l (fun _ => K) = l.length * K := by
  induction l with
  | nil => simp [total]
  | cons a l ih => simp only [total, List.foldr_cons, List.length_cons] at ih ⊢; rw [ih, Nat.succ_mul]; omega

theorem total_upd_not_mem (g : Fin N → Nat) (p : Fin N) (v : Nat) (l : List (Fin N)) (h : p ∉ l) : total l (upd g p v) = total l g := by
  induction l with
  | nil => simp [total]
  | cons a l ih =>
    simp only [List.mem_cons, not_or] at h
    simp only [total, List.foldr_cons] at ih ⊢
    rw [ih h.2]; unfold upd; rw [ite_eq_right (fun h' => h.1 h'.symm)]

theorem total_upd (g : Fin N → Nat) (p : Fin N) (v : Nat) (l : List (Fin N)) (hn : l.Nodup) (h : p ∈ l) :
    total l (upd g p v) + g p = total l g + v := by
  induction l with
  | nil => cases h
  | cons a l ih =>
    rw [List.nodup_cons] at hn
    by_cases hp : p = a
    · subst hp
      have := total_upd_not_mem g p v l hn.1
      simp only [total, List.foldr_cons] at this ⊢
      rw [this]; unfold upd; rw [ite_eq_left rfl]; omega
    · have := ih hn.2 ((List.mem_cons.mp h).resolve_left hp)
      simp only [total, List.foldr_cons] at this ⊢
      have h2 : upd g p v a = g a := by unfold upd; rw [ite_eq_right (fun h' => hp h'.symm)]
      omega

theorem S_upd (g : Fin N → Nat) (p : Fin N) (v : Nat) : S (upd g p v) + g p = S g + v :=
  total_upd g p v _ (List.nodup_finRange N) (List.mem_finRange p)
theorem S_le {g h : Fin N → Nat} (H : ∀ i, g i ≤ h i) : S g ≤ S h := total_le H _
theorem S_const (K : Nat) : S (fun _ : Fin N => K) = N * K := by unfold S; rw [total_const, List.length_finRange]
theorem S_add (g h : Fin N → Nat) : S (fun i => g i + h i) = S g + S h := total_add g h _

theorem S_one (g : Fin N → Nat) (i : Fin N) : g i ≤ S g := by have := S_upd g i 0; omega
theorem S_two (g : Fin N → Nat) (i j : Fin N) (h : i ≠ j) : g i + g j ≤ S g := by
  have h1 := S_upd g i 0
  have h2 := S_one (upd g i 0) j
  have h3 : upd g i 0 j = g j := ite_eq_right (fun h' => h h'.symm)
  omega
theorem S_three (g : Fin N → Nat) (i j k : Fin N) (h : i ≠ j) (h' : i ≠ k) (h'' : j ≠ k) : g i + g j + g k ≤ S g := by
  have h1 := S_upd g i 0
  have h2 := S_two (upd g i 0) j k h''
  have h3 : upd g i 0 j = g j := ite_eq_right (fun h' => h h'.symm)
  have h4 : upd g i 0 k = g k := ite_eq_right (fun h => h' h.symm)
  omega
/-- If all values are at most `K`, three of them bound the sum. -/
theorem S_upper (g : Fin N → Nat) (K : Nat) (H : ∀ i, g i ≤ K) (i j k : Fin N) (h : i ≠ j) (h' : i ≠ k) (h'' : j ≠ k) :
    S g + 3 * K ≤ N * K + (g i + g j + g k) := by
  have h1 := S_upd g i K
  have h2 := S_upd (upd g i K) j K
  have h3 := S_upd (upd (upd g i K) j K) k K
  have e1 : upd g i K j = g j := ite_eq_right (fun h' => h h'.symm)
  have e2 : upd (upd g i K) j K k = g k := by unfold upd; rw [ite_eq_right (fun h => h'' h.symm), ite_eq_right (fun h => h' h.symm)]
  have h4 : S (upd (upd (upd g i K) j K) k K) ≤ S (fun _ : Fin N => K) := S_le (by
    intro t; unfold upd; have := H t; split <;> (try split) <;> (try split) <;> omega)
  rw [S_const] at h4; omega

/-! ### State of the reading phase -/

/-- Total error if the codeword is `x`, from the per-coordinate error tables `f`. -/
def errOf (f : Fin N → A → Nat) (x : Word N A) : Nat := S (fun i => f i (x i))

/-- Lead word `w`, margins `m`, non-lead counts `b`. -/
def Table (f : Fin N → A → Nat) (w : Word N A) (m b : Fin N → Nat) : Prop :=
  ∀ i a, b i + (if a = w i then 0 else m i) ≤ f i a

def reply (f : Fin N → A → Nat) (p : Fin N) (a : A) : Fin N → A → Nat :=
  fun i c => f i c + if i = p then (if c = a then 0 else 1) else 0

theorem errOf_reply (f : Fin N → A → Nat) (p : Fin N) (a : A) (x : Word N A) :
    errOf (reply f p a) x = errOf f x + miss x p a := by
  have h := S_upd (fun i => f i (x i)) p (f p (x p) + miss x p a)
  have : (fun i => reply f p a i (x i)) = upd (fun i => f i (x i)) p (f p (x p) + miss x p a) := by
    funext i; unfold reply upd miss
    by_cases hi : i = p
    · rw [hi, ite_eq_left rfl, ite_eq_left rfl]
    · rw [ite_eq_right hi, ite_eq_right hi]; rfl
  unfold errOf; rw [this]; omega

/-- The effect of one read at `p`. -/
structure Step (w w' : Word N A) (m m' b b' : Fin N → Nat) (p : Fin N) : Prop where
  other_w : ∀ i, i ≠ p → w' i = w i
  other_m : ∀ i, i ≠ p → m' i = m i
  sums : (S m' = S m + 1 ∧ S b' = S b ∧ m' p = m p + 1 ∧ (w' = w ∨ m p = 0)) ∨
         (S b' = S b + 1 ∧ w' = w ∧ S m ≤ S m' + 1 ∧ m p ≤ m' p + 1 ∧ m' p ≤ m p)

theorem step (f : Fin N → A → Nat) (w : Word N A) (m b : Fin N → Nat) (H : Table f w m b) (p : Fin N) (a : A) :
    ∃ w' m' b', Table (reply f p a) w' m' b' ∧ Step w w' m m' b b' p := by
  have hp := H p
  by_cases h1 : a = w p
  · refine ⟨w, upd m p (m p + 1), b, ?_, fun _ _ => rfl, fun i hi => ite_eq_right hi, Or.inl ⟨?_, rfl, ite_eq_left rfl, Or.inl rfl⟩⟩
    · intro i c; have := H i c; unfold reply upd
      by_cases hi : i = p
      · subst hi; subst h1; by_cases hc : c = w i <;> simp [hc] at this ⊢ <;> omega
      · simp [hi]; exact this
    · have := S_upd m p (m p + 1); omega
  · by_cases h2 : m p = 0
    · by_cases h3 : f p a = b p
      · refine ⟨fun i => if i = p then a else w i, upd m p (m p + 1), b, ?_, fun i hi => ite_eq_right hi, fun i hi => ite_eq_right hi,
          Or.inl ⟨?_, rfl, ite_eq_left rfl, Or.inr h2⟩⟩
        · intro i c; have := H i c; unfold reply upd
          by_cases hi : i = p
          · subst hi
            by_cases hc : c = a
            · simp [hc]; omega
            · simp [hc]; split at this <;> omega
          · simp [hi]; exact this
        · have := S_upd m p (m p + 1); omega
      · refine ⟨w, m, upd b p (b p + 1), ?_, fun _ _ => rfl, fun _ _ => rfl, Or.inr ⟨?_, rfl, by omega, by omega, Nat.le_refl _⟩⟩
        · intro i c; have := H i c; unfold reply upd
          by_cases hi : i = p
          · subst hi
            by_cases hc : c = a
            · subst hc; simp [h1]; have := H i c; split at this <;> omega
            · simp [hc]; split <;> simp_all <;> omega
          · simp [hi]; exact this
        · have := S_upd b p (b p + 1); omega
    · refine ⟨w, upd m p (m p - 1), upd b p (b p + 1), ?_, fun _ _ => rfl, fun i hi => ite_eq_right hi, Or.inr ⟨?_, rfl, ?_, ?_, ?_⟩⟩
      · intro i c; have := H i c; unfold reply upd
        by_cases hi : i = p
        · subst hi
          by_cases hc : c = a
          · subst hc; simp [h1] at this ⊢; omega
          · simp [hc]; split <;> simp_all <;> omega
        · simp [hi]; exact this
      · have := S_upd b p (b p + 1); omega
      · have := S_upd m p (m p - 1); omega
      · have : upd m p (m p - 1) p = m p - 1 := ite_eq_left rfl
        omega
      · have : upd m p (m p - 1) p = m p - 1 := ite_eq_left rfl
        omega

/-- Errors of a codeword that differs from the lead word at given coordinates. -/
theorem err_split (f : Fin N → A → Nat) (w : Word N A) (m b : Fin N → Nat) (H : Table f w m b) (x : Word N A) :
    S b + S (fun i => if x i = w i then 0 else m i) ≤ errOf f x := by
  rw [← S_add]; exact S_le fun i => H i (x i)

theorem err_one {f : Fin N → A → Nat} {w : Word N A} {m b : Fin N → Nat} (H : Table f w m b) (x : Word N A) (i : Fin N)
    (hi : x i ≠ w i) : S b + m i ≤ errOf f x := by
  have h1 := err_split f w m b H x
  have h2 := S_one (fun i => if x i = w i then 0 else m i) i
  simp only [hi, ite_false] at h2; omega

theorem err_two {f : Fin N → A → Nat} {w : Word N A} {m b : Fin N → Nat} (H : Table f w m b) (x : Word N A) (i j : Fin N)
    (hij : i ≠ j) (hi : x i ≠ w i) (hj : x j ≠ w j) : S b + m i + m j ≤ errOf f x := by
  have h1 := err_split f w m b H x
  have h2 := S_two (fun i => if x i = w i then 0 else m i) i j hij
  simp only [hi, hj, ite_false] at h2; omega

theorem err_three {f : Fin N → A → Nat} {w : Word N A} {m b : Fin N → Nat} (H : Table f w m b) (x : Word N A) (i j k : Fin N)
    (hij : i ≠ j) (hik : i ≠ k) (hjk : j ≠ k) (hi : x i ≠ w i) (hj : x j ≠ w j) (hk : x k ≠ w k) :
    S b + m i + m j + m k ≤ errOf f x := by
  have h1 := err_split f w m b H x
  have h2 := S_three (fun i => if x i = w i then 0 else m i) i j k hij hik hjk
  simp only [hi, hj, hk, ite_false] at h2; omega

/-! ### Code hypotheses -/

/-- `x` and `w` agree outside two coordinates. -/
def Within2 (x w : Word N A) : Prop := ∃ i j, ∀ k, k ≠ i → k ≠ j → x k = w k
/-- Some codeword agrees with `w` outside one coordinate. -/
def Near (C : Word N A → Prop) (w : Word N A) : Prop := ∃ u, C u ∧ ∃ j, ∀ k, k ≠ j → u k = w k

/-- Minimum distance at least 3; at most `Lam` codewords at distance 2 from a word next to a codeword;
and, for a word with no codeword within distance 1, a list of at most `tau` coordinates on which
the codewords at distance 2 are pairwise different. -/
structure Code (C : Word N A → Prop) (Lam tau : Nat) : Prop where
  dist3 : ∀ x y, C x → C y → Within2 x y → x = y
  rivals : ∀ w u j, C u → u j ≠ w j → (∀ k, k ≠ j → u k = w k) →
    ∃ L : List (Word N A), L.length ≤ Lam ∧ (∀ y ∈ L, C y ∧ y ≠ u ∧ Within2 y w) ∧ ∀ y, C y → Within2 y w → y ≠ u → y ∈ L
  closing : ∀ w, ¬ Near C w → ∃ l : List (Fin N), l.length ≤ tau ∧
    ∀ x y, C x → C y → Within2 x w → Within2 y w → x ≠ y → ∃ k ∈ l, x k ≠ y k

theorem two_of_not_one (x w : Word N A) (i₀ : Fin N) (h : ¬ ∃ j, ∀ k, k ≠ j → x k = w k) : ∃ i j, i ≠ j ∧ x i ≠ w i ∧ x j ≠ w j := by
  have h1 : ∃ i, x i ≠ w i := Classical.byContradiction fun h' => h ⟨i₀, fun k _ => Classical.byContradiction fun h'' => h' ⟨k, h''⟩⟩
  obtain ⟨i, hi⟩ := h1
  have h2 : ∃ j, j ≠ i ∧ x j ≠ w j := Classical.byContradiction fun h' => h ⟨i, fun k hk => Classical.byContradiction fun h'' => h' ⟨k, hk, h''⟩⟩
  obtain ⟨j, hj, hj'⟩ := h2
  exact ⟨i, j, fun h => hj h.symm, hi, hj'⟩

theorem three_of_not_two (x w : Word N A) (i₀ : Fin N) (h : ¬ Within2 x w) :
    ∃ i j k, i ≠ j ∧ i ≠ k ∧ j ≠ k ∧ x i ≠ w i ∧ x j ≠ w j ∧ x k ≠ w k := by
  obtain ⟨i, j, hij, hi, hj⟩ := two_of_not_one x w i₀ (fun ⟨j, hj⟩ => h ⟨j, j, fun k hk _ => hj k hk⟩)
  have h2 : ∃ k, k ≠ i ∧ k ≠ j ∧ x k ≠ w k := Classical.byContradiction fun h' =>
    h ⟨i, j, fun k hk hk' => Classical.byContradiction fun h'' => h' ⟨k, hk, hk', h''⟩⟩
  obtain ⟨k, h3, h4, h5⟩ := h2
  exact ⟨i, j, k, hij, fun h => h3 h.symm, fun h => h4 h.symm, hi, hj, h5⟩

theorem exists_min (g : Fin N → Nat) (i₀ : Fin N) : ∃ p, ∀ i, g p ≤ g i := by
  have : ∀ n, ∀ q, g q ≤ n → ∃ p, ∀ i, g p ≤ g i := by
    intro n
    induction n with
    | zero => intro q hq; exact ⟨q, fun i => by omega⟩
    | succ n ih =>
      intro q hq
      by_cases h : ∃ r, g r < g q
      · obtain ⟨r, hr⟩ := h; exact ih r (by omega)
      · exact ⟨q, fun i => Nat.le_of_not_lt fun h' => h ⟨i, h'⟩⟩
  exact this _ i₀ (Nat.le_refl _)

theorem mul_shift {n K k c : Nat} (hN : c ≤ n) (hK : K ≤ k) : n * K + c * k ≤ n * k + c * K := by
  obtain ⟨t, rfl⟩ := Nat.exists_eq_add_of_le hK
  have := Nat.mul_le_mul_right t hN
  rw [Nat.mul_add, Nat.mul_add]; omega

/-! ### Finishing after S1 and S2, and the closing reads -/

theorem slack_bound (err : Word N A → Nat) (v : Nat) (L : List (Word N A)) (h : ∀ y ∈ L, e + 1 - err y ≤ v) :
    slack e err L ≤ L.length * v := by
  induction L with
  | nil => simp [slack]
  | cons a L ih =>
    have h1 := h a List.mem_cons_self
    have h2 := ih fun y hy => h y (List.mem_cons_of_mem a hy)
    simp only [slack, List.foldr_cons, List.length_cons] at h2 ⊢
    rw [Nat.succ_mul]; omega

/-- `q` bounds the errors charged to any distance-1 word and `q + K` (minus one) those of a distance-2 word. -/
theorem finish_near {Lam tau : Nat} (hC : Code C Lam tau) {f : Fin N → A → Nat} {w : Word N A} {m b : Fin N → Nat}
    (H : Table f w m b) (hn : Near C w)
    (h3 : ∀ i j k, i ≠ j → i ≠ k → j ≠ k → e < S b + m i + m j + m k)
    (q K : Nat) (h1 : ∀ i, q ≤ S b + m i) (h2 : ∀ i j, i ≠ j → q + K ≤ S b + m i + m j + 1) (hq : q ≤ e) (hKq : K ≤ q + 1) :
    Win C e (errOf f) ((e + 1 - q) + Lam * (e + 3 - 2 * K)) := by
  obtain ⟨u, hu, j, hj⟩ := hn
  have live2 : ∀ x, C x → errOf f x ≤ e → Within2 x w := fun x _ hx => Classical.byContradiction fun h => by
    obtain ⟨i, j, k, a1, a2, a3, a4, a5, a6⟩ := three_of_not_two x w j h
    have := err_three H x i j k a1 a2 a3 a4 a5 a6
    have := h3 i j k a1 a2 a3; omega
  by_cases huj : u j = w j
  · have huw : u = w := funext fun k => by
      by_cases hk : k = j
      · rw [hk]; exact huj
      · exact hj k hk
    refine win_stop fun x y hx hy h h' => ?_
    rw [hC.dist3 x u hx hu (huw ▸ live2 x hx h), hC.dist3 y u hy hu (huw ▸ live2 y hy h')]
  · obtain ⟨L, hL, hL1, hL2⟩ := hC.rivals w u j hu huj hj
    refine win_mono (win_duel _ _ (u :: L) (fun x hx h => ?_) (Nat.le_refl _)) ?_
    · by_cases hxu : x = u
      · rw [hxu]; exact List.mem_cons_self
      · exact List.mem_cons_of_mem _ (hL2 x hx (live2 x hx h) hxu)
    · have hb : slack e (errOf f) L ≤ L.length * (e + 3 - 2 * K) := slack_bound _ _ L fun y hy => by
        obtain ⟨hy1, hy2, hy3⟩ := hL1 y hy
        obtain ⟨i, k, hik, hi, hk⟩ := two_of_not_one y w j (fun ⟨i, hi⟩ => hy2 (hC.dist3 y u hy1 hu
          ⟨i, j, fun k h h' => (hi k h).trans (hj k h').symm⟩))
        have := err_two H y i k hik hi hk
        have := h2 i k hik; omega
      have hb2 : L.length * (e + 3 - 2 * K) ≤ Lam * (e + 3 - 2 * K) := Nat.mul_le_mul_right _ hL
      have hu1 := err_one H u j huj
      have hu2 := h1 j
      simp only [slack, List.foldr_cons] at hb ⊢; omega

theorem diff_replicate (n : Nat) (p : Fin N) (x y : Word N A) (h : x p ≠ y p) : diff (List.replicate n p) x y = n := by
  induction n with
  | zero => simp [diff]
  | succ n ih => simp only [diff, List.replicate_succ, List.countP_cons] at ih ⊢; rw [ih]; simp [h]

theorem finish_far {Lam tau : Nat} (hC : Code C Lam tau) {f : Fin N → A → Nat} {w : Word N A} {m b : Fin N → Nat}
    (H : Table f w m b) (hn : ¬ Near C w) (p : Fin N)
    (h3 : ∀ i j, i ≠ p → j ≠ p → i ≠ j → e < S b + m i + m j)
    (q K : Nat) (h2 : ∀ i j, i ≠ j → q + K ≤ S b + m i + m j + 1) :
    Win C e (errOf f) (2 * e + 3 - 2 * (q + K)) := by
  have live : ∀ x, C x → errOf f x ≤ e → ∃ j, (∀ k, k ≠ p → k ≠ j → x k = w k) ∧ q + K ≤ errOf f x + 1 := by
    intro x hx hxe
    obtain ⟨i, j, hij, hi, hj⟩ := two_of_not_one x w p (fun h => hn ⟨x, hx, h⟩)
    have e2 := err_two H x i j hij hi hj
    have e3 := h2 i j hij
    have key : ∀ i j, i ≠ j → x i ≠ w i → x j ≠ w j → i = p ∨ j = p := fun i j hij hi hj => by
      have := err_two H x i j hij hi hj
      by_cases h : i = p
      · exact Or.inl h
      · by_cases h' : j = p
        · exact Or.inr h'
        · have := h3 i j h h' hij; omega
    have : ∃ j, j ≠ p ∧ x j ≠ w j := by
      rcases key i j hij hi hj with h | h
      · exact ⟨j, fun h' => hij (h.trans h'.symm), hj⟩
      · exact ⟨i, fun h' => hij (h'.trans h.symm), hi⟩
    obtain ⟨j', hj', hj''⟩ := this
    refine ⟨j', fun k hk hk' => Classical.byContradiction fun h => ?_, by omega⟩
    exact (key k j' hk' h hj'').elim hk hj'
  refine win_mono (win_scan (List.replicate (2 * e + 3 - 2 * (q + K)) p) _ fun x y hx hy hne h h' => ?_) (by simp)
  obtain ⟨i, hi, e1⟩ := live x hx h
  obtain ⟨j, hj, e2⟩ := live y hy h'
  have hp : x p ≠ y p := fun hp => hne (hC.dist3 x y hx hy ⟨i, j, fun k hk hk' => by
    by_cases hkp : k = p
    · rw [hkp]; exact hp
    · exact (hi k hkp hk).trans (hj k hkp hk').symm⟩)
  rw [diff_replicate _ _ _ _ hp]; omega

theorem diff_pos {l : List (Fin N)} {x y : Word N A} (h : ∃ k ∈ l, x k ≠ y k) : 1 ≤ diff l x y := by
  obtain ⟨k, hk, hk'⟩ := h
  exact List.countP_pos_iff.mpr ⟨k, hk, by simp [hk']⟩

theorem diff_scan {Lam tau : Nat} (hC : Code C Lam tau) (i₀ : Fin N) {x y : Word N A} (hx : C x) (hy : C y) (hne : x ≠ y) :
    3 ≤ diff (List.finRange N) x y := by
  obtain ⟨i, j, k, a1, a2, a3, a4, a5, a6⟩ := three_of_not_two x y i₀ (fun h => hne (hC.dist3 x y hx hy h))
  have : diff (List.finRange N) x y = S (fun i => if x i ≠ y i then 1 else 0) := by
    unfold S diff
    generalize List.finRange N = l
    induction l with
    | nil => simp [total]
    | cons a l ih => simp only [List.countP_cons, total, List.foldr_cons] at ih ⊢; rw [ih]; by_cases h : x a = y a <;> simp [h] <;> omega
  rw [this]
  have := S_three (fun i => if x i ≠ y i then 1 else 0) i j k a1 a2 a3
  simp only [ne_eq, a4, a5, a6, not_false_eq_true, ite_true] at this; omega

/-! ### The policy -/

/-- Neither stopping rule applies: `p` is a coordinate of smallest margin. -/
def Running (C : Word N A → Prop) (e : Nat) (w : Word N A) (m b : Fin N → Nat) (p : Fin N) : Prop :=
  ∃ i j, i ≠ p ∧ j ≠ p ∧ i ≠ j ∧ S b + m i + m j ≤ e ∧ (Near C w → S b + m p + m i + m j ≤ e)

theorem run {Lam tau : Nat} (hC : Code C Lam tau) (hN : 6 ≤ N) (he : e < 3 * (e / 2)) (D : Nat)
    (hEven : e % 2 = 0 → N * (e / 2) + tau ≤ D)
    (hOdd : e % 2 = 1 → N * (e / 2) + N ≤ D ∧ N * (e / 2) + 2 + tau ≤ D)
    (hFar : N * (e / 2) + 3 * e + 5 ≤ D + 6 * (e / 2))
    (hNear : ∀ K, K ≤ e / 2 → 3 * K ≤ e + 3 → N * K + 2 * e + 2 + Lam * (e + 3 - 2 * K) ≤ D + 3 * K) :
    ∀ (d : Nat) (f : Fin N → A → Nat) (w : Word N A) (m b : Fin N → Nat) (K : Nat) (p : Fin N) (T : Nat),
      Table f w m b → (∀ i, m i ≤ K) → (∀ i, i ≠ p → K ≤ m i + 1) → K ≤ S b + m p + 1 → (∀ i, m p ≤ m i) →
      T ≤ S m + 2 * S b → D ≤ T + d → K ≤ e / 2 → Running C e w m b p → Win C e (errOf f) d := by
  intro d
  induction d with
  | zero =>
    intro f w m b K p T H hK hK1 hKp hmin hT hD hk ⟨i, j, hi, hj, hij, hr, hnr⟩
    exfalso
    have h1 := S_upper m K hK p i j (fun h => hi h.symm) (fun h => hj h.symm) hij
    have h2 := mul_shift hN hk
    have := hK1 i hi; have := hK1 j hj; have := hmin i; have := hmin j
    omega
  | succ d ih =>
    intro f w m b K p T H hK hK1 hKp hmin hT hD hk ⟨i, j, hi, hj, hij, hr, hnr⟩
    have h1 := S_upper m K hK p i j (fun h => hi h.symm) (fun h => hj h.symm) hij
    have h2 := mul_shift hN hk
    have hi1 := hK1 i hi; have hj1 := hK1 j hj; have hi2 := hmin i; have hj2 := hmin j
    by_cases hsw : m p = e / 2
    · -- the switch: every margin equals `e / 2`
      have all : ∀ t, m t = e / 2 := fun t => by have := hK t; have := hmin t; omega
      have hKe : K = e / 2 := by have := hK p; omega
      have hnn : ¬ Near C w := fun h => by have := hnr h; have := all i; have := all j; omega
      have live : ∀ x, C x → errOf f x ≤ e → Within2 x w ∧ S b + 2 * (e / 2) ≤ errOf f x := by
        intro x hx hxe
        refine ⟨Classical.byContradiction fun h => ?_, ?_⟩
        · obtain ⟨i, j, k, a1, a2, a3, a4, a5, a6⟩ := three_of_not_two x w p h
          have := err_three H x i j k a1 a2 a3 a4 a5 a6
          have := all i; have := all j; have := all k; omega
        · obtain ⟨i, j, a1, a2, a3⟩ := two_of_not_one x w p (fun h => hnn ⟨x, hx, h⟩)
          have := err_two H x i j a1 a2 a3
          have := all i; have := all j; omega
      have ai := all i; have aj := all j; have ap := all p
      subst hKe
      by_cases hc : e % 2 = 1 ∧ S b = 0
      · have h3 := (hOdd hc.1).1
        refine win_mono (win_scan (List.finRange N) _ fun x y hx hy hne h h' => ?_) (by rw [List.length_finRange]; omega)
        have := (live x hx h).2; have := (live y hy h').2
        have := diff_scan hC p hx hy hne; omega
      · obtain ⟨l, hl, hl'⟩ := hC.closing w hnn
        refine win_mono (win_scan l _ fun x y hx hy hne h h' => ?_) (d := l.length) ?_
        · have a1 := live x hx h; have a2 := live y hy h'
          have := diff_pos (hl' x y hx hy a1.1 a2.1 hne); omega
        · rcases Nat.mod_two_eq_zero_or_one e with h0 | h0
          · have := hEven h0; omega
          · have := (hOdd h0).2; omega
    · refine win_ask p fun a => ?_
      have hrep : (fun x => errOf f x + miss x p a) = errOf (reply f p a) := funext fun x => (errOf_reply f p a x).symm
      rw [hrep]
      obtain ⟨w', m', b', H', st⟩ := step f w m b H p a
      have mp : S b + m p ≤ S b' + m' p := by rcases st.sums with h | h <;> omega
      have bb : S b ≤ S b' := by rcases st.sums with h | h <;> omega
      have q1 : ∀ t, S b + m p ≤ S b' + m' t := fun t => by
        by_cases ht : t = p
        · rw [ht]; exact mp
        · rw [st.other_m t ht]; have := hmin t; omega
      have q2 : ∀ s t, s ≠ t → (S b + m p) + K ≤ S b' + m' s + m' t + 1 := fun s t hst => by
        by_cases ht : t = p
        · have hs : s ≠ p := fun h => hst (h.trans ht.symm)
          rw [ht, st.other_m s hs]; have := hK1 s hs; omega
        · rw [st.other_m t ht]; have := hK1 t ht; have := q1 s; omega
      obtain ⟨p', hp'⟩ := exists_min m' p
      by_cases s1 : Near C w' ∧ ∀ i j k, i ≠ j → i ≠ k → j ≠ k → e < S b' + m' i + m' j + m' k
      · have hs : S b + m p + m i + m j ≤ e := by
          by_cases hw : w' = w
          · exact hnr (hw ▸ s1.1)
          · rcases st.sums with h | h
            · have := h.2.2.2.resolve_left hw; omega
            · exact absurd h.2.1 hw
        have h3 := hNear K hk (by omega)
        exact win_mono (finish_near hC H' s1.1 s1.2 (S b + m p) K q1 q2 (by omega) (by omega)) (by omega)
      · by_cases s0 : Running C e w' m' b' p'
        · -- continue, with a new level if all margins were equal
          have hKp' := hK p
          have level : ∃ K', (∀ t, m' t ≤ K') ∧ (∀ t, t ≠ p' → K' ≤ m' t + 1) ∧ K' ≤ S b' + m' p' + 1 ∧ K' ≤ e / 2 := by
            by_cases hall : m p = K
            · refine ⟨K + 1, fun t => ?_, fun t ht => ?_, ?_, by omega⟩
              · by_cases h : t = p
                · rw [h]; rcases st.sums with h | h <;> omega
                · rw [st.other_m t h]; have := hK t; omega
              · by_cases h : t = p
                · have h4 : p' ≠ p := fun h' => ht (h.trans h'.symm)
                  have h5 := hp' t; rw [st.other_m p' h4] at h5; have := hmin p'; omega
                · rw [st.other_m t h]; have := hmin t; omega
              · have := q1 p'; omega
            · refine ⟨K, fun t => ?_, fun t ht => ?_, ?_, hk⟩
              · by_cases h : t = p
                · rw [h]; rcases st.sums with h | h <;> omega
                · rw [st.other_m t h]; exact hK t
              · by_cases h : t = p
                · have h4 : p' ≠ p := fun h' => ht (h.trans h'.symm)
                  have h5 := hp' t; rw [st.other_m p' h4] at h5; have := hK1 p' h4; omega
                · rw [st.other_m t h]; exact hK1 t h
              · have := q1 p'; omega
          obtain ⟨K', l1, l2, l3, l4⟩ := level
          exact ih _ w' m' b' K' p' (T + 1) H' l1 l2 l3 hp' (by rcases st.sums with h | h <;> omega) (by omega) l4 s0
        · -- S2
          have far : ∀ i j, i ≠ p' → j ≠ p' → i ≠ j → Near C w' → S b' + m' p' + m' i + m' j ≤ e → False :=
            fun i j hi hj hij hn hs => s0 ⟨i, j, hi, hj, hij, by omega, fun _ => hs⟩
          have hn' : ¬ Near C w' := fun hn => s1 ⟨hn, fun i j k a1 a2 a3 => Nat.lt_of_not_le fun hs => by
            have := hp' i; have := hp' j; have := hp' k
            by_cases c1 : i = p'
            · subst c1; exact far j k (fun h => a1 h.symm) (fun h => a2 h.symm) a3 hn (by omega)
            · by_cases c2 : j = p'
              · subst c2; exact far i k a1 (fun h => a3 h.symm) a2 hn (by omega)
              · exact far i j c1 c2 a1 hn (by omega)⟩
          have h3 : ∀ i j, i ≠ p' → j ≠ p' → i ≠ j → e < S b' + m' i + m' j := fun i j hi hj hij =>
            Nat.lt_of_not_le fun hs => s0 ⟨i, j, hi, hj, hij, hs, fun hn => absurd hn hn'⟩
          exact win_mono (finish_far hC H' hn' p' h3 (S b + m p) K q2) (by omega)

/-- **Upper bound.** For `e = 2` and `e ≥ 4` (equivalently `e < 3 * (e / 2)`), `D` coordinate reads identify a codeword
in spite of `e` changing wrong replies as soon as `D` dominates the four explicit terms. -/
theorem switch_upper_bound {Lam tau : Nat} (hC : Code C Lam tau) (hN : 6 ≤ N) (w₀ : Word N A) (he : e < 3 * (e / 2)) (D : Nat)
    (hEven : e % 2 = 0 → N * (e / 2) + tau ≤ D)
    (hOdd : e % 2 = 1 → N * (e / 2) + N ≤ D ∧ N * (e / 2) + 2 + tau ≤ D)
    (hFar : N * (e / 2) + 3 * e + 5 ≤ D + 6 * (e / 2))
    (hNear : ∀ K, K ≤ e / 2 → 3 * K ≤ e + 3 → N * K + 2 * e + 2 + Lam * (e + 3 - 2 * K) ≤ D + 3 * K) :
    ∃ t : Tree (Fin N) A, Bounded t D ∧ Identifies C miss e t (fun _ => 0) := by
  have z : S (fun _ : Fin N => 0) = 0 := by rw [S_const]; rfl
  have hz : errOf (fun (_ : Fin N) (_ : A) => 0) = fun _ => 0 := funext fun _ => z
  have := run hC hN he D hEven hOdd hFar hNear D (fun _ _ => 0) w₀ (fun _ => 0) (fun _ => 0) 0 ⟨0, by omega⟩ 0
    (fun i a => by simp) (fun _ => Nat.le_refl _) (fun _ _ => by omega) (by omega) (fun _ => Nat.le_refl _) (by omega) (by omega) (by omega)
    ⟨⟨1, by omega⟩, ⟨2, by omega⟩, by simp, by simp, by simp, by simp only; omega, fun _ => by simp only; omega⟩
  rw [hz] at this
  exact this

/-- The parameters of the 24-frame cube code: `N = 24`, `Lam = 2`, `tau = 17`. -/
theorem cube_parameters (C : Word 24 A → Prop) (hC : Code C 2 17) (w₀ : Word 24 A) (e : Nat) (he : e = 2 ∨ 4 ≤ e) :
    ∃ t : Tree (Fin 24) A, Bounded t (12 * (e + 1) + 5 * ((e + 1) % 2)) ∧ Identifies C miss e t (fun _ => 0) := by
  refine switch_upper_bound hC (by omega) w₀ (by omega) _ ?_ ?_ ?_ ?_ <;> (intros; omega)

/-- The parameters of a colour graph with `n` edges, `v` vertices, maximum degree `M`, all degrees at least 4:
`N = 2 n`, `Lam = M - 2`, `tau = 2 n - v - 1`. The two hypotheses on `n` follow from the degree sum. -/
theorem graph_parameters (n v M : Nat) (h4 : 4 ≤ M) (hv : M + 1 ≤ v) (hn : M + 4 * (v - 1) ≤ 2 * n)
    (C : Word (2 * n) A → Prop) (hC : Code C (M - 2) (2 * n - v - 1)) (w₀ : Word (2 * n) A) (e : Nat) (he : e = 2 ∨ 4 ≤ e) :
    ∃ t : Tree (Fin (2 * n)) A, Bounded t (n * (e + 1) + (n - v - 1) * ((e + 1) % 2)) ∧ Identifies C miss e t (fun _ => 0) := by
  have h5 : 5 * M ≤ 2 * n := by omega
  have hmod : (e + 1) % 2 = 1 ∧ e = 2 * (e / 2) ∨ (e + 1) % 2 = 0 ∧ e = 2 * (e / 2) + 1 := by omega
  -- all products are written with `k = e / 2`
  have hk : ∀ k, 2 * n * k = 2 * (n * k) := fun k => Nat.mul_assoc 2 n k
  have main : n * (e + 1) + (n - v - 1) * ((e + 1) % 2) = 2 * (n * (e / 2)) + n + (if e % 2 = 0 then n - v - 1 else n) := by
    rcases hmod with ⟨h, h'⟩ | ⟨h, h'⟩
    · have : n * (e + 1) = 2 * (n * (e / 2)) + n := by
        have : e + 1 = 2 * (e / 2) + 1 := by omega
        rw [this, Nat.mul_add, Nat.mul_left_comm]; omega
      have h0 : e % 2 = 0 := by omega
      rw [this, h]; simp [h0]
    · have : n * (e + 1) = 2 * (n * (e / 2)) + n + n := by
        have : e + 1 = 2 * (e / 2) + 2 := by omega
        rw [this, Nat.mul_add, Nat.mul_left_comm]; omega
      have h0 : ¬ e % 2 = 0 := by omega
      rw [this, h]; simp [h0]
  refine switch_upper_bound hC (by omega) w₀ (by omega) _ ?_ ?_ ?_ ?_
  · intro h; rw [main, hk]; simp only [h, ite_true]; omega
  · intro h
    have h0 : ¬ e % 2 = 0 := by omega
    rw [main, hk]; simp only [h0, ite_false]; omega
  · rw [main, hk]; split <;> omega
  · intro K hK1 hK2
    rw [main, hk]
    have hr : 3 ≤ e + 3 - 2 * K := by omega
    by_cases h3 : e + 3 - 2 * K = 3
    · -- `e = 2 K`, hence `e` is 2, 4 or 6
      have h0 : e % 2 = 0 := by omega
      have : e / 2 = K := by omega
      rw [h3, this]; simp only [h0, ite_true]; omega
    · obtain ⟨s, hs⟩ : ∃ s, e + 3 - 2 * K = s + 4 := ⟨e + 3 - 2 * K - 4, by omega⟩
      have a1 := Nat.mul_le_mul_right (s + 2) h5
      have a2 := Nat.mul_le_mul_right s h4
      have a3 : (M - 2) * (s + 4) + 2 * (s + 4) = M * (s + 4) := by rw [← Nat.add_mul]; congr 1; omega
      have a4 : n * (e + 1) = 2 * (n * K) + n * (s + 2) := by
        have : e + 1 = 2 * K + (s + 2) := by omega
        rw [this, Nat.mul_add, Nat.mul_left_comm]
      rw [← main, hs, a4]
      simp only [Nat.mul_add, Nat.mul_assoc] at a1 a2 a3 ⊢
      omega

end SwitchPolicy

#print axioms SwitchPolicy.switch_upper_bound
#print axioms SwitchPolicy.cube_parameters
#print axioms SwitchPolicy.graph_parameters
