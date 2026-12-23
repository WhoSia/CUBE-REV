import CubeModel
import SwitchPolicy

/-
  The sticker words of reachable cube states, read as 24 frames (edge address i with corner address i),
  form a code that satisfies the hypotheses `SwitchPolicy.Code` with `Lam = 2` and `tau = 17`.
-/

namespace CubeCode
open CubeModel PermSign SwitchPolicy

def eL (s : Cube) (r : Nat) : Nat := s.ep.getD r 0
def eO (s : Cube) (r : Nat) : Nat := s.eo.getD r 0
def cL (s : Cube) (q : Nat) : Nat := s.cp.getD q 0
def cO (s : Cube) (q : Nat) : Nat := s.co.getD q 0

/-- Colour at side `k` of an edge (corner) position holding label `l` with orientation `o`. -/
def ec (l o k : Nat) : Nat := (edgeLabels.getD l []).getD ((k + o) % 2) 9
def cc (l o k : Nat) : Nat := (cornerLabels.getD l []).getD ((k + o) % 3) 9

theorem edge_at (s : Cube) (i : Fin 24) : edgeColour s i = ec (eL s (i.val / 2)) (eO s (i.val / 2)) (i.val % 2) := rfl
theorem corner_at (s : Cube) (i : Fin 24) : cornerColour s i = cc (cL s (i.val / 3)) (cO s (i.val / 3)) (i.val % 3) := rfl

/-! ### Finite facts about the labels -/

set_option synthInstance.maxSize 1024
set_option synthInstance.maxHeartbeats 400000

theorem te1 : ∀ l, l < 12 → ∀ l', l' < 12 → ∀ o, o < 2 → ∀ o', o' < 2 →
    ec l o 0 = ec l' o' 0 → ec l o 1 = ec l' o' 1 → l = l' ∧ o = o' := by decide +kernel
theorem te2 : ∀ l, l < 12 → ∀ o, o < 2 → ∀ o', o' < 2 → ∀ k, k < 2 → ec l o k = ec l o' k → o = o' := by decide +kernel
theorem tc1 : ∀ l, l < 8 → ∀ l', l' < 8 → ∀ o, o < 3 → ∀ o', o' < 3 → ∀ k, k < 3 → ∀ k', k' < 3 → k ≠ k' →
    cc l o k = cc l' o' k → cc l o k' = cc l' o' k' → l = l' ∧ o = o' := by
  have h : ∀ (l l' : Fin 8) (o o' k k' : Fin 3), k.val ≠ k'.val → cc l.val o.val k.val = cc l'.val o'.val k.val →
      cc l.val o.val k'.val = cc l'.val o'.val k'.val → l.val = l'.val ∧ o.val = o'.val := by decide +kernel
  exact fun l h1 l' h2 o h3 o' h4 k h5 k' h6 => h ⟨l, h1⟩ ⟨l', h2⟩ ⟨o, h3⟩ ⟨o', h4⟩ ⟨k, h5⟩ ⟨k', h6⟩
theorem tc2 : ∀ l, l < 8 → ∀ o, o < 3 → ∀ o', o' < 3 → ∀ k, k < 3 → cc l o k = cc l o' k → o = o' := by decide +kernel
/-- Two edge labels share at most one colour. -/
theorem ts : ∀ l, l < 12 → ∀ l', l' < 12 → l ≠ l' → ∀ o, o < 2 → ∀ o', o' < 2 → ∀ a, a < 2 → ∀ a', a' < 2 → ∀ k, k < 2 → ∀ k', k' < 2 →
    ec l o k = ec l' a k → ec l' o' k' = ec l a' k' → ec l o k = ec l' o' k' := by
  have h : ∀ (l l' : Fin 12), l.val ≠ l'.val → ∀ (o o' a a' k k' : Fin 2), ec l.val o.val k.val = ec l'.val a.val k.val →
      ec l'.val o'.val k'.val = ec l.val a'.val k'.val → ec l.val o.val k.val = ec l'.val o'.val k'.val := by decide +kernel
  exact fun l h1 l' h2 hne o h3 o' h4 a h5 a' h6 k h7 k' h8 => h ⟨l, h1⟩ ⟨l', h2⟩ hne ⟨o, h3⟩ ⟨o', h4⟩ ⟨a, h5⟩ ⟨a', h6⟩ ⟨k, h7⟩ ⟨k', h8⟩

/-! ### Valid states -/

/-- Permutations with orientations in range; parity and sign conditions are separate. -/
structure Valid (s : Cube) : Prop where
  ep : IsPerm 12 s.ep
  eol : s.eo.length = 12
  eo : ∀ r, eO s r < 2
  cp : IsPerm 8 s.cp
  col : s.co.length = 8
  co : ∀ q, cO s q < 3

def sum (L : List Nat) : Nat := L.foldr (· + ·) 0

theorem getD_lt {L : List Nat} {b : Nat} (hb : 0 < b) (h : ∀ x ∈ L, x < b) (r : Nat) : L.getD r 0 < b := by
  by_cases hr : r < L.length
  · rw [getD_eq r hr]; exact h _ (List.getElem_mem _)
  · simp [List.getD, List.getElem?_eq_none (Nat.le_of_not_lt hr)]; exact hb

theorem legal_iff (s : Cube) (h : Legal s) : Valid s ∧ sum s.eo % 2 = 0 ∧ sum s.co % 3 = 0 ∧ odd s.ep = odd s.cp := by
  unfold Legal legalB at h
  simp only [Bool.and_eq_true, beq_iff_eq, List.all_eq_true, List.mem_range, List.contains_iff_mem, decide_eq_true_eq] at h
  obtain ⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨h1, h2⟩, h3⟩, h4⟩, h5⟩, h6⟩, h7⟩, h8⟩, h9⟩, h10⟩, h11⟩ := h
  exact ⟨⟨isPerm_of_contains h1 h2, h3, getD_lt (by omega) h4, isPerm_of_contains h6 h7, h8, getD_lt (by omega) h9⟩, h5, h10, h11⟩

theorem Valid.eLlt {s : Cube} (h : Valid s) {r : Nat} (hr : r < 12) : eL s r < 12 := h.ep.at_lt hr
theorem Valid.cLlt {s : Cube} (h : Valid s) {q : Nat} (hq : q < 8) : cL s q < 8 := h.cp.at_lt hq

theorem list_ext {L L' : List Nat} (h : L.length = L'.length) (H : ∀ t, t < L.length → L.getD t 0 = L'.getD t 0) : L = L' :=
  List.ext_getElem h fun t ht ht' => by have := H t ht; rwa [getD_eq t ht, getD_eq t ht'] at this

theorem state_ext {x y : Cube} (hx : Valid x) (hy : Valid y) (he : ∀ r, r < 12 → eL x r = eL y r ∧ eO x r = eO y r)
    (hc : ∀ q, q < 8 → cL x q = cL y q ∧ cO x q = cO y q) : x = y := by
  have h1 := list_ext (hx.ep.len.trans hy.ep.len.symm) fun t ht => (he t (hx.ep.len ▸ ht)).1
  have h2 := list_ext (hx.eol.trans hy.eol.symm) fun t ht => (he t (hx.eol ▸ ht)).2
  have h3 := list_ext (hx.cp.len.trans hy.cp.len.symm) fun t ht => (hc t (hx.cp.len ▸ ht)).1
  have h4 := list_ext (hx.col.trans hy.col.symm) fun t ht => (hc t (hx.col ▸ ht)).2
  cases x; cases y; simp_all

/-- Lists that agree except at one position have sums that differ by the two entries. -/
theorem sum_agree (L L' : List Nat) (q : Nat) (h : L.length = L'.length) (H : ∀ t, t ≠ q → L.getD t 0 = L'.getD t 0) :
    sum L + L'.getD q 0 = sum L' + L.getD q 0 := by
  induction L generalizing L' q with
  | nil => cases L' with
    | nil => rfl
    | cons b L' => simp at h
  | cons a L ih => cases L' with
    | nil => simp at h
    | cons b L' =>
      simp only [List.length_cons, Nat.add_right_cancel_iff] at h
      cases q with
      | zero =>
        have : L = L' := list_ext h fun t _ => H (t+1) (by omega)
        subst this
        show a + sum L + b = b + sum L + a
        omega
      | succ q =>
        have h1 := ih L' q h fun t ht => H (t+1) (by omega)
        have h2 : a = b := H 0 (by omega)
        show a + sum L + L'.getD q 0 = b + sum L' + L.getD q 0
        omega

/-! ### Agreement outside a few frames -/

/-- The words of `x` and `y` agree outside the frames `i`, `j`, `k`. -/
def Agree (x y : Cube) (i j k : Fin 24) : Prop :=
  ∀ t, t ≠ i → t ≠ j → t ≠ k → edgeColour x t = edgeColour y t ∧ cornerColour x t = cornerColour y t

variable {x y : Cube} {i j k : Fin 24}

theorem Agree.edge (H : Agree x y i j k) {r a : Nat} (hr : r < 12) (ha : a < 2) (h1 : 2*r+a ≠ i.val) (h2 : 2*r+a ≠ j.val) (h3 : 2*r+a ≠ k.val) :
    ec (eL x r) (eO x r) a = ec (eL y r) (eO y r) a := by
  have := (H ⟨2*r+a, by omega⟩ (fun h => h1 (congrArg Fin.val h)) (fun h => h2 (congrArg Fin.val h)) (fun h => h3 (congrArg Fin.val h))).1
  rw [edge_at, edge_at] at this
  simpa only [show (2*r+a)/2 = r by omega, show (2*r+a)%2 = a by omega] using this

theorem Agree.corner (H : Agree x y i j k) {q a : Nat} (hq : q < 8) (ha : a < 3) (h1 : 3*q+a ≠ i.val) (h2 : 3*q+a ≠ j.val) (h3 : 3*q+a ≠ k.val) :
    cc (cL x q) (cO x q) a = cc (cL y q) (cO y q) a := by
  have := (H ⟨3*q+a, by omega⟩ (fun h => h1 (congrArg Fin.val h)) (fun h => h2 (congrArg Fin.val h)) (fun h => h3 (congrArg Fin.val h))).2
  rw [corner_at, corner_at] at this
  simpa only [show (3*q+a)/3 = q by omega, show (3*q+a)%3 = a by omega] using this

def SameC (x y : Cube) (q : Nat) : Prop := cL x q = cL y q ∧ cO x q = cO y q
def SameE (x y : Cube) (r : Nat) : Prop := eL x r = eL y r ∧ eO x r = eO y r

/-- A corner position whose label or twist differs uses two of the three exceptional frames. -/
theorem corner_two (hx : Valid x) (hy : Valid y) (H : Agree x y i j k) {q : Nat} (hq : q < 8) (h : ¬ SameC x y q) :
    ∃ a b, a < 3 ∧ b < 3 ∧ a ≠ b ∧ (3*q+a = i.val ∨ 3*q+a = j.val ∨ 3*q+a = k.val) ∧ (3*q+b = i.val ∨ 3*q+b = j.val ∨ 3*q+b = k.val) := by
  have T := tc1 _ (hx.cLlt hq) _ (hy.cLlt hq) _ (hx.co q) _ (hy.co q)
  have two : ∀ a b, a < 3 → b < 3 → a ≠ b → (3*q+a = i.val ∨ 3*q+a = j.val ∨ 3*q+a = k.val) ∨ (3*q+b = i.val ∨ 3*q+b = j.val ∨ 3*q+b = k.val) :=
    fun a b ha hb hab => Classical.byContradiction fun h' => by
      simp only [not_or] at h'
      exact h (T a ha b hb hab (H.corner hq ha h'.1.1 h'.1.2.1 h'.1.2.2) (H.corner hq hb h'.2.1 h'.2.2.1 h'.2.2.2))
  rcases two 0 1 (by omega) (by omega) (by omega) with h0 | h1
  · rcases two 1 2 (by omega) (by omega) (by omega) with h1 | h2
    · exact ⟨0, 1, by omega, by omega, by omega, h0, h1⟩
    · exact ⟨0, 2, by omega, by omega, by omega, h0, h2⟩
  · rcases two 0 2 (by omega) (by omega) (by omega) with h0 | h2
    · exact ⟨0, 1, by omega, by omega, by omega, h0, h1⟩
    · exact ⟨1, 2, by omega, by omega, by omega, h1, h2⟩

theorem corner_labels (hx : Valid x) (hy : Valid y) (H : Agree x y i j k) :
    (∀ q, q < 8 → cL x q = cL y q) ∧ ∀ q q', q < 8 → q' < 8 → ¬ SameC x y q → ¬ SameC x y q' → q = q' := by
  have one : ∀ q q', q < 8 → q' < 8 → ¬ SameC x y q → ¬ SameC x y q' → q = q' := fun q q' hq hq' h h' => by
    obtain ⟨a, b, ha, hb, hab, h1, h2⟩ := corner_two hx hy H hq h
    obtain ⟨a', b', ha', hb', hab', h3, h4⟩ := corner_two hx hy H hq' h'
    omega
  refine ⟨fun q hq => ?_, one⟩
  by_cases h : SameC x y q
  · exact h.1
  · have := hx.cp.agree_two hy.cp hq hq fun t ht h1 _ => Classical.byContradiction fun h2 =>
      h1 (one t q ht hq (fun h3 => h2 h3.1) h)
    rcases this with h | h <;> exact h.1.symm

/-- With two exceptional frames the corners agree. -/
theorem corner_same_two (hx : Valid x) (hy : Valid y) (H : Agree x y i j j) : ∀ q, q < 8 → SameC x y q := fun q hq => by
  have hl := (corner_labels hx hy H).1 q hq
  refine ⟨hl, ?_⟩
  have T := tc2 _ (hy.cLlt hq) _ (hx.co q) _ (hy.co q)
  have : ∃ a, a < 3 ∧ 3*q+a ≠ i.val ∧ 3*q+a ≠ j.val := Classical.byContradiction fun h => by
    simp only [not_exists, not_and] at h
    have h0 := h 0; have h1 := h 1; have h2 := h 2; omega
  obtain ⟨a, ha, h1, h2⟩ := this
  have := H.corner hq ha h1 h2 h2
  rw [hl] at this; exact T a ha this

/-- With three exceptional frames and equal twist sums the corners agree. -/
theorem corner_same_three (hx : Valid x) (hy : Valid y) (sx : sum x.co % 3 = 0) (sy : sum y.co % 3 = 0) (H : Agree x y i j k) :
    ∀ q, q < 8 → SameC x y q := fun q hq => Classical.byContradiction fun h => by
  obtain ⟨hl, one⟩ := corner_labels hx hy H
  have := sum_agree x.co y.co q (hx.col.trans hy.col.symm) fun t ht => by
    by_cases ht' : t < 8
    · exact Classical.byContradiction fun h' => ht (one t q ht' hq (fun h3 => h' h3.2) h)
    · simp [List.getD, List.getElem?_eq_none (Nat.le_trans (Nat.le_of_eq hx.col) (Nat.le_of_not_lt ht')), List.getElem?_eq_none (Nat.le_trans (Nat.le_of_eq hy.col) (Nat.le_of_not_lt ht'))]
  have h1 := hx.co q; have h2 := hy.co q
  unfold cO at h1 h2
  exact h ⟨hl q hq, show x.co.getD q 0 = y.co.getD q 0 by omega⟩

theorem same_sign (hx : Valid x) (hy : Valid y) (h : ∀ q, q < 8 → SameC x y q) : odd x.cp = odd y.cp := by
  rw [list_ext (hx.cp.len.trans hy.cp.len.symm) fun t ht => (h t (hx.cp.len ▸ ht)).1]

/-- An edge position that avoids the exceptional frames is unchanged. -/
theorem edge_same (hx : Valid x) (hy : Valid y) (H : Agree x y i j k) {r : Nat} (hr : r < 12)
    (h1 : r ≠ i.val / 2) (h2 : r ≠ j.val / 2) (h3 : r ≠ k.val / 2) : SameE x y r :=
  te1 _ (hx.eLlt hr) _ (hy.eLlt hr) _ (hx.eo r) _ (hy.eo r)
    (H.edge hr (by omega) (by omega) (by omega) (by omega)) (H.edge hr (by omega) (by omega) (by omega) (by omega))

/-- Edge labels that agree outside two positions, with equal signs, are equal. -/
theorem labels_two (hx : Valid x) (hy : Valid y) (hs : odd x.ep = odd y.ep) {r s : Nat} (hr : r < 12) (hs' : s < 12)
    (H : ∀ t, t < 12 → t ≠ r → t ≠ s → eL x t = eL y t) : ∀ t, t < 12 → eL x t = eL y t := by
  have hh := hx.ep.agree_two hy.ep hr hs' H
  have fin : (eL y r = eL x r ∧ eL y s = eL x s) → ∀ t, t < 12 → eL x t = eL y t := fun h t ht => by
    by_cases h1 : t = r
    · rw [h1]; exact h.1.symm
    · by_cases h2 : t = s
      · rw [h2]; exact h.2.symm
      · exact H t ht h1 h2
  rcases hh with h | h
  · exact fin h
  · by_cases hrs : r = s
    · subst hrs; exact fin ⟨h.1, h.1⟩
    · exfalso
      have : odd y.ep = !odd x.ep := by
        rcases Nat.lt_or_gt_of_ne hrs with h' | h'
        · exact odd_of_exchange hx.ep hy.ep h' hs' H h.1 h.2
        · exact odd_of_exchange hx.ep hy.ep h' hr (fun t ht a b => H t ht b a) h.2 h.1
      rw [hs] at this; revert this; cases odd y.ep <;> simp

/-- Equal labels everywhere, even flip sums, at most three exceptional frames: the edges are equal. -/
theorem flips (hx : Valid x) (hy : Valid y) (sx : sum x.eo % 2 = 0) (sy : sum y.eo % 2 = 0) (H : Agree x y i j k)
    (hl : ∀ t, t < 12 → eL x t = eL y t) : ∀ t, t < 12 → SameE x y t := fun r hr => Classical.byContradiction fun h => by
  have both : ∀ t, t < 12 → eO x t ≠ eO y t → ∀ a, a < 2 → 2*t+a = i.val ∨ 2*t+a = j.val ∨ 2*t+a = k.val := fun t ht hne a ha =>
    Classical.byContradiction fun h' => by
      simp only [not_or] at h'
      have := H.edge ht ha h'.1 h'.2.1 h'.2.2
      rw [hl t ht] at this
      exact hne (te2 _ (hy.eLlt ht) _ (hx.eo t) _ (hy.eo t) a ha this)
  have hr' : eO x r ≠ eO y r := fun h' => h ⟨hl r hr, h'⟩
  have a0 := both r hr hr' 0 (by omega); have a1 := both r hr hr' 1 (by omega)
  have := sum_agree x.eo y.eo r (hx.eol.trans hy.eol.symm) fun t ht => by
    by_cases ht' : t < 12
    · exact Classical.byContradiction fun h' => by
        have b0 := both t ht' h' 0 (by omega); have b1 := both t ht' h' 1 (by omega); omega
    · simp [List.getD, List.getElem?_eq_none (Nat.le_trans (Nat.le_of_eq hx.eol) (Nat.le_of_not_lt ht')), List.getElem?_eq_none (Nat.le_trans (Nat.le_of_eq hy.eol) (Nat.le_of_not_lt ht'))]
  have h1 := hx.eo r; have h2 := hy.eo r
  unfold eO at h1 h2 hr'; omega

/-- **Minimum distance 3**: reachable states whose words agree outside two frames are equal. -/
theorem legal_dist3 (hx : Legal x) (hy : Legal y) (H : Agree x y i j j) : x = y := by
  obtain ⟨vx, ex, cx, sx⟩ := legal_iff x hx
  obtain ⟨vy, ey, cy, sy⟩ := legal_iff y hy
  have hc := corner_same_two vx vy H
  have hs : odd x.ep = odd y.ep := by rw [sx, sy, same_sign vx vy hc]
  have hl := labels_two vx vy hs (r := i.val / 2) (s := j.val / 2) (by omega) (by omega) fun t ht h1 h2 => (edge_same vx vy H ht h1 h2 h2).1
  exact state_ext vx vy (flips vx vy ex ey H hl) hc

/-! ### At most two rivals next to a codeword -/

theorem getD_set (L : List Nat) (r t v : Nat) : (L.set r v).getD t 0 = if t = r ∧ r < L.length then v else L.getD t 0 := by
  simp only [List.getD, List.getElem?_set]
  by_cases h : r = t
  · subst h
    by_cases h2 : r < L.length
    · simp [h2]
    · simp [h2]
  · have : ¬ t = r := fun h' => h h'.symm
    simp [h, this]

theorem sum_agree3 (L L' : List Nat) (r s t : Nat) (h : L.length = L'.length) (hrs : r ≠ s) (hrt : r ≠ t) (hst : s ≠ t)
    (hr : r < L.length) (hs : s < L.length)
    (H : ∀ a, a ≠ r → a ≠ s → a ≠ t → L.getD a 0 = L'.getD a 0) :
    sum L + (L'.getD r 0 + L'.getD s 0 + L'.getD t 0) = sum L' + (L.getD r 0 + L.getD s 0 + L.getD t 0) := by
  have h1 := sum_agree L (L.set r (L'.getD r 0)) r (by simp) fun a ha => by rw [getD_set]; simp [ha]
  have h2 := sum_agree (L.set r (L'.getD r 0)) ((L.set r (L'.getD r 0)).set s (L'.getD s 0)) s (by simp) fun a ha => by
    rw [getD_set (L.set r (L'.getD r 0))]; simp [ha]
  have h3 := sum_agree ((L.set r (L'.getD r 0)).set s (L'.getD s 0)) L' t (by simp [h]) fun a ha => by
    rw [getD_set, getD_set]
    by_cases a1 : a = s
    · subst a1; simp [hs]
    · by_cases a2 : a = r
      · subst a2; simp [a1, hr]
      · simp [a1, a2]; simpa [List.getD] using H a a2 a1 ha
  have e1 : (L.set r (L'.getD r 0)).getD r 0 = L'.getD r 0 := by rw [getD_set]; simp [hr]
  have e2 : ((L.set r (L'.getD r 0)).set s (L'.getD s 0)).getD s 0 = L'.getD s 0 := by rw [getD_set]; simp [hs]
  have e3 : (L.set r (L'.getD r 0)).getD s 0 = L.getD s 0 := by rw [getD_set, ite_eq_right (fun h => hrs h.1.symm)]
  have e4 : ((L.set r (L'.getD r 0)).set s (L'.getD s 0)).getD t 0 = L.getD t 0 := by
    rw [getD_set, ite_eq_right (fun h => hst h.1.symm), getD_set, ite_eq_right (fun h => hrt h.1.symm)]
  rw [e1] at h1; rw [e2, e3] at h2; rw [e4] at h3; omega

def share (l l' : Nat) : Bool := ec l 0 0 == ec l' 0 0 || ec l 0 1 == ec l' 0 1 || ec l 0 0 == ec l' 0 1 || ec l 0 1 == ec l' 0 0
/-- Orientation change forced when label `l` is replaced by `l'` and one side keeps its colour. -/
def delta (l l' : Nat) : Nat := if ec l 0 0 = ec l' 0 0 ∨ ec l 0 1 = ec l' 0 1 then 0 else 1

theorem td (l l' o o' k : Nat) (h1 : l < 12) (h2 : l' < 12) (h3 : o < 2) (h4 : o' < 2) (h5 : k < 2) (hne : l ≠ l')
    (h : ec l o k = ec l' o' k) : share l l' = true ∧ (o + o') % 2 = delta l l' := by
  have T : ∀ (l l' : Fin 12) (o o' k : Fin 2), l.val ≠ l'.val → ec l.val o.val k.val = ec l'.val o'.val k.val →
      share l.val l'.val = true ∧ (o.val + o'.val) % 2 = delta l.val l'.val := by decide +kernel
  exact T ⟨l, h1⟩ ⟨l', h2⟩ ⟨o, h3⟩ ⟨o', h4⟩ ⟨k, h5⟩ hne h

/-- Third labels of an orientation-preserving three-cycle that starts by replacing `l0` with `l1`. -/
def cand (l0 l1 : Nat) : List Nat := (List.range 12).filter fun l2 =>
  l2 != l0 && l2 != l1 && share l1 l2 && share l2 l0 && (delta l0 l1 + delta l1 l2 + delta l2 l0) % 2 == 0

theorem cand_two (l0 l1 : Nat) (h0 : l0 < 12) (h1 : l1 < 12) (hne : l0 ≠ l1) (hs : share l0 l1 = true) : (cand l0 l1).length ≤ 2 := by
  have T : ∀ l0 l1 : Fin 12, l0.val ≠ l1.val → share l0.val l1.val = true → (cand l0.val l1.val).length ≤ 2 := by decide +kernel
  exact T ⟨l0, h0⟩ ⟨l1, h1⟩ hne hs

/-- A second state that differs in three frames is an edge three-cycle, one frame per edge position. -/
theorem rival_shape {u y : Cube} (hu : Legal u) (hy : Legal y) (hne : y ≠ u) (H : Agree u y j i k) :
    (∀ q, q < 8 → SameC u y q) ∧ ec (eL u (j.val/2)) (eO u (j.val/2)) (1 - j.val%2) = ec (eL y (j.val/2)) (eO y (j.val/2)) (1 - j.val%2) ∧
    ∃ s t ks kt, s < 12 ∧ t < 12 ∧ ks < 2 ∧ kt < 2 ∧ j.val/2 ≠ s ∧ j.val/2 ≠ t ∧ s ≠ t ∧
      (∀ a, a < 12 → a ≠ j.val/2 → a ≠ s → a ≠ t → SameE u y a) ∧
      eL y (j.val/2) = eL u s ∧ eL y s = eL u t ∧ eL y t = eL u (j.val/2) ∧
      ec (eL u s) (eO u s) ks = ec (eL y s) (eO y s) ks ∧ ec (eL u t) (eO u t) kt = ec (eL y t) (eO y t) kt := by
  obtain ⟨vu, eu, cu, su⟩ := legal_iff u hu
  obtain ⟨vy, ey, cy, sy⟩ := legal_iff y hy
  have hc := corner_same_three vu vy cu cy H
  have hs : odd u.ep = odd y.ep := by rw [su, sy, same_sign vu vy hc]
  have n1 : ¬ ∀ t, t < 12 → eL u t = eL y t := fun h => hne (state_ext vu vy (flips vu vy eu ey H h) hc).symm
  have n2 : ∀ r s, r < 12 → s < 12 → ¬ ∀ t, t < 12 → t ≠ r → t ≠ s → eL u t = eL y t := fun r s hr hs' h => n1 (labels_two vu vy hs hr hs' h)
  have hr : j.val/2 < 12 := by omega
  have ha : i.val/2 < 12 := by omega
  have hb : k.val/2 < 12 := by omega
  have off := fun t (ht : t < 12) h1 h2 h3 => edge_same vu vy H ht h1 h2 h3
  have d1 : j.val/2 ≠ i.val/2 := fun h => n2 _ _ ha hb fun t ht h1 h2 => (off t ht (by omega) h1 h2).1
  have d2 : j.val/2 ≠ k.val/2 := fun h => n2 _ _ ha hb fun t ht h1 h2 => (off t ht (by omega) h1 h2).1
  have d3 : i.val/2 ≠ k.val/2 := fun h => n2 _ _ hr hb fun t ht h1 h2 => (off t ht h1 (by omega) h2).1
  have ne : ∀ t, t < 12 → (t = j.val/2 ∨ t = i.val/2 ∨ t = k.val/2) → eL y t ≠ eL u t := fun t ht h h' => by
    rcases h with h | h | h <;> subst h
    · exact n2 _ _ ha hb fun t ht h1 h2 => by
        by_cases h3 : t = j.val/2
        · rw [h3]; exact h'.symm
        · exact (off t ht h3 h1 h2).1
    · exact n2 _ _ hr hb fun t ht h1 h2 => by
        by_cases h3 : t = i.val/2
        · rw [h3]; exact h'.symm
        · exact (off t ht h1 h3 h2).1
    · exact n2 _ _ hr ha fun t ht h1 h2 => by
        by_cases h3 : t = k.val/2
        · rw [h3]; exact h'.symm
        · exact (off t ht h1 h2 h3).1
  -- the label at an exceptional position of `y` comes from another exceptional position of `u`
  have src : ∀ t, t < 12 → (t = j.val/2 ∨ t = i.val/2 ∨ t = k.val/2) →
      ∃ p, (p = j.val/2 ∨ p = i.val/2 ∨ p = k.val/2) ∧ p ≠ t ∧ eL y t = eL u p := fun t ht h => by
    obtain ⟨p, hp, he⟩ := vu.ep.surj (vy.eLlt ht)
    refine ⟨p, ?_, fun h' => ne t ht h (h' ▸ he.symm), he.symm⟩
    refine Classical.byContradiction fun h' => ?_
    simp only [not_or] at h'
    have h1 := (off p hp h'.1 h'.2.1 h'.2.2).1
    have := vy.ep.inj ht hp (he.symm.trans h1)
    omega
  have side : ∀ t, t < 12 → (t = j.val/2 ∨ t = i.val/2 ∨ t = k.val/2) → ∃ a, a < 2 ∧ ec (eL u t) (eO u t) a = ec (eL y t) (eO y t) a := fun t ht h => by
    rcases h with h | h | h
    · exact ⟨1 - j.val%2, by omega, H.edge ht (by omega) (by omega) (by omega) (by omega)⟩
    · exact ⟨1 - i.val%2, by omega, H.edge ht (by omega) (by omega) (by omega) (by omega)⟩
    · exact ⟨1 - k.val%2, by omega, H.edge ht (by omega) (by omega) (by omega) (by omega)⟩
  refine ⟨hc, H.edge hr (by omega) (by omega) (by omega) (by omega), ?_⟩
  have build : ∀ s t, s < 12 → t < 12 → j.val/2 ≠ s → j.val/2 ≠ t → s ≠ t → (s = i.val/2 ∧ t = k.val/2 ∨ s = k.val/2 ∧ t = i.val/2) →
      eL y (j.val/2) = eL u s → ∃ s t ks kt, s < 12 ∧ t < 12 ∧ ks < 2 ∧ kt < 2 ∧ j.val/2 ≠ s ∧ j.val/2 ≠ t ∧ s ≠ t ∧
      (∀ a, a < 12 → a ≠ j.val/2 → a ≠ s → a ≠ t → SameE u y a) ∧
      eL y (j.val/2) = eL u s ∧ eL y s = eL u t ∧ eL y t = eL u (j.val/2) ∧
      ec (eL u s) (eO u s) ks = ec (eL y s) (eO y s) ks ∧ ec (eL u t) (eO u t) kt = ec (eL y t) (eO y t) kt := by
    intro s t hs' ht h1 h2 h3 h4 h5
    have ms : s = j.val/2 ∨ s = i.val/2 ∨ s = k.val/2 := by omega
    have mt : t = j.val/2 ∨ t = i.val/2 ∨ t = k.val/2 := by omega
    obtain ⟨ks, hks, es⟩ := side s hs' ms
    obtain ⟨kt, hkt, et⟩ := side t ht mt
    obtain ⟨p, hp, hp', ep⟩ := src s hs' ms
    obtain ⟨q, hq, hq', eq⟩ := src t ht mt
    have qs : q ≠ s := fun h => h2 (vy.ep.inj hr ht (h5.trans (h ▸ eq.symm)))
    have qr : q = j.val/2 := by omega
    have pr : p ≠ j.val/2 := fun h => h3 (vy.ep.inj hs' ht (ep.trans (by rw [h, ← qr]; exact eq.symm)))
    have pt : p = t := by omega
    exact ⟨s, t, ks, kt, hs', ht, hks, hkt, h1, h2, h3, fun a ha' a1 a2 a3 => off a ha' a1 (by omega) (by omega), h5, pt ▸ ep, qr ▸ eq, es, et⟩
  obtain ⟨p, hp, hp', ep⟩ := src _ hr (Or.inl rfl)
  rcases hp with h | h | h
  · exact absurd h hp'
  · exact build _ _ ha hb d1 d2 d3 (Or.inl ⟨rfl, rfl⟩) (h ▸ ep)
  · exact build _ _ hb ha d2 d1 (fun h => d3 h.symm) (Or.inr ⟨rfl, rfl⟩) (h ▸ ep)

/-- The 24-frame word of a state. -/
def word (s : Cube) : Word 24 (Nat × Nat) := fun i => (edgeColour s i, cornerColour s i)
def CubeWords (w : Word 24 (Nat × Nat)) : Prop := ∃ s, Legal s ∧ word s = w

theorem agree_of_word {x y : Cube} (h : ∀ t, t ≠ i → t ≠ j → t ≠ k → word x t = word y t) : Agree x y i j k :=
  fun t h1 h2 h3 => ⟨congrArg Prod.fst (h t h1 h2 h3), congrArg Prod.snd (h t h1 h2 h3)⟩

theorem word_dist3 {x y : Cube} (hx : Legal x) (hy : Legal y) (h : Within2 (word x) (word y)) : x = y := by
  obtain ⟨i, j, h⟩ := h
  exact legal_dist3 hx hy (agree_of_word fun t h1 h2 _ => h t h1 h2)

theorem pick_list {α : Type} : ∀ (F : List Nat) (P : α → Prop) (f : α → Nat), (∀ y, P y → f y ∈ F) → (∀ y y', P y → P y' → f y = f y' → y = y') →
    ∃ L : List α, L.length ≤ F.length ∧ (∀ y ∈ L, P y) ∧ ∀ y, P y → y ∈ L := by
  intro F
  induction F with
  | nil => intro P f h _; exact ⟨[], Nat.le_refl _, fun y hy => (by cases hy), fun y hy => absurd (h y hy) (by simp)⟩
  | cons a F ih =>
    intro P f h hinj
    obtain ⟨L, h1, h2, h3⟩ := ih (fun y => P y ∧ f y ≠ a) f (fun y hy => (List.mem_cons.mp (h y hy.1)).resolve_left hy.2) (fun y y' h h' => hinj y y' h.1 h'.1)
    by_cases hex : ∃ y, P y ∧ f y = a
    · obtain ⟨y0, h4, h5⟩ := hex
      refine ⟨y0 :: L, by simp only [List.length_cons]; omega, fun y hy => ?_, fun y hy => ?_⟩
      · rcases List.mem_cons.mp hy with h | h
        · rw [h]; exact h4
        · exact (h2 y h).1
      · by_cases h6 : f y = a
        · rw [hinj y y0 hy h4 (h6.trans h5.symm)]; exact List.mem_cons_self
        · exact List.mem_cons_of_mem _ (h3 y ⟨hy, h6⟩)
    · exact ⟨L, by simp only [List.length_cons]; omega, fun y hy => (h2 y hy).1, fun y hy => h3 y ⟨hy, fun h => hex ⟨y, hy, h⟩⟩⟩

theorem cube_rivals (w : Word 24 (Nat × Nat)) (u : Cube) (hu : Legal u) (j : Fin 24) (_ : word u j ≠ w j) (huw : ∀ k, k ≠ j → word u k = w k) :
    ∃ L : List Cube, L.length ≤ 2 ∧ (∀ y ∈ L, Legal y ∧ y ≠ u ∧ Within2 (word y) w) ∧ ∀ y, Legal y ∧ y ≠ u ∧ Within2 (word y) w → y ∈ L := by
  by_cases hex : ∃ y, Legal y ∧ y ≠ u ∧ Within2 (word y) w
  case neg => exact ⟨[], by simp, fun y hy => (by cases hy), fun y hy => absurd ⟨y, hy⟩ hex⟩
  -- every rival shows `w j` at `j` and has the shape above
  have fact : ∀ y, Legal y ∧ y ≠ u ∧ Within2 (word y) w → word y j = w j ∧ ∃ i k, Agree u y j i k := fun y ⟨h1, h2, i, k, h3⟩ => by
    have hyj : word y j = w j := Classical.byContradiction fun h => h2 (by
      have hij : j = i ∨ j = k := Classical.byContradiction fun h' => by
        simp only [not_or] at h'; exact h (h3 j h'.1 h'.2)
      refine word_dist3 h1 hu ⟨i, k, fun t ht ht' => ?_⟩
      have : t ≠ j := fun h => by rcases hij with h' | h' <;> simp_all
      rw [h3 t ht ht', huw t this])
    exact ⟨hyj, i, k, agree_of_word fun t ht1 ht2 ht3 => by rw [huw t ht1, h3 t ht2 ht3]⟩
  have hr : j.val/2 < 12 := by omega
  obtain ⟨vu, eu, cu, su⟩ := legal_iff u hu
  -- the row of `j` is the same in all rivals
  have row : ∀ y y', (Legal y ∧ y ≠ u ∧ Within2 (word y) w) → (Legal y' ∧ y' ≠ u ∧ Within2 (word y') w) → SameE y y' (j.val/2) := fun y y' hy hy' => by
    obtain ⟨a1, i, k, a2⟩ := fact y hy
    obtain ⟨b1, i', k', b2⟩ := fact y' hy'
    have a3 := (rival_shape hu hy.1 hy.2.1 a2).2.1
    have b3 := (rival_shape hu hy'.1 hy'.2.1 b2).2.1
    have e1 : edgeColour y j = edgeColour y' j := congrArg Prod.fst (a1.trans b1.symm)
    rw [edge_at, edge_at] at e1
    have e2 := a3.symm.trans b3
    have vy := (legal_iff y hy.1).1; have vy' := (legal_iff y' hy'.1).1
    have T := te1 _ (vy.eLlt hr) _ (vy'.eLlt hr) _ (vy.eo (j.val/2)) _ (vy'.eo (j.val/2))
    rcases Nat.mod_two_eq_zero_or_one j.val with h | h <;> rw [h] at e1 e2
    · exact T e1 e2
    · exact T e2 e1
  obtain ⟨y0, hy0⟩ := hex
  obtain ⟨_, i0, k0, H0⟩ := fact y0 hy0
  obtain ⟨_, _, s, t0, ks0, _, hs, _, hks0, _, hrs, _, _, _, l1, _, _, es0, _⟩ := rival_shape hu hy0.1 hy0.2.1 H0
  -- shape with the fixed position `s`
  have shape : ∀ y, (Legal y ∧ y ≠ u ∧ Within2 (word y) w) → (∀ q, q < 8 → SameC u y q) ∧ ∃ t, t < 12 ∧ j.val/2 ≠ t ∧ s ≠ t ∧
      (∀ a, a < 12 → a ≠ j.val/2 → a ≠ s → a ≠ t → SameE u y a) ∧ eL y (j.val/2) = eL u s ∧ eL y s = eL u t ∧ eL y t = eL u (j.val/2) ∧
      share (eL u (j.val/2)) (eL u s) = true ∧ share (eL u s) (eL u t) = true ∧ share (eL u t) (eL u (j.val/2)) = true ∧
      (eO u (j.val/2) + eO y (j.val/2)) % 2 = delta (eL u (j.val/2)) (eL u s) ∧ (eO u s + eO y s) % 2 = delta (eL u s) (eL u t) ∧
      (eO u t + eO y t) % 2 = delta (eL u t) (eL u (j.val/2)) := fun y hy => by
    obtain ⟨_, i, k, H⟩ := fact y hy
    obtain ⟨c1, c2, s', t, ks, kt, h1, h2, h3, h4, h5, h6, h7, h8, h9, h10, h11, h12, h13⟩ := rival_shape hu hy.1 hy.2.1 H
    have hss : s' = s := vu.ep.inj h1 hs (h9.symm.trans ((row y y0 hy hy0).1.trans l1))
    subst hss
    have vy := (legal_iff y hy.1).1
    have g : ∀ a b, a < 12 → b < 12 → a ≠ b → eL u a ≠ eL u b := fun a b ha hb hab h => hab (vu.ep.inj ha hb h)
    have d1 := td _ _ _ _ _ (vu.eLlt hr) (vy.eLlt hr) (vu.eo (j.val/2)) (vy.eo (j.val/2)) (by omega) (by rw [h9]; exact g _ _ hr h1 h5) c2
    have d2 := td _ _ _ _ _ (vu.eLlt h1) (vy.eLlt h1) (vu.eo s') (vy.eo s') h3 (by rw [h10]; exact g _ _ h1 h2 h7) h12
    have d3 := td _ _ _ _ _ (vu.eLlt h2) (vy.eLlt h2) (vu.eo t) (vy.eo t) h4 (by rw [h11]; exact g _ _ h2 hr (fun h => h6 h.symm)) h13
    rw [h9] at d1; rw [h10] at d2; rw [h11] at d3
    exact ⟨c1, t, h2, h6, h7, h8, h9, h10, h11, d1.1, d2.1, d3.1, d1.2, d2.2, d3.2⟩
  obtain ⟨L, hL, hL1, hL2⟩ := pick_list (cand (eL u (j.val/2)) (eL u s)) (fun y => Legal y ∧ y ≠ u ∧ Within2 (word y) w) (fun y => eL y s)
    (fun y hy => by
      obtain ⟨_, t, h2, h6, h7, h8, h9, h10, h11, d1, d2, d3, d4, d5, d6⟩ := shape y hy
      obtain ⟨vy, ey, _, _⟩ := legal_iff y hy.1
      have hsum := sum_agree3 u.eo y.eo (j.val/2) s t (vu.eol.trans vy.eol.symm) hrs h6 h7 (by rw [vu.eol]; exact hr) (by rw [vu.eol]; exact hs) fun a a1 a2 a3 => by
        by_cases ha : a < 12
        · exact (h8 a ha a1 a2 a3).2
        · simp [List.getD, List.getElem?_eq_none (Nat.le_trans (Nat.le_of_eq vu.eol) (Nat.le_of_not_lt ha)), List.getElem?_eq_none (Nat.le_trans (Nat.le_of_eq vy.eol) (Nat.le_of_not_lt ha))]
      have ne1 : eL u t ≠ eL u (j.val/2) := fun h => h6 (vu.ep.inj h2 hr h).symm
      have ne2 : eL u t ≠ eL u s := fun h => h7 (vu.ep.inj h2 hs h).symm
      unfold cand
      simp only [List.mem_filter, List.mem_range, Bool.and_eq_true, bne_iff_ne, beq_iff_eq, h10]
      refine ⟨vu.eLlt h2, ⟨⟨⟨ne1, ne2⟩, d2⟩, d3⟩, ?_⟩
      rw [← d4, ← d5, ← d6]
      simp only [eO] at *; omega)
    (fun y y' hy hy' he => by
      obtain ⟨c, t, h2, h6, h7, h8, h9, h10, h11, d1, d2, d3, d4, d5, d6⟩ := shape y hy
      obtain ⟨c', t', h2', h6', h7', h8', h9', h10', h11', d1', d2', d3', d4', d5', d6'⟩ := shape y' hy'
      have htt : t = t' := vu.ep.inj h2 h2' (h10.symm.trans (he.trans h10'))
      subst htt
      have vy := (legal_iff y hy.1).1; have vy' := (legal_iff y' hy'.1).1
      refine state_ext vy vy' (fun a ha => ?_) (fun q hq => ⟨(c q hq).1.symm.trans (c' q hq).1, (c q hq).2.symm.trans (c' q hq).2⟩)
      have o1 := vy.eo a; have o2 := vy'.eo a
      by_cases a1 : a = j.val/2
      · rw [a1]; exact row y y' hy hy'
      · by_cases a2 : a = s
        · subst a2; exact ⟨he, by omega⟩
        · by_cases a3 : a = t
          · subst a3; exact ⟨h11.trans h11'.symm, by omega⟩
          · exact ⟨(h8 a ha a1 a2 a3).1.symm.trans (h8' a ha a1 a2 a3).1, (h8 a ha a1 a2 a3).2.symm.trans (h8' a ha a1 a2 a3).2⟩)
  obtain ⟨_, t, h2, _, _, _, _, _, _, d1, _⟩ := shape y0 hy0
  exact ⟨L, Nat.le_trans hL (cand_two _ _ (vu.eLlt hr) (vu.eLlt hs) (fun h => hrs (vu.ep.inj hr hs h)) d1), hL1, hL2⟩

/-! ### Closing lists of at most 17 frames -/

/-- A list of frames separates the nearby codewords if at most one of them agrees with `w` on the whole list. -/
theorem closing_of_cover (w : Word 24 (Nat × Nat)) (l : List (Fin 24))
    (h : ∀ x y, Legal x → Legal y → Within2 (word x) w → Within2 (word y) w → (∀ c ∈ l, word x c = w c) → (∀ c ∈ l, word y c = w c) → x = y) :
    ∀ x y, CubeWords x → CubeWords y → Within2 x w → Within2 y w → x ≠ y → ∃ k ∈ l, x k ≠ y k := by
  intro x' y' ⟨x, hx, ex⟩ ⟨y, hy, ey⟩ h1 h2 hne
  subst ex; subst ey
  refine Classical.byContradiction fun hc => hne ?_
  have same : ∀ c ∈ l, word x c = word y c := fun c hc' => Classical.byContradiction fun h' => hc ⟨c, hc', h'⟩
  by_cases hw : ∀ c ∈ l, word x c = w c
  · rw [h x y hx hy h1 h2 hw fun c hc' => (same c hc').symm.trans (hw c hc')]
  · have : ∃ c, c ∈ l ∧ word x c ≠ w c := Classical.byContradiction fun h' => hw fun c hc' => Classical.byContradiction fun h'' => h' ⟨c, hc', h''⟩
    obtain ⟨c, hc', hcw⟩ := this
    obtain ⟨i, j, h1⟩ := h1
    obtain ⟨i', j', h2⟩ := h2
    have hcy : word y c ≠ w c := same c hc' ▸ hcw
    have s1 : c = i ∨ c = j := Classical.byContradiction fun h' => by simp only [not_or] at h'; exact hcw (h1 c h'.1 h'.2)
    have s2 : c = i' ∨ c = j' := Classical.byContradiction fun h' => by simp only [not_or] at h'; exact hcy (h2 c h'.1 h'.2)
    have fin : ∀ p q, (∀ k, k ≠ c → k ≠ p → word x k = w k) → (∀ k, k ≠ c → k ≠ q → word y k = w k) → word x = word y := fun p q a b =>
      congrArg word (word_dist3 hx hy ⟨p, q, fun k k1 k2 => by
        by_cases hk : k = c
        · rw [hk]; exact same c hc'
        · rw [a k hk k1, b k hk k2]⟩)
    rcases s1 with s1 | s1 <;> rcases s2 with s2 | s2
    · exact fin j j' (fun k a b => h1 k (s1 ▸ a) b) (fun k a b => h2 k (s2 ▸ a) b)
    · exact fin j i' (fun k a b => h1 k (s1 ▸ a) b) (fun k a b => h2 k b (s2 ▸ a))
    · exact fin i j' (fun k a b => h1 k b (s1 ▸ a)) (fun k a b => h2 k (s2 ▸ a) b)
    · exact fin i i' (fun k a b => h1 k b (s1 ▸ a)) (fun k a b => h2 k b (s2 ▸ a))

/-- Frame number `n`. -/
def fr (n : Nat) (h : n < 24) : Fin 24 := ⟨n, h⟩

theorem word_edge (s : Cube) (r a : Nat) (hr : r < 12) (ha : a < 2) : (word s (fr (2*r+a) (by omega))).1 = ec (eL s r) (eO s r) a := by
  show edgeColour s _ = _
  rw [edge_at]
  simp only [fr, show (2*r+a)/2 = r by omega, show (2*r+a)%2 = a by omega]
theorem word_corner (s : Cube) (q a : Nat) (hq : q < 8) (ha : a < 3) : (word s (fr (3*q+a) (by omega))).2 = cc (cL s q) (cO s q) a := by
  show cornerColour s _ = _
  rw [corner_at]
  simp only [fr, show (3*q+a)/3 = q by omega, show (3*q+a)%3 = a by omega]

theorem list_of (n : Nat) (P : Nat → Nat → Prop) (h : ∀ r, r < n → ∃ v, P r v) : ∃ L : List Nat, L.length = n ∧ ∀ r, r < n → P r (L.getD r 0) := by
  induction n with
  | zero => exact ⟨[], rfl, fun r hr => absurd hr (by omega)⟩
  | succ n ih =>
    obtain ⟨L, h1, h2⟩ := ih fun r hr => h r (by omega)
    obtain ⟨v, hv⟩ := h n (by omega)
    refine ⟨L ++ [v], by simp [h1], fun r hr => ?_⟩
    by_cases h3 : r < n
    · have : (L ++ [v]).getD r 0 = L.getD r 0 := by simp [List.getD, List.getElem?_append, h1, h3]
      rw [this]; exact h2 r h3
    · have h4 : r = n := by omega
      have : (L ++ [v]).getD r 0 = v := by simp [List.getD, h4, ← h1]
      rw [this, h4]; exact hv

theorem isPerm_of_inj {n : Nat} {L : List Nat} (hl : L.length = n) (hlt : ∀ r, r < n → L.getD r 0 < n)
    (hinj : ∀ r s, r < n → s < n → L.getD r 0 = L.getD s 0 → r = s) : IsPerm n L := by
  have lt : ∀ x ∈ L, x < n := fun x hx => by
    obtain ⟨t, ht, he⟩ := List.getElem_of_mem hx
    have := hlt t (hl ▸ ht); rw [getD_eq t ht, he] at this; exact this
  have nd : L.Nodup := by
    refine List.pairwise_iff_getElem.mpr fun i j hi hj hij h => ?_
    have := hinj i j (hl ▸ hi) (hl ▸ hj) (by rw [getD_eq i hi, getD_eq j hj]; exact h)
    omega
  have p := perm_of_subset L (List.range n) nd (fun x hx => List.mem_range.mpr (lt x hx)) (by simp [hl])
  exact ⟨hl, nd, lt, fun x hx => p.mem_iff.mpr (List.mem_range.mpr hx)⟩

/-- Either a list of at most 6 frames closes `w`, or `w` is the word of a valid (perhaps unreachable) state. -/
theorem short_or_valid (w : Word 24 (Nat × Nat)) :
    (∃ l : List (Fin 24), l.length ≤ 17 ∧ ∀ x, Legal x → (∀ c ∈ l, word x c = w c) → False) ∨ ∃ W, Valid W ∧ word W = w := by
  by_cases e1 : ∀ r, ∀ hr : r < 12, ∃ l o, l < 12 ∧ o < 2 ∧ ec l o 0 = (w (fr (2*r) (by omega))).1 ∧ ec l o 1 = (w (fr (2*r+1) (by omega))).1
  case neg =>
    simp only [Classical.not_forall] at e1
    obtain ⟨r, hr, e1⟩ := e1
    refine Or.inl ⟨[fr (2*r) (by omega), fr (2*r+1) (by omega)], by simp, fun x hx h => e1 ?_⟩
    have vx := (legal_iff x hx).1
    have h0 := h _ List.mem_cons_self
    have h1 := h _ (List.mem_cons_of_mem _ List.mem_cons_self)
    exact ⟨eL x r, eO x r, vx.eLlt hr, vx.eo r, by rw [← h0]; exact (word_edge x r 0 hr (by omega)).symm, by rw [← h1]; exact (word_edge x r 1 hr (by omega)).symm⟩
  by_cases c1 : ∀ q, ∀ hq : q < 8, ∃ l o, l < 8 ∧ o < 3 ∧ cc l o 0 = (w (fr (3*q) (by omega))).2 ∧ cc l o 1 = (w (fr (3*q+1) (by omega))).2 ∧ cc l o 2 = (w (fr (3*q+2) (by omega))).2
  case neg =>
    simp only [Classical.not_forall] at c1
    obtain ⟨q, hq, c1⟩ := c1
    refine Or.inl ⟨[fr (3*q) (by omega), fr (3*q+1) (by omega), fr (3*q+2) (by omega)], by simp, fun x hx h => c1 ?_⟩
    have vx := (legal_iff x hx).1
    have h0 := h _ List.mem_cons_self
    have h1 := h _ (List.mem_cons_of_mem _ List.mem_cons_self)
    have h2 := h _ (List.mem_cons_of_mem _ (List.mem_cons_of_mem _ List.mem_cons_self))
    exact ⟨cL x q, cO x q, vx.cLlt hq, vx.co q, by rw [← h0]; exact (word_corner x q 0 hq (by omega)).symm,
      by rw [← h1]; exact (word_corner x q 1 hq (by omega)).symm, by rw [← h2]; exact (word_corner x q 2 hq (by omega)).symm⟩
  obtain ⟨ep, lep, hep⟩ := list_of 12 (fun r l => ∃ hr : r < 12, ∃ o, l < 12 ∧ o < 2 ∧ ec l o 0 = (w (fr (2*r) (by omega))).1 ∧ ec l o 1 = (w (fr (2*r+1) (by omega))).1)
    fun r hr => by obtain ⟨l, o, h⟩ := e1 r hr; exact ⟨l, hr, o, h⟩
  obtain ⟨eo, leo, heo⟩ := list_of 12 (fun r o => ∃ hr : r < 12, o < 2 ∧ ec (ep.getD r 0) o 0 = (w (fr (2*r) (by omega))).1 ∧ ec (ep.getD r 0) o 1 = (w (fr (2*r+1) (by omega))).1)
    fun r hr => by obtain ⟨_, o, _, h⟩ := hep r hr; exact ⟨o, hr, h⟩
  obtain ⟨cp, lcp, hcp⟩ := list_of 8 (fun q l => ∃ hq : q < 8, ∃ o, l < 8 ∧ o < 3 ∧ cc l o 0 = (w (fr (3*q) (by omega))).2 ∧ cc l o 1 = (w (fr (3*q+1) (by omega))).2 ∧ cc l o 2 = (w (fr (3*q+2) (by omega))).2)
    fun q hq => by obtain ⟨l, o, h⟩ := c1 q hq; exact ⟨l, hq, o, h⟩
  obtain ⟨co, lco, hco⟩ := list_of 8 (fun q o => ∃ hq : q < 8, o < 3 ∧ cc (cp.getD q 0) o 0 = (w (fr (3*q) (by omega))).2 ∧ cc (cp.getD q 0) o 1 = (w (fr (3*q+1) (by omega))).2 ∧ cc (cp.getD q 0) o 2 = (w (fr (3*q+2) (by omega))).2)
    fun q hq => by obtain ⟨_, o, _, h⟩ := hcp q hq; exact ⟨o, hq, h⟩
  have epl : ∀ r, r < 12 → ep.getD r 0 < 12 := fun r hr => by obtain ⟨_, _, h, _⟩ := hep r hr; exact h
  have cpl : ∀ q, q < 8 → cp.getD q 0 < 8 := fun q hq => by obtain ⟨_, _, h, _⟩ := hcp q hq; exact h
  have eol : ∀ r, eo.getD r 0 < 2 := fun r => by
    by_cases hr : r < 12
    · obtain ⟨_, h, _⟩ := heo r hr; exact h
    · simp [List.getD, List.getElem?_eq_none (Nat.le_trans (Nat.le_of_eq leo) (Nat.le_of_not_lt hr))]
  have col : ∀ q, co.getD q 0 < 3 := fun q => by
    by_cases hq : q < 8
    · obtain ⟨_, h, _⟩ := hco q hq; exact h
    · simp [List.getD, List.getElem?_eq_none (Nat.le_trans (Nat.le_of_eq lco) (Nat.le_of_not_lt hq))]
  -- a codeword that agrees with `w` on a whole position has the label found there
  have edge_label : ∀ x, Legal x → ∀ r, ∀ hr : r < 12, word x (fr (2*r) (by omega)) = w (fr (2*r) (by omega)) → word x (fr (2*r+1) (by omega)) = w (fr (2*r+1) (by omega)) →
      eL x r = ep.getD r 0 := fun x hx r hr h0 h1 => by
    obtain ⟨_, o, _, a1, a2, a3⟩ := hep r hr
    have vx := (legal_iff x hx).1
    exact (te1 _ (vx.eLlt hr) _ (epl r hr) _ (vx.eo r) _ a1 (by rw [a2, ← h0]; exact (word_edge x r 0 hr (by omega)).symm) (by rw [a3, ← h1]; exact (word_edge x r 1 hr (by omega)).symm)).1
  have corner_label : ∀ x, Legal x → ∀ q, ∀ hq : q < 8, word x (fr (3*q) (by omega)) = w (fr (3*q) (by omega)) → word x (fr (3*q+1) (by omega)) = w (fr (3*q+1) (by omega)) →
      cL x q = cp.getD q 0 := fun x hx q hq h0 h1 => by
    obtain ⟨_, o, _, a1, a2, a3, _⟩ := hcp q hq
    have vx := (legal_iff x hx).1
    exact (tc1 _ (vx.cLlt hq) _ (cpl q hq) _ (vx.co q) _ a1 0 (by omega) 1 (by omega) (by omega)
      (by rw [a2, ← h0]; exact (word_corner x q 0 hq (by omega)).symm) (by rw [a3, ← h1]; exact (word_corner x q 1 hq (by omega)).symm)).1
  by_cases e2 : ∀ r s, r < 12 → s < 12 → ep.getD r 0 = ep.getD s 0 → r = s
  case neg =>
    simp only [Classical.not_forall] at e2
    obtain ⟨r, s, hr, hs, he, hne⟩ := e2
    refine Or.inl ⟨[fr (2*r) (by omega), fr (2*r+1) (by omega), fr (2*s) (by omega), fr (2*s+1) (by omega)], by simp, fun x hx h => hne ?_⟩
    have g1 := edge_label x hx r hr (h _ (by simp)) (h _ (by simp))
    have g2 := edge_label x hx s hs (h _ (by simp)) (h _ (by simp))
    exact (legal_iff x hx).1.ep.inj hr hs (g1.trans (he.trans g2.symm))
  by_cases c2 : ∀ r s, r < 8 → s < 8 → cp.getD r 0 = cp.getD s 0 → r = s
  case neg =>
    simp only [Classical.not_forall] at c2
    obtain ⟨r, s, hr, hs, he, hne⟩ := c2
    refine Or.inl ⟨[fr (3*r) (by omega), fr (3*r+1) (by omega), fr (3*s) (by omega), fr (3*s+1) (by omega)], by simp, fun x hx h => hne ?_⟩
    have g1 := corner_label x hx r hr (h _ (by simp)) (h _ (by simp))
    have g2 := corner_label x hx s hs (h _ (by simp)) (h _ (by simp))
    exact (legal_iff x hx).1.cp.inj hr hs (g1.trans (he.trans g2.symm))
  refine Or.inr ⟨⟨ep, eo, cp, co⟩, ⟨isPerm_of_inj lep epl e2, leo, eol, isPerm_of_inj lcp cpl c2, lco, col⟩, funext fun t => ?_⟩
  obtain ⟨t, ht⟩ := t
  refine Prod.ext ?_ ?_
  · obtain ⟨_, _, a1, a2⟩ := heo (t/2) (by omega)
    show ec (ep.getD (t/2) 0) (eo.getD (t/2) 0) (t%2) = _
    rcases Nat.mod_two_eq_zero_or_one t with h | h
    · rw [h, a1]; congr 2; apply Fin.ext; show 2*(t/2) = t; omega
    · rw [h, a2]; congr 2; apply Fin.ext; show 2*(t/2)+1 = t; omega
  · obtain ⟨_, _, a1, a2, a3⟩ := hco (t/3) (by omega)
    show cc (cp.getD (t/3) 0) (co.getD (t/3) 0) (t%3) = _
    have : t%3 = 0 ∨ t%3 = 1 ∨ t%3 = 2 := by omega
    rcases this with h | h | h
    · rw [h, a1]; congr 2; apply Fin.ext; show 3*(t/3) = t; omega
    · rw [h, a2]; congr 2; apply Fin.ext; show 3*(t/3)+1 = t; omega
    · rw [h, a3]; congr 2; apply Fin.ext; show 3*(t/3)+2 = t; omega

theorem shares : ∀ l, l < 12 → ∀ o, o < 2 → ∀ c, (ec l 0 0 = c ∨ ec l 0 1 = c) → ∃ a, a < 2 ∧ ec l o (1 - a) = c := by
  have T : ∀ (l : Fin 12) (o : Fin 2) (c : Fin 6), (ec l.val 0 0 = c.val ∨ ec l.val 0 1 = c.val) → ∃ a : Fin 2, ec l.val o.val (1 - a.val) = c.val := by decide +kernel
  have R : ∀ l : Fin 12, ec l.val 0 0 < 6 ∧ ec l.val 0 1 < 6 := by decide +kernel
  intro l hl o ho c hc
  have hc6 : c < 6 := by have := R ⟨l, hl⟩; simp only at this; omega
  obtain ⟨a, ha⟩ := T ⟨l, hl⟩ ⟨o, ho⟩ ⟨c, hc6⟩ hc
  exact ⟨a.val, a.isLt, ha⟩

theorem partner_lt : ∀ l, l < 12 → ∀ o, o < 2 → ∀ a, a < 2 → ec l o a < 6 := by decide +kernel

theorem closing_valid (W : Cube) (hW : Valid W) : ∃ l : List (Fin 24), l.length ≤ 17 ∧
    ∀ x y, Legal x → Legal y → Within2 (word x) (word W) → Within2 (word y) (word W) →
      (∀ c ∈ l, word x c = word W c) → (∀ c ∈ l, word y c = word W c) → x = y := by
  have agr : ∀ x, Within2 (word x) (word W) → ∃ i j, Agree W x i j j := fun x ⟨i, j, h⟩ =>
    ⟨i, j, agree_of_word fun t h1 h2 _ => (h t h1 h2).symm⟩
  have cs : ∀ x, Legal x → Within2 (word x) (word W) → (∀ q, q < 8 → SameC W x q) ∧ odd W.cp = odd x.ep := fun x hx h => by
    obtain ⟨i, j, H⟩ := agr x h
    obtain ⟨vx, _, _, sx⟩ := legal_iff x hx
    have := corner_same_two hW vx H
    exact ⟨this, by rw [sx, same_sign hW vx this]⟩
  by_cases hs : odd W.ep = odd W.cp
  · -- equal signs: only one flip is possible, seen on the even frames
    refine ⟨(List.range 12).attach.map fun r => fr (2*r.val) (by have := List.mem_range.mp r.property; omega), by simp, fun x y hx hy h1 h2 e1 e2 => ?_⟩
    have key : ∀ x, Legal x → Within2 (word x) (word W) → (∀ c ∈ (List.range 12).attach.map (fun r => fr (2*r.val) (by have := List.mem_range.mp r.property; omega)), word x c = word W c) → W = x := fun x hx h1 e1 => by
      obtain ⟨c, sg⟩ := cs x hx h1
      obtain ⟨i, j, H⟩ := agr x h1
      have vx := (legal_iff x hx).1
      have hl := labels_two hW vx (hs.trans sg) (r := i.val/2) (s := j.val/2) (by omega) (by omega) fun t ht a b => (edge_same hW vx H ht a b b).1
      refine state_ext hW vx (fun r hr => ⟨hl r hr, ?_⟩) c
      have := e1 (fr (2*r) (by omega)) (List.mem_map.mpr ⟨⟨r, List.mem_range.mpr hr⟩, List.mem_attach _ _, rfl⟩)
      have := congrArg Prod.fst this
      have e3 := (word_edge x r 0 hr (by omega)).symm.trans (this.trans (word_edge W r 0 hr (by omega)))
      rw [← hl r hr] at e3
      exact (te2 _ (hW.eLlt hr) _ (vx.eo r) _ (hW.eo r) 0 (by omega) e3).symm
    exact (key x hx h1 e1).symm.trans (key y hy h2 e2)
  · -- opposite signs: exchanges of two labels, inside the classes given by the partner colour
    have pick : ∀ l, l < 12 → ∀ c, (ec l 0 0 = c ∨ ec l 0 1 = c) → ∃ f : Fin 24, eL W (f.val/2) = l ∧ ec (eL W (f.val/2)) (eO W (f.val/2)) (1 - f.val%2) = c := fun l hl c hc => by
      obtain ⟨r, hr, he⟩ := hW.ep.surj hl
      obtain ⟨a, ha, h⟩ := shares l hl (eO W r) (hW.eo r) c hc
      refine ⟨⟨2*r+a, by omega⟩, ?_, ?_⟩
      · simp only [show (2*r+a)/2 = r by omega]; exact he
      · simp only [show (2*r+a)/2 = r by omega, show (2*r+a)%2 = a by omega]
        have : eL W r = l := he
        rw [this]; exact h
    obtain ⟨a0, l0, p0⟩ := pick 0 (by omega) 0 (by decide)
    obtain ⟨a1, l1, p1⟩ := pick 1 (by omega) 0 (by decide)
    obtain ⟨a2, l2, p2⟩ := pick 4 (by omega) 1 (by decide)
    obtain ⟨a3, l3, p3⟩ := pick 5 (by omega) 2 (by decide)
    obtain ⟨a4, l4, p4⟩ := pick 6 (by omega) 3 (by decide)
    obtain ⟨a5, l5, p5⟩ := pick 2 (by omega) 4 (by decide)
    obtain ⟨a6, l6, p6⟩ := pick 3 (by omega) 5 (by decide)
    have ne : ∀ {a b : Fin 24} {m n : Nat}, eL W (a.val/2) = m → eL W (b.val/2) = n → m ≠ n → a ≠ b := fun h1 h2 h3 h => h3 (by rw [← h1, ← h2, h])
    have hU : [a0,a1,a2,a3,a4,a5,a6].Nodup := by
      simp only [List.nodup_cons, List.mem_cons, List.not_mem_nil, or_false, not_or, not_false_eq_true, List.nodup_nil, and_true]
      refine ⟨⟨ne l0 l1 ?_, ne l0 l2 ?_, ne l0 l3 ?_, ne l0 l4 ?_, ne l0 l5 ?_, ne l0 l6 ?_⟩, ⟨ne l1 l2 ?_, ne l1 l3 ?_, ne l1 l4 ?_, ne l1 l5 ?_, ne l1 l6 ?_⟩,
        ⟨ne l2 l3 ?_, ne l2 l4 ?_, ne l2 l5 ?_, ne l2 l6 ?_⟩, ⟨ne l3 l4 ?_, ne l3 l5 ?_, ne l3 l6 ?_⟩, ⟨ne l4 l5 ?_, ne l4 l6 ?_⟩, ne l5 l6 ?_⟩ <;> omega
    refine ⟨(List.finRange 24).filter fun t => decide (t ∉ [a0,a1,a2,a3,a4,a5,a6]), ?_, fun x y hx hy h1 h2 e1 e2 => ?_⟩
    · have hn : ((List.finRange 24).filter (fun t => decide (t ∉ [a0,a1,a2,a3,a4,a5,a6])) ++ [a0,a1,a2,a3,a4,a5,a6]).Nodup :=
        List.nodup_append.mpr ⟨(List.nodup_finRange 24).filter _, hU, fun a ha b hb hab => by
          have := (List.mem_filter.mp ha).2
          simp only [decide_eq_true_eq] at this
          exact this (hab ▸ hb)⟩
      have := List.Nodup.length_le_of_subset hn (l₂ := List.finRange 24) (fun a _ => List.mem_finRange a)
      rw [List.length_append, List.length_finRange] at this
      simp only [List.length_cons, List.length_nil] at this
      omega
    · -- a codeword that agrees outside the seven frames differs from `W` exactly on `a0` and `a1`
      have key : ∀ x, Legal x → Within2 (word x) (word W) → (∀ c ∈ (List.finRange 24).filter (fun t => decide (t ∉ [a0,a1,a2,a3,a4,a5,a6])), word x c = word W c) →
          ∀ t, t ≠ a0 → t ≠ a1 → word x t = word W t := fun x hx h1 e1 => by
        obtain ⟨c, sg⟩ := cs x hx h1
        have vx := (legal_iff x hx).1
        obtain ⟨i, j, h⟩ := h1
        have H : Agree W x i j j := agree_of_word fun t h1 h2 _ => (h t h1 h2).symm
        have hr : i.val/2 < 12 := by omega
        have hs' : j.val/2 < 12 := by omega
        have eqs : (∀ t, t < 12 → eL W t = eL x t) → False := fun h2 => hs (by
          rw [sg, list_ext (hW.ep.len.trans vx.ep.len.symm) fun t ht => h2 t (hW.ep.len ▸ ht)])
        have off := fun t (ht : t < 12) (h1 : t ≠ i.val/2) (h2 : t ≠ j.val/2) => (edge_same hW vx H ht h1 h2 h2).1
        have same : eL x (i.val/2) = eL W (i.val/2) → eL x (j.val/2) = eL W (j.val/2) → False := fun g1 g2 => eqs fun t ht => by
          by_cases h1 : t = i.val/2
          · rw [h1]; exact g1.symm
          · by_cases h2 : t = j.val/2
            · rw [h2]; exact g2.symm
            · exact off t ht h1 h2
        have hx1 : eL x (i.val/2) = eL W (j.val/2) ∧ eL x (j.val/2) = eL W (i.val/2) :=
          (hW.ep.agree_two vx.ep hr hs' off).resolve_left fun g => same g.1 g.2
        have rs : i.val/2 ≠ j.val/2 := fun g => same (hx1.1.trans (by rw [g])) (hx1.2.trans (by rw [g]))
        have lne : eL W (i.val/2) ≠ eL W (j.val/2) := fun g => rs (hW.ep.inj hr hs' g)
        have g1 := H.edge hr (a := 1 - i.val%2) (by omega) (by omega) (by omega) (by omega)
        have g2 := H.edge hs' (a := 1 - j.val%2) (by omega) (by omega) (by omega) (by omega)
        have di : word x i ≠ word W i := fun g => by
          have g3 := congrArg Prod.fst g
          change edgeColour x i = edgeColour W i at g3
          rw [edge_at, edge_at] at g3
          have T := te1 _ (vx.eLlt hr) _ (hW.eLlt hr) _ (vx.eo (i.val/2)) _ (hW.eo (i.val/2))
          have : eL x (i.val/2) = eL W (i.val/2) := by
            rcases Nat.mod_two_eq_zero_or_one i.val with h | h <;> rw [h] at g1 g3
            · exact (T g3 g1.symm).1
            · exact (T g1.symm g3).1
          exact lne (this.symm.trans hx1.1)
        have dj : word x j ≠ word W j := fun g => by
          have g3 := congrArg Prod.fst g
          change edgeColour x j = edgeColour W j at g3
          rw [edge_at, edge_at] at g3
          have T := te1 _ (vx.eLlt hs') _ (hW.eLlt hs') _ (vx.eo (j.val/2)) _ (hW.eo (j.val/2))
          have : eL x (j.val/2) = eL W (j.val/2) := by
            rcases Nat.mod_two_eq_zero_or_one j.val with h | h <;> rw [h] at g2 g3
            · exact (T g3 g2.symm).1
            · exact (T g2.symm g3).1
          exact lne (hx1.2.symm.trans this)
        have mem : ∀ f, word x f ≠ word W f → f ∈ [a0,a1,a2,a3,a4,a5,a6] := fun f hf => Classical.byContradiction fun g =>
          hf (e1 f (List.mem_filter.mpr ⟨List.mem_finRange f, by simpa using g⟩))
        rw [hx1.1] at g1; rw [hx1.2] at g2
        have pp := ts _ (hW.eLlt hr) _ (hW.eLlt hs') lne _ (hW.eo (i.val/2)) _ (hW.eo (j.val/2)) _ (vx.eo (i.val/2)) _ (vx.eo (j.val/2))
          (1 - i.val%2) (by omega) (1 - j.val%2) (by omega) g1 g2
        have ij : i ≠ j := fun g => rs (by rw [g])
        have final : (i = a0 ∨ i = a1) ∧ (j = a0 ∨ j = a1) := by
          have mi := mem i di
          have mj := mem j dj
          clear e1 h g1 g2 H off same eqs mem di dj hx1
          simp only [List.mem_cons, List.not_mem_nil, or_false] at mi mj
          rcases mi with m | m | m | m | m | m | m <;> rcases mj with m' | m' | m' | m' | m' | m' | m' <;>
            first
            | exact ⟨Or.inl m, Or.inl m'⟩
            | exact ⟨Or.inl m, Or.inr m'⟩
            | exact ⟨Or.inr m, Or.inl m'⟩
            | exact ⟨Or.inr m, Or.inr m'⟩
            | exact absurd (m.trans m'.symm) ij
            | (exfalso; rw [m, m'] at pp; omega)
        intro t t1 t2
        exact h t (fun g => final.1.elim (fun f => t1 (g.trans f)) (fun f => t2 (g.trans f)))
          (fun g => final.2.elim (fun f => t1 (g.trans f)) (fun f => t2 (g.trans f)))
      exact word_dist3 hx hy ⟨a0, a1, fun t t1 t2 => (key x hx h1 e1 t t1 t2).trans (key y hy h2 e2 t t1 t2).symm⟩

theorem cube_closing (w : Word 24 (Nat × Nat)) : ∃ l : List (Fin 24), l.length ≤ 17 ∧
    ∀ x y, CubeWords x → CubeWords y → Within2 x w → Within2 y w → x ≠ y → ∃ k ∈ l, x k ≠ y k := by
  rcases short_or_valid w with ⟨l, h1, h2⟩ | ⟨W, h1, h2⟩
  · exact ⟨l, h1, closing_of_cover w l fun x y hx _ _ _ h _ => (h2 x hx h).elim⟩
  · subst h2
    obtain ⟨l, h3, h4⟩ := closing_valid W h1
    exact ⟨l, h3, closing_of_cover _ l h4⟩

/-- The cube code satisfies the hypotheses of the switched policy. -/
theorem cube_code : Code CubeWords 2 17 where
  dist3 := fun x' y' ⟨x, hx, ex⟩ ⟨y, hy, ey⟩ h => by subst ex; subst ey; exact congrArg word (word_dist3 hx hy h)
  rivals := fun w u' j ⟨u, hu, eu⟩ hj h => by
    subst eu
    obtain ⟨L, h1, h2, h3⟩ := cube_rivals w u hu j hj h
    refine ⟨L.map word, by simpa using h1, fun y hy => ?_, fun y' ⟨y, hy, ey⟩ hw hne => ?_⟩
    · obtain ⟨z, hz, ez⟩ := List.mem_map.mp hy
      subst ez
      obtain ⟨a, b, c⟩ := h2 z hz
      exact ⟨⟨z, a, rfl⟩, fun h => b (word_dist3 a hu ⟨0, 0, fun k _ _ => congrFun h k⟩), c⟩
    · subst ey
      exact List.mem_map.mpr ⟨y, h3 y ⟨hy, fun h => hne (congrArg word h), hw⟩, rfl⟩
  closing := fun w _ => cube_closing w

/-- States that differ in at most three frames, all among the first four, are equal. -/
theorem first_rows {x y : Cube} {i j k : Fin 24} (hx : Legal x) (hy : Legal y) (H : Agree x y i j k)
    (h4 : ∀ t : Fin 24, 4 ≤ t.val → word x t = word y t) : x = y := by
  obtain ⟨vx, ex, cx, sx⟩ := legal_iff x hx
  obtain ⟨vy, ey, cy, sy⟩ := legal_iff y hy
  have hc := corner_same_three vx vy cx cy H
  have hs : odd x.ep = odd y.ep := by rw [sx, sy, same_sign vx vy hc]
  have hl := labels_two vx vy hs (r := 0) (s := 1) (by omega) (by omega) fun t ht h1 h2 => by
    have e0 := congrArg Prod.fst (h4 (fr (2*t+0) (by omega)) (by show 4 ≤ 2*t+0; omega))
    have e1 := congrArg Prod.fst (h4 (fr (2*t+1) (by omega)) (by show 4 ≤ 2*t+1; omega))
    rw [word_edge x t 0 ht (by omega), word_edge y t 0 ht (by omega)] at e0
    rw [word_edge x t 1 ht (by omega), word_edge y t 1 ht (by omega)] at e1
    exact (te1 _ (vx.eLlt ht) _ (vy.eLlt ht) _ (vx.eo t) _ (vy.eo t) e0 e1).1
  exact state_ext vx vy (flips vx vy ex ey H hl) hc

end CubeCode

#print axioms CubeCode.cube_code
