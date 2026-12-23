/-
  Adaptive strategies against at most `e` wrong replies, which may change between repeated queries.
-/

namespace Strategy


/-! ### Adaptive strategies with wrong replies -/

/-- A deterministic adaptive strategy: stop, or ask `q` and continue according to the reply. -/
inductive Tree (Q A : Type) where
  | stop : Tree Q A
  | ask (q : Q) (next : A → Tree Q A) : Tree Q A

/-- `Bounded t d`: every branch of `t` asks at most `d` queries. -/
def Bounded {Q A : Type} : Tree Q A → Nat → Prop
  | .stop, _ => True
  | .ask _ _, 0 => False
  | .ask _ k, d + 1 => ∀ a, Bounded (k a) d

/-- Whatever the replies are, when `t` stops at most one state in `legal` has total error at most `e`.
`miss x q a` is the number of errors in reply `a` to query `q` if the state is `x`; `err` is the error so far. -/
def Identifies {Q A S : Type} (legal : S → Prop) (miss : S → Q → A → Nat) (e : Nat) :
    Tree Q A → (S → Nat) → Prop
  | .stop, err => ∀ x y, legal x → legal y → err x ≤ e → err y ≤ e → x = y
  | .ask q k, err => ∀ a, Identifies legal miss e (k a) (fun x => err x + miss x q a)

end Strategy
