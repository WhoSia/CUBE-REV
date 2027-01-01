/-
  CUBE-REV 0.30: the scaled-distance metric-noise family `S(m, h)`
  (`papers/0.30/20261230_FIXED_SCHEDULE_RATE.md`, section
  "Sharpened lower bound for the metric-noise gap", 2027-01-02).

  Hypotheses `(k, b) : Fin m × Bool`, all residual `h`, distinct labels, `m >= 2`, `h >= 1`.
  Queries (cost 1 each):
    `A`   : replies `Fin m`, true answer `k`, `d(a, z) = h` for `a != z` (scaled discrete metric);
    `B_t` : replies `Bool`, true answer `b` when `k = t` else `false`, unit discrete metric.
  A reply adds `d(true answer, reply)` hits to the hypothesis.

  Proved here (no Mathlib, no `sorry`, no `native_decide`):
    adaptive cost  `A(r) = 2h`  (`win_allH` and `not_win_allH`),
    fixed cost     `F_int(r) = 1 + m (2h - 1)`  (`fixed_upper` and `fixed_lower`).
  Hence `F_int / A = m - (m - 1) / (2h)`, which tends to `m = M / 2` as `h -> infinity`.
-/

namespace MetricNoiseGap

attribute [local instance] Classical.propDecidable

/-- Hypotheses `(k, b)`: address `k` and bit `b` (`false` = 0, `true` = 1). -/
abbrev Hyp (m : Nat) := Fin m × Bool

/-! ### Finite sums over `Fin m` -/

section Sums

variable {m : Nat}

/-- Sum of `g` over a list of addresses. -/
def total (l : List (Fin m)) (g : Fin m → Nat) : Nat := l.foldr (fun i s => g i + s) 0

/-- Sum of `g` over all `m` addresses. -/
def sumF (g : Fin m → Nat) : Nat := total (List.finRange m) g

/-- Point update of a function on addresses. -/
def fupd (g : Fin m → Nat) (p : Fin m) (v : Nat) : Fin m → Nat :=
  fun i => if i = p then v else g i

theorem total_le {f g : Fin m → Nat} (H : ∀ i, f i ≤ g i) (l : List (Fin m)) :
    total l f ≤ total l g := by
  induction l with
  | nil => simp [total]
  | cons a l ih =>
    simp only [total, List.foldr_cons] at ih ⊢
    have := H a
    omega

theorem total_const (K : Nat) (l : List (Fin m)) : total l (fun _ => K) = l.length * K := by
  induction l with
  | nil => simp [total]
  | cons a l ih =>
    simp only [total, List.foldr_cons, List.length_cons] at ih ⊢
    rw [ih, Nat.succ_mul]
    omega

theorem mem_finRange : ∀ {n : Nat} (i : Fin n), i ∈ List.finRange n
  | 0, i => i.elim0
  | _ + 1, i => by
    rw [List.finRange_succ]
    refine Fin.cases ?_ ?_ i
    · simp
    · intro j
      simp only [List.mem_cons, List.mem_map]
      exact Or.inr ⟨j, mem_finRange j, rfl⟩

theorem nodup_finRange : ∀ n : Nat, (List.finRange n).Nodup
  | 0 => by simp [List.finRange_zero]
  | n + 1 => by
    rw [List.finRange_succ]
    rw [List.nodup_cons]
    constructor
    · intro h
      rw [List.mem_map] at h
      obtain ⟨a, _, ha⟩ := h
      exact Fin.succ_ne_zero a ha
    · have hm := List.Pairwise.map (f := Fin.succ) (R := fun a b : Fin n => a ≠ b)
        (S := fun a b : Fin (n + 1) => a ≠ b)
        (fun a b hab h => hab (Fin.succ_inj.mp h)) (nodup_finRange n)
      exact hm

theorem total_upd_not_mem (g : Fin m → Nat) (p : Fin m) (v : Nat) (l : List (Fin m))
    (h : p ∉ l) : total l (fupd g p v) = total l g := by
  induction l with
  | nil => simp [total]
  | cons a l ih =>
    simp only [List.mem_cons, not_or] at h
    simp only [total, List.foldr_cons] at ih ⊢
    rw [ih h.2]
    unfold fupd
    rw [if_neg (fun h' => h.1 h'.symm)]

theorem total_upd (g : Fin m → Nat) (p : Fin m) (v : Nat) (l : List (Fin m))
    (hn : l.Nodup) (h : p ∈ l) : total l (fupd g p v) + g p = total l g + v := by
  induction l with
  | nil => cases h
  | cons a l ih =>
    rw [List.nodup_cons] at hn
    by_cases hp : p = a
    · subst hp
      have h2 := total_upd_not_mem g p v l hn.1
      simp only [total, List.foldr_cons] at h2 ⊢
      rw [h2]
      unfold fupd
      rw [if_pos rfl]
      omega
    · have := ih hn.2 ((List.mem_cons.mp h).resolve_left hp)
      simp only [total, List.foldr_cons] at this ⊢
      have h2 : fupd g p v a = g a := by unfold fupd; rw [if_neg (fun h' => hp h'.symm)]
      rw [h2]
      omega

theorem sumF_le {f g : Fin m → Nat} (H : ∀ i, f i ≤ g i) : sumF f ≤ sumF g :=
  total_le H _

theorem sumF_const (K : Nat) : sumF (fun _ : Fin m => K) = m * K := by
  unfold sumF
  rw [total_const, List.length_finRange]

theorem sumF_upd (g : Fin m → Nat) (p : Fin m) (v : Nat) :
    sumF (fupd g p v) + g p = sumF g + v :=
  total_upd g p v _ (nodup_finRange m) (mem_finRange p)

theorem sumF_zero : sumF (fun _ : Fin m => 0) = 0 := by
  have := sumF_const (m := m) 0
  simpa using this

theorem sumF_one (g : Fin m → Nat) (i : Fin m) : g i ≤ sumF g := by
  have h := sumF_upd g i 0
  omega

theorem sumF_ind (t : Fin m) (v : Nat) :
    sumF (fun k : Fin m => if k = t then v else 0) = v := by
  have h := sumF_upd (fun _ : Fin m => 0) t v
  rw [sumF_zero] at h
  have hc : sumF (fun k : Fin m => if k = t then v else 0) = sumF (fupd (fun _ : Fin m => 0) t v) := by
    unfold sumF total fupd
    congr 1
  omega

end Sums

section Game

variable {m : Nat}

/-- Hit vector of the address query `A` with reply `a`: `h` on every other address. -/
def hitA (h : Nat) (a : Fin m) (x : Hyp m) : Nat := if x.1 = a then 0 else h

/-- True answer of `B_t` for hypothesis `(k, b)`. -/
def trueB (t : Fin m) (x : Hyp m) : Bool := if x.1 = t then x.2 else false

/-- Hit vector of `B_t` with reply `rep`: unit discrete metric around the true answer. -/
def hitB (t : Fin m) (rep : Bool) (x : Hyp m) : Nat := if rep = trueB t x then 0 else 1

/-- Residuals after asking `A` and receiving reply `a`. -/
def stepA (h : Nat) (r : Hyp m → Nat) (a : Fin m) : Hyp m → Nat :=
  fun x => r x - hitA h a x

/-- Residuals after asking `B_t` and receiving reply `rep`. -/
def stepB (r : Hyp m → Nat) (t : Fin m) (rep : Bool) : Hyp m → Nat :=
  fun x => r x - hitB t rep x

/-- All residuals equal `h`. -/
def allH (m h : Nat) : Hyp m → Nat := fun _ => h

/-- At most one hypothesis is still alive. -/
def Closed (r : Hyp m → Nat) : Prop := ∀ x y, 0 < r x → 0 < r y → x = y

/-- The adaptive elimination game: the questioner can close the state `r` at cost at most `d`
(each query costs 1). -/
inductive Win (m h : Nat) : (Hyp m → Nat) → Nat → Prop
  | closed {r : Hyp m → Nat} (d : Nat) : Closed r → Win m h r d
  | askA {r : Hyp m → Nat} {d : Nat} :
      (∀ a : Fin m, Win m h (stepA h r a) d) → Win m h r (d + 1)
  | askB {r : Hyp m → Nat} {d : Nat} (t : Fin m) :
      (∀ rep : Bool, Win m h (stepB r t rep) d) → Win m h r (d + 1)

/-- `r` lives on the two hypotheses `(a, false)`, `(a, true)` with residuals `x`, `y`. -/
def PairState (a : Fin m) (x y : Nat) (r : Hyp m → Nat) : Prop :=
  r (a, false) = x ∧ r (a, true) = y ∧
    ∀ z : Hyp m, z ≠ (a, false) → z ≠ (a, true) → r z = 0

/-- **Adaptive upper bound, pair stage**: on `(a, false)`, `(a, true)` with residuals `x`, `y`,
`B_a` closes the game in `x + y - 1` queries. -/
theorem win_pair (h : Nat) (a : Fin m) (n : Nat) :
    ∀ (x y : Nat) (r : Hyp m → Nat), x + y = n →
      PairState a x y r → Win m h r (x + y - 1) :=
  Nat.strongRecOn n (fun n ih x y r hsum hst => by
    by_cases hzero : x = 0 ∨ y = 0
    · -- at most one hypothesis alive: already closed
      refine Win.closed _ ?_
      intro u v hu hv
      obtain ⟨r1, r2, r3⟩ := hst
      have hu1 : u = (a, false) ∨ u = (a, true) := by
        by_cases h1 : u = (a, false)
        · exact Or.inl h1
        · by_cases h2 : u = (a, true)
          · exact Or.inr h2
          · exact absurd (r3 u h1 h2) (by omega)
      have hv1 : v = (a, false) ∨ v = (a, true) := by
        by_cases h1 : v = (a, false)
        · exact Or.inl h1
        · by_cases h2 : v = (a, true)
          · exact Or.inr h2
          · exact absurd (r3 v h1 h2) (by omega)
      rcases hzero with hx | hy
      · have hx0 : r (a, false) = 0 := by omega
        have hu' : u = (a, true) := by
          rcases hu1 with hu1 | hu1
          · rw [hu1, hx0] at hu; omega
          · exact hu1
        have hv' : v = (a, true) := by
          rcases hv1 with hv1 | hv1
          · rw [hv1, hx0] at hv; omega
          · exact hv1
        rw [hu', hv']
      · have hy0 : r (a, true) = 0 := by omega
        have hu' : u = (a, false) := by
          rcases hu1 with hu1 | hu1
          · exact hu1
          · rw [hu1, hy0] at hu; omega
        have hv' : v = (a, false) := by
          rcases hv1 with hv1 | hv1
          · exact hv1
          · rw [hv1, hy0] at hv; omega
        rw [hu', hv']
    · -- both residuals are positive: ask `B_a`
      have hx : 0 < x := Nat.pos_of_ne_zero (fun h => hzero (Or.inl h))
      have hy : 0 < y := Nat.pos_of_ne_zero (fun h => hzero (Or.inr h))
      obtain ⟨r1, r2, r3⟩ := hst
      have hstep : ∀ rep : Bool, Win m h (stepB r a rep) (x + y - 1 - 1) := by
        intro rep
        cases rep with
        | false =>
          have hst' : PairState a x (y - 1) (stepB r a false) := by
            refine ⟨?_, ?_, ?_⟩
            · unfold stepB hitB trueB
              rw [r1]; simp
            · unfold stepB hitB trueB
              rw [r2]; simp
            · intro z hz1 hz2
              unfold stepB hitB
              rw [r3 z hz1 hz2]; omega
          have := ih (x + (y - 1)) (by omega) x (y - 1) (stepB r a false) rfl hst'
          have he : x + (y - 1) - 1 = x + y - 1 - 1 := by omega
          rwa [he] at this
        | true =>
          have hst' : PairState a (x - 1) y (stepB r a true) := by
            refine ⟨?_, ?_, ?_⟩
            · unfold stepB hitB trueB
              rw [r1]; simp
            · unfold stepB hitB trueB
              rw [r2]; simp
            · intro z hz1 hz2
              unfold stepB hitB
              rw [r3 z hz1 hz2]; omega
          have := ih ((x - 1) + y) (by omega) (x - 1) y (stepB r a true) rfl hst'
          have he : (x - 1) + y - 1 = x + y - 1 - 1 := by omega
          rwa [he] at this
      have hW := Win.askB (m := m) (h := h) (r := r) (d := x + y - 1 - 1) a hstep
      have he : x + y - 1 - 1 + 1 = x + y - 1 := by omega
      rwa [he] at hW)

/-- **Adaptive upper bound**: `A(all h) <= 2h`. Ask `A` once, then `B_a` `2h - 1` times. -/
theorem win_allH (hh : 1 ≤ h) : Win m h (allH m h) (2 * h) := by
  have hstep : ∀ a : Fin m, Win m h (stepA h (allH m h) a) (2 * h - 1) := by
    intro a
    have hst : PairState a h h (stepA h (allH m h) a) := by
      refine ⟨?_, ?_, ?_⟩
      · simp [stepA, allH, hitA]
      · simp [stepA, allH, hitA]
      · intro z hz1 hz2
        have hk : z.1 ≠ a := by
          intro hka
          cases hb : z.2
          · exact hz1 (Prod.ext hka hb)
          · exact hz2 (Prod.ext hka hb)
        simp [stepA, allH, hitA, hk]
    have hW := win_pair h a (h + h) h h (stepA h (allH m h) a) rfl hst
    have he : h + h - 1 = 2 * h - 1 := by omega
    rwa [he] at hW
  have hW := Win.askA (m := m) (h := h) (r := allH m h) (d := 2 * h - 1) hstep
  have he : 2 * h - 1 + 1 = 2 * h := by omega
  rwa [he] at hW

end Game

section Invariant

variable {m : Nat}

/-- Address `0`. -/
def z0 (hm : 2 ≤ m) : Fin m := ⟨0, by omega⟩

/-- Every address other than `0` is dead. -/
def deadOthers (r : Hyp m → Nat) : Prop :=
  ∀ k : Fin m, k.val ≠ 0 → r (k, false) = 0 ∧ r (k, true) = 0

/-- Type I states: only address `0` survives, and its two residuals differ by at most 1. -/
def S1 (hm : 2 ≤ m) (r : Hyp m → Nat) : Prop :=
  deadOthers r ∧
    (r (z0 hm, false) = r (z0 hm, true) ∨
      r (z0 hm, false) = r (z0 hm, true) + 1 ∨
      r (z0 hm, true) = r (z0 hm, false) + 1)

/-- Type II states: every address has the same `false` residual `a`, and the `0` address has
`true` residual `a` or `a - 1`. -/
def S2 (hm : 2 ≤ m) (r : Hyp m → Nat) : Prop :=
  (∀ k : Fin m, r (k, false) = r (z0 hm, false)) ∧
    (r (z0 hm, false) = r (z0 hm, true) ∨ r (z0 hm, false) = r (z0 hm, true) + 1)

/-- Adversary invariant: residuals at most `h`, and type I or type II. -/
def InS (hm : 2 ≤ m) (h : Nat) (r : Hyp m → Nat) : Prop :=
  (∀ x : Hyp m, r x ≤ h) ∧ (S1 hm r ∨ S2 hm r)

/-- Total `true`-residual deficit of the non-zero addresses. -/
def deficit (hm : 2 ≤ m) (r : Hyp m → Nat) : Nat :=
  sumF (fun k : Fin m => if k.val = 0 then 0 else r (z0 hm, false) - r (k, true))

/-- Adversary potential. -/
noncomputable def V (hm : 2 ≤ m) (r : Hyp m → Nat) : Nat :=
  if Closed r then 0
    else if deadOthers r then r (z0 hm, false) + r (z0 hm, true) - 1
    else r (z0 hm, false) + r (z0 hm, true) - deficit hm r

end Invariant

section Step

variable {m : Nat}

theorem hitB_false (t : Fin m) (x : Hyp m) :
    hitB t false x = if x = (t, true) then 1 else 0 := by
  rcases x with ⟨k, b⟩
  unfold hitB trueB
  by_cases h1 : k = t
  · subst h1
    cases b <;> simp
  · have hne : (k, b) ≠ (t, true) := fun h => h1 (congrArg Prod.fst h)
    simp [h1, hne]

theorem hitB_true (t : Fin m) (x : Hyp m) :
    hitB t true x = if x = (t, true) then 0 else 1 := by
  rcases x with ⟨k, b⟩
  unfold hitB trueB
  by_cases h1 : k = t
  · subst h1
    cases b <;> simp
  · have hne : (k, b) ≠ (t, true) := fun h => h1 (congrArg Prod.fst h)
    simp [h1, hne]

theorem stepB_false (t : Fin m) (r : Hyp m → Nat) (x : Hyp m) :
    stepB r t false x = r x - (if x = (t, true) then 1 else 0) := by
  unfold stepB
  rw [hitB_false]

theorem stepB_true (t : Fin m) (r : Hyp m → Nat) (x : Hyp m) :
    stepB r t true x = r x - (if x = (t, true) then 0 else 1) := by
  unfold stepB
  rw [hitB_true]

theorem stepA_same (h : Nat) (r : Hyp m → Nat) (a : Fin m) (x : Hyp m) (hx : x.1 = a) :
    stepA h r a x = r x := by
  unfold stepA hitA
  rw [if_pos hx, Nat.sub_zero]

theorem stepA_other (h : Nat) (r : Hyp m → Nat) (a : Fin m) (x : Hyp m) (hx : x.1 ≠ a) :
    stepA h r a x = r x - h := by
  unfold stepA hitA
  rw [if_neg hx]

theorem V_of_closed (hm : 2 ≤ m) {r : Hyp m → Nat} (hc : Closed r) : V hm r = 0 := by
  unfold V
  rw [if_pos hc]

theorem V_of_not_closed_not_dead (hm : 2 ≤ m) {r : Hyp m → Nat} (hc : ¬ Closed r)
    (hd : ¬ deadOthers r) :
    V hm r = r (z0 hm, false) + r (z0 hm, true) - deficit hm r := by
  unfold V
  rw [if_neg hc, if_neg hd]

theorem V_of_not_closed_dead (hm : 2 ≤ m) {r : Hyp m → Nat} (hc : ¬ Closed r)
    (hd : deadOthers r) :
    V hm r = r (z0 hm, false) + r (z0 hm, true) - 1 := by
  unfold V
  rw [if_neg hc, if_pos hd]

/-- Type I closed states have total address-0 residual at most one. -/
theorem S1_closed_sum_le_one (hm : 2 ≤ m) {r : Hyp m → Nat} (hS1 : S1 hm r) (hc : Closed r) :
    r (z0 hm, false) + r (z0 hm, true) ≤ 1 := by
  obtain ⟨hdead, hab⟩ := hS1
  have hnot : ¬ (0 < r (z0 hm, false) ∧ 0 < r (z0 hm, true)) := by
    intro hboth
    have := hc (z0 hm, false) (z0 hm, true) hboth.1 hboth.2
    exact absurd this (by simp)
  omega

/-- With only address `0` possibly alive, `(z0, false)` dead forces every live hypothesis to be
`(z0, true)`. -/
theorem alive_eq_true_of_deadOthers (hm : 2 ≤ m) {r : Hyp m → Nat} (hdead : deadOthers r)
    (h0 : r (z0 hm, false) = 0) {u : Hyp m} (hu : 0 < r u) : u = (z0 hm, true) := by
  rcases u with ⟨k, b⟩
  by_cases hk : k.val = 0
  · have hke : k = z0 hm := Fin.ext hk
    subst hke
    cases b with
    | false => omega
    | true => rfl
  · have hd := hdead k hk
    cases b with
    | false => rw [hd.1] at hu; omega
    | true => rw [hd.2] at hu; omega

/-- With only address `0` possibly alive, `(z0, true)` dead forces every live hypothesis to be
`(z0, false)`. -/
theorem alive_eq_false_of_deadOthers (hm : 2 ≤ m) {r : Hyp m → Nat} (hdead : deadOthers r)
    (h1 : r (z0 hm, true) = 0) {u : Hyp m} (hu : 0 < r u) : u = (z0 hm, false) := by
  rcases u with ⟨k, b⟩
  by_cases hk : k.val = 0
  · have hke : k = z0 hm := Fin.ext hk
    subst hke
    cases b with
    | false => rfl
    | true => omega
  · have hd := hdead k hk
    cases b with
    | false => rw [hd.1] at hu; omega
    | true => rw [hd.2] at hu; omega

/-- Every live hypothesis has address `0` when the others are dead. -/
theorem addr_eq_z0_of_deadOthers (hm : 2 ≤ m) {r : Hyp m → Nat} (hdead : deadOthers r)
    {u : Hyp m} (hu : 0 < r u) : u.1 = z0 hm := by
  rcases u with ⟨k, b⟩
  by_cases hk : k.val = 0
  · exact Fin.ext hk
  · have hd := hdead k hk
    cases b with
    | false => rw [hd.1] at hu; omega
    | true => rw [hd.2] at hu; omega

/-- The core of the adversary step for type I: the answer to a query is invariant except that the
sum of the two address-0 residuals drops by at most one. -/
theorem step_S1 (hm : 2 ≤ m) {h : Nat} {r : Hyp m → Nat}
    (hbound : ∀ x : Hyp m, r x ≤ h) (hS1 : S1 hm r) (hdead : deadOthers r) (hnc : ¬ Closed r) :
    (∃ a : Fin m, S1 hm (stepA h r a) ∧ deadOthers (stepA h r a) ∧
      (∀ x, stepA h r a x ≤ h) ∧
      r (z0 hm, false) + r (z0 hm, true) ≤
        stepA h r a (z0 hm, false) + stepA h r a (z0 hm, true) + 1) ∧
    (∀ t : Fin m, ∃ rep : Bool, S1 hm (stepB r t rep) ∧ deadOthers (stepB r t rep) ∧
      (∀ x, stepB r t rep x ≤ h) ∧
      r (z0 hm, false) + r (z0 hm, true) ≤
        stepB r t rep (z0 hm, false) + stepB r t rep (z0 hm, true) + 1) := by
  have hab := hS1.2
  have hb1 : 1 ≤ r (z0 hm, true) := by
    by_cases h1 : r (z0 hm, true) = 0
    · exfalso; apply hnc; intro u v hu hv
      rw [alive_eq_false_of_deadOthers hm hdead h1 hu, alive_eq_false_of_deadOthers hm hdead h1 hv]
    · omega
  have ha1 : 1 ≤ r (z0 hm, false) := by
    by_cases h0 : r (z0 hm, false) = 0
    · exfalso; apply hnc; intro u v hu hv
      rw [alive_eq_true_of_deadOthers hm hdead h0 hu, alive_eq_true_of_deadOthers hm hdead h0 hv]
    · omega
  constructor
  · refine ⟨z0 hm, ?_⟩
    have hrsame : stepA h r (z0 hm) = r := by
      funext x
      rcases x with ⟨k, b⟩
      by_cases hx : k = z0 hm
      · exact stepA_same h r (z0 hm) (k, b) hx
      · rw [stepA_other h r (z0 hm) (k, b) hx]
        have hk : k.val ≠ 0 := by intro hv; exact hx (Fin.ext hv)
        have hd := hdead k hk
        cases b with
        | false => rw [hd.1]; omega
        | true => rw [hd.2]; omega
    rw [hrsame]
    exact ⟨⟨hdead, hab⟩, hdead, hbound, by omega⟩
  · intro t
    by_cases ht : t.val = 0
    · have hte : t = z0 hm := Fin.ext ht
      subst hte
      by_cases hcomp : r (z0 hm, true) ≤ r (z0 hm, false)
      · -- reply `true` reduces `(z0, false)`
        refine ⟨true, ?_⟩
        have hv1 : stepB r (z0 hm) true (z0 hm, false) = r (z0 hm, false) - 1 := by
          rw [stepB_true]; simp
        have hv2 : stepB r (z0 hm) true (z0 hm, true) = r (z0 hm, true) := by
          rw [stepB_true]; simp
        have hshape : ∀ x : Hyp m, stepB r (z0 hm) true x =
            if x = (z0 hm, true) then r (z0 hm, true)
            else if x = (z0 hm, false) then r (z0 hm, false) - 1 else 0 := by
          intro x
          rw [stepB_true]
          rcases x with ⟨k, b⟩
          by_cases h1 : (k, b) = (z0 hm, true)
          · rw [if_pos h1, if_pos h1, h1]; omega
          · by_cases h2 : (k, b) = (z0 hm, false)
            · rw [if_neg h1, if_neg h1, if_pos h2, h2]
            · rw [if_neg h1, if_neg h1, if_neg h2]
              have hk : k.val ≠ 0 := by
                intro hv
                have hke : k = z0 hm := Fin.ext hv
                cases b with
                | false => exact h2 (Prod.ext hke rfl)
                | true => exact h1 (Prod.ext hke rfl)
              have hd := hdead k hk
              cases b with
              | false => rw [hd.1]
              | true => rw [hd.2]
        have hdead' : deadOthers (stepB r (z0 hm) true) := by
          intro k hk
          constructor
          · rw [hshape]
            have h1 : (k, false) ≠ (z0 hm, true) := by
              intro hh; have hk' : k = z0 hm := congrArg Prod.fst hh
              exact hk (by rw [hk']; exact ht)
            have h2 : (k, false) ≠ (z0 hm, false) := by
              intro hh; have hk' : k = z0 hm := congrArg Prod.fst hh
              exact hk (by rw [hk']; exact ht)
            rw [if_neg h1, if_neg h2]
          · rw [hshape]
            have h1 : (k, true) ≠ (z0 hm, true) := by
              intro hh; have hk' : k = z0 hm := congrArg Prod.fst hh
              exact hk (by rw [hk']; exact ht)
            have h2 : (k, true) ≠ (z0 hm, false) := by
              intro hh; rw [Prod.mk.injEq] at hh; exact Bool.noConfusion hh.2
            rw [if_neg h1, if_neg h2]
        have hbound' : ∀ x, stepB r (z0 hm) true x ≤ h := by
          intro x
          rw [hshape]
          by_cases h1 : x = (z0 hm, true)
          · rw [if_pos h1]; rw [← h1]; exact hbound x
          · rw [if_neg h1]
            by_cases h2 : x = (z0 hm, false)
            · rw [if_pos h2]; have := hbound x; rw [h2] at this; omega
            · rw [if_neg h2]; exact Nat.zero_le h
        have hS1' : S1 hm (stepB r (z0 hm) true) := by
          refine ⟨hdead', ?_⟩
          rw [hv1, hv2]
          rcases hab with h | h | h
          · exact Or.inr (Or.inr (by omega))
          · exact Or.inl (by omega)
          · omega
        refine ⟨hS1', hdead', hbound', ?_⟩
        rw [hv1, hv2]
        omega
      · -- reply `false` reduces `(z0, true)`
        refine ⟨false, ?_⟩
        have hba : r (z0 hm, true) = r (z0 hm, false) + 1 := by
          rcases hab with h | h | h <;> omega
        have hv1 : stepB r (z0 hm) false (z0 hm, false) = r (z0 hm, false) := by
          rw [stepB_false]; simp
        have hv2 : stepB r (z0 hm) false (z0 hm, true) = r (z0 hm, true) - 1 := by
          rw [stepB_false]; simp
        have hshape : ∀ x : Hyp m, stepB r (z0 hm) false x =
            if x = (z0 hm, true) then r (z0 hm, true) - 1 else r x := by
          intro x
          rw [stepB_false]
          by_cases h1 : x = (z0 hm, true)
          · rw [if_pos h1, if_pos h1, h1]
          · rw [if_neg h1, if_neg h1]; omega
        have hdead' : deadOthers (stepB r (z0 hm) false) := by
          intro k hk
          constructor
          · rw [hshape]
            have h1 : (k, false) ≠ (z0 hm, true) := by
              intro hh; have hk' : k = z0 hm := congrArg Prod.fst hh
              exact hk (by rw [hk']; exact ht)
            rw [if_neg h1, (hdead k hk).1]
          · rw [hshape]
            have h1 : (k, true) ≠ (z0 hm, true) := by
              intro hh; have hk' : k = z0 hm := congrArg Prod.fst hh
              exact hk (by rw [hk']; exact ht)
            rw [if_neg h1, (hdead k hk).2]
        have hbound' : ∀ x, stepB r (z0 hm) false x ≤ h := by
          intro x
          rw [hshape]
          by_cases h1 : x = (z0 hm, true)
          · rw [if_pos h1]; have := hbound x; rw [h1] at this; omega
          · rw [if_neg h1]; exact hbound x
        have hS1' : S1 hm (stepB r (z0 hm) false) := by
          refine ⟨hdead', ?_⟩
          rw [hv1, hv2]
          exact Or.inl (by omega)
        refine ⟨hS1', hdead', hbound', ?_⟩
        rw [hv1, hv2]
        omega
    · -- `t` is not address `0`: reply `false` hits only the dead `(t, true)`
      refine ⟨false, ?_⟩
      have hrsame : stepB r t false = r := by
        funext x
        rw [stepB_false]
        by_cases hx : x = (t, true)
        · rw [if_pos hx, hx, (hdead t ht).2]
        · rw [if_neg hx]; omega
      rw [hrsame]
      exact ⟨⟨hdead, hab⟩, hdead, hbound, by omega⟩

end Step

section Step2

variable {m : Nat}

theorem ne_z0_of_val_ne (hm : 2 ≤ m) {k : Fin m} (hk : k.val ≠ 0) : k ≠ z0 hm := by
  intro h; apply hk; rw [h]; rfl

theorem one_fin_ne_z0 (hm : 2 ≤ m) : (⟨1, by omega⟩ : Fin m) ≠ z0 hm := by
  intro h
  have h1 : (1 : Nat) = 0 := congrArg Fin.val h
  omega

/-- Two live hypotheses when the `false` residuals are positive: type I/II states with `a >= 1`
are never closed. Used below: the `false` row keeps every address at residual `a`. -/
theorem not_closed_of_false_pos (hm : 2 ≤ m) {r : Hyp m → Nat}
    (hcol : ∀ k : Fin m, r (k, false) = r (z0 hm, false))
    (ha : 1 ≤ r (z0 hm, false)) : ¬ Closed r := by
  intro hc
  have h1 : 0 < r (⟨1, by omega⟩, false) := by rw [hcol]; exact ha
  have h2 : 0 < r (z0 hm, false) := ha
  have := hc (⟨1, by omega⟩, false) (z0 hm, false) h1 h2
  exact one_fin_ne_z0 hm (congrArg Prod.fst this)

/-- Type II: if `false` residuals are positive, some non-zero address is alive. -/
theorem not_dead_of_false_pos (hm : 2 ≤ m) {r : Hyp m → Nat}
    (hcol : ∀ k : Fin m, r (k, false) = r (z0 hm, false))
    (ha : 1 ≤ r (z0 hm, false)) : ¬ deadOthers r := by
  intro hd
  have h := (hd ⟨1, by omega⟩ (by simp)).1
  have h2 := hcol ⟨1, by omega⟩
  omega

/-- The core of the adversary step for type II states. -/
theorem step_S2 (hm : 2 ≤ m) {h : Nat} {r : Hyp m → Nat}
    (hbound : ∀ x : Hyp m, r x ≤ h) (hS2 : S2 hm r) (_hnc : ¬ Closed r) :
    (∃ a : Fin m, InS hm h (stepA h r a) ∧ V hm r ≤ V hm (stepA h r a) + 1) ∧
    (∀ t : Fin m, ∃ rep : Bool, InS hm h (stepB r t rep) ∧ V hm r ≤ V hm (stepB r t rep) + 1) := by
  obtain ⟨hcol, hab⟩ := hS2
  have hb_le : r (z0 hm, true) ≤ r (z0 hm, false) := by
    rcases hab with h | h <;> omega
  by_cases ha0 : r (z0 hm, false) = 0
  · -- zero state: potential zero
    have hb0 : r (z0 hm, true) = 0 := by omega
    have hVr : V hm r = 0 := by
      unfold V
      by_cases hc : Closed r
      · rw [if_pos hc]
      · rw [if_neg hc]
        by_cases hd : deadOthers r
        · rw [if_pos hd]; omega
        · rw [if_neg hd]
          have hdef : deficit hm r = 0 := by
            unfold deficit
            have hc0 : (fun k : Fin m => if k.val = 0 then 0 else r (z0 hm, false) - r (k, true))
                = fun _ => 0 := by
              funext k
              by_cases hk : k.val = 0
              · rw [if_pos hk]
              · rw [if_neg hk, ha0]; omega
            rw [hc0, sumF_zero]
          omega
    constructor
    · refine ⟨z0 hm, ?_, by omega⟩
      have hshape : ∀ x : Hyp m, stepA h r (z0 hm) x =
          if x.1 = z0 hm then r x else 0 := by
        intro x
        by_cases hx : x.1 = z0 hm
        · rw [stepA_same h r (z0 hm) x hx, if_pos hx]
        · rw [stepA_other h r (z0 hm) x hx, if_neg hx]
          have := hbound x; omega
      refine ⟨?_, Or.inr ⟨?_, ?_⟩⟩
      · intro x
        rw [hshape]
        by_cases hx : x.1 = z0 hm
        · rw [if_pos hx]; exact hbound x
        · rw [if_neg hx]; exact Nat.zero_le h
      · intro k
        rw [hshape, hshape]
        by_cases hk : k.val = 0
        · have hke : k = z0 hm := Fin.ext hk
          have h1 : (if (k, false).1 = z0 hm then r (k, false) else 0) = r (k, false) :=
            if_pos hke
          have h2 : (if (z0 hm, false).1 = z0 hm then r (z0 hm, false) else 0) =
              r (z0 hm, false) := if_pos rfl
          rw [h1, h2]
          exact hcol k
        · have hne : (k, false).1 ≠ z0 hm := by
            intro hh
            have hh' := congrArg Fin.val hh
            exact hk (by simpa [z0] using hh')
          have h3 : (if (z0 hm, false).1 = z0 hm then r (z0 hm, false) else 0) =
              r (z0 hm, false) := if_pos rfl
          rw [if_neg hne, h3]
          omega
      · have h1 : stepA h r (z0 hm) (z0 hm, false) = 0 := by
          rw [hshape, if_pos rfl]; exact ha0
        have h2 : stepA h r (z0 hm) (z0 hm, true) = 0 := by
          rw [hshape, if_pos rfl]; exact hb0
        rw [h1, h2]; exact Or.inl rfl
    · intro t
      refine ⟨false, ?_, by omega⟩
      have hshape : ∀ x : Hyp m, stepB r t false x =
          if x = (t, true) then r x - 1 else r x := by
        intro x
        rw [stepB_false]
        by_cases hx : x = (t, true)
        · rw [if_pos hx, if_pos hx, hx]
        · rw [if_neg hx, if_neg hx]; omega
      refine ⟨?_, Or.inr ⟨?_, ?_⟩⟩
      · intro x
        rw [hshape]
        by_cases hx : x = (t, true)
        · rw [if_pos hx]; have := hbound x; omega
        · rw [if_neg hx]; exact hbound x
      · intro k
        rw [hshape, hshape]
        by_cases hx : (k, false) = (t, true)
        · exact absurd (congrArg Prod.snd hx) (by simp)
        · rw [if_neg hx]
          by_cases hx2 : (z0 hm, false) = (t, true)
          · exact absurd (congrArg Prod.snd hx2) (by simp)
          · rw [if_neg hx2]; exact hcol k
      · have h1 : stepB r t false (z0 hm, false) = 0 := by
          rw [hshape]
          by_cases hx : (z0 hm, false) = (t, true)
          · exact absurd (congrArg Prod.snd hx) (by simp)
          · rw [if_neg hx]; exact ha0
        have h2 : stepB r t false (z0 hm, true) = 0 := by
          rw [hshape]
          by_cases hx : (z0 hm, true) = (t, true)
          · rw [if_pos hx]; omega
          · rw [if_neg hx]; exact hb0
        rw [h1, h2]; exact Or.inl rfl
  · -- a >= 1
    have ha1 : 1 ≤ r (z0 hm, false) := by omega
    have hnotdead : ¬ deadOthers r := not_dead_of_false_pos hm hcol ha1
    have hnotclosed : ¬ Closed r := not_closed_of_false_pos hm hcol ha1
    have hVr : V hm r = r (z0 hm, false) + r (z0 hm, true) - deficit hm r :=
      V_of_not_closed_not_dead hm hnotclosed hnotdead
    constructor
    · -- address query, reply `0`
      have hshape : ∀ x : Hyp m, stepA h r (z0 hm) x =
          if x.1 = z0 hm then r x else 0 := by
        intro x
        by_cases hx : x.1 = z0 hm
        · rw [stepA_same h r (z0 hm) x hx, if_pos hx]
        · rw [stepA_other h r (z0 hm) x hx, if_neg hx]
          have := hbound x; omega
      have hvc : stepA h r (z0 hm) (z0 hm, false) = r (z0 hm, false) := by
        rw [hshape, if_pos rfl]
      have hvt : stepA h r (z0 hm) (z0 hm, true) = r (z0 hm, true) := by
        rw [hshape, if_pos rfl]
      have hdeadA : deadOthers (stepA h r (z0 hm)) := by
        intro k hk
        constructor
        · rw [hshape, if_neg (fun hh => ne_z0_of_val_ne hm hk hh)]
        · rw [hshape, if_neg (fun hh => ne_z0_of_val_ne hm hk hh)]
      have hS1A : S1 hm (stepA h r (z0 hm)) := by
        refine ⟨hdeadA, ?_⟩
        rw [hvc, hvt]
        rcases hab with h | h
        · exact Or.inl h
        · exact Or.inr (Or.inl h)
      refine ⟨z0 hm, ⟨?_, Or.inl hS1A⟩, ?_⟩
      · intro x
        rw [hshape]
        by_cases hx : x.1 = z0 hm
        · rw [if_pos hx]; exact hbound x
        · rw [if_neg hx]; exact Nat.zero_le h
      · rw [hVr]
        by_cases hc' : Closed (stepA h r (z0 hm))
        · rw [V_of_closed hm hc']
          have hb0 : r (z0 hm, true) = 0 := by
            by_cases hb : 0 < r (z0 hm, true)
            · exfalso
              have hz1 : 0 < stepA h r (z0 hm) (z0 hm, false) := by rw [hvc]; omega
              have hz2 : 0 < stepA h r (z0 hm) (z0 hm, true) := by rw [hvt]; exact hb
              have := hc' _ _ hz1 hz2
              exact absurd this (by simp)
            · omega
          have haeq : r (z0 hm, false) = 1 := by
            rcases hab with h | h <;> omega
          omega
        · rw [V_of_not_closed_dead hm hc' hdeadA]
          rw [hvc, hvt]
          omega
    · intro t
      by_cases ht : t.val = 0
      · have hte : t = z0 hm := Fin.ext ht
        subst hte
        by_cases hcase : r (z0 hm, true) = r (z0 hm, false)
        · -- a = b: reply `false` reduces `(z0, true)`
          have hv1 : stepB r (z0 hm) false (z0 hm, false) = r (z0 hm, false) := by
            rw [stepB_false]; simp
          have hv2 : stepB r (z0 hm) false (z0 hm, true) = r (z0 hm, true) - 1 := by
            rw [stepB_false]; simp
          have hshape : ∀ x : Hyp m, stepB r (z0 hm) false x =
              if x = (z0 hm, true) then r (z0 hm, true) - 1 else r x := by
            intro x
            rw [stepB_false]
            by_cases h1 : x = (z0 hm, true)
            · rw [if_pos h1, if_pos h1, h1]
            · rw [if_neg h1, if_neg h1]; omega
          have hbound' : ∀ x, stepB r (z0 hm) false x ≤ h := by
            intro x
            rw [hshape]
            by_cases h1 : x = (z0 hm, true)
            · rw [if_pos h1]; have := hbound x; rw [h1] at this; omega
            · rw [if_neg h1]; exact hbound x
          have hcol' : ∀ k : Fin m,
              stepB r (z0 hm) false (k, false) = stepB r (z0 hm) false (z0 hm, false) := by
            intro k
            by_cases hk : k = z0 hm
            · rw [hk]
            · simp only [hshape]
              have h1 : (k, false) ≠ (z0 hm, true) := by
                intro hh; exact absurd (congrArg Prod.snd hh) (by simp)
              have h2 : (z0 hm, false) ≠ (z0 hm, true) := by simp
              rw [if_neg h1, if_neg h2]
              exact hcol k
          have hS2' : S2 hm (stepB r (z0 hm) false) := by
            refine ⟨hcol', ?_⟩
            rw [hv1, hv2]
            omega
          have hInS' : InS hm h (stepB r (z0 hm) false) := ⟨hbound', Or.inr hS2'⟩
          have hnc' : ¬ Closed (stepB r (z0 hm) false) :=
            not_closed_of_false_pos hm hcol' (by rw [hv1]; exact ha1)
          have hnd' : ¬ deadOthers (stepB r (z0 hm) false) :=
            not_dead_of_false_pos hm hcol' (by rw [hv1]; exact ha1)
          refine ⟨false, hInS', ?_⟩
          rw [hVr, V_of_not_closed_not_dead hm hnc' hnd']
          have hdef_le : deficit hm (stepB r (z0 hm) false) ≤ deficit hm r := by
            unfold deficit
            apply sumF_le
            intro k
            by_cases hk0 : k.val = 0
            · rw [if_pos hk0, if_pos hk0]; omega
            · rw [if_neg hk0, if_neg hk0]
              have hne : k ≠ z0 hm := ne_z0_of_val_ne hm hk0
              have h1 : stepB r (z0 hm) false (z0 hm, false) = r (z0 hm, false) := hv1
              have h2 : stepB r (z0 hm) false (k, true) = r (k, true) := by
                simp only [hshape]
                have hx : (k, true) ≠ (z0 hm, true) := by
                  intro hh; exact hne (congrArg Prod.fst hh)
                rw [if_neg hx]
              rw [h1, h2]; omega
          rw [hv1, hv2]
          omega
        · -- a = b + 1: reply `true`
          have hba : r (z0 hm, false) = r (z0 hm, true) + 1 := by
            rcases hab with h | h
            · omega
            · exact h
          have hv1 : stepB r (z0 hm) true (z0 hm, false) = r (z0 hm, false) - 1 := by
            rw [stepB_true]; simp
          have hv2 : stepB r (z0 hm) true (z0 hm, true) = r (z0 hm, true) := by
            rw [stepB_true]; simp
          have hshape : ∀ x : Hyp m, stepB r (z0 hm) true x =
              if x.1 = z0 hm then
                (if x = (z0 hm, true) then r (z0 hm, true) else r (z0 hm, false) - 1)
              else r x - 1 := by
            intro x
            rw [stepB_true]
            by_cases hx : x.1 = z0 hm
            · rw [if_pos hx]
              by_cases h1 : x = (z0 hm, true)
              · rw [if_pos h1]; simp [h1]
              · have h2 : x = (z0 hm, false) := by
                  rcases x with ⟨k, b⟩
                  cases b with
                  | false => exact Prod.ext hx rfl
                  | true =>
                    have hc : (k, true) = (z0 hm, true) := Prod.ext hx rfl
                    exact absurd hc h1
                rw [if_neg h1]; simp [h2]
            · rw [if_neg hx]
              have h1 : x ≠ (z0 hm, true) := by
                intro hh; exact hx (by rw [hh])
              rw [if_neg h1]
          have hbound' : ∀ x, stepB r (z0 hm) true x ≤ h := by
            intro x
            rw [hshape]
            by_cases hx : x.1 = z0 hm
            · rw [if_pos hx]
              by_cases h1 : x = (z0 hm, true)
              · rw [if_pos h1]; rw [← h1]; exact hbound x
              · rw [if_neg h1]
                have hx2 : x = (z0 hm, false) := by
                  rcases x with ⟨k, b⟩
                  cases b with
                  | false => exact Prod.ext hx rfl
                  | true =>
                    have hc : (k, true) = (z0 hm, true) := Prod.ext hx rfl
                    exact absurd hc h1
                have := hbound x
                rw [hx2] at this
                omega
            · rw [if_neg hx]; have := hbound x; omega
          have hcol' : ∀ k : Fin m,
              stepB r (z0 hm) true (k, false) = stepB r (z0 hm) true (z0 hm, false) := by
            intro k
            by_cases hk : k.val = 0
            · have hke : k = z0 hm := Fin.ext hk
              rw [hke]
            · have hkz : k ≠ z0 hm := fun hh => hk (by rw [hh]; simp [z0])
              have hpt : stepB r (z0 hm) true (k, false) = r (k, false) - 1 := by
                rw [hshape]
                rw [if_neg (show ¬((k, false).1 = z0 hm) from hkz)]
              rw [hpt, hv1, hcol k]
          have hS2' : S2 hm (stepB r (z0 hm) true) := by
            refine ⟨hcol', ?_⟩
            rw [hcol' (z0 hm), hv1, hv2]
            exact Or.inl (by omega)
          have hInS' : InS hm h (stepB r (z0 hm) true) := ⟨hbound', Or.inr hS2'⟩
          refine ⟨true, hInS', ?_⟩
          have hdef_le : deficit hm (stepB r (z0 hm) true) ≤ deficit hm r := by
            unfold deficit
            apply sumF_le
            intro k
            by_cases hk : k.val = 0
            · rw [if_pos hk, if_pos hk]; omega
            · have hkz : k ≠ z0 hm := fun hh => hk (by rw [hh]; simp [z0])
              rw [if_neg hk, if_neg hk]
              have h1 : stepB r (z0 hm) true (k, true) = r (k, true) - 1 := by
                simp only [hshape]
                rw [if_neg hkz]
              rw [hv1, h1]
              omega
          rw [hVr]
          have h1vec : stepB r (z0 hm) true (⟨1, by omega⟩, false) = r (z0 hm, false) - 1 := by
            rw [hshape]
            rw [if_neg (fun hh => one_fin_ne_z0 hm hh)]
            rw [hcol ⟨1, by omega⟩]
          by_cases hc' : Closed (stepB r (z0 hm) true)
          · rw [V_of_closed hm hc']
            have hb0 : r (z0 hm, true) = 0 := by
              by_cases hb : 0 < r (z0 hm, true)
              · exfalso
                have h1 : 0 < stepB r (z0 hm) true (z0 hm, false) := by rw [hv1]; omega
                have h2 : 0 < stepB r (z0 hm) true (⟨1, by omega⟩, false) := by
                  rw [hcol' ⟨1, by omega⟩]; exact h1
                have := hc' (z0 hm, false) (⟨1, by omega⟩, false) h1 h2
                exact one_fin_ne_z0 hm (congrArg Prod.fst this).symm
              · omega
            have haeq : r (z0 hm, false) = 1 := by omega
            omega
          · by_cases hd' : deadOthers (stepB r (z0 hm) true)
            · rw [V_of_not_closed_dead hm hc' hd', hv1, hv2]
              have hb0 : r (z0 hm, true) = 0 := by
                have h := (hd' ⟨1, by omega⟩ (by simp)).1
                rw [h1vec] at h
                omega
              omega
            · rw [V_of_not_closed_not_dead hm hc' hd', hv1, hv2]
              omega
      · -- t is not address 0: reply `false` hits only `(t, true)`
        have hv1 : stepB r t false (z0 hm, false) = r (z0 hm, false) := by
          rw [stepB_false]
          have h1 : (z0 hm, false) ≠ (t, true) := by
            intro hh
            have hk : t.val = 0 := (congrArg (fun p : Hyp m => p.1.val) hh).symm
            exact ht hk
          rw [if_neg h1]; omega
        have hv2 : stepB r t false (z0 hm, true) = r (z0 hm, true) := by
          rw [stepB_false]
          have h1 : (z0 hm, true) ≠ (t, true) := by
            intro hh
            have hk : t.val = 0 := (congrArg (fun p : Hyp m => p.1.val) hh).symm
            exact ht hk
          rw [if_neg h1]; omega
        have hshape : ∀ x : Hyp m, stepB r t false x =
            if x = (t, true) then r x - 1 else r x := by
          intro x
          rw [stepB_false]
          by_cases hx : x = (t, true)
          · rw [if_pos hx, if_pos hx]
          · rw [if_neg hx, if_neg hx]; omega
        have hbound' : ∀ x, stepB r t false x ≤ h := by
          intro x
          rw [hshape]
          by_cases hx : x = (t, true)
          · rw [if_pos hx]; have := hbound x; omega
          · rw [if_neg hx]; exact hbound x
        have hcol' : ∀ k : Fin m,
            stepB r t false (k, false) = stepB r t false (z0 hm, false) := by
          intro k
          have hkp : (k, false) ≠ (t, true) := by
            intro hh; exact absurd (congrArg Prod.snd hh) (by simp)
          have hzp : (z0 hm, false) ≠ (t, true) := by
            intro hh
            have hk : t.val = 0 := (congrArg (fun p : Hyp m => p.1.val) hh).symm
            exact ht hk
          rw [hshape, hshape, if_neg hkp, if_neg hzp]
          exact hcol k
        have hS2' : S2 hm (stepB r t false) := by
          refine ⟨hcol', ?_⟩
          rw [hv1, hv2]
          exact hab
        have hnc' : ¬ Closed (stepB r t false) := by
          apply not_closed_of_false_pos hm hcol'
          rw [hv1]; exact ha1
        have hnd' : ¬ deadOthers (stepB r t false) := by
          apply not_dead_of_false_pos hm hcol'
          rw [hv1]; exact ha1
        refine ⟨false, ⟨hbound', Or.inr hS2'⟩, ?_⟩
        rw [hVr, V_of_not_closed_not_dead hm hnc' hnd']
        have hdef_le : deficit hm (stepB r t false) ≤ deficit hm r + 1 := by
          unfold deficit
          have hupd : (fun k : Fin m => if k.val = 0 then 0
              else (stepB r t false) (z0 hm, false) - (stepB r t false) (k, true))
              = fupd (fun k : Fin m => if k.val = 0 then 0 else r (z0 hm, false) - r (k, true))
                t ((stepB r t false) (z0 hm, false) - (stepB r t false) (t, true)) := by
            funext k
            by_cases hkt : k = t
            · rw [hkt, if_neg ht]; simp [fupd]
            · by_cases hk0 : k.val = 0
              · rw [if_pos hk0]
                unfold fupd
                rw [if_neg (fun hh : k = t => hkt hh)]
                simp only [if_pos hk0]
              · rw [if_neg hk0]
                have hx : (k, true) ≠ (t, true) := by
                  intro hh; exact hkt (congrArg Prod.fst hh)
                have hzp : (z0 hm, false) ≠ (t, true) := by
                  intro hh
                  have hk : t.val = 0 := (congrArg (fun p : Hyp m => p.1.val) hh).symm
                  exact ht hk
                simp only [hshape]
                rw [if_neg hzp, if_neg hx]
                unfold fupd
                rw [if_neg (fun hh : k = t => hkt hh)]
                simp only [if_neg hk0]
          rw [hupd]
          have hstep_upd :=
            sumF_upd (fun k : Fin m => if k.val = 0 then 0 else r (z0 hm, false) - r (k, true))
              t ((stepB r t false) (z0 hm, false) - (stepB r t false) (t, true))
          have hgt : (stepB r t false) (z0 hm, false) - (stepB r t false) (t, true)
              ≤ (if t.val = 0 then 0 else r (z0 hm, false) - r (t, true)) + 1 := by
            rw [hv1]
            have hshape' : stepB r t false (t, true) = r (t, true) - 1 := by
              rw [hshape, if_pos rfl]
            rw [hshape', if_neg ht]
            omega
          omega
        rw [hv1, hv2]
        omega

end Step2

section Lower

variable {m : Nat}

/-- A type I state carries `V + 1` at least its address-0 residual sum. -/
theorem V_S1_plus_one_ge_sum (hm : 2 ≤ m) {r : Hyp m → Nat} (hS1 : S1 hm r) :
    r (z0 hm, false) + r (z0 hm, true) ≤ V hm r + 1 := by
  by_cases hc : Closed r
  · rw [V_of_closed hm hc]
    exact S1_closed_sum_le_one hm hS1 hc
  · rw [V_of_not_closed_dead hm hc hS1.1]
    omega

/-- The adversary step for every invariant state. -/
theorem step_exists (hm : 2 ≤ m) {h : Nat} {r : Hyp m → Nat}
    (hs : InS hm h r) (hnc : ¬ Closed r) :
    (∃ a : Fin m, InS hm h (stepA h r a) ∧ V hm r ≤ V hm (stepA h r a) + 1) ∧
    (∀ t : Fin m, ∃ rep : Bool, InS hm h (stepB r t rep) ∧ V hm r ≤ V hm (stepB r t rep) + 1) := by
  obtain ⟨hbound, hS | hS⟩ := hs
  · -- type I
    have hS1 : S1 hm r := hS
    have hdead : deadOthers r := hS.1
    have hstep := step_S1 hm hbound hS1 hdead hnc
    constructor
    · obtain ⟨a, hS1', hdead', hbnd', hsum⟩ := hstep.1
      refine ⟨a, ⟨hbnd', Or.inl hS1'⟩, ?_⟩
      rw [V_of_not_closed_dead hm hnc hdead]
      have := V_S1_plus_one_ge_sum hm hS1'
      omega
    · intro t
      obtain ⟨rep, hS1', hdead', hbnd', hsum⟩ := hstep.2 t
      refine ⟨rep, ⟨hbnd', Or.inl hS1'⟩, ?_⟩
      rw [V_of_not_closed_dead hm hnc hdead]
      have := V_S1_plus_one_ge_sum hm hS1'
      omega
  · -- type II
    exact step_S2 hm hbound hS hnc

/-- **Adversary potential bound**: any adaptive strategy that closes `r` from an invariant state
costs at least `V r`. -/
theorem win_le_V (hm : 2 ≤ m) {h : Nat} :
    ∀ {r : Hyp m → Nat} {d : Nat}, Win m h r d → InS hm h r → V hm r ≤ d :=
  @Win.rec m h (fun r d _ => InS hm h r → V hm r ≤ d)
    (fun {r} d hc hs => by
      rw [V_of_closed hm hc]
      exact Nat.zero_le d)
    (fun {r} d hstep ih hs => by
      by_cases hc : Closed r
      · rw [V_of_closed hm hc]
        exact Nat.zero_le (d + 1)
      · obtain ⟨⟨a, hInS, hV⟩, _⟩ := step_exists hm hs hc
        have := ih a hInS
        omega)
    (fun {r} d t hstep ih hs => by
      by_cases hc : Closed r
      · rw [V_of_closed hm hc]
        exact Nat.zero_le (d + 1)
      · obtain ⟨_, hB⟩ := step_exists hm hs hc
        obtain ⟨rep, hInS, hV⟩ := hB t
        have := ih rep hInS
        omega)

/-- **Adaptive lower bound**: `A(all h) >= 2h`. -/
theorem not_win_allH (hm : 2 ≤ m) (hh : 1 ≤ h) : ¬ Win m h (allH m h) (2 * h - 1) := by
  intro hW
  have hs : InS hm h (allH m h) := by
    refine ⟨?_, Or.inr ⟨?_, ?_⟩⟩
    · intro x; exact Nat.le_refl h
    · intro k; rfl
    · exact Or.inl rfl
  have hle := win_le_V hm hW hs
  have hv : V hm (allH m h) = 2 * h := by
    have hnotclosed : ¬ Closed (allH m h) := by
      intro hc
      have h1 : 0 < allH m h (z0 hm, false) := by
        simp [allH]; omega
      have h2 : 0 < allH m h (⟨1, by omega⟩, false) := by
        simp [allH]; omega
      have := hc (z0 hm, false) (⟨1, by omega⟩, false) h1 h2
      exact one_fin_ne_z0 hm (congrArg Prod.fst this).symm
    have hnotdead : ¬ deadOthers (allH m h) := by
      intro hd
      have := (hd ⟨1, by omega⟩ (by simp)).1
      simp [allH] at this
      omega
    have hdef : deficit hm (allH m h) = 0 := by
      unfold deficit
      have hc0 : (fun k : Fin m => if k.val = 0 then 0
          else allH m h (z0 hm, false) - allH m h (k, true)) = fun _ => 0 := by
        funext k
        by_cases hk : k.val = 0
        · rw [if_pos hk]
        · rw [if_neg hk]; simp [allH]
      rw [hc0, sumF_zero]
    rw [V_of_not_closed_not_dead hm hnotclosed hnotdead, hdef]
    simp [allH]
    omega
  omega

end Lower

section Fixed

variable {m : Nat}

theorem total_congr {l : List (Fin m)} {f g : Fin m → Nat} (H : ∀ i, f i = g i) :
    total l f = total l g := by
  induction l with
  | nil => simp [total]
  | cons a l ih =>
    simp only [total, List.foldr_cons] at ih ⊢
    rw [H a, ih]

theorem sumF_congr {f g : Fin m → Nat} (H : ∀ i, f i = g i) : sumF f = sumF g :=
  total_congr H

theorem sumF_two (g : Fin m → Nat) (i j : Fin m) (h : i ≠ j) : g i + g j ≤ sumF g := by
  have h1 := sumF_upd g i 0
  have h2 := sumF_one (fupd g i 0) j
  have e : fupd g i 0 j = g j := by
    unfold fupd
    rw [if_neg (fun hh => h hh.symm)]
  omega

/-- `B_t` contribution to hypothesis `x` in a fixed schedule: `d t` is the number of `true`
replies to `B_t`. -/
def hitsBsch (nB d : Fin m → Nat) (t : Fin m) (x : Hyp m) : Nat :=
  if trueB t x = true then nB t - d t else d t

/-- Total hits a fixed schedule gives hypothesis `x`: `nA` copies of `A` with reply counts `c`,
`nB t` copies of `B_t` with `d t` `true` replies. -/
def Hits (h nA : Nat) (nB c d : Fin m → Nat) (x : Hyp m) : Nat :=
  h * (nA - c x.1) + sumF (fun t => hitsBsch nB d t x)

/-- A fixed schedule closes the game if every admissible reply count keeps at most one
hypothesis alive. -/
def FixedCloses (h nA : Nat) (nB : Fin m → Nat) : Prop :=
  ∀ c d : Fin m → Nat, sumF c = nA → (∀ t, d t ≤ nB t) →
    ∀ x y : Hyp m, Hits h nA nB c d x < h → Hits h nA nB c d y < h → x = y

theorem Hits_false (h nA : Nat) (nB c d : Fin m → Nat) (k : Fin m) :
    Hits h nA nB c d (k, false) = h * (nA - c k) + sumF d := by
  unfold Hits
  congr 1
  apply sumF_congr
  intro t
  unfold hitsBsch trueB
  by_cases hkt : k = t
  · subst hkt; simp
  · simp [hkt]

theorem Hits_true (h nA : Nat) (nB c d : Fin m → Nat) (k : Fin m) :
    Hits h nA nB c d (k, true) =
      h * (nA - c k) + sumF (fupd d k (nB k - d k)) := by
  unfold Hits
  congr 1
  apply sumF_congr
  intro t
  unfold hitsBsch trueB fupd
  by_cases hkt : k = t
  · subst hkt; simp
  · by_cases htk : t = k
    · exact absurd htk.symm hkt
    · simp [hkt, htk]

/-- Schedule `1` copy of `A` plus `2h - 1` copies of every `B_t` closes the game. -/
theorem fixed_upper (_hm : 2 ≤ m) (_hh : 1 ≤ h) :
    FixedCloses (m := m) h 1 (fun _ => 2 * h - 1) := by
  intro c d hc hd
  -- the single reply of `A` is some address `a`
  have hex : ∃ a : Fin m, c a ≠ 0 := by
    by_cases h0 : ∃ a : Fin m, c a ≠ 0
    · exact h0
    · exfalso
      have hall : ∀ a, c a = 0 := by
        intro a
        by_cases ha : c a = 0
        · exact ha
        · exact absurd ⟨a, ha⟩ h0
      have : sumF c = 0 := sumF_congr (fun a => (hall a).symm) ▸ sumF_zero
      omega
  obtain ⟨a, ha⟩ := hex
  have hca : c a = 1 := by
    have h1 := sumF_one c a
    have h2 : c a ≤ 1 := by omega
    have h3 : 1 ≤ c a := by
      by_cases hc0 : c a = 0
      · exact absurd hc0 ha
      · omega
    omega
  have hrest : ∀ k : Fin m, k ≠ a → c k = 0 := by
    intro k hk
    have h1 := sumF_two c a k (fun hh => hk hh.symm)
    omega
  intro x y hx hy
  rcases x with ⟨kx, bx⟩
  rcases y with ⟨ky, by_⟩
  -- both must sit at address `a`
  have hkx : kx = a := by
    by_cases hk : kx = a
    · exact hk
    · exfalso
      have hck : c kx = 0 := hrest kx hk
      cases bx with
      | false =>
        rw [Hits_false, hck] at hx
        omega
      | true =>
        rw [Hits_true, hck] at hx
        simp at hx
        omega
  have hky : ky = a := by
    by_cases hk : ky = a
    · exact hk
    · exfalso
      have hck : c ky = 0 := hrest ky hk
      cases by_ with
      | false =>
        rw [Hits_false, hck] at hy
        omega
      | true =>
        rw [Hits_true, hck] at hy
        simp at hy
        omega
  subst kx
  subst ky
  -- now both at address `a`; if different bits, impossible
  have hdval : d a ≤ sumF d := sumF_one d a
  cases bx with
  | false =>
    cases by_ with
    | false => rfl
    | true =>
      exfalso
      have hh' : (fun _ : Fin m => 2 * h - 1) a = 2 * h - 1 := rfl
      rw [Hits_false, hca] at hx
      rw [Hits_true, hca] at hy
      simp only [hh', Nat.sub_self, Nat.mul_zero, Nat.zero_add] at hx hy
      have hupd : sumF (fupd d a (2 * h - 1 - d a)) + d a = sumF d + (2 * h - 1 - d a) :=
        sumF_upd d a _
      omega
  | true =>
    cases by_ with
    | false =>
      exfalso
      have hh' : (fun _ : Fin m => 2 * h - 1) a = 2 * h - 1 := rfl
      rw [Hits_false, hca] at hy
      rw [Hits_true, hca] at hx
      simp only [hh', Nat.sub_self, Nat.mul_zero, Nat.zero_add] at hx hy
      have hupd : sumF (fupd d a (2 * h - 1 - d a)) + d a = sumF d + (2 * h - 1 - d a) :=
        sumF_upd d a _
      omega
    | true => rfl

end Fixed

section FixedLower

variable {m : Nat}

/-- **Fixed-schedule lower bound**: no fixed schedule of cost `< 1 + m (2h - 1)` closes the game. -/
theorem fixed_lower (hm : 2 ≤ m) (hh : 1 ≤ h) {nA : Nat} {nB : Fin m → Nat}
    (hcl : FixedCloses (m := m) h nA nB) : 1 + m * (2 * h - 1) ≤ nA + sumF nB := by
  by_cases hge : 1 + m * (2 * h - 1) ≤ nA + sumF nB
  · exact hge
  · exfalso
    have hlt : nA + sumF nB < m * (2 * h - 1) + 1 := by
      have h1 := Nat.lt_of_not_le hge
      rwa [Nat.add_comm 1 (m * (2 * h - 1))] at h1
    have hle : nA + sumF nB ≤ m * (2 * h - 1) := Nat.lt_succ_iff.mp hlt
    have pigeon : sumF nB ≤ m * (2 * h - 1) - 1 → ∃ t : Fin m, nB t ≤ 2 * h - 2 := by
      intro hble
      by_cases hex : ∃ t : Fin m, nB t ≤ 2 * h - 2
      · exact hex
      · exfalso
        have hall : ∀ t : Fin m, 2 * h - 1 ≤ nB t := by
          intro t
          by_cases ht : nB t ≤ 2 * h - 2
          · exact absurd ⟨t, ht⟩ hex
          · omega
        have h1 : sumF (fun _ : Fin m => 2 * h - 1) ≤ sumF nB := sumF_le hall
        rw [sumF_const] at h1
        have h2 : m * (2 * h - 1) ≤ m * (2 * h - 1) - 1 := Nat.le_trans h1 hble
        have hpos : 0 < m * (2 * h - 1) := Nat.mul_pos (by omega) (by omega)
        have h3 := Nat.sub_lt hpos Nat.one_pos
        omega
    -- a reply-count vector `d` on `B_t0` that keeps both `(t0, false)` and `(t0, true)` alive
    have witness : ∀ (t0 : Fin m) (c : Fin m → Nat), nB t0 ≤ 2 * h - 2 → sumF c = nA →
        c t0 = nA → False := by
      intro t0 c hb0 hcsum hct0
      let dval : Nat := if h - 1 ≤ nB t0 then nB t0 - (h - 1) else 0
      let d : Fin m → Nat := fupd (fun _ : Fin m => 0) t0 dval
      have hdt0 : d t0 = dval := by
        unfold d fupd; rw [if_pos rfl]
      have hdother : ∀ t : Fin m, t ≠ t0 → d t = 0 := by
        intro t ht
        unfold d fupd
        rw [if_neg ht]
      have hdle : ∀ t : Fin m, d t ≤ nB t := by
        intro t
        by_cases ht : t = t0
        · subst ht
          rw [hdt0]
          unfold dval
          by_cases hc : h - 1 ≤ nB t
          · rw [if_pos hc]; omega
          · rw [if_neg hc]; omega
        · rw [hdother t ht]; exact Nat.zero_le _
      have hsumd : sumF d = dval := by
        have h1 := sumF_upd (fun _ : Fin m => 0) t0 dval
        rw [sumF_zero] at h1
        have e : sumF d = sumF (fupd (fun _ : Fin m => 0) t0 dval) := rfl
        omega
      have hdval_le : dval ≤ h - 1 := by
        unfold dval
        by_cases hc : h - 1 ≤ nB t0
        · rw [if_pos hc]; omega
        · rw [if_neg hc]; omega
      have hrem_le : nB t0 - dval ≤ h - 1 := by
        unfold dval
        by_cases hc : h - 1 ≤ nB t0
        · rw [if_pos hc]; omega
        · rw [if_neg hc]; omega
      have halive1 : Hits h nA nB c d (t0, false) < h := by
        rw [Hits_false, hct0]
        have : nA - nA = 0 := Nat.sub_self nA
        rw [this, Nat.mul_zero, Nat.zero_add, hsumd]
        omega
      have halive2 : Hits h nA nB c d (t0, true) < h := by
        rw [Hits_true, hct0]
        have h1 : nA - nA = 0 := Nat.sub_self nA
        rw [h1, Nat.mul_zero, Nat.zero_add]
        have h2 : nB t0 - d t0 = nB t0 - dval := by rw [hdt0]
        rw [h2]
        have hupd := sumF_upd d t0 (nB t0 - dval)
        rw [hsumd, hdt0] at hupd
        have heq : sumF (fupd d t0 (nB t0 - dval)) = dval + (nB t0 - dval) - dval := by
          omega
        rw [heq]
        omega
      have := hcl c d hcsum hdle (t0, false) (t0, true) halive1 halive2
      exact absurd this (by simp)
    by_cases hnA : nA = 0
    · -- no address query
      by_cases hex : ∃ t0 : Fin m, nB t0 ≤ 2 * h - 2
      · obtain ⟨t0, hb0⟩ := hex
        exact witness t0 (fun _ => 0) hb0 (by rw [sumF_zero, hnA]) hnA.symm
      · -- all nB large: all `(k, false)` stay alive with `c = d = 0`
        have hall : ∀ t : Fin m, 2 * h - 1 ≤ nB t := by
          intro t
          by_cases ht : nB t ≤ 2 * h - 2
          · exact absurd ⟨t, ht⟩ hex
          · omega
        have hc0 : sumF (fun _ : Fin m => 0) = nA := by rw [sumF_zero, hnA]
        have hdle : ∀ t : Fin m, (fun _ : Fin m => (0 : Nat)) t ≤ nB t := fun t => Nat.zero_le _
        have halive : ∀ k : Fin m, Hits h nA nB (fun _ => 0) (fun _ => 0) (k, false) < h := by
          intro k
          rw [Hits_false]
          have h1 : nA - (fun _ : Fin m => 0) k = 0 := by rw [hnA]; rfl
          rw [h1, Nat.mul_zero, Nat.zero_add, sumF_zero]
          omega
        have := hcl (fun _ => 0) (fun _ => 0) hc0 hdle
          (z0 hm, false) (⟨1, by omega⟩, false) (halive (z0 hm)) (halive ⟨1, by omega⟩)
        exact one_fin_ne_z0 hm (congrArg Prod.fst this).symm
    · -- at least one address query
      have hnA1 : 1 ≤ nA := by omega
      have hle' : sumF nB ≤ m * (2 * h - 1) - 1 := by omega
      obtain ⟨t0, hb0⟩ := pigeon hle'
      refine witness t0 (fupd (fun _ : Fin m => 0) t0 nA) hb0 ?_ ?_
      · have h1 := sumF_upd (fun _ : Fin m => 0) t0 nA
        rw [sumF_zero] at h1
        omega
      · unfold fupd; rw [if_pos rfl]

end FixedLower

section Summary

/-- **The `S(m, h)` theorem**: adaptive cost `2h` and fixed cost `1 + m (2h - 1)`. -/
theorem metric_noise_gap (hm : 2 ≤ m) (hh : 1 ≤ h) :
    Win m h (allH m h) (2 * h) ∧ ¬ Win m h (allH m h) (2 * h - 1) ∧
      FixedCloses (m := m) h 1 (fun _ => 2 * h - 1) ∧
      ∀ (nA : Nat) (nB : Fin m → Nat), FixedCloses (m := m) h nA nB →
        1 + m * (2 * h - 1) ≤ nA + sumF nB :=
  ⟨win_allH hh, not_win_allH hm hh, fixed_upper hm hh,
    fun _ _ hcl => fixed_lower hm hh hcl⟩

end Summary

end MetricNoiseGap

#print axioms MetricNoiseGap.win_allH
#print axioms MetricNoiseGap.not_win_allH
#print axioms MetricNoiseGap.fixed_upper
#print axioms MetricNoiseGap.fixed_lower
#print axioms MetricNoiseGap.metric_noise_gap
