import PermSign

/-
  The 3x3x3 cube with fixed centres: reachable states and the colours seen at sticker addresses.
-/

namespace CubeModel
open PermSign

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

end CubeModel
