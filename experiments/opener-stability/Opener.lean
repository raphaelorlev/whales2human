import Std

/-! Rational identities and worst-case bounds for a paired Brier forecast.
    Extends the one-observation shrinkage calculation of #2015 to weighted
    panels, common-step bounds and a two-direction oracle. -/
namespace Opener

def loss (p y : Rat) := 2*(p-y)*(p-y)

theorem relative (b a r : Rat) (hb : 0 < b) :
    r < (b-a)/b ↔ 0 < (1-r)*b-a := by
  rw [Rat.lt_div_iff hb]
  grind

/-- Exact decomposition for one fixed world. D is the sum of surviving
    per-date changes due to refitting, before averaging. -/
theorem deletion (n old removed D new : Rat)
    (eqn : (n-1)*new = n*old-removed+D) :
    (n-1)*(new-old) = old-removed+D := by
  grind

/-- Either order of replacing the evaluation set and training rule. -/
theorem paired (a b c d : Rat) :
    (b-a)+(d-b) = (c-a)+(d-c) ∧ (d-b)-(c-a) = (d-c)-(b-a) := by
  grind

/-- A binary label admits one of two contributions when the fits stay fixed. -/
def choices : List (Rat × Rat) → List Rat
  | [] => [0]
  | (a,b) :: t => (choices t).map (a + ·) ++ (choices t).map (b + ·)

def bottom : List (Rat × Rat) → Rat
  | [] => 0
  | (a,b) :: t => min a b + bottom t

theorem sharp (xs : List (Rat × Rat)) :
    bottom xs ∈ choices xs ∧ ∀ z ∈ choices xs, bottom xs ≤ z := by
  induction xs with
  | nil => simp [bottom, choices]
  | cons head t ih =>
    obtain ⟨a,b⟩ := head
    obtain ⟨w, h⟩ := ih
    simp only [bottom, choices, List.mem_append, List.mem_map]
    constructor
    · by_cases hab : a ≤ b
      · exact Or.inl ⟨_, w, by rw [Rat.min_def, if_pos hab]⟩
      · exact Or.inr ⟨_, w, by rw [Rat.min_def, if_neg hab]⟩
    · intro z hz
      rcases hz with ⟨v,hv,rfl⟩ | ⟨v,hv,rfl⟩
      · have := h v hv
        have : min a b ≤ a := by grind
        grind
      · have := h v hv
        have : min a b ≤ b := by grind
        grind

/-- A bad completion is excluded exactly when too many of the selected
    readings have to disagree. Works for an arbitrary refitting procedure. -/
theorem reviews {W : Type} (conflicts : W → Nat) (good : W → Prop) (k : Nat) :
    (∀ w, conflicts w ≤ k → good w) ↔ (∀ w, ¬ good w → k < conflicts w) := by
  constructor
  · intro h w bad
    apply Nat.lt_of_not_ge
    exact fun hk => bad (h w hk)
  · intro h w ok
    apply Classical.byContradiction
    intro bad
    exact Nat.not_lt_of_le ok (h w bad)

theorem square (x : Rat) : 0 ≤ x*x := by
  by_cases h : 0 ≤ x
  · exact Rat.mul_nonneg h h
  · have hx : 0 ≤ -x := by grind
    have := Rat.mul_nonneg hx hx
    grind

/-- One-sided rounding error. Apply in both directions for a bracket. -/
theorem rounding (p q y e : Rat) (hp : 0 ≤ p) (hp' : p ≤ 1) (_hq : 0 ≤ q)
    (_hq' : q ≤ 1) (hy : 0 ≤ y) (hy' : y ≤ 1)
    (lo : -e ≤ p-q) (hi : p-q ≤ e) : loss p y - loss q y ≤ 4*e := by
  unfold loss
  by_cases h : 0 ≤ p-q
  · have := Rat.mul_le_mul_of_nonneg_left (show p+q-2*y ≤ 2 by grind) h
    grind
  · have := Rat.mul_le_mul_of_nonneg_left (show 2*y-p-q ≤ 2 by grind)
       (show 0 ≤ q-p by grind)
    grind

structure Row where
  w : Rat
  y : Rat
  p : Rat
  a : Rat
  hw : 0 ≤ w

def b (r : Row) := r.w * loss r.p r.y
def l (r : Row) := 4*r.w*(r.y-r.p)*(r.a-r.p)
def q (r : Row) := 2*r.w*(r.a-r.p)*(r.a-r.p)
def mix (r : Row) (t : Rat) := r.p + t*(r.a-r.p)
def gain (r : Row) (t f : Rat) := (1-f)*b r - r.w*loss (mix r t) r.y

def curve (B L Q t f : Rat) := t*(L-t*Q) - f*B

theorem aggregate (rs : List Row) (t f : Rat) :
    (rs.map (fun r => gain r t f)).sum =
      curve (rs.map b).sum (rs.map l).sum (rs.map q).sum t f := by
  induction rs with
  | nil => simp [curve] <;> grind
  | cons r rs ih =>
    simp only [List.map_cons, List.sum_cons, ih, curve]
    have one : gain r t f = t*(l r - t*q r) - f*b r := by
      unfold gain b l q loss mix
      grind
    rw [one]
    grind

theorem convexCost (rs : List Row) : 0 ≤ (rs.map q).sum := by
  induction rs with
  | nil => simp
  | cons r rs ih =>
    simp only [List.map_cons, List.sum_cons]
    have h := Rat.mul_nonneg r.hw (square (r.a-r.p))
    unfold q at *
    grind

theorem obstruction (B L Q t f : Rat) (hB : 0 ≤ B) (hL : L < 0) (hQ : 0 ≤ Q)
    (ht : 0 < t) (hf : 0 ≤ f) : curve B L Q t f < 0 := by
  have := Rat.mul_nonneg hf hB
  have := Rat.mul_nonneg (show 0 ≤ t by grind) hQ
  have := Rat.mul_pos ht (show 0 < t*Q-L by grind)
  unfold curve
  grind

theorem tangent (B L Q t f s : Rat) (hq : 0 ≤ Q) :
    curve B L Q t f ≤ curve B L Q s f + (L-2*s*Q)*(t-s) := by
  have := Rat.mul_nonneg hq (square (t-s))
  unfold curve
  grind

/-- Two support lines suffice for an upper bound on a common-step guarantee.
    m need only be a lower envelope, so this works for any number of panels. -/
theorem commonCap (m : Rat → Rat) (s a b c d u : Rat)
    (left : ∀ t, m t ≤ a + b*(t-s)) (right : ∀ t, m t ≤ c + d*(t-s))
    (ha : a ≤ u) (hb : 0 ≤ b) (hc : c ≤ u) (hd : d ≤ 0) (t : Rat) : m t ≤ u := by
  by_cases h : t ≤ s
  · have := Rat.mul_nonneg hb (show 0 ≤ s-t by grind)
    have := left t
    grind
  · have := Rat.mul_nonneg (show 0 ≤ -d by grind) (show 0 ≤ t-s by grind)
    have := right t
    grind

/- A baseline (training fraction), two displacements u and v from it,
   and e = label minus baseline. p and a below denote the two mixture weights. -/
structure Direction where
  w : Rat
  e : Rat
  u : Rat
  v : Rat
  hw : 0 ≤ w

def disp (r : Direction) (p a : Rat) := p*r.u + a*r.v
def benefit (r : Direction) (p a : Rat) :=
  2*r.w*(r.e*r.e - (r.e-disp r p a)*(r.e-disp r p a))
def gx (r : Direction) (s t : Rat) := 4*r.w*(r.e-disp r s t)*r.u
def gz (r : Direction) (s t : Rat) := 4*r.w*(r.e-disp r s t)*r.v

def total (rs : List Direction) (p a : Rat) := (rs.map (fun r => benefit r p a)).sum
def dx (rs : List Direction) (s t : Rat) := (rs.map (fun r => gx r s t)).sum
def dz (rs : List Direction) (s t : Rat) := (rs.map (fun r => gz r s t)).sum

theorem plane (rs : List Direction) (p a s t : Rat) :
    total rs p a ≤ total rs s t + dx rs s t*(p-s) + dz rs s t*(a-t) := by
  induction rs with
  | nil => simp [total, dx, dz] <;> grind
  | cons r rs ih =>
    have h : benefit r p a ≤ benefit r s t + gx r s t*(p-s) + gz r s t*(a-t) := by
      have sq := Rat.mul_nonneg r.hw (square (disp r p a - disp r s t))
      unfold benefit gx gz disp at *
      grind
    unfold total dx dz at *
    simp only [List.map_cons, List.sum_cons]
    grind

/-- Only three vertex values are needed to certify a bound on the whole triangle. -/
theorem triangleCap (rs : List Direction) (p a s t u : Rat)
    (hp : 0 ≤ p) (ha : 0 ≤ a) (mixing : p+a ≤ 1)
    (origin : total rs s t - dx rs s t*s - dz rs s t*t ≤ u)
    (history : total rs s t + dx rs s t*(1-s) - dz rs s t*t ≤ u)
    (cue : total rs s t - dx rs s t*s + dz rs s t*(1-t) ≤ u) :
    total rs p a ≤ u := by
  have := Rat.mul_le_mul_of_nonneg_left origin (show 0 ≤ 1-p-a by grind)
  have := Rat.mul_le_mul_of_nonneg_left history hp
  have := Rat.mul_le_mul_of_nonneg_left cue ha
  have := plane rs p a s t
  grind

theorem rateBest (rs : List Direction) (p a : Rat) (hp : 0 ≤ p) (ha : 0 ≤ a)
    (nontrivial : 0 < p+a) (left : dx rs 0 0 < 0) (right : dz rs 0 0 < 0) :
    total rs p a < total rs 0 0 := by
  have bound := plane rs p a 0 0
  have hx := Rat.mul_nonneg (show 0 ≤ -dx rs 0 0 by grind) hp
  have hz := Rat.mul_nonneg (show 0 ≤ -dz rs 0 0 by grind) ha
  by_cases h : 0 < p
  · have := Rat.mul_pos (show 0 < -dx rs 0 0 by grind) h
    grind
  · have := Rat.mul_pos (show 0 < -dz rs 0 0 by grind) (show 0 < a by grind)
    grind

/-- If m is the mean donor prediction, replacing the mean forecast by a
    random donor adds twice the donor variance to the expected loss. -/
theorem donorLoss (ps : List Rat) (m y : Rat)
    (centered : (ps.map (fun p => p-m)).sum = 0) :
    (ps.map (fun p => loss p y)).sum =
    (ps.map (fun _ => loss m y)).sum + (ps.map (fun p => loss p m)).sum := by
  have decomp : ∀ xs : List Rat, (xs.map (fun p => loss p y)).sum =
      (xs.map (fun _ => loss m y)).sum + (xs.map (fun p => loss p m)).sum +
      4*(m-y)*(xs.map (fun p => p-m)).sum := by
    intro xs
    induction xs with
    | nil => simp <;> grind
    | cons z zs ih =>
      simp only [List.map_cons, List.sum_cons, ih]
      unfold loss
      grind
  rw [decomp ps, centered]
  grind

def poly (g h C D K x z : Rat) := g*x + h*z - C*x*x - 2*K*x*z - D*z*z

def uu (r : Direction) := 2*r.w*r.u*r.u
def vv (r : Direction) := 2*r.w*r.v*r.v
def uv (r : Direction) := 2*r.w*r.u*r.v

/-- Exact link between the row-wise scoring rule and the five coefficients. -/
theorem expansion (rs : List Direction) (x z : Rat) :
    total rs x z = poly (dx rs 0 0) (dz rs 0 0) (rs.map uu).sum
      (rs.map vv).sum (rs.map uv).sum x z := by
  induction rs with
  | nil => simp [total, dx, dz, poly] <;> grind
  | cons r rs ih =>
    unfold total dx dz poly at *
    simp only [List.map_cons, List.sum_cons, ih]
    unfold benefit gx gz disp uu vv uv
    grind

/-- If the history slope is nonpositive and the cross term nonnegative,
    any nonnegative history weight can only reduce the improvement. -/
theorem dropHistory (g h C D K x z H d : Rat) (hg : g ≤ 0) (hh : h ≤ H)
    (hc : 0 ≤ C) (hd : d ≤ D) (hk : 0 ≤ K) (hx : 0 ≤ x) (hz : 0 ≤ z) :
    poly g h C D K x z ≤ z*(H-d*z) := by
  have := Rat.mul_nonneg (show 0 ≤ -g by grind) hx
  have := Rat.mul_le_mul_of_nonneg_right hh hz
  have := Rat.mul_nonneg hc (square x)
  have := Rat.mul_nonneg hk (Rat.mul_nonneg hx hz)
  have := Rat.mul_le_mul_of_nonneg_right hd (square z)
  unfold poly
  grind

/-- Discriminant certificate. No division by a possibly tiny slope. -/
theorem discriminant (value z H d : Rat) (hd : 0 < d) (hv : value ≤ z*(H-d*z)) :
    4*d*value ≤ H*H := by
  have := Rat.mul_le_mul_of_nonneg_left hv (show 0 ≤ d by grind)
  have := square (H-2*d*z)
  grind

end Opener
