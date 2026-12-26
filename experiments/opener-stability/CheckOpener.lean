import OpenerCases

open Opener

-- Type contracts are checked independently of the generated bounds.
example : ∀ b a r : Rat, 0 < b → (r < (b-a)/b ↔ 0 < (1-r)*b-a) := Opener.relative
example : ∀ n old removed change new : Rat, (n-1)*new = n*old-removed+change →
  (n-1)*(new-old) = old-removed+change := Opener.deletion
example : ∀ a b c d : Rat, (b-a)+(d-b) = (c-a)+(d-c) ∧ (d-b)-(c-a) = (d-c)-(b-a) :=
  Opener.paired
example : ∀ xs : List (Rat × Rat), bottom xs ∈ choices xs ∧
  ∀ z ∈ choices xs, bottom xs ≤ z := Opener.sharp
example : ∀ {W : Type} (m : W → Nat) (p : W → Prop) (k : Nat),
  (∀ w, m w ≤ k → p w) ↔ (∀ w, ¬p w → k < m w) := Opener.reviews
example : ∀ t : Rat, 0 ≤ t*t := Opener.square
example : ∀ p q y e : Rat, 0 ≤ p → p ≤ 1 → 0 ≤ q → q ≤ 1 → 0 ≤ y → y ≤ 1 →
  -e ≤ p-q → p-q ≤ e → loss p y - loss q y ≤ 4*e := Opener.rounding
example : ∀ (rs : List Row) (t f : Rat), (rs.map (fun r => gain r t f)).sum =
  curve (rs.map b).sum (rs.map l).sum (rs.map q).sum t f := Opener.aggregate
example : ∀ rs : List Row, 0 ≤ (rs.map q).sum := Opener.convexCost
example : ∀ B L Q t f : Rat, 0 ≤ B → L < 0 → 0 ≤ Q → 0 < t → 0 ≤ f →
  curve B L Q t f < 0 := Opener.obstruction
example : ∀ B L Q t f s : Rat, 0 ≤ Q →
  curve B L Q t f ≤ curve B L Q s f + (L-2*s*Q)*(t-s) := Opener.tangent
example : ∀ (f : Rat → Rat) (s a b c d u : Rat), (∀ t, f t ≤ a+b*(t-s)) →
  (∀ t, f t ≤ c+d*(t-s)) → a ≤ u → 0 ≤ b → c ≤ u → d ≤ 0 → ∀ t, f t ≤ u :=
  Opener.commonCap
example : ∀ (rs : List Direction) (p a s t : Rat),
  total rs p a ≤ total rs s t + dx rs s t*(p-s) + dz rs s t*(a-t) := Opener.plane
example : ∀ (rs : List Direction) (p a s t u : Rat), 0 ≤ p → 0 ≤ a → p+a ≤ 1 →
  total rs s t - dx rs s t*s - dz rs s t*t ≤ u →
  total rs s t + dx rs s t*(1-s) - dz rs s t*t ≤ u →
  total rs s t - dx rs s t*s + dz rs s t*(1-t) ≤ u → total rs p a ≤ u :=
  Opener.triangleCap
example : ∀ (rs : List Direction) (x z : Rat), 0 ≤ x → 0 ≤ z → 0 < x+z →
  dx rs 0 0 < 0 → dz rs 0 0 < 0 → total rs x z < total rs 0 0 := Opener.rateBest
example : ∀ (ps : List Rat) (m y : Rat), (ps.map (fun p => p-m)).sum = 0 →
  (ps.map (fun p => loss p y)).sum =
    (ps.map (fun _ => loss m y)).sum + (ps.map (fun p => loss p m)).sum := Opener.donorLoss
example : ∀ (rs : List Direction) (x z : Rat), total rs x z =
  poly (dx rs 0 0) (dz rs 0 0) (rs.map uu).sum (rs.map vv).sum (rs.map uv).sum x z :=
  Opener.expansion
example : ∀ g h C D K x z H d : Rat, g ≤ 0 → h ≤ H → 0 ≤ C → d ≤ D → 0 ≤ K →
  0 ≤ x → 0 ≤ z → poly g h C D K x z ≤ z*(H-d*z) := Opener.dropHistory
example : ∀ v z H d : Rat, 0 < d → v ≤ z*(H-d*z) → 4*d*v ≤ H*H := Opener.discriminant
example : ∀ a b c d e : Bool,
  (if d then (cell a b c d e).twoHigh < -1 else 1 < (cell a b c d e).twoLow) ∧
  (if b && !e then 1 < (cell a b c d e).sixLow else (cell a b c d e).sixHigh < -1) ∧
  (rule b d e = true → 1 < (cell a b c d e).allLow) := Opener.cells
example : ∀ (a b c d e : Bool) (p : Panel) (eps : Rat), 0 ≤ eps → eps ≤ 1 →
  enclosed (cell a b c d e) p →
  (eps < p.m2 ↔ d = false) ∧ (eps < p.g2 ↔ d = false) ∧
  (eps < p.m26 ↔ b = true ∧ e = false) ∧ (eps < p.g26 ↔ b = true ∧ e = false) ∧
  (eps < p.allM ↔ rule b d e = true) ∧ (eps < p.allG ↔ rule b d e = true) := Opener.pass
example : ∀ A B C D E : Bool, decides A B C D E ↔ B = true ∧ D = true ∧ E = true :=
  Opener.leastReview
example : (passing false).length = 4 ∧ passing true = [] := Opener.count
example : ∀ linked c d e : Bool, let t := edge linked c d e
  0 < t.bLo ∧ t.gHi < 0 ∧ 0 < t.kLo ∧ 0 < t.dLo ∧
    1000000000*t.hHi*t.hHi < 4*t.dLo*t.bLo*nanoCap linked := Opener.edgeCaps
example : ∀ (linked c d e : Bool) (B g h C D K x z : Rat), box (edge linked c d e) B g h D K →
  0 ≤ C → 0 ≤ x → 0 ≤ z → poly g h C D K x z / B < nanoCap linked / 1000000000 ∧
  poly g h C D K x z / B < 1/50 := Opener.oracleUpper
example : ∀ linked : Bool, let t := edge linked false false false
  0 ≤ t.probe ∧ t.probe ≤ 1000000 ∧
  1000*(nanoCap linked-1)*t.bHi < t.probe*(1000000*t.hLo-t.probe*t.dHi) := Opener.feasiblePoint
example : ∀ (linked : Bool) (B g h C D K : Rat), 0 < B → B ≤ (edge linked false false false).bHi →
  (edge linked false false false).hLo ≤ h → D ≤ (edge linked false false false).dHi →
  ∃ z : Rat, 0 ≤ z ∧ z ≤ 1 ∧ (nanoCap linked-1) / 1000000000 < poly g h C D K 0 z / B :=
  Opener.oracleLower

#print axioms Opener.relative
#print axioms Opener.deletion
#print axioms Opener.paired
#print axioms Opener.sharp
#print axioms Opener.reviews
#print axioms Opener.square
#print axioms Opener.rounding
#print axioms Opener.aggregate
#print axioms Opener.convexCost
#print axioms Opener.obstruction
#print axioms Opener.tangent
#print axioms Opener.commonCap
#print axioms Opener.plane
#print axioms Opener.triangleCap
#print axioms Opener.rateBest
#print axioms Opener.donorLoss
#print axioms Opener.expansion
#print axioms Opener.dropHistory
#print axioms Opener.discriminant
#print axioms Opener.cells
#print axioms Opener.pass
#print axioms Opener.leastReview
#print axioms Opener.count
#print axioms Opener.edgeCaps
#print axioms Opener.oracleUpper
#print axioms Opener.feasiblePoint
#print axioms Opener.oracleLower
