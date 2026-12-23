import PhantomLowerBound
import CubeCode

/-
  The exact worst-case number of frames for every error budget `e ≥ 1`:
  the cases `e = 1` and `e = 3`, and the final theorem.
-/

namespace CubeOptimum
open Strategy CubeModel SwitchPolicy CubeCode

variable {A : Type} [DecidableEq A] {C : Word 24 A → Prop} {tau : Nat}

/-! ### One scan, and one error -/

/-- Number of coordinates at which `x` and `w` differ. -/
def far (w x : Word 24 A) : Nat := S fun i => miss x i (w i)

theorem far_one {w x : Word 24 A} (i : Fin 24) (h : x i ≠ w i) : 1 ≤ far w x := by
  have := S_one (fun i => miss x i (w i)) i
  simp only [miss, h, ite_false] at this; exact this
theorem far_two {w x : Word 24 A} (i j : Fin 24) (hij : i ≠ j) (hi : x i ≠ w i) (hj : x j ≠ w j) : 2 ≤ far w x := by
  have := S_two (fun i => miss x i (w i)) i j hij
  simp only [miss, hi, hj, ite_false] at this; exact this
theorem far_three {w x : Word 24 A} (i j k : Fin 24) (hij : i ≠ j) (hik : i ≠ k) (hjk : j ≠ k) (hi : x i ≠ w i) (hj : x j ≠ w j) (hk : x k ≠ w k) :
    3 ≤ far w x := by
  have := S_three (fun i => miss x i (w i)) i j k hij hik hjk
  simp only [miss, hi, hj, hk, ite_false] at this; exact this
theorem far_four {w x : Word 24 A} (l i j k : Fin 24) (hli : l ≠ i) (hlj : l ≠ j) (hlk : l ≠ k) (hij : i ≠ j) (hik : i ≠ k) (hjk : j ≠ k)
    (hl : x l ≠ w l) (hi : x i ≠ w i) (hj : x j ≠ w j) (hk : x k ≠ w k) : 4 ≤ far w x := by
  have h1 : S (upd (fun i => miss x i (w i)) l 0) + miss x l (w l) = S (fun i => miss x i (w i)) + 0 := S_upd (fun i => miss x i (w i)) l 0
  have h2 := S_three (upd (fun i => miss x i (w i)) l 0) i j k hij hik hjk
  have e1 : upd (fun i => miss x i (w i)) l 0 i = 1 := by unfold upd; rw [ite_eq_right (fun h => hli h.symm)]; simp [miss, hi]
  have e2 : upd (fun i => miss x i (w i)) l 0 j = 1 := by unfold upd; rw [ite_eq_right (fun h => hlj h.symm)]; simp [miss, hj]
  have e3 : upd (fun i => miss x i (w i)) l 0 k = 1 := by unfold upd; rw [ite_eq_right (fun h => hlk h.symm)]; simp [miss, hk]
  have e4 : miss x l (w l) = 1 := by simp [miss, hl]
  unfold far; omega

theorem total_congr {g h : Fin 24 → Nat} (l : List (Fin 24)) (H : ∀ k ∈ l, g k = h k) : total l g = total l h := by
  induction l with
  | nil => rfl
  | cons a l ih =>
    have h1 := ih fun k hk => H k (List.mem_cons_of_mem _ hk)
    simp only [total, List.foldr_cons] at h1 ⊢
    rw [h1, H a List.mem_cons_self]

/-- Read a list once; the replies are recorded in a word. -/
theorem win_read {e d : Nat} : ∀ (l : List (Fin 24)) (err : Word 24 A → Nat), l.Nodup → (w₀ : Word 24 A) →
    (∀ w : Word 24 A, Win C e (fun x => err x + total l (fun i => miss x i (w i))) d) → Win C e err (l.length + d) := by
  intro l
  induction l with
  | nil => intro err _ w₀ h; have := h w₀; simpa [total] using this
  | cons i l ih =>
    intro err hn w₀ h
    rw [List.nodup_cons] at hn
    have : (i :: l).length + d = (l.length + d) + 1 := by simp only [List.length_cons]; omega
    rw [this]
    refine win_ask i fun a => ih _ hn.2 w₀ fun w => ?_
    have h1 := h (fun k => if k = i then a else w k)
    have e1 : ∀ x : Word 24 A, total l (fun k => miss x k (if k = i then a else w k)) = total l (fun k => miss x k (w k)) := fun x =>
      total_congr l fun k hk => by simp only [ite_eq_right (fun h : k = i => hn.1 (h ▸ hk))]
    have e2 : (fun x => err x + total (i :: l) (fun k => miss x k (if k = i then a else w k))) = fun x => err x + miss x i a + total l (fun k => miss x k (w k)) := by
      funext x
      have h2 : total (i :: l) (fun k => miss x k (if k = i then a else w k)) = miss x i a + total l (fun k => miss x k (if k = i then a else w k)) := by
        simp only [total, List.foldr_cons, ite_eq_left]
      rw [h2, e1 x]; omega
    rw [e2] at h1; exact h1

theorem win_first_scan {e d : Nat} (w₀ : Word 24 A) (h : ∀ w : Word 24 A, Win C e (far w) d) : Win C e (fun _ => 0) (24 + d) := by
  have := win_read (C := C) (e := e) (d := d) (List.finRange 24) (fun _ => 0) (List.nodup_finRange 24) w₀ fun w => by
    have h1 : (fun x : Word 24 A => 0 + total (List.finRange 24) (fun i => miss x i (w i))) = far w := by funext x; rw [Nat.zero_add]; rfl
    rw [h1]; exact h w
  rwa [List.length_finRange] at this

theorem one_error (hC : Code C 2 tau) : Win C 1 (fun _ => 0) 24 := by
  have := win_scan (C := C) (e := 1) (List.finRange 24) (fun _ => 0) fun x y hx hy hne _ _ => by
    have := diff_scan hC 0 hx hy hne; omega
  rwa [List.length_finRange] at this

/-! ### Three errors -/

/-- As `win_duel`, one read cheaper. -/
theorem win_duel' {e : Nat} : ∀ (n : Nat) (err : Word 24 A → Nat) (L : List (Word 24 A)),
    (∀ x, C x → err x ≤ e → x ∈ L) → slack e err L ≤ n + 1 → Win C e err n := by
  intro n
  induction n with
  | zero =>
    intro err L hL hs
    refine win_stop fun x y hx hy h1 h2 => Classical.byContradiction fun hne => ?_
    -- two live codewords have slack at least two
    classical
    have a1 := slack_lt (e := e) (err := err) (err' := fun z => if z = x then err z + 1 else err z)
      (fun z => by by_cases h : z = x <;> simp [h]) L x (hL x hx h1) (by simp) h1
    have a2 := slack_lt (e := e) (err := fun z => if z = x then err z + 1 else err z) (err' := fun z => err z + 1)
      (fun z => by by_cases h : z = x <;> simp [h]) L y (hL y hy h2)
      (by show (if y = x then err y + 1 else err y) < err y + 1; split; exact absurd ‹y = x› (fun h => hne h.symm); omega)
      (by show (if y = x then err y + 1 else err y) ≤ e; split; exact absurd ‹y = x› (fun h => hne h.symm); exact h2)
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

/-- Read a list while the replies follow `w`. -/
theorem win_follow {e d : Nat} (w : Word 24 A) : ∀ (l : List (Fin 24)) (err : Word 24 A → Nat),
    (∀ err' : Word 24 A → Nat, (∀ x, err x ≤ err' x) → (∀ x, ∀ i ∈ l, x i ≠ w i → err x + 1 ≤ err' x) → Win C e err' d) →
    (∀ err' : Word 24 A → Nat, (∀ x, err x ≤ err' x) → ∀ i ∈ l, ∀ a, a ≠ w i → Win C e (fun x => err' x + miss x i a) d) →
    Win C e err (l.length + d) := by
  intro l
  induction l with
  | nil => intro err h1 _; exact win_mono (h1 err (fun _ => Nat.le_refl _) (fun _ i hi => by cases hi)) (by omega)
  | cons i l ih =>
    intro err h1 h2
    have : (i :: l).length + d = (l.length + d) + 1 := by simp only [List.length_cons]; omega
    rw [this]
    refine win_ask i fun a => ?_
    by_cases ha : a = w i
    · refine ih _ (fun err' h3 h4 => h1 err' (fun x => by have := h3 x; omega) fun x k hk hx => ?_)
        (fun err' h3 k hk b hb => h2 err' (fun x => by have := h3 x; omega) k (List.mem_cons_of_mem _ hk) b hb)
      rcases List.mem_cons.mp hk with h | h
      · subst h
        have h5 := h3 x
        have h6 : miss x k a = 1 := by unfold miss; rw [ha]; simp [hx]
        omega
      · have := h4 x k h hx; omega
    · exact win_mono (h2 err (fun _ => Nat.le_refl _) i List.mem_cons_self a ha) (by omega)

theorem within3 {w x : Word 24 A} (h : far w x ≤ 3) (i : Fin 24) (hi : x i ≠ w i) : ∃ p q, ∀ k, k ≠ i → k ≠ p → k ≠ q → x k = w k := by
  by_cases h2 : ∃ p, p ≠ i ∧ x p ≠ w p
  · obtain ⟨p, hp, hp'⟩ := h2
    by_cases h3 : ∃ q, q ≠ i ∧ q ≠ p ∧ x q ≠ w q
    · obtain ⟨q, hq, hq', hq''⟩ := h3
      refine ⟨p, q, fun k h1 h2 h3 => Classical.byContradiction fun h4 => ?_⟩
      have := far_four k i p q h1 h2 h3 (fun h => hp h.symm) (fun h => hq h.symm) (fun h => hq' h.symm) h4 hi hp' hq''
      omega
    · exact ⟨p, p, fun k h1 h2 _ => Classical.byContradiction fun h4 => h3 ⟨k, h1, h2, h4⟩⟩
  · exact ⟨i, i, fun k h1 _ _ => Classical.byContradiction fun h4 => h2 ⟨k, h1, h4⟩⟩

theorem far_code (hC : Code C 2 tau) {x y : Word 24 A} (hx : C x) (hy : C y) (hne : x ≠ y) : 3 ≤ far y x := by
  obtain ⟨i, j, k, a1, a2, a3, a4, a5, a6⟩ := three_of_not_two x y 0 (fun h => hne (hC.dist3 x y hx hy h))
  exact far_three i j k a1 a2 a3 a4 a5 a6

/-- Codewords that differ in at most three coordinates, all among the first four, are equal. -/
def FirstRows (C : Word 24 A → Prop) : Prop :=
  ∀ x y, C x → C y → (∃ i j k, ∀ t, t ≠ i → t ≠ j → t ≠ k → x t = y t) → (∀ t : Fin 24, 4 ≤ t.val → x t = y t) → x = y

theorem diff_eq_S (P : Fin 24 → Bool) (x y : Word 24 A) :
    diff ((List.finRange 24).filter P) x y = S fun i => if P i = true ∧ x i ≠ y i then 1 else 0 := by
  unfold S diff
  generalize List.finRange 24 = l
  induction l with
  | nil => simp [total]
  | cons a l ih =>
    simp only [total, List.foldr_cons] at ih ⊢
    rw [← ih, List.filter_cons]
    by_cases h : P a = true
    · by_cases h' : x a = y a <;> simp [h, h'] <;> omega
    · simp [h]

/-- After the first scan, 24 further reads suffice for three errors. -/
theorem second_stage (hC : Code C 2 tau) (hF : FirstRows C) (w : Word 24 A) : Win C 3 (far w) 24 := by
  by_cases hn : Near C w
  case neg =>
    -- no codeword within distance 1: a second scan
    refine win_mono (win_scan (List.finRange 24) (far w) fun x y hx hy hne _ _ => ?_) (by rw [List.length_finRange]; omega)
    have two : ∀ x, C x → 2 ≤ far w x := fun x hx => by
      obtain ⟨i, j, h1, h2, h3⟩ := two_of_not_one x w 0 (fun h => hn ⟨x, hx, h⟩)
      exact far_two i j h1 h2 h3
    have := two x hx; have := two y hy; have := diff_scan hC 0 hx hy hne; omega
  obtain ⟨u, hu, j, hj⟩ := hn
  by_cases huj : u j = w j
  · -- the scan is a codeword
    have huw : u = w := funext fun k => by
      by_cases hk : k = j
      · rw [hk]; exact huj
      · exact hj k hk
    subst huw
    have hl : ((List.finRange 24).filter fun t => decide (4 ≤ t.val)).length = 20 := by decide +kernel
    have := win_follow (C := C) (e := 3) (d := 4) u ((List.finRange 24).filter fun t => decide (4 ≤ t.val)) (far u) ?_ ?_
    · rwa [hl] at this
    · intro err' h1 h2
      refine win_stop fun x y hx hy hx3 hy3 => ?_
      have key : ∀ x, C x → err' x ≤ 3 → x = u := fun x hx hx3 => Classical.byContradiction fun hne => by
        have h3 := far_code hC hx hu hne
        have h4 := h1 x
        obtain ⟨i, _, _, _, _, _, hi, _, _⟩ := three_of_not_two x u 0 (fun h => hne (hC.dist3 x u hx hu h))
        obtain ⟨p, q, h5⟩ := within3 (by omega) i hi
        refine hne (hF x u hx hu ⟨i, p, q, h5⟩ fun t ht => Classical.byContradiction fun h6 => ?_)
        have := h2 x t (List.mem_filter.mpr ⟨List.mem_finRange t, by simpa using ht⟩) h6
        omega
      rw [key x hx hx3, key y hy hy3]
    · intro err' h1 i _ a ha
      obtain ⟨L, hL, hL1, hL2⟩ := hC.rivals (fun k => if k = i then a else u k) u i hu (by simp; exact fun h => ha h.symm) (fun k hk => by simp [hk])
      refine win_duel' 4 _ (u :: L) (fun x hx hx3 => ?_) ?_
      · by_cases hxu : x = u
        · rw [hxu]; exact List.mem_cons_self
        · refine List.mem_cons_of_mem _ (hL2 x hx ?_ hxu)
          have h3 := far_code hC hx hu hxu
          have h4 := h1 x
          have h5 : x i = a := Classical.byContradiction fun h => by
            have : miss x i a = 1 := by simp [miss, h]
            omega
          obtain ⟨p, q, h6⟩ := within3 (w := u) (x := x) (by omega) i (by rw [h5]; exact ha)
          refine ⟨p, q, fun k k1 k2 => ?_⟩
          by_cases hk : k = i
          · simp [hk, h5]
          · simp only [hk, ite_false]; exact h6 k hk k1 k2
      · have hb := slack_bound (e := 3) (fun x => err' x + miss x i a) 1 L fun y hy => by
          have := far_code hC (hL1 y hy).1 hu (hL1 y hy).2.1
          have := h1 y; omega
        have hu1 : miss u i a = 1 := by simp [miss]; exact fun h => ha h.symm
        simp only [slack, List.foldr_cons] at hb ⊢; omega
  · -- a codeword `u` differs from the scan exactly at `j`
    obtain ⟨L, hL, hL1, hL2⟩ := hC.rivals w u j hu huj hj
    have fu : 1 ≤ far w u := far_one j huj
    -- rivals at distance 2 agree with the scan at `j`
    have Lj : ∀ y ∈ L, y j = w j := fun y hy => Classical.byContradiction fun h => by
      obtain ⟨h1, h2, p, q, h3⟩ := hL1 y hy
      have hjj : j = p ∨ j = q := Classical.byContradiction fun h' => by simp only [not_or] at h'; exact h (h3 j h'.1 h'.2)
      refine h2 (hC.dist3 y u h1 hu ⟨p, q, fun k k1 k2 => ?_⟩)
      have : k ≠ j := fun g => by rcases hjj with g' | g'
                                  · exact k1 (g.trans g')
                                  · exact k2 (g.trans g')
      rw [h3 k k1 k2, hj k this]
    have L2 : ∀ y ∈ L, 2 ≤ far w y := fun y hy => by
      obtain ⟨h1, h2, _⟩ := hL1 y hy
      obtain ⟨p, q, a1, a2, a3⟩ := two_of_not_one y w 0 (fun ⟨i, hi⟩ => h2 (hC.dist3 y u h1 hu ⟨i, j, fun k h h' => (hi k h).trans (hj k h').symm⟩))
      exact far_two p q a1 a2 a3
    have L3 : ∀ z, C z → z ≠ u → z ∉ L → 3 ≤ far w z := fun z hz h1 h2 => by
      obtain ⟨p, q, r, a1, a2, a3, a4, a5, a6⟩ := three_of_not_two z w 0 (fun h => h2 (hL2 z hz h h1))
      exact far_three p q r a1 a2 a3 a4 a5 a6
    refine win_ask (d := 23) j fun a => ?_
    by_cases ha : a = w j
    case neg =>
      -- a deviating reply at `j`
      by_cases hua : u j = a
      · refine win_mono (win_duel _ _ (u :: L) (fun x hx hx3 => ?_) (Nat.le_refl _)) ?_
        · by_cases hxu : x = u
          · rw [hxu]; exact List.mem_cons_self
          · by_cases hxL : x ∈ L
            · exact List.mem_cons_of_mem _ hxL
            · exfalso
              have h3 := L3 x hx hxu hxL
              have h5 : x j = a := Classical.byContradiction fun h => by
                have : miss x j a = 1 := by simp [miss, h]
                omega
              obtain ⟨p, q, h6⟩ := within3 (w := w) (x := x) (by omega) j (by rw [h5]; exact ha)
              refine hxu (hC.dist3 x u hx hu ⟨p, q, fun k k1 k2 => ?_⟩)
              by_cases hk : k = j
              · rw [hk, h5, hua]
              · rw [h6 k hk k1 k2, hj k hk]
        · have hb := slack_bound (e := 3) (fun x => far w x + miss x j a) 2 L fun y hy => by have := L2 y hy; omega
          simp only [slack, List.foldr_cons] at hb ⊢; omega
      · obtain ⟨L', hL', hL1', hL2'⟩ := hC.rivals (fun k => if k = j then a else w k) u j hu (by simpa using hua) (fun k hk => by simp [hk]; exact hj k hk)
        refine win_mono (win_duel _ _ (u :: (L ++ L')) (fun x hx hx3 => ?_) (Nat.le_refl _)) ?_
        · by_cases hxu : x = u
          · rw [hxu]; exact List.mem_cons_self
          · by_cases hxL : x ∈ L
            · exact List.mem_cons_of_mem _ (List.mem_append_left _ hxL)
            · refine List.mem_cons_of_mem _ (List.mem_append_right _ (hL2' x hx ?_ hxu))
              have h3 := L3 x hx hxu hxL
              have h5 : x j = a := Classical.byContradiction fun h => by
                have : miss x j a = 1 := by simp [miss, h]
                omega
              obtain ⟨p, q, h6⟩ := within3 (w := w) (x := x) (by omega) j (by rw [h5]; exact ha)
              refine ⟨p, q, fun k k1 k2 => ?_⟩
              by_cases hk : k = j
              · simp [hk, h5]
              · simp only [hk, ite_false]; exact h6 k hk k1 k2
        · have hb := slack_bound (e := 3) (fun x => far w x + miss x j a) 4 (L ++ L') fun y _ => by omega
          rw [List.length_append] at hb
          simp only [slack, List.foldr_cons] at hb ⊢; omega
    -- first reply `w j`: read `j` again
    subst ha
    have mu : miss u j (w j) = 1 := by simp [miss, huj]
    refine win_ask (d := 22) j fun b => ?_
    by_cases hb : b = w j
    case neg =>
      refine win_mono (win_duel _ _ (u :: L) (fun x hx hx3 => ?_) (Nat.le_refl _)) ?_
      · by_cases hxu : x = u
        · rw [hxu]; exact List.mem_cons_self
        · by_cases hxL : x ∈ L
          · exact List.mem_cons_of_mem _ hxL
          · exfalso
            have h3 := L3 x hx hxu hxL
            by_cases h5 : x j = w j
            · have : miss x j b = 1 := by simp [miss, h5]; exact fun h => hb h.symm
              omega
            · have : miss x j (w j) = 1 := by simp [miss, h5]
              omega
      · have hb := slack_bound (e := 3) (fun x => far w x + miss x j (w j) + miss x j b) 2 L fun y hy => by have := L2 y hy; omega
        simp only [slack, List.foldr_cons] at hb ⊢; omega
    subst hb
    -- both replies `w j`: `u` has no error left; scan the other coordinates except one
    have free : ∃ i, i ≠ j ∧ ∀ y ∈ L, y i = w i := by
      have sup : ∃ M : List (Fin 24), M.length ≤ 2 * L.length ∧ ∀ y ∈ L, ∀ k, k ∉ M → y k = w k := by
        have hL1'' : ∀ y ∈ L, Within2 y w := fun y hy => (hL1 y hy).2.2
        clear hL hL1 hL2 Lj L2 L3
        induction L with
        | nil => exact ⟨[], by simp, fun y hy => by cases hy⟩
        | cons y L ih =>
          obtain ⟨M, h1, h2⟩ := ih fun y hy => hL1'' y (List.mem_cons_of_mem _ hy)
          obtain ⟨p, q, h3⟩ := hL1'' y List.mem_cons_self
          refine ⟨p :: q :: M, by simp only [List.length_cons]; omega, fun z hz k hk => ?_⟩
          simp only [List.mem_cons, not_or] at hk
          rcases List.mem_cons.mp hz with h | h
          · rw [h]; exact h3 k hk.1 hk.2.1
          · exact h2 z h k hk.2.2
      obtain ⟨M, h1, h2⟩ := sup
      have : ∃ i, i ∉ j :: M := Classical.byContradiction fun h => by
        have := List.Nodup.length_le_of_subset (List.nodup_finRange 24) (l₂ := j :: M) fun i _ => Classical.byContradiction fun h' => h ⟨i, h'⟩
        rw [List.length_finRange] at this; simp only [List.length_cons] at this; omega
      obtain ⟨i, hi⟩ := this
      simp only [List.mem_cons, not_or] at hi
      exact ⟨i, hi.1, fun y hy => h2 y hy i hi.2⟩
    obtain ⟨i, hij, hi⟩ := free
    have hlen : ((List.finRange 24).filter fun t => decide (t ≠ j ∧ t ≠ i)).length ≤ 22 := by
      have hn : ((List.finRange 24).filter (fun t => decide (t ≠ j ∧ t ≠ i)) ++ [j, i]).Nodup :=
        List.nodup_append.mpr ⟨(List.nodup_finRange 24).filter _, by simp; exact fun h => hij h.symm, fun a ha b hb hab => by
          have := (List.mem_filter.mp ha).2
          simp only [decide_eq_true_eq] at this
          simp only [List.mem_cons, List.not_mem_nil, or_false] at hb
          rcases hb with h | h
          · exact this.1 (hab.trans h)
          · exact this.2 (hab.trans h)⟩
      have := List.Nodup.length_le_of_subset hn (l₂ := List.finRange 24) (fun a _ => List.mem_finRange a)
      rw [List.length_append, List.length_finRange] at this
      simp only [List.length_cons, List.length_nil] at this; omega
    refine win_mono (win_scan _ _ fun x y hx hy hne hx3 hy3 => ?_) hlen
    rw [diff_eq_S]
    -- every live codeword other than `u` agrees with `w` at `j`
    have atj : ∀ z, C z → z ≠ u → far w z + miss z j (w j) + miss z j (w j) ≤ 3 → z j = w j := fun z hz h1 h2 => by
      by_cases hzL : z ∈ L
      · exact Lj z hzL
      · have := L3 z hz h1 hzL
        exact Classical.byContradiction fun h => by
          have : miss z j (w j) = 1 := by simp [miss, h]
          omega
    -- lower bounds for the number of separating coordinates in the list
    have g1 : ∀ x y : Word 24 A, C x → C y → x ≠ y → 1 ≤ S fun t => if decide (t ≠ j ∧ t ≠ i) = true ∧ x t ≠ y t then 1 else 0 := fun x y hx hy hne => by
      have : ∃ k, k ≠ j ∧ k ≠ i ∧ x k ≠ y k := Classical.byContradiction fun h => hne (hC.dist3 x y hx hy
        ⟨j, i, fun k h1 h2 => Classical.byContradiction fun h3 => h ⟨k, h1, h2, h3⟩⟩)
      obtain ⟨k, h1, h2, h3⟩ := this
      have := S_one (fun t => if decide (t ≠ j ∧ t ≠ i) = true ∧ x t ≠ y t then 1 else 0) k
      simpa [h1, h2, h3] using this
    have g2 : ∀ x y : Word 24 A, C x → C y → x ≠ y → (x j = y j ∨ x i = y i) → 2 ≤ S fun t => if decide (t ≠ j ∧ t ≠ i) = true ∧ x t ≠ y t then 1 else 0 := fun x y hx hy hne hor => by
      have hex : ∃ c, ∀ k, k ≠ c → x k ≠ y k → k ≠ j ∧ k ≠ i := by
        rcases hor with h | h
        · exact ⟨i, fun k h1 h2 => ⟨fun g => h2 (g ▸ h), h1⟩⟩
        · exact ⟨j, fun k h1 h2 => ⟨h1, fun g => h2 (g ▸ h)⟩⟩
      obtain ⟨c, hc⟩ := hex
      have h0 : ∃ k, k ≠ c ∧ x k ≠ y k := Classical.byContradiction fun h => hne (hC.dist3 x y hx hy
        ⟨c, c, fun k h1 _ => Classical.byContradiction fun h3 => h ⟨k, h1, h3⟩⟩)
      obtain ⟨k, h1, h2⟩ := h0
      have h0' : ∃ l, l ≠ c ∧ l ≠ k ∧ x l ≠ y l := Classical.byContradiction fun h => hne (hC.dist3 x y hx hy
        ⟨c, k, fun l h1 h2 => Classical.byContradiction fun h3 => h ⟨l, h1, h2, h3⟩⟩)
      obtain ⟨l, h3, h4, h5⟩ := h0'
      have := S_two (fun t => if decide (t ≠ j ∧ t ≠ i) = true ∧ x t ≠ y t then 1 else 0) k l (fun h => h4 h.symm)
      have a1 := hc k h1 h2; have a2 := hc l h3 h5
      simpa [a1.1, a1.2, a2.1, a2.2, h2, h5] using this
    have g3 : ∀ x y : Word 24 A, C x → C y → x ≠ y → x j = y j → x i = y i → 3 ≤ S fun t => if decide (t ≠ j ∧ t ≠ i) = true ∧ x t ≠ y t then 1 else 0 := fun x y hx hy hne h1 h2 => by
      obtain ⟨p, q, r, a1, a2, a3, a4, a5, a6⟩ := three_of_not_two x y 0 (fun h => hne (hC.dist3 x y hx hy h))
      have key : ∀ k, x k ≠ y k → k ≠ j ∧ k ≠ i := fun k hk => ⟨fun g => hk (g ▸ h1), fun g => hk (g ▸ h2)⟩
      have := S_three (fun t => if decide (t ≠ j ∧ t ≠ i) = true ∧ x t ≠ y t then 1 else 0) p q r a1 a2 a3
      simpa [(key p a4).1, (key p a4).2, (key q a5).1, (key q a5).2, (key r a6).1, (key r a6).2, a4, a5, a6] using this
    -- `u` against another live codeword
    have withu : ∀ y, C y → y ≠ u → far w y + miss y j (w j) + miss y j (w j) ≤ 3 → ∀ s, 1 ≤ s → (y i = u i → 2 ≤ s) →
        2 * 3 + 1 ≤ (far w u + miss u j (w j) + miss u j (w j)) + (far w y + miss y j (w j) + miss y j (w j)) + s := fun y hy hyu _ s hs1 hs2 => by
      by_cases hyL : y ∈ L
      · have := L2 y hyL
        have := hs2 ((hi y hyL).trans (hj i hij).symm)
        omega
      · have := L3 y hy hyu hyL; omega
    by_cases hxu : x = u
    · subst hxu
      exact withu y hy (fun h => hne h.symm) hy3 _ (g1 _ _ hx hy hne) (fun h => g2 _ _ hx hy hne (Or.inr h.symm))
    · by_cases hyu : y = u
      · subst hyu
        have := withu x hx hxu hx3 _ (g1 _ _ hx hy hne) (fun h => g2 _ _ hx hy hne (Or.inr h))
        omega
      · have ej : x j = y j := (atj x hx hxu hx3).trans (atj y hy hyu hy3).symm
        have b1 := g1 x y hx hy hne
        have b2 := g2 x y hx hy hne (Or.inl ej)
        by_cases hxL : x ∈ L
        · have := L2 x hxL
          by_cases hyL : y ∈ L
          · have := L2 y hyL
            have := g3 x y hx hy hne ej ((hi x hxL).trans (hi y hyL).symm)
            omega
          · have := L3 y hy hyu hyL; omega
        · have := L3 x hx hxu hxL
          by_cases hyL : y ∈ L
          · have := L2 y hyL; omega
          · have := L3 y hy hyu hyL; omega

theorem three_errors (hC : Code C 2 tau) (hF : FirstRows C) (w₀ : Word 24 A) : Win C 3 (fun _ => 0) 48 :=
  win_first_scan w₀ (second_stage hC hF)

/-! ### From words back to cube states -/

theorem cube_first_rows : FirstRows CubeWords := by
  intro x' y' ⟨x, hx, ex⟩ ⟨y, hy, ey⟩ ⟨i, j, k, h⟩ h4
  subst ex; subst ey
  exact congrArg word (first_rows hx hy (agree_of_word h) h4)

/-- Every budget `e ≥ 1`: a strategy on the 24 paired frames. -/
theorem word_upper (e : Nat) (he : 1 ≤ e) : Win CubeWords e (fun _ => 0) (12 * (e + 1) + 5 * ((e + 1) % 2)) := by
  by_cases h1 : e = 1
  · subst h1; exact one_error cube_code
  · by_cases h3 : e = 3
    · subst h3; exact three_errors cube_code cube_first_rows (fun _ => (0, 0))
    · exact cube_parameters CubeWords cube_code (fun _ => (0, 0)) e (by omega)

/-- Read frame `i` as edge address `i` together with corner address `i`. -/
def pairUp : Tree (Fin 24) (Nat × Nat) → Tree Frame Reply
  | .stop => .stop
  | .ask q k => .ask (q, q) fun a => pairUp (k a)

theorem pairUp_bounded : ∀ (t : Tree (Fin 24) (Nat × Nat)) (d : Nat), Bounded t d → Bounded (pairUp t) d := by
  intro t
  induction t with
  | stop => intros; trivial
  | ask q k ih => intro d h; cases d with
    | zero => exact h
    | succ d => exact fun a => ih a d (h a)

/-- Any error count that charges at least one error for a wrong frame. -/
def Charges (cost : Cube → Frame → Reply → Nat) : Prop := ∀ s q a, frameErrors s q a ≤ cost s q a

theorem pairUp_identifies (cost : Cube → Frame → Reply → Nat) (hc : Charges cost) (e : Nat) :
    ∀ (t : Tree (Fin 24) (Nat × Nat)) (err : Word 24 (Nat × Nat) → Nat) (err' : Cube → Nat), (∀ s, err (word s) ≤ err' s) →
      Identifies CubeWords miss e t err → Identifies Legal cost e (pairUp t) err' := by
  intro t
  induction t with
  | stop =>
    intro err err' h hi x y hx hy h1 h2
    have := hi (word x) (word y) ⟨x, hx, rfl⟩ ⟨y, hy, rfl⟩ (Nat.le_trans (h x) h1) (Nat.le_trans (h y) h2)
    exact word_dist3 hx hy ⟨0, 0, fun k _ _ => congrFun this k⟩
  | ask q k ih =>
    intro err err' h hi a
    refine ih a _ _ (fun s => ?_) (hi a)
    have h1 := h s
    have h2 := hc s (q, q) a
    have h3 : miss (word s) q a = frameErrors s (q, q) a := by
      obtain ⟨a1, a2⟩ := a
      simp only [miss, frameErrors, word, Prod.mk.injEq]
    omega

theorem frame_charges : Charges frameErrors := fun _ _ _ => Nat.le_refl _
theorem sticker_charges : Charges stickerErrors := fun s q a => by
  unfold frameErrors stickerErrors
  by_cases h1 : edgeColour s q.1 = a.1 <;> by_cases h2 : cornerColour s q.2 = a.2 <;> simp [h1, h2]

/-- `d` frames suffice in the worst case to identify every reachable state in spite of `e` changing errors. -/
def Suffices (cost : Cube → Frame → Reply → Nat) (e d : Nat) : Prop :=
  ∃ t : Tree Frame Reply, Bounded t d ∧ Identifies Legal cost e t (fun _ => 0)

/-- **Main theorem.** For every `e ≥ 1`, `d` adaptively chosen frames suffice if and only if
`d ≥ 12 (e+1) + 5 ((e+1) mod 2)`, whether errors are counted per sticker or per frame. -/
theorem cube_optimum (e : Nat) (he : 1 ≤ e) (d : Nat) :
    (Suffices stickerErrors e d ↔ 12 * (e + 1) + 5 * ((e + 1) % 2) ≤ d) ∧
    (Suffices frameErrors e d ↔ 12 * (e + 1) + 5 * ((e + 1) % 2) ≤ d) := by
  have up : ∀ cost, Charges cost → 12 * (e + 1) + 5 * ((e + 1) % 2) ≤ d → Suffices cost e d := fun cost hc hd => by
    obtain ⟨t, h1, h2⟩ := win_mono (word_upper e he) hd
    exact ⟨pairUp t, pairUp_bounded t d h1, pairUp_identifies cost hc e t _ _ (fun _ => Nat.le_refl _) h2⟩
  exact ⟨⟨fun ⟨t, h1, h2⟩ => PhantomLowerBound.sticker_lower_bound e d t h1 h2, up _ sticker_charges⟩,
    ⟨fun ⟨t, h1, h2⟩ => PhantomLowerBound.frame_lower_bound e d t h1 h2, up _ frame_charges⟩⟩

end CubeOptimum

#print axioms CubeOptimum.cube_optimum
