import Opener
import OpenerData

/-!
Conditional finite certificates. The table is checked in Lean. Whether
it encloses particular fitted forecasts is checked outside Lean.
-/
namespace Opener

def rule (b d e : Bool) : Bool := b && !d && !e

/-- These tests use a spare micro-unit on each side of zero.
    a,b,c,d,e are the five unobserved endpoints in source order. -/
theorem cells (a b c d e : Bool) :
    (if d then (cell a b c d e).twoHigh < -1 else 1 < (cell a b c d e).twoLow) ∧
    (if b && !e then 1 < (cell a b c d e).sixLow else (cell a b c d e).sixHigh < -1) ∧
    (rule b d e = true → 1 < (cell a b c d e).allLow) := by
  cases a <;> cases b <;> cases c <;> cases d <;> cases e <;> decide

/-- Scores of either set of folds, in micro-Brier. allM and allG
    denote minima over the full panel and all applicable omissions.
    M is the 2% margin, G is raw gain. -/
structure Panel where
  allM : Rat
  allG : Rat
  m2 : Rat
  g2 : Rat
  m26 : Rat
  g26 : Rat
  order : allM ≤ allG ∧ m2 ≤ g2 ∧ m26 ≤ g26 ∧ allG ≤ g2 ∧ allG ≤ g26

def enclosed (z : Cell) (p : Panel) : Prop :=
  z.allLow ≤ p.allM ∧ z.twoLow ≤ p.m2 ∧ p.g2 ≤ z.twoHigh ∧
  z.sixLow ≤ p.m26 ∧ p.g26 ≤ z.sixHigh

/-- Covers both strict positivity and a tolerance of 0.0001 micro-units. -/
theorem pass (a b c d e : Bool) (p : Panel) (eps : Rat) (h0 : 0 ≤ eps) (h1 : eps ≤ 1)
    (bounds : enclosed (cell a b c d e) p) :
    (eps < p.m2 ↔ d = false) ∧ (eps < p.g2 ↔ d = false) ∧
    (eps < p.m26 ↔ b = true ∧ e = false) ∧ (eps < p.g26 ↔ b = true ∧ e = false) ∧
    (eps < p.allM ↔ rule b d e = true) ∧ (eps < p.allG ↔ rule b d e = true) := by
  have table := cells a b c d e
  have ordered := p.order
  unfold enclosed at bounds
  unfold rule at *
  cases b <;> cases d <;> cases e <;> simp only [Bool.not_false, Bool.not_true,
    Bool.true_and, Bool.false_and, Bool.false_eq_true, if_true, if_false] at * <;> grind

def same (asked x y : Bool) : Prop := asked = true → x = y

def decides (A B C D E : Bool) : Prop :=
  ∀ a b c d e a' b' c' d' e' : Bool, same A a a' → same B b b' →
    same C c c' → same D d d' → same E e e' → rule b d e = rule b' d' e'

/-- A nonadaptive set of readings determines the verdict for every outcome
    exactly when it contains the three indicated coordinates. -/
theorem leastReview (A B C D E : Bool) :
    decides A B C D E ↔ B = true ∧ D = true ∧ E = true := by
  constructor
  · intro dec
    have hb := dec false true false false false false false false false false
    have hd := dec false true false false false false true false true false
    have he := dec false true false false false false true false false true
    simp [same, rule] at hb hd he
    grind
  · intro h a b c d e a' b' c' d' e' _ hb _ hd he
    rw [hb h.1, hd h.2.1, he h.2.2]

def passing (fixZero : Bool) : List (Bool × Bool × Bool × Bool × Bool) :=
  let bits := [false, true]
  bits.flatMap fun a =>
  (if fixZero then [false] else bits).flatMap fun b =>
  bits.flatMap fun c =>
  bits.flatMap fun d =>
  bits.flatMap fun e =>
  if rule b d e then [(a,b,c,d,e)] else []

theorem count : (passing false).length = 4 ∧ passing true = [] := by decide

def nanoCap (linked : Bool) : Rat := if linked then 467534 else 13501111

/-- All 16 coefficient boxes. This version uses no precomputed oracle value. -/
theorem edgeCaps (linked c d e : Bool) :
    let t := edge linked c d e
    0 < t.bLo ∧ t.gHi < 0 ∧ 0 < t.kLo ∧ 0 < t.dLo ∧
    1000000000*t.hHi*t.hHi < 4*t.dLo*t.bLo*nanoCap linked := by
  cases linked <;> cases c <;> cases d <;> cases e <;>
    simp only [edge, nanoCap, Bool.false_eq_true, if_false, if_true] <;> grind

def box (t : Edge) (B g h D K : Rat) : Prop :=
  t.bLo ≤ B ∧ g ≤ t.gHi ∧ h ≤ t.hHi ∧ t.dLo ≤ D ∧ t.kLo ≤ K

/-- The conclusion holds even on the whole nonnegative quadrant.
    For the triangle of forecasts the additional condition is x + z ≤ 1. -/
theorem oracleUpper (linked c d e : Bool) (B g h C D K x z : Rat)
    (bounds : box (edge linked c d e) B g h D K) (hc : 0 ≤ C) (hx : 0 ≤ x) (hz : 0 ≤ z) :
    poly g h C D K x z / B < nanoCap linked / 1000000000 ∧
    poly g h C D K x z / B < 1/50 := by
  let t := edge linked c d e
  obtain ⟨pb, ng, pk, pd, cap⟩ := edgeCaps linked c d e
  obtain ⟨bb, bg, bh, bd, bk⟩ := bounds
  have limit := dropHistory g h C D K x z t.hHi t.dLo
    (by grind) bh hc bd (by grind) hx hz
  have disc := discriminant _ _ _ _ pd limit
  have pos : 0 < B := by grind
  have rate : 0 < nanoCap linked ∧ nanoCap linked/1000000000 < 1/50 := by
    cases linked <;> simp only [nanoCap, Bool.false_eq_true, if_false, if_true] <;> grind
  have hbase := Rat.mul_le_mul_of_nonneg_left bb
    (show 0 ≤ t.dLo*nanoCap linked from Rat.mul_nonneg (by grind) (by grind))
  have result : poly g h C D K x z / B < nanoCap linked / 1000000000 := by
    rw [Rat.div_lt_iff pos]
    apply Rat.lt_of_mul_lt_mul_left (c := 4*t.dLo*1000000000) _ (by grind)
    have eq : nanoCap linked/1000000000*1000000000 = nanoCap linked :=
      Rat.div_mul_cancel (by decide)
    have move : 4*t.dLo*1000000000*(nanoCap linked/1000000000*B) =
        4*t.dLo*nanoCap linked*B := by grind
    grind
  grind

theorem feasiblePoint (linked : Bool) :
    let t := edge linked false false false
    0 ≤ t.probe ∧ t.probe ≤ 1000000 ∧
    1000*(nanoCap linked-1)*t.bHi < t.probe*(1000000*t.hLo - t.probe*t.dHi) := by
  cases linked <;> simp only [edge, nanoCap, Bool.false_eq_true, if_false, if_true] <;> grind

/-- A feasible forecast certifies the matching lower bound for the maximum. -/
theorem oracleLower (linked : Bool) (B g h C D K : Rat) (pos : 0 < B)
    (hb : B ≤ (edge linked false false false).bHi)
    (hh : (edge linked false false false).hLo ≤ h)
    (hd : D ≤ (edge linked false false false).dHi) :
    ∃ z : Rat, 0 ≤ z ∧ z ≤ 1 ∧
      (nanoCap linked-1) / 1000000000 < poly g h C D K 0 z / B := by
  let t := edge linked false false false
  let z := t.probe/1000000
  have eq : z*1000000 = t.probe := Rat.div_mul_cancel (by decide)
  obtain ⟨n, u, cert⟩ := feasiblePoint linked
  have hz : 0 ≤ z := by grind
  refine ⟨z, hz, by grind, ?_⟩
  rw [Rat.lt_div_iff pos]
  have rate : 0 ≤ nanoCap linked - 1 := by
    cases linked <;> simp only [nanoCap, Bool.false_eq_true, if_false, if_true] <;> grind
  have := Rat.mul_le_mul_of_nonneg_left hb rate
  have := Rat.mul_le_mul_of_nonneg_right hh hz
  have := Rat.mul_le_mul_of_nonneg_right hd (square z)
  have eq2 : (nanoCap linked-1)/1000000000*1000000000 = nanoCap linked-1 :=
    Rat.div_mul_cancel (by decide)
  have mv : t.probe*(1000000*t.hLo - t.probe*t.dHi) =
      1000000000000*(z*t.hLo - z*z*t.dHi) := by grind
  unfold poly
  grind

end Opener
