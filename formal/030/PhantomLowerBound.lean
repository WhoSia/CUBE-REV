import Strategy

/-
  CUBE-REV 0.30: lower bound for identifying a legal 3x3x3 cube state from frames
  (one edge sticker and one corner sticker) when at most `e` replies are wrong and
  the wrong replies may change between repeated reads.

  No Mathlib, no `sorry`, no `native_decide`.
-/

namespace PhantomLowerBound
open Strategy

/-! ### The cube -/

/-- Cubie in each position and its orientation. -/
structure Cube where
  ep : List Nat
  eo : List Nat
  cp : List Nat
  co : List Nat
deriving DecidableEq

def edgeLabels : List (List Nat) := -- colours U0 R1 F2 D3 L4 B5
  [[0,1],[0,2],[0,4],[0,5],[3,1],[3,2],[3,4],[3,5],[2,1],[2,4],[5,4],[5,1]]
-- clockwise from the U or D sticker
def cornerLabels : List (List Nat) :=
  [[0,1,2],[0,2,4],[0,4,5],[0,5,1],[3,2,1],[3,4,2],[3,5,4],[3,1,5]]

def odd : List Nat → Bool
  | [] => false
  | a :: l => (l.foldr (fun b r => xor (decide (b < a)) r) false) ^^ odd l

/-- Reachable states: permutations, even flip sum, twist sum divisible by 3, equal permutation signs. -/
def legalB (s : Cube) : Bool :=
  s.ep.length == 12 && (List.range 12).all (fun i => s.ep.contains i) &&
  s.eo.length == 12 && s.eo.all (· < 2) && s.eo.foldr (· + ·) 0 % 2 == 0 &&
  s.cp.length == 8 && (List.range 8).all (fun i => s.cp.contains i) &&
  s.co.length == 8 && s.co.all (· < 3) && s.co.foldr (· + ·) 0 % 3 == 0 &&
  odd s.ep == odd s.cp

def Legal (s : Cube) : Prop := legalB s = true

def edgeColour (s : Cube) (i : Fin 24) : Nat :=
  (edgeLabels.getD (s.ep.getD (i.val / 2) 0) []).getD ((i.val % 2 + s.eo.getD (i.val / 2) 0) % 2) 9
def cornerColour (s : Cube) (j : Fin 24) : Nat :=
  (cornerLabels.getD (s.cp.getD (j.val / 3) 0) []).getD ((j.val % 3 + s.co.getD (j.val / 3) 0) % 3) 9

/-- A frame reads one edge address and one corner address, chosen together. -/
abbrev Frame := Fin 24 × Fin 24
abbrev Reply := Nat × Nat

def stickerErrors (s : Cube) (q : Frame) (a : Reply) : Nat :=
  (if edgeColour s q.1 = a.1 then 0 else 1) + (if cornerColour s q.2 = a.2 then 0 else 1)
def frameErrors (s : Cube) (q : Frame) (a : Reply) : Nat :=
  if edgeColour s q.1 = a.1 ∧ cornerColour s q.2 = a.2 then 0 else 1

/-! ### The phantom and its 36 repairs -/

def solvedCorners : List Nat := [0,1,2,3,4,5,6,7]
/-- Solved corners with the edges UR and UF exchanged: not reachable. -/
def phantom : Cube := ⟨[1,0,2,3,4,5,6,7,8,9,10,11], [0,0,0,0,0,0,0,0,0,0,0,0], solvedCorners, [0,0,0,0,0,0,0,0]⟩

/-- For each colour, the four addresses whose partner shows that colour in the phantom. -/
def block (c : Fin 6) (i : Fin 4) : Fin 24 :=
  (([[1,3,5,7],[2,8,16,22],[0,10,17,19],[9,11,13,15],[4,12,18,20],[6,14,21,23]] : List (List (Fin 24))).getD c.val []).getD i.val 0

/-- Put the label of row `r` into row `s` and conversely; choose flips so that only the two given addresses change. -/
def exchange (u v : Fin 24) : Cube :=
  let p := phantom.ep
  let a := p.getD (u.val / 2) 0
  let b := p.getD (v.val / 2) 0
  let common := edgeColour phantom ⟨u.val ^^^ 1, by have := u.isLt; revert this; revert u; decide⟩
  -- side of the common colour in a canonical label, and in the row
  let side := fun l => if (edgeLabels.getD l []).getD 0 9 = common then 0 else 1
  let ep := (p.set (u.val / 2) b).set (v.val / 2) a
  let fu := (side b + (u.val + 1)) % 2
  let fv := (side a + (v.val + 1)) % 2
  ⟨ep, (phantom.eo.set (u.val / 2) fu).set (v.val / 2) fv, solvedCorners, phantom.co⟩

def pairs : List (Fin 4 × Fin 4) := [(0,1),(0,2),(0,3),(1,2),(1,3),(2,3)]

def repair (c : Fin 6) (p : Fin 4 × Fin 4) : Cube := exchange (block c p.1) (block c p.2)

theorem repair_legal : ∀ c : Fin 6, ∀ p ∈ pairs, legalB (repair c p) = true := by decide +kernel

theorem repair_injective : ∀ c : Fin 6, ∀ p ∈ pairs, ∀ c' : Fin 6, ∀ p' ∈ pairs,
    repair c p = repair c' p' → c = c' ∧ p = p' := by decide +kernel

theorem repair_edge : ∀ c : Fin 6, ∀ p ∈ pairs, ∀ i : Fin 24,
    (edgeColour (repair c p) i = edgeColour phantom i ↔ ¬ (i = block c p.1 ∨ i = block c p.2)) := by decide +kernel

theorem repair_corner : ∀ c : Fin 6, ∀ p ∈ pairs, ∀ j : Fin 24,
    cornerColour (repair c p) j = cornerColour phantom j := by decide +kernel

theorem block_ne : ∀ c : Fin 6, ∀ p ∈ pairs, block c p.1 ≠ block c p.2 := by decide +kernel

/-! ### Read counts along the phantom path -/

def bump (n : Fin 24 → Nat) (i : Fin 24) : Fin 24 → Nat := fun j => n j + if j = i then 1 else 0
def total (l : List (Fin 24)) (n : Fin 24 → Nat) : Nat := l.foldr (fun i s => n i + s) 0

theorem total_bump (n : Fin 24 → Nat) (i : Fin 24) (l : List (Fin 24)) :
    total l (bump n i) = total l n + l.count i := by
  induction l with
  | nil => simp [total]
  | cons a l ih =>
    simp only [total, List.foldr_cons, List.count_cons] at ih ⊢
    rw [ih]; unfold bump
    by_cases h : a = i <;> simp [h] <;> omega

def every : List (Fin 24) := List.finRange 24
theorem every_count : ∀ i : Fin 24, every.count i = 1 := by decide +kernel

/-- A miss function charging one error exactly when an edge reply is wrong and the corner reply is right. -/
def EdgeCharging (miss : Cube → Frame → Reply → Nat) : Prop :=
  ∀ s q, (∀ j, cornerColour s j = cornerColour phantom j) →
    miss s q (edgeColour phantom q.1, cornerColour phantom q.2) = if edgeColour s q.1 = edgeColour phantom q.1 then 0 else 1

theorem sticker_charging : EdgeCharging stickerErrors := by
  intro s q h; simp [stickerErrors, h]
theorem frame_charging : EdgeCharging frameErrors := by
  intro s q h; simp [frameErrors, h]

/-- Answering every frame from the phantom leaves read counts for which at most one repair is affordable. -/
theorem phantom_path (miss : Cube → Frame → Reply → Nat) (hm : EdgeCharging miss) (e : Nat) :
    ∀ (t : Tree Frame Reply) (d : Nat) (err : Cube → Nat) (n : Fin 24 → Nat),
      Bounded t d → Identifies Legal miss e t err →
      (∀ c, ∀ p ∈ pairs, err (repair c p) = n (block c p.1) + n (block c p.2)) →
      ∃ n' : Fin 24 → Nat, total every n' ≤ total every n + d ∧
        ∀ c, ∀ p ∈ pairs, ∀ c', ∀ p' ∈ pairs,
          n' (block c p.1) + n' (block c p.2) ≤ e → n' (block c' p'.1) + n' (block c' p'.2) ≤ e → c = c' ∧ p = p' := by
  intro t
  induction t with
  | stop =>
    intro d err n _ hi hn
    refine ⟨n, by omega, ?_⟩
    intro c p hp c' p' hp' h h'
    exact repair_injective c p hp c' p' hp'
      (hi _ _ (repair_legal c p hp) (repair_legal c' p' hp') (by rw [hn c p hp]; exact h) (by rw [hn c' p' hp']; exact h'))
  | ask q k ih =>
    intro d err n hb hi hn
    cases d with
    | zero => exact absurd hb (by simp [Bounded])
    | succ d =>
      have := ih (edgeColour phantom q.1, cornerColour phantom q.2) d _ (bump n q.1) (hb _) (hi _) (by
        intro c p hp
        have hne := block_ne c p hp
        have he := repair_edge c p hp q.1
        show err (repair c p) + _ = _
        rw [hn c p hp, hm _ q (repair_corner c p hp)]
        unfold bump
        by_cases h1 : block c p.1 = q.1
        · have h2 : ¬ block c p.2 = q.1 := fun h => hne (h1.trans h.symm)
          have : ¬ edgeColour (repair c p) q.1 = edgeColour phantom q.1 := fun h => (he.mp h) (Or.inl h1.symm)
          simp [h1, h2, this]; omega
        · by_cases h2 : block c p.2 = q.1
          · have : ¬ edgeColour (repair c p) q.1 = edgeColour phantom q.1 := fun h => (he.mp h) (Or.inr h2.symm)
            simp [h1, h2, this]; omega
          · have : edgeColour (repair c p) q.1 = edgeColour phantom q.1 :=
              he.mpr (fun h => h.elim (fun h => h1 h.symm) (fun h => h2 h.symm))
            simp [h1, h2, this])
      obtain ⟨n', h1, h2⟩ := this
      refine ⟨n', ?_, h2⟩
      rw [total_bump, every_count] at h1; omega

/-! ### Counting in one block and in six blocks -/

/-- Four counts: total at least `2h + h % 2` if every pair sums to `h` or more, and at least `2h` if one pair may fail. -/
theorem block_cost (h : Nat) (n : Fin 4 → Nat) (bad : Nat)
    (hb : (∀ p ∈ pairs, h ≤ n p.1 + n p.2) ∧ bad = 0 ∨
          (∃ p₀ ∈ pairs, ∀ p ∈ pairs, p ≠ p₀ → h ≤ n p.1 + n p.2) ∧ bad = 1) :
    2 * h + h % 2 ≤ n 0 + n 1 + n 2 + n 3 + bad * (h % 2) := by
  rcases hb with ⟨H, rfl⟩ | ⟨⟨p₀, hp₀, H⟩, rfl⟩
  · simp only [pairs, List.mem_cons, List.not_mem_nil, or_false, forall_eq_or_imp, forall_eq] at H; omega
  · simp only [pairs, List.mem_cons, List.not_mem_nil, or_false] at hp₀
    rcases hp₀ with rfl | rfl | rfl | rfl | rfl | rfl <;>
    · simp only [pairs, List.mem_cons, List.not_mem_nil, or_false, forall_eq_or_imp, forall_eq] at H
      simp (decide := true) only [false_implies, true_implies, true_and, and_true] at H
      omega

theorem total_blocks (n : Fin 24 → Nat) : total every n =
    (n (block 0 0) + n (block 0 1) + n (block 0 2) + n (block 0 3)) + (n (block 1 0) + n (block 1 1) + n (block 1 2) + n (block 1 3)) +
    (n (block 2 0) + n (block 2 1) + n (block 2 2) + n (block 2 3)) + (n (block 3 0) + n (block 3 1) + n (block 3 2) + n (block 3 3)) +
    (n (block 4 0) + n (block 4 1) + n (block 4 2) + n (block 4 3)) + (n (block 5 0) + n (block 5 1) + n (block 5 2) + n (block 5 3)) := by
  have hl : every = [0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23] := by decide +kernel
  have h00 : n (block 0 0) = n 1 := congrArg n (by decide +kernel)
  have h01 : n (block 0 1) = n 3 := congrArg n (by decide +kernel)
  have h02 : n (block 0 2) = n 5 := congrArg n (by decide +kernel)
  have h03 : n (block 0 3) = n 7 := congrArg n (by decide +kernel)
  have h10 : n (block 1 0) = n 2 := congrArg n (by decide +kernel)
  have h11 : n (block 1 1) = n 8 := congrArg n (by decide +kernel)
  have h12 : n (block 1 2) = n 16 := congrArg n (by decide +kernel)
  have h13 : n (block 1 3) = n 22 := congrArg n (by decide +kernel)
  have h20 : n (block 2 0) = n 0 := congrArg n (by decide +kernel)
  have h21 : n (block 2 1) = n 10 := congrArg n (by decide +kernel)
  have h22 : n (block 2 2) = n 17 := congrArg n (by decide +kernel)
  have h23 : n (block 2 3) = n 19 := congrArg n (by decide +kernel)
  have h30 : n (block 3 0) = n 9 := congrArg n (by decide +kernel)
  have h31 : n (block 3 1) = n 11 := congrArg n (by decide +kernel)
  have h32 : n (block 3 2) = n 13 := congrArg n (by decide +kernel)
  have h33 : n (block 3 3) = n 15 := congrArg n (by decide +kernel)
  have h40 : n (block 4 0) = n 4 := congrArg n (by decide +kernel)
  have h41 : n (block 4 1) = n 12 := congrArg n (by decide +kernel)
  have h42 : n (block 4 2) = n 18 := congrArg n (by decide +kernel)
  have h43 : n (block 4 3) = n 20 := congrArg n (by decide +kernel)
  have h50 : n (block 5 0) = n 6 := congrArg n (by decide +kernel)
  have h51 : n (block 5 1) = n 14 := congrArg n (by decide +kernel)
  have h52 : n (block 5 2) = n 21 := congrArg n (by decide +kernel)
  have h53 : n (block 5 3) = n 23 := congrArg n (by decide +kernel)
  rw [h00, h01, h02, h03, h10, h11, h12, h13, h20, h21, h22, h23, h30, h31, h32, h33, h40, h41, h42, h43, h50, h51, h52, h53, hl]
  clear h00 h01 h02 h03 h10 h11 h12 h13 h20 h21 h22 h23 h30 h31 h32 h33 h40 h41 h42 h43 h50 h51 h52 h53
  simp only [total, List.foldr_cons, List.foldr_nil]
  ac_rfl

theorem one_hot : ∀ c₀ : Fin 6, (if (0:Fin 6) = c₀ then 1 else 0) + (if (1:Fin 6) = c₀ then 1 else 0) + (if (2:Fin 6) = c₀ then 1 else 0) +
    (if (3:Fin 6) = c₀ then 1 else 0) + (if (4:Fin 6) = c₀ then 1 else 0) + (if (5:Fin 6) = c₀ then 1 else 0) = 1 := by decide

/-- Read counts that leave at most one affordable repair cost at least `12 (e+1) + 5 ((e+1) % 2)`. -/
theorem counts_bound (e : Nat) (n : Fin 24 → Nat)
    (H : ∀ c, ∀ p ∈ pairs, ∀ c', ∀ p' ∈ pairs,
      n (block c p.1) + n (block c p.2) ≤ e → n (block c' p'.1) + n (block c' p'.2) ≤ e → c = c' ∧ p = p') :
    12 * (e + 1) + 5 * ((e + 1) % 2) ≤ total every n := by
  by_cases hex : ∃ c, ∃ p ∈ pairs, n (block c p.1) + n (block c p.2) ≤ e
  · obtain ⟨c₀, p₀, hp₀, h₀⟩ := hex
    have B : ∀ c, 2 * (e+1) + (e+1) % 2 ≤ n (block c 0) + n (block c 1) + n (block c 2) + n (block c 3) + (if c = c₀ then 1 else 0) * ((e+1) % 2) := by
      intro c
      by_cases hc : c = c₀
      · subst hc
        refine block_cost (e+1) (fun i => n (block c i)) _ (Or.inr ⟨⟨p₀, hp₀, fun p hp hne => ?_⟩, by simp⟩)
        exact Nat.lt_of_not_le (fun h => hne (H c p hp c p₀ hp₀ h h₀).2)
      · refine block_cost (e+1) (fun i => n (block c i)) _ (Or.inl ⟨fun p hp => ?_, by simp [hc]⟩)
        exact Nat.lt_of_not_le (fun h => hc (H c p hp c₀ p₀ hp₀ h h₀).1)
    have b0 := B 0; have b1 := B 1; have b2 := B 2; have b3 := B 3; have b4 := B 4; have b5 := B 5
    rw [total_blocks]
    have hc := one_hot c₀
    rcases Nat.mod_two_eq_zero_or_one (e+1) with h2 | h2 <;> rw [h2] at b0 b1 b2 b3 b4 b5 ⊢ <;> omega
  · have B : ∀ c, 2 * (e+1) + (e+1) % 2 ≤ n (block c 0) + n (block c 1) + n (block c 2) + n (block c 3) + 0 * ((e+1) % 2) := fun c =>
      block_cost (e+1) (fun i => n (block c i)) 0 (Or.inl ⟨fun p hp => Nat.lt_of_not_le (fun h => hex ⟨c, p, hp, h⟩), rfl⟩)
    have b0 := B 0; have b1 := B 1; have b2 := B 2; have b3 := B 3; have b4 := B 4; have b5 := B 5
    rw [total_blocks]; omega

/-! ### Main theorem -/

theorem lower_bound (miss : Cube → Frame → Reply → Nat) (hm : EdgeCharging miss) (e d : Nat) (t : Tree Frame Reply)
    (hb : Bounded t d) (hi : Identifies Legal miss e t (fun _ => 0)) : 12 * (e + 1) + 5 * ((e + 1) % 2) ≤ d := by
  obtain ⟨n, h1, h2⟩ := phantom_path miss hm e t d (fun _ => 0) (fun _ => 0) hb hi (by intros; rfl)
  have h3 := counts_bound e n h2
  have h4 : total every (fun _ => 0) = 0 := by decide +kernel
  omega

/-- Individual-sticker errors: every identifying strategy needs `12 (e+1) + 5 ((e+1) mod 2)` frames in the worst case. -/
theorem sticker_lower_bound (e d : Nat) (t : Tree Frame Reply) (hb : Bounded t d)
    (hi : Identifies Legal stickerErrors e t (fun _ => 0)) : 12 * (e + 1) + 5 * ((e + 1) % 2) ≤ d :=
  lower_bound _ sticker_charging e d t hb hi

/-- The same bound when a wrong frame counts once. -/
theorem frame_lower_bound (e d : Nat) (t : Tree Frame Reply) (hb : Bounded t d)
    (hi : Identifies Legal frameErrors e t (fun _ => 0)) : 12 * (e + 1) + 5 * ((e + 1) % 2) ≤ d :=
  lower_bound _ frame_charging e d t hb hi

/-- The phantom itself is not a legal state. -/
theorem phantom_not_legal : ¬ Legal phantom := by unfold Legal; decide +kernel

end PhantomLowerBound

#print axioms PhantomLowerBound.sticker_lower_bound
#print axioms PhantomLowerBound.frame_lower_bound
