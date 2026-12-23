/-
  Lists that enumerate 0, …, n-1, and the inversion parity `odd`: exchanging two entries flips it.
-/

namespace PermSign

/-- Parity of the number of inversions. -/
def odd : List Nat → Bool
  | [] => false
  | a :: l => (l.foldr (fun b r => xor (decide (b < a)) r) false) ^^ odd l

/-- `L` lists each of `0, …, n-1` exactly once. -/
structure IsPerm (n : Nat) (L : List Nat) : Prop where
  len : L.length = n
  nodup : L.Nodup
  lt : ∀ x ∈ L, x < n
  mem : ∀ x, x < n → x ∈ L

theorem perm_of_subset : ∀ (l₁ l₂ : List Nat), l₁.Nodup → (∀ x ∈ l₁, x ∈ l₂) → l₂.length ≤ l₁.length → l₁.Perm l₂ := by
  intro l₁
  induction l₁ with
  | nil => intro l₂ _ _ h; cases l₂ with
    | nil => exact List.Perm.refl _
    | cons a l => simp at h
  | cons a t ih =>
    intro l₂ hn hs hl
    rw [List.nodup_cons] at hn
    have ha : a ∈ l₂ := hs a List.mem_cons_self
    have h1 : t.Perm (l₂.erase a) := ih _ hn.2 (fun x hx => (List.mem_erase_of_ne (by intro h; subst h; exact hn.1 hx)).mpr (hs x (List.mem_cons_of_mem _ hx)))
      (by rw [List.length_erase_of_mem ha]; simp only [List.length_cons] at hl; omega)
    exact (h1.cons a).trans (List.perm_cons_erase ha).symm

theorem isPerm_of_contains {n : Nat} {L : List Nat} (hl : L.length = n) (h : ∀ i, i < n → i ∈ L) : IsPerm n L := by
  have p : (List.range n).Perm L := perm_of_subset _ _ List.nodup_range (fun x hx => h x (List.mem_range.mp hx)) (by simp [hl])
  exact ⟨hl, p.nodup_iff.mp List.nodup_range, fun x hx => List.mem_range.mp (p.mem_iff.mpr hx), h⟩

variable {n : Nat} {L L' : List Nat}

theorem getD_eq {d : Nat} (t : Nat) (h : t < L.length) : L.getD t d = L[t] := by simp [h]

theorem IsPerm.at_lt (h : IsPerm n L) {t : Nat} (ht : t < n) : L.getD t 0 < n := by
  rw [getD_eq t (h.len ▸ ht)]; exact h.lt _ (List.getElem_mem _)

theorem IsPerm.inj (h : IsPerm n L) {t t' : Nat} (ht : t < n) (ht' : t' < n) (he : L.getD t 0 = L.getD t' 0) : t = t' := by
  rw [getD_eq t (h.len ▸ ht), getD_eq t' (h.len ▸ ht')] at he
  exact (List.Nodup.getElem_inj h.nodup).mp he

theorem IsPerm.surj (h : IsPerm n L) {v : Nat} (hv : v < n) : ∃ t, t < n ∧ L.getD t 0 = v := by
  obtain ⟨t, ht, he⟩ := List.getElem_of_mem (h.mem v hv)
  exact ⟨t, h.len ▸ ht, by rw [getD_eq t ht]; exact he⟩

/-- Two enumerations that agree outside `r` and `s` are equal there or exchange the two entries. -/
theorem IsPerm.agree_two (h : IsPerm n L) (h' : IsPerm n L') {r s : Nat} (hr : r < n) (hs : s < n)
    (H : ∀ t, t < n → t ≠ r → t ≠ s → L.getD t 0 = L'.getD t 0) :
    (L'.getD r 0 = L.getD r 0 ∧ L'.getD s 0 = L.getD s 0) ∨ (L'.getD r 0 = L.getD s 0 ∧ L'.getD s 0 = L.getD r 0) := by
  have key : ∀ q, q < n → (q = r ∨ q = s) → L'.getD q 0 = L.getD r 0 ∨ L'.getD q 0 = L.getD s 0 := by
    intro q hq hq'
    obtain ⟨t, ht, he⟩ := h.surj (h'.at_lt hq)
    by_cases h1 : t = r
    · left; rw [← he, h1]
    · by_cases h2 : t = s
      · right; rw [← he, h2]
      · have := h'.inj hq ht (by rw [← he]; exact H t ht h1 h2)
        rcases hq' with h | h <;> omega
  by_cases hrs : r = s
  · subst hrs; rcases key r hr (Or.inl rfl) with h | h <;> exact Or.inl ⟨h, h⟩
  · rcases key r hr (Or.inl rfl) with h1 | h1 <;> rcases key s hs (Or.inr rfl) with h2 | h2
    · exact absurd (h'.inj hr hs (h1.trans h2.symm)) hrs
    · exact Or.inl ⟨h1, h2⟩
    · exact Or.inr ⟨h1, h2⟩
    · exact absurd (h'.inj hr hs (h1.trans h2.symm)) hrs

/-! ### Parity of an exchange -/

def below (a : Nat) (l : List Nat) : Bool := l.foldr (fun b r => xor (decide (b < a)) r) false
def above (a : Nat) (l : List Nat) : Bool := l.foldr (fun b r => xor (decide (a < b)) r) false

theorem below_append (a : Nat) (l l' : List Nat) : below a (l ++ l') = (below a l ^^ below a l') := by
  induction l with
  | nil => simp [below]
  | cons b l ih => simp only [below, List.cons_append, List.foldr_cons] at ih ⊢; rw [ih]; simp

/-- Inversions between two blocks. -/
def cross : List Nat → List Nat → Bool
  | [], _ => false
  | a :: l, m => below a m ^^ cross l m

theorem odd_append (l m : List Nat) : odd (l ++ m) = (odd l ^^ cross l m ^^ odd m) := by
  induction l with
  | nil => simp [odd, cross]
  | cons a l ih =>
    show (below a (l ++ m) ^^ odd (l ++ m)) = ((below a l ^^ odd l) ^^ (below a m ^^ cross l m) ^^ odd m)
    rw [below_append, ih]
    cases below a l <;> cases below a m <;> cases odd l <;> cases cross l m <;> cases odd m <;> rfl

theorem below_exchange (c a b : Nat) (m : List Nat) (t : List Nat) :
    below c (a :: m ++ b :: t) = below c (b :: m ++ a :: t) := by
  rw [below_append, below_append]
  show ((decide (a < c) ^^ below c m) ^^ (decide (b < c) ^^ below c t)) = ((decide (b < c) ^^ below c m) ^^ (decide (a < c) ^^ below c t))
  cases decide (a < c) <;> cases below c m <;> cases decide (b < c) <;> cases below c t <;> rfl

theorem cross_exchange_right (l : List Nat) (a b : Nat) (m t : List Nat) :
    cross l (a :: m ++ b :: t) = cross l (b :: m ++ a :: t) := by
  induction l with
  | nil => rfl
  | cons c l ih => simp only [cross]; rw [ih, below_exchange]

theorem cross_singleton (l : List Nat) (b : Nat) : cross l [b] = above b l := by
  induction l with
  | nil => rfl
  | cons c l ih => simp only [cross, above, below, List.foldr_cons, List.foldr_nil] at ih ⊢; rw [ih]; simp

theorem cross_cons (l : List Nat) (b : Nat) (t : List Nat) : cross l (b :: t) = (above b l ^^ cross l t) := by
  induction l with
  | nil => rfl
  | cons c l ih =>
    simp only [cross]; rw [ih]
    show ((decide (b < c) ^^ below c t) ^^ (above b l ^^ cross l t)) = ((decide (b < c) ^^ above b l) ^^ (below c t ^^ cross l t))
    cases decide (b < c) <;> cases below c t <;> cases above b l <;> cases cross l t <;> rfl

theorem below_above (a : Nat) (l : List Nat) (h : a ∉ l) : (below a l ^^ above a l) = decide (l.length % 2 = 1) := by
  induction l with
  | nil => rfl
  | cons c l ih =>
    simp only [List.mem_cons, not_or] at h
    have := ih h.2
    show ((decide (c < a) ^^ below a l) ^^ (decide (a < c) ^^ above a l)) = _
    have e1 : (decide (c < a) ^^ decide (a < c)) = true := by
      rcases Nat.lt_or_gt_of_ne h.1 with h' | h'
      · simp [h', Nat.lt_asymm h']
      · simp [h', Nat.lt_asymm h']
    have e2 : decide ((c :: l).length % 2 = 1) = !decide (l.length % 2 = 1) := by
      simp only [List.length_cons]
      rcases Nat.mod_two_eq_zero_or_one l.length with h | h
      · have : (l.length + 1) % 2 = 1 := by omega
        simp [h, this]
      · have : (l.length + 1) % 2 = 0 := by omega
        simp [h, this]
    rw [e2, ← this]
    revert e1
    cases decide (c < a) <;> cases decide (a < c) <;> cases below a l <;> cases above a l <;> simp

theorem odd_exchange (l m t : List Nat) (a b : Nat) (h : (l ++ (a :: m ++ b :: t)).Nodup) :
    odd (l ++ (b :: m ++ a :: t)) = !odd (l ++ (a :: m ++ b :: t)) := by
  have hn := (List.nodup_append.mp h).2.1
  have hab : a ≠ b := fun h' => by subst h'; simp at hn
  have ham : a ∉ m := fun h' => by simp [h'] at hn
  have hbm : b ∉ m := fun h' => by
    have := (List.nodup_append.mp (List.nodup_cons.mp hn).2).2.2 b h' b List.mem_cons_self
    exact this rfl
  rw [odd_append l (b :: m ++ a :: t), odd_append l (a :: m ++ b :: t), cross_exchange_right l b a m t]
  have core : odd (b :: m ++ a :: t) = !odd (a :: m ++ b :: t) := by
    have e : ∀ x y, odd (x :: m ++ y :: t) = ((below x m ^^ (decide (y < x) ^^ below x t)) ^^ (odd m ^^ (above y m ^^ cross m t) ^^ (below y t ^^ odd t))) := by
      intro x y
      show (below x (m ++ y :: t) ^^ odd (m ++ y :: t)) = _
      rw [below_append, odd_append, cross_cons]; rfl
    rw [e, e]
    have h1 := below_above a m ham
    have h2 := below_above b m hbm
    have h3 : (decide (b < a) ^^ decide (a < b)) = true := by
      rcases Nat.lt_or_gt_of_ne hab with h' | h'
      · simp [h', Nat.lt_asymm h']
      · simp [h', Nat.lt_asymm h']
    rw [← h2] at h1
    revert h1 h3
    generalize below a m = p1; generalize above a m = p2; generalize below b m = p3; generalize above b m = p4
    generalize decide (a < b) = p5; generalize decide (b < a) = p6; generalize below a t = p7; generalize below b t = p8
    generalize odd m = p9; generalize cross m t = p10; generalize odd t = p11
    revert p1 p2 p3 p4 p5 p6 p7 p8 p9 p10 p11; decide +kernel
  rw [core]
  cases odd l <;> cases cross l (a :: m ++ b :: t) <;> cases odd (a :: m ++ b :: t) <;> rfl

theorem split_two (L : List Nat) (r s : Nat) (hrs : r < s) (hs : s < L.length) :
    L = L.take r ++ (L.getD r 0 :: (L.drop (r+1)).take (s-r-1) ++ L.getD s 0 :: L.drop (s+1)) := by
  have hr : r < L.length := by omega
  rw [getD_eq r hr, getD_eq s hs]
  apply List.ext_getElem?
  intro i
  simp only [List.getElem?_append, List.length_take, List.cons_append, List.getElem?_cons, List.getElem?_take, List.getElem?_drop, List.length_drop]
  repeat' split
  all_goals first | rfl | omega | (congr 1; omega) | (rw [List.getElem?_eq_getElem (by omega)]; congr 1; congr 1; omega)

/-- Exchanging the entries at two positions flips the parity. -/
theorem odd_of_exchange (h : IsPerm n L) (h' : IsPerm n L') {r s : Nat} (hrs : r < s) (hs : s < n)
    (H : ∀ t, t < n → t ≠ r → t ≠ s → L.getD t 0 = L'.getD t 0)
    (h1 : L'.getD r 0 = L.getD s 0) (h2 : L'.getD s 0 = L.getD r 0) : odd L' = !odd L := by
  have hl : ∀ t, t ≠ r → t ≠ s → L[t]? = L'[t]? := by
    intro t a b
    by_cases ht : t < n
    · have := H t ht a b
      rw [getD_eq t (h.len ▸ ht), getD_eq t (h'.len ▸ ht)] at this
      rw [List.getElem?_eq_getElem (h.len ▸ ht), List.getElem?_eq_getElem (h'.len ▸ ht), this]
    · rw [List.getElem?_eq_none (by have := h.len; omega), List.getElem?_eq_none (by have := h'.len; omega)]
  have e := split_two L r s hrs (h.len ▸ hs)
  have e' := split_two L' r s hrs (h'.len ▸ hs)
  have t1 : L'.take r = L.take r := List.ext_getElem? fun i => by
    simp only [List.getElem?_take]; split
    · exact (hl i (by omega) (by omega)).symm
    · rfl
  have t2 : (L'.drop (r+1)).take (s-r-1) = (L.drop (r+1)).take (s-r-1) := List.ext_getElem? fun i => by
    simp only [List.getElem?_take, List.getElem?_drop]; split
    · exact (hl _ (by omega) (by omega)).symm
    · rfl
  have t3 : L'.drop (s+1) = L.drop (s+1) := List.ext_getElem? fun i => by
    simp only [List.getElem?_drop]; exact (hl _ (by omega) (by omega)).symm
  rw [t1, t2, t3, h1, h2] at e'
  have hn := h.nodup
  rw [e] at hn
  have := odd_exchange _ _ _ _ _ hn
  rw [← e, ← e'] at this
  exact this

end PermSign
