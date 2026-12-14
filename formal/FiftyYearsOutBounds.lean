/-
  FiftyYearsOutBounds.lean
  Self-contained, zero-dependency Lean 4.36.0 formalization of the core
  mathematical bounds in the Fifty Years Out audit.

  Every theorem is proved from first principles over exact Rat, Nat, Bool,
  and Fin types with zero `sorry`, zero `admit`, and zero custom axioms.
-/

/-! ## Foundational Exact Rational Helpers -/

theorem rat_pow_nonneg (r : Rat) (hr : 0 ≤ r) : ∀ (n : Nat), 0 ≤ r ^ n
  | 0 => by grind
  | n + 1 => by
    rw [Rat.pow_succ]
    exact Rat.mul_nonneg (rat_pow_nonneg r hr n) hr

theorem rat_mul_pos {a b : Rat} (ha : 0 < a) (hb : 0 < b) : 0 < a * b := by
  have h := Rat.mul_lt_mul_of_pos_left hb ha
  grind

theorem rat_mul_le_mul {a b c d : Rat}
    (hb : 0 ≤ b) (hc : 0 ≤ c) (hab : a ≤ b) (hcd : c ≤ d) :
    a * c ≤ b * d := by
  have h1 : a * c ≤ b * c := Rat.mul_le_mul_of_nonneg_right hab hc
  have h2 : b * c ≤ b * d := Rat.mul_le_mul_of_nonneg_left hcd hb
  grind

theorem rat_eq_div_iff {a b c : Rat} (hc : 0 < c) : a = b / c ↔ a * c = b := by
  have h1 : a < b / c ↔ a * c < b := Rat.lt_div_iff hc
  have h2 : b / c < a ↔ b < a * c := Rat.div_lt_iff hc
  grind

theorem rat_div_lt_div_iff {a b c d : Rat} (hb : 0 < b) (hd : 0 < d) :
    a / b < c / d ↔ a * d < c * b := by
  have hMulDiv : (c / d) * b = (c * b) / d := by grind
  rw [Rat.div_lt_iff hb, hMulDiv, Rat.lt_div_iff hd]

theorem rat_mul_cancel_right {a b c : Rat} (hc : 0 < c) : a * c = b * c ↔ a = b := by
  constructor
  · intro hEq
    by_cases hLt : a < b
    · have h := Rat.mul_lt_mul_of_pos_right hLt hc
      grind
    · by_cases hGt : b < a
      · have h := Rat.mul_lt_mul_of_pos_right hGt hc
        grind
      · grind
  · intro hEq
    subst hEq
    rfl

theorem natCast_pos_rat {k : Nat} (hk : 0 < k) : (0 : Rat) < (k : Rat) := by
  have hCast : ((0 : Nat) : Rat) < (k : Rat) := (@Rat.natCast_lt_natCast 0 k).mpr hk
  have hZero : ((0 : Nat) : Rat) = 0 := by grind
  grind

def InUnitInterval (x : Rat) : Prop := 0 ≤ x ∧ x ≤ 1

/-! ## 1. Kremer O-Ring Serial Decay & Verified Retry Recovery -/

/-- Adding one unverified serial step monotonically degrades chain reliability for `0 ≤ r ≤ 1`. -/
theorem oring_pow_le (r : Rat) (hr0 : 0 ≤ r) (hr1 : r ≤ 1) (n : Nat) :
    r ^ (n + 1) ≤ r ^ n := by
  rw [Rat.pow_succ]
  have hpow : 0 ≤ r ^ n := rat_pow_nonneg r hr0 n
  have hmul : r ^ n * r ≤ r ^ n * 1 := Rat.mul_le_mul_of_nonneg_left hr1 hpow
  grind

/-- Multi-step O-ring reliability is antitone in chain length `n`. -/
theorem oring_pow_antitone (r : Rat) (hr0 : 0 ≤ r) (hr1 : r ≤ 1) :
    ∀ {m n : Nat}, m ≤ n → r ^ n ≤ r ^ m
  | m, 0, hmn => by
    have hm0 : m = 0 := by omega
    subst hm0
    grind
  | m, n + 1, hmn => by
    by_cases hle : m ≤ n
    · have ih : r ^ n ≤ r ^ m := oring_pow_antitone r hr0 hr1 hle
      have hstep : r ^ (n + 1) ≤ r ^ n := oring_pow_le r hr0 hr1 n
      grind
    · have hEq : m = n + 1 := by omega
      subst hEq
      grind

/-- Effective single-step reliability with an exact verifier and `k` independent attempts. -/
def verifiedStepReliability (r : Rat) (k : Nat) : Rat :=
  1 - (1 - r) ^ k

/-- Exact certification: 20 unverified steps at 90% step reliability collapse below 13% (12.16%),
    while 3 verified attempts per step reach 99.9% per-step and exceed 98% across 20 steps. -/
theorem oring_20step_90pct_bound :
    ((9 : Rat) / 10) ^ 20 < 13 / 100 ∧
    verifiedStepReliability ((9 : Rat) / 10) 3 = 999 / 1000 ∧
    (verifiedStepReliability ((9 : Rat) / 10) 3) ^ 20 > 98 / 100 := by
  unfold verifiedStepReliability
  grind

/-! ## 2. Verifier Economic Dominance Threshold -/

/-- A task is economically automatable when AI retry compute plus verification undercuts human wage. -/
def TaskAutomatable (k cAI cv wH : Rat) : Prop :=
  k * cAI + cv < wH

/-- Exact algebraic threshold for verifier-backed AI arbitrage. -/
theorem verifier_arbitrage_iff (k cAI cv wH : Rat) (hk : 0 < k) :
    (TaskAutomatable k cAI cv wH ↔ cv < wH - k * cAI) ∧
    (TaskAutomatable k cAI cv wH ↔ cAI < (wH - cv) / k) := by
  unfold TaskAutomatable
  constructor
  · grind
  · rw [Rat.lt_div_iff hk]
    grind

/-- Increasing verification cost shrinks the automatable set, and once `cv ≥ wH` no task with
    nonnegative inference cost can be automated profitably. -/
theorem verifier_automatable_shrinking (k cAI cv1 cv2 wH : Rat)
    (hk : 0 ≤ k) (hcAI : 0 ≤ cAI) :
    (cv1 ≤ cv2 → TaskAutomatable k cAI cv2 wH → TaskAutomatable k cAI cv1 wH) ∧
    (wH ≤ cv2 → ¬ TaskAutomatable k cAI cv2 wH) := by
  unfold TaskAutomatable
  have hProd : 0 ≤ k * cAI := Rat.mul_nonneg hk hcAI
  grind

/-! ## 3. Fixed-State Compression Pigeonhole & Exact-Recall Lower Bound -/

/-- Finite pigeonhole principle: no map `Fin m → Fin n` with `n < m` can be injective. -/
theorem fin_pigeonhole :
    ∀ (n m : Nat), n < m → ∀ (f : Fin m → Fin n), ∃ x y : Fin m, x ≠ y ∧ f x = f y
  | 0, m, hnm, f =>
    let z := f ⟨0, hnm⟩
    False.elim (by have := z.isLt; omega)
  | n + 1, 0, hnm, _ => False.elim (by omega)
  | n + 1, m + 1, hnm, f => by
    let top : Fin (m + 1) := ⟨m, Nat.lt_succ_self m⟩
    by_cases hHit : ∃ i : Fin m, f ⟨i.val, Nat.lt_succ_of_lt i.isLt⟩ = f top
    · obtain ⟨i, hiEq⟩ := hHit
      refine ⟨⟨i.val, Nat.lt_succ_of_lt i.isLt⟩, top, ?_, hiEq⟩
      intro hSame
      have hVal : i.val = m := congrArg Fin.val hSame
      have hiLt := i.isLt
      omega
    · have hNoTop : ∀ i : Fin m, f ⟨i.val, Nat.lt_succ_of_lt i.isLt⟩ ≠ f top :=
        fun i h => hHit ⟨i, h⟩
      have hShrinkBound : ∀ i : Fin m,
          (if (f ⟨i.val, Nat.lt_succ_of_lt i.isLt⟩).val < n
           then (f ⟨i.val, Nat.lt_succ_of_lt i.isLt⟩).val
           else (f top).val) < n := by
        intro i
        have hFiLt := (f ⟨i.val, Nat.lt_succ_of_lt i.isLt⟩).isLt
        have hTopLt := (f top).isLt
        have hNeVal : (f ⟨i.val, Nat.lt_succ_of_lt i.isLt⟩).val ≠ (f top).val :=
          fun h => hNoTop i (Fin.ext h)
        split <;> omega
      let shrink (i : Fin m) : Fin n :=
        ⟨if (f ⟨i.val, Nat.lt_succ_of_lt i.isLt⟩).val < n
         then (f ⟨i.val, Nat.lt_succ_of_lt i.isLt⟩).val
         else (f top).val, hShrinkBound i⟩
      obtain ⟨a, b, habNe, habEq⟩ := fin_pigeonhole n m (by omega) shrink
      refine ⟨⟨a.val, Nat.lt_succ_of_lt a.isLt⟩, ⟨b.val, Nat.lt_succ_of_lt b.isLt⟩, ?_, ?_⟩
      · intro hSame
        apply habNe
        have hVal : (⟨a.val, Nat.lt_succ_of_lt a.isLt⟩ : Fin (m + 1)).val =
            (⟨b.val, Nat.lt_succ_of_lt b.isLt⟩ : Fin (m + 1)).val := congrArg Fin.val hSame
        exact Fin.ext hVal
      · have habVal :
            (if (f ⟨a.val, Nat.lt_succ_of_lt a.isLt⟩).val < n
             then (f ⟨a.val, Nat.lt_succ_of_lt a.isLt⟩).val
             else (f top).val) =
            (if (f ⟨b.val, Nat.lt_succ_of_lt b.isLt⟩).val < n
             then (f ⟨b.val, Nat.lt_succ_of_lt b.isLt⟩).val
             else (f top).val) :=
          congrArg Fin.val habEq
        have haLt := (f ⟨a.val, Nat.lt_succ_of_lt a.isLt⟩).isLt
        have hbLt := (f ⟨b.val, Nat.lt_succ_of_lt b.isLt⟩).isLt
        have htLt := (f top).isLt
        have haNe : (f ⟨a.val, Nat.lt_succ_of_lt a.isLt⟩).val ≠ (f top).val :=
          fun h => hNoTop a (Fin.ext h)
        have hbNe : (f ⟨b.val, Nat.lt_succ_of_lt b.isLt⟩).val ≠ (f top).val :=
          fun h => hNoTop b (Fin.ext h)
        apply Fin.ext
        by_cases ha : (f ⟨a.val, Nat.lt_succ_of_lt a.isLt⟩).val < n <;>
          by_cases hb : (f ⟨b.val, Nat.lt_succ_of_lt b.isLt⟩).val < n <;>
          simp [ha, hb] at habVal <;>
          omega

/-- Fixed-state compression lower bound over `Fin (2 ^ B)`: whenever identifier cardinality
    `M > 2 ^ B`, every encoder has a distinct-input collision and every decoder makes at least
    one exact-recall error. -/
theorem lossy_state_collision_exists {B M : Nat} (hCap : 2 ^ B < M)
    (enc : Fin M → Fin (2 ^ B)) (dec : Fin (2 ^ B) → Fin M) :
    (∃ x y : Fin M, x ≠ y ∧ enc x = enc y) ∧
    (∃ x : Fin M, dec (enc x) ≠ x) := by
  obtain ⟨x, y, hxne, henc⟩ := fin_pigeonhole (2 ^ B) M hCap enc
  refine ⟨⟨x, y, hxne, henc⟩, ?_⟩
  by_cases hx : dec (enc x) = x
  · refine ⟨y, ?_⟩
    intro hy
    apply hxne
    rw [← hx, henc, hy]
  · exact ⟨x, hx⟩

/-- Length-`B` bitvector state (`Bool` tuple of length `B`). -/
inductive BitTuple : Nat → Type where
  | nil : BitTuple 0
  | cons : Bool → BitTuple n → BitTuple (n + 1)

def bitTupleToFin : {B : Nat} → BitTuple B → Fin (2 ^ B)
  | 0, .nil => ⟨0, by decide⟩
  | n + 1, .cons false rest =>
    let sub := bitTupleToFin rest
    have hPow : 2 ^ (n + 1) = 2 * 2 ^ n := by grind
    ⟨sub.val, by have := sub.isLt; omega⟩
  | n + 1, .cons true rest =>
    let sub := bitTupleToFin rest
    have hPow : 2 ^ (n + 1) = 2 * 2 ^ n := by grind
    ⟨2 ^ n + sub.val, by have := sub.isLt; omega⟩

theorem bitTupleToFin_injective : {B : Nat} → {u v : BitTuple B} →
    bitTupleToFin u = bitTupleToFin v → u = v
  | 0, .nil, .nil, _ => rfl
  | n + 1, .cons false r1, .cons false r2, hEq => by
    have hVal : (bitTupleToFin (BitTuple.cons false r1)).val =
        (bitTupleToFin (BitTuple.cons false r2)).val := congrArg Fin.val hEq
    have hVal' : (bitTupleToFin r1).val = (bitTupleToFin r2).val := hVal
    have hRec : r1 = r2 := bitTupleToFin_injective (Fin.ext hVal')
    rw [hRec]
  | n + 1, .cons false r1, .cons true r2, hEq => by
    have hVal : (bitTupleToFin r1).val = 2 ^ n + (bitTupleToFin r2).val := congrArg Fin.val hEq
    have hr1 := (bitTupleToFin r1).isLt
    omega
  | n + 1, .cons true r1, .cons false r2, hEq => by
    have hVal : 2 ^ n + (bitTupleToFin r1).val = (bitTupleToFin r2).val := congrArg Fin.val hEq
    have hr2 := (bitTupleToFin r2).isLt
    omega
  | n + 1, .cons true r1, .cons true r2, hEq => by
    have hVal : 2 ^ n + (bitTupleToFin r1).val = 2 ^ n + (bitTupleToFin r2).val :=
      congrArg Fin.val hEq
    have hSub : (bitTupleToFin r1).val = (bitTupleToFin r2).val := by omega
    have hRec : r1 = r2 := bitTupleToFin_injective (Fin.ext hSub)
    rw [hRec]

/-- Bit-tuple version of the fixed-state collision and exact-recall impossibility bound. -/
theorem lossy_bittuple_collision_exists {B M : Nat} (hCap : 2 ^ B < M)
    (enc : Fin M → BitTuple B) (dec : BitTuple B → Fin M) :
    (∃ x y : Fin M, x ≠ y ∧ enc x = enc y) ∧
    (∃ x : Fin M, dec (enc x) ≠ x) := by
  let encFin : Fin M → Fin (2 ^ B) := fun x => bitTupleToFin (enc x)
  obtain ⟨x, y, hxne, hencFin⟩ := fin_pigeonhole (2 ^ B) M hCap encFin
  have henc : enc x = enc y := bitTupleToFin_injective hencFin
  refine ⟨⟨x, y, hxne, henc⟩, ?_⟩
  by_cases hx : dec (enc x) = x
  · refine ⟨y, ?_⟩
    intro hy
    apply hxne
    rw [← hx, henc, hy]
  · exact ⟨x, hx⟩

/-- Hybrid memory pairing a compressed `B`-bit state with an exact episodic lookup dictionary. -/
structure HybridEpisodicMemory (M B : Nat) (α : Type) where
  compressedSummary : BitTuple B
  episodicDict : Fin M → α

def hybridEncode {M B : Nat} {α : Type}
    (summary : BitTuple B) (records : Fin M → α) : HybridEpisodicMemory M B α :=
  { compressedSummary := summary, episodicDict := records }

def hybridDecode {M B : Nat} {α : Type}
    (mem : HybridEpisodicMemory M B α) (query : Fin M) : α :=
  mem.episodicDict query

/-- Adding a direct episodic lookup dictionary restores exact zero-error reconstruction across
    arbitrary identifier spaces `M` regardless of summary width `B`. -/
theorem episodic_lookup_exact_recovery {M B : Nat} {α : Type}
    (summary : BitTuple B) (records : Fin M → α) :
    (∀ x : Fin M, hybridDecode (hybridEncode summary records) x = records x) ∧
    (∀ x : Fin M, hybridDecode (hybridEncode summary (fun i : Fin M => i)) x = x) := by
  exact ⟨fun _ => rfl, fun _ => rfl⟩

/-! ## 4. Baumol Relative-Expenditure Monotonicity Under Gross Complementarity -/

/-- Nominal GDP expenditure share `R / (1 + R)` of the physical/care sector. -/
def nominalShare (R : Rat) : Rat :=
  R / (1 + R)

theorem nominalShare_strictMono {R0 R1 : Rat} (hR0 : 0 < R0) (hLt : R0 < R1) :
    nominalShare R0 < nominalShare R1 := by
  unfold nominalShare
  have h10 : 0 < 1 + R0 := by grind
  have h11 : 0 < 1 + R1 := by grind
  rw [rat_div_lt_div_iff h10 h11]
  have hDiff : R1 * (1 + R0) - R0 * (1 + R1) = R1 - R0 := by grind
  grind

theorem rat_pow_gt_one {g : Rat} (hg : 1 < g) : ∀ {k : Nat}, 1 ≤ k → 1 < g ^ k
  | 0, hk => absurd hk (by omega)
  | 1, _ => by
    have h1 : g ^ 1 = g := by grind
    grind
  | m + 2, _ => by
    rw [Rat.pow_succ]
    have ih : 1 < g ^ (m + 1) := rat_pow_gt_one hg (by omega)
    have hPos : 0 < g ^ (m + 1) := by grind
    have hMul : g ^ (m + 1) * 1 < g ^ (m + 1) * g := Rat.mul_lt_mul_of_pos_left hg hPos
    grind

/-- Baumol expenditure shift (positive integer complementarity power `k = 1 - σ ≥ 1`):
    when cognitive productivity growth `GC` exceeds physical/care growth `GP > 0`,
    both the expenditure ratio `R1 = R0 * (GC / GP) ^ k` and the nominal GDP share
    `R / (1 + R)` strictly increase. -/
theorem baumol_share_increases (R0 GC GP : Rat) (k : Nat)
    (hR0 : 0 < R0) (hGP : 0 < GP) (hGrowth : GP < GC) (hk : 1 ≤ k) :
    R0 < R0 * (GC / GP) ^ k ∧
    nominalShare R0 < nominalShare (R0 * (GC / GP) ^ k) := by
  have hRatio : 1 < GC / GP := (Rat.lt_div_iff hGP).mpr (by grind)
  have hPow : 1 < (GC / GP) ^ k := rat_pow_gt_one hRatio hk
  have hR1 : R0 < R0 * (GC / GP) ^ k := by
    have hMul := Rat.mul_lt_mul_of_pos_left hPow hR0
    grind
  exact ⟨hR1, nominalShare_strictMono hR0 hR1⟩

/-- Exact rational `σ = 1/2` Baumol witness (`1 - σ = 1/2`, characterized algebraically by
    `R1 ^ 2 = R0 ^ 2 * (GC / GP)` with `R0, R1 > 0`): `R1 > R0` and nominal share increases. -/
theorem baumol_half_sigma_share_increases (R0 R1 GC GP : Rat)
    (hR0 : 0 < R0) (hR1 : 0 < R1) (hGP : 0 < GP) (hGrowth : GP < GC)
    (hSq : R1 ^ 2 = R0 ^ 2 * (GC / GP)) :
    R0 < R1 ∧ nominalShare R0 < nominalShare R1 := by
  have hRatio : 1 < GC / GP := (Rat.lt_div_iff hGP).mpr (by grind)
  have hR0SqPos : 0 < R0 ^ 2 := by
    have hMul : 0 < R0 * R0 := rat_mul_pos hR0 hR0
    have hEq : R0 ^ 2 = R0 * R0 := by grind
    grind
  have hSqLt : R0 ^ 2 < R1 ^ 2 := by
    have hMul := Rat.mul_lt_mul_of_pos_left hRatio hR0SqPos
    grind
  have hLt : R0 < R1 := by
    by_cases h : R0 < R1
    · exact h
    · exfalso
      have hLe : R1 ≤ R0 := by grind
      have hR0Nonneg : 0 ≤ R0 := by grind
      have hR1Nonneg : 0 ≤ R1 := by grind
      have hProdLe : R1 * R1 ≤ R0 * R0 := rat_mul_le_mul hR0Nonneg hR1Nonneg hLe hLe
      have hEq0 : R0 ^ 2 = R0 * R0 := by grind
      have hEq1 : R1 ^ 2 = R1 * R1 := by grind
      grind
  exact ⟨hLt, nominalShare_strictMono hR0 hLt⟩

/-! ## 5. Jevons Labor-Expansion Condition -/

/-- Jevons human-labor expansion equivalence: for automated share `α ∈ (0, 1)` and cost drop
    factor `s` under demand scaling `s ^ ε`, aggregate human labor `(1 - α) * s ^ ε` expands
    above baseline `1` iff `s ^ ε > (1 - α)⁻¹` (with threshold strictly exceeding `1`),
    together with concrete `α = 3/5, s = 2` contraction (`ε = 1`) and expansion (`ε = 2`) witnesses. -/
theorem jevons_human_hours_expand_iff (α s : Rat) (ε : Nat)
    (hα0 : 0 < α) (hα1 : α < 1) :
    (1 < (1 - α)⁻¹) ∧
    ((1 - α) * (s ^ ε) > 1 ↔ s ^ ε > (1 - α)⁻¹) ∧
    ((1 - (3 : Rat) / 5) * (2 : Rat) ^ 1 = 4 / 5 ∧ (4 : Rat) / 5 < 1) ∧
    ((1 - (3 : Rat) / 5) * (2 : Rat) ^ 2 = 8 / 5 ∧ (8 : Rat) / 5 > 1) := by
  have h1a : 0 < 1 - α := by grind
  have hInv : (1 - α)⁻¹ = 1 / (1 - α) := by grind
  have hGtOne : 1 < (1 - α)⁻¹ := by
    rw [hInv, Rat.lt_div_iff h1a]
    have _ := hα0
    grind
  have hIff : (1 - α) * (s ^ ε) > 1 ↔ s ^ ε > (1 - α)⁻¹ := by
    show 1 < (1 - α) * (s ^ ε) ↔ (1 - α)⁻¹ < s ^ ε
    rw [hInv, Rat.div_lt_iff h1a]
    grind
  refine ⟨hGtOne, hIff, ?_, ?_⟩ <;> grind

/-! ## 6. Six-Gate Multiplicative P(doom) Upper Bound & Physical Autarky Cap -/

theorem prod6_le_pow6 {g1 g2 g3 g4 g5 g6 m : Rat}
    (hg1 : 0 ≤ g1) (hg2 : 0 ≤ g2) (hg3 : 0 ≤ g3)
    (hg4 : 0 ≤ g4) (hg5 : 0 ≤ g5) (hg6 : 0 ≤ g6)
    (h1 : g1 ≤ m) (h2 : g2 ≤ m) (h3 : g3 ≤ m)
    (h4 : g4 ≤ m) (h5 : g5 ≤ m) (h6 : g6 ≤ m) :
    g1 * g2 * g3 * g4 * g5 * g6 ≤ m ^ 6 := by
  have hm : 0 ≤ m := by have := hg1; grind
  have p2 : g1 * g2 ≤ m * m := rat_mul_le_mul hm hg2 h1 h2
  have hp2 : 0 ≤ m * m := Rat.mul_nonneg hm hm
  have p3 : g1 * g2 * g3 ≤ m * m * m := rat_mul_le_mul hp2 hg3 p2 h3
  have hp3 : 0 ≤ m * m * m := Rat.mul_nonneg hp2 hm
  have p4 : g1 * g2 * g3 * g4 ≤ m * m * m * m := rat_mul_le_mul hp3 hg4 p3 h4
  have hp4 : 0 ≤ m * m * m * m := Rat.mul_nonneg hp3 hm
  have p5 : g1 * g2 * g3 * g4 * g5 ≤ m * m * m * m * m := rat_mul_le_mul hp4 hg5 p4 h5
  have hp5 : 0 ≤ m * m * m * m * m := Rat.mul_nonneg hp4 hm
  have p6 : g1 * g2 * g3 * g4 * g5 * g6 ≤ m * m * m * m * m * m := rat_mul_le_mul hp5 hg6 p5 h6
  have hPow : m * m * m * m * m * m = m ^ 6 := by grind
  grind

def rmax (a b : Rat) : Rat := if a ≤ b then b else a

theorem le_rmax_left (a b : Rat) : a ≤ rmax a b := by
  unfold rmax; split <;> grind

theorem le_rmax_right (a b : Rat) : b ≤ rmax a b := by
  unfold rmax; split <;> grind

theorem rmax_eq_or (a b : Rat) : rmax a b = a ∨ rmax a b = b := by
  unfold rmax; split <;> grind

/-- Six-gate 50% obstruction: for any 6 gate probabilities in `[0, 1]`,
    (1) if their product reaches `1/2`, at least one gate must satisfy `g_i ^ 6 ≥ 1/2`, and
    (2) if every gate is at most `89/100`, the joint probability is at most `(89/100)^6 < 1/2`. -/
theorem six_gate_half_obstruction (g1 g2 g3 g4 g5 g6 : Rat)
    (u1 : InUnitInterval g1) (u2 : InUnitInterval g2) (u3 : InUnitInterval g3)
    (u4 : InUnitInterval g4) (u5 : InUnitInterval g5) (u6 : InUnitInterval g6) :
    (g1 * g2 * g3 * g4 * g5 * g6 ≥ 1 / 2 →
      (g1 ^ 6 ≥ 1 / 2 ∨ g2 ^ 6 ≥ 1 / 2 ∨ g3 ^ 6 ≥ 1 / 2 ∨
       g4 ^ 6 ≥ 1 / 2 ∨ g5 ^ 6 ≥ 1 / 2 ∨ g6 ^ 6 ≥ 1 / 2)) ∧
    ((g1 ≤ 89 / 100 ∧ g2 ≤ 89 / 100 ∧ g3 ≤ 89 / 100 ∧
      g4 ≤ 89 / 100 ∧ g5 ≤ 89 / 100 ∧ g6 ≤ 89 / 100) →
      g1 * g2 * g3 * g4 * g5 * g6 ≤ ((89 : Rat) / 100) ^ 6 ∧
      ((89 : Rat) / 100) ^ 6 < 1 / 2) := by
  rcases u1 with ⟨hg1, _⟩; rcases u2 with ⟨hg2, _⟩; rcases u3 with ⟨hg3, _⟩
  rcases u4 with ⟨hg4, _⟩; rcases u5 with ⟨hg5, _⟩; rcases u6 with ⟨hg6, _⟩
  constructor
  · intro hHalf
    let m2 := rmax g1 g2
    let m3 := rmax m2 g3
    let m4 := rmax m3 g4
    let m5 := rmax m4 g5
    let m6 := rmax m5 g6
    have l12 : g1 ≤ m2 := le_rmax_left g1 g2
    have r12 : g2 ≤ m2 := le_rmax_right g1 g2
    have l23 : m2 ≤ m3 := le_rmax_left m2 g3
    have r23 : g3 ≤ m3 := le_rmax_right m2 g3
    have l34 : m3 ≤ m4 := le_rmax_left m3 g4
    have r34 : g4 ≤ m4 := le_rmax_right m3 g4
    have l45 : m4 ≤ m5 := le_rmax_left m4 g5
    have r45 : g5 ≤ m5 := le_rmax_right m4 g5
    have l56 : m5 ≤ m6 := le_rmax_left m5 g6
    have r56 : g6 ≤ m6 := le_rmax_right m5 g6
    have b1 : g1 ≤ m6 := by grind
    have b2 : g2 ≤ m6 := by grind
    have b3 : g3 ≤ m6 := by grind
    have b4 : g4 ≤ m6 := by grind
    have b5 : g5 ≤ m6 := by grind
    have hProd : g1 * g2 * g3 * g4 * g5 * g6 ≤ m6 ^ 6 :=
      prod6_le_pow6 hg1 hg2 hg3 hg4 hg5 hg6 b1 b2 b3 b4 b5 r56
    have hm6Half : 1 / 2 ≤ m6 ^ 6 := by grind
    have hm6Half : 1 / 2 ≤ (rmax (rmax (rmax (rmax (rmax g1 g2) g3) g4) g5) g6) ^ 6 := hm6Half
    rcases rmax_eq_or (rmax (rmax (rmax (rmax g1 g2) g3) g4) g5) g6 with hm6 | hm6
    · rw [hm6] at hm6Half
      rcases rmax_eq_or (rmax (rmax (rmax g1 g2) g3) g4) g5 with hm5 | hm5
      · rw [hm5] at hm6Half
        rcases rmax_eq_or (rmax (rmax g1 g2) g3) g4 with hm4 | hm4
        · rw [hm4] at hm6Half
          rcases rmax_eq_or (rmax g1 g2) g3 with hm3 | hm3
          · rw [hm3] at hm6Half
            rcases rmax_eq_or g1 g2 with hm2 | hm2
            · rw [hm2] at hm6Half; exact Or.inl hm6Half
            · rw [hm2] at hm6Half; exact Or.inr (Or.inl hm6Half)
          · rw [hm3] at hm6Half; exact Or.inr (Or.inr (Or.inl hm6Half))
        · rw [hm4] at hm6Half; exact Or.inr (Or.inr (Or.inr (Or.inl hm6Half)))
      · rw [hm5] at hm6Half; exact Or.inr (Or.inr (Or.inr (Or.inr (Or.inl hm6Half))))
    · rw [hm6] at hm6Half; exact Or.inr (Or.inr (Or.inr (Or.inr (Or.inr hm6Half))))
  · rintro ⟨b1, b2, b3, b4, b5, b6⟩
    refine ⟨prod6_le_pow6 hg1 hg2 hg3 hg4 hg5 hg6 b1 b2 b3 b4 b5 b6, ?_⟩
    grind

/-- Physical industrial autarky cap across 6 independent supply-chain chokepoints:
    at `≤ 65%` compromise probability per node, full autarky is bounded by `(65/100)^6 < 7.6%`. -/
theorem autarky_chokepoint_cap (c1 c2 c3 c4 c5 c6 : Rat)
    (hc1 : 0 ≤ c1 ∧ c1 ≤ 65 / 100) (hc2 : 0 ≤ c2 ∧ c2 ≤ 65 / 100)
    (hc3 : 0 ≤ c3 ∧ c3 ≤ 65 / 100) (hc4 : 0 ≤ c4 ∧ c4 ≤ 65 / 100)
    (hc5 : 0 ≤ c5 ∧ c5 ≤ 65 / 100) (hc6 : 0 ≤ c6 ∧ c6 ≤ 65 / 100) :
    ((65 : Rat) / 100) ^ 6 < 76 / 1000 ∧
    c1 * c2 * c3 * c4 * c5 * c6 < 76 / 1000 := by
  have hCap : ((65 : Rat) / 100) ^ 6 < 76 / 1000 := by grind
  have hLe := prod6_le_pow6 hc1.1 hc2.1 hc3.1 hc4.1 hc5.1 hc6.1 hc1.2 hc2.2 hc3.2 hc4.2 hc5.2 hc6.2
  exact ⟨hCap, by grind⟩

/-! ## 7. 2026 Observational Unidentifiability Witness Theorem -/

/-- Empirical 2026 observables visible to contemporary evaluators. -/
structure Observable2026 where
  r2026 : Rat
  adopt2026 : Rat
  jGap2026 : Rat
  sandbaggingObserved : Bool
  deriving DecidableEq

/-- Structural world combining 2026 empirical observables and latent high-reliability gates. -/
structure LatentWorld where
  r2026 : Rat
  adopt2026 : Rat
  jGap2026 : Rat
  sandbaggingObserved : Bool
  g1 : Rat
  g2 : Rat
  g3 : Rat
  g4 : Rat
  g5 : Rat
  g6 : Rat

def projObs (w : LatentWorld) : Observable2026 :=
  { r2026 := w.r2026
    adopt2026 := w.adopt2026
    jGap2026 := w.jGap2026
    sandbaggingObserved := w.sandbaggingObserved }

def terminalExtinction (w : LatentWorld) : Rat :=
  w.g1 * w.g2 * w.g3 * w.g4 * w.g5 * w.g6

def ValidLatentGates (w : LatentWorld) : Prop :=
  InUnitInterval w.g1 ∧ InUnitInterval w.g2 ∧ InUnitInterval w.g3 ∧
  InUnitInterval w.g4 ∧ InUnitInterval w.g5 ∧ InUnitInterval w.g6

def worldLow : LatentWorld :=
  { r2026 := 89 / 100
    adopt2026 := 33 / 100
    jGap2026 := -19 / 100
    sandbaggingObserved := true
    g1 := 45 / 100
    g2 := 48 / 100
    g3 := 8 / 100
    g4 := 14 / 100
    g5 := 22 / 100
    g6 := 35 / 100 }

def worldHigh : LatentWorld :=
  { r2026 := 89 / 100
    adopt2026 := 33 / 100
    jGap2026 := -19 / 100
    sandbaggingObserved := true
    g1 := 88 / 100
    g2 := 86 / 100
    g3 := 62 / 100
    g4 := 68 / 100
    g5 := 72 / 100
    g6 := 75 / 100 }

theorem worldLow_high_obs_defeq : projObs worldLow = projObs worldHigh := rfl

/-- Two valid structural parameterizations with definitionally identical 2026 observables
    diverge by more than 900x (specifically 924.9x) in terminal extinction probability. -/
theorem observational_unidentifiability_900x :
    projObs worldLow = projObs worldHigh ∧
    ValidLatentGates worldLow ∧
    ValidLatentGates worldHigh ∧
    0 < terminalExtinction worldLow ∧
    terminalExtinction worldHigh > 900 * terminalExtinction worldLow := by
  refine ⟨rfl, ?_, ?_, ?_, ?_⟩
  · unfold ValidLatentGates InUnitInterval worldLow
    exact ⟨⟨by grind, by grind⟩, ⟨by grind, by grind⟩, ⟨by grind, by grind⟩,
           ⟨by grind, by grind⟩, ⟨by grind, by grind⟩, ⟨by grind, by grind⟩⟩
  · unfold ValidLatentGates InUnitInterval worldHigh
    exact ⟨⟨by grind, by grind⟩, ⟨by grind, by grind⟩, ⟨by grind, by grind⟩,
           ⟨by grind, by grind⟩, ⟨by grind, by grind⟩, ⟨by grind, by grind⟩⟩
  · unfold terminalExtinction worldLow; grind
  · unfold terminalExtinction worldLow worldHigh; grind

/-! ## 8. Apprenticeship Stock-Flow Equilibrium Theorem -/

/-- Linear stock-flow recurrence `S_{t+1} = (1 - δ) * S_t + γ * J`. -/
def seniorStep (δ γ J S : Rat) : Rat :=
  (1 - δ) * S + γ * J

/-- Unique steady-state senior stock `S* = (γ * J) / δ` for `0 < δ ≤ 1`, single-step geometric
    contraction factor `0 ≤ 1 - δ < 1`, and exact preservation of `S*` under junior hiring cut
    `J' = (1 - c) * J0` iff apprenticeship promotion yield scales to `γ' = γ0 / (1 - c)`. -/
theorem steady_state_senior_stock (δ γ0 γ' J0 c S : Rat)
    (hδ0 : 0 < δ) (hδ1 : δ ≤ 1) (hJ0 : 0 < J0) (hc : c < 1) :
    (seniorStep δ γ0 J0 S = S ↔ S = (γ0 * J0) / δ) ∧
    (0 ≤ 1 - δ ∧ 1 - δ < 1) ∧
    ((γ' * ((1 - c) * J0)) / δ = (γ0 * J0) / δ ↔ γ' = γ0 / (1 - c)) := by
  have h1c : 0 < 1 - c := by grind
  refine ⟨?_, ?_, ?_⟩
  · unfold seniorStep
    have hLin : (1 - δ) * S + γ0 * J0 = S ↔ S * δ = γ0 * J0 := by grind
    rw [hLin, ← rat_eq_div_iff hδ0]
  · have _ := hδ1
    grind
  · have hBase : ((γ0 * J0) / δ) * δ = γ0 * J0 := (rat_eq_div_iff hδ0).mp rfl
    have hEq1 : (γ' * ((1 - c) * J0)) / δ = (γ0 * J0) / δ ↔
        (γ0 * J0) / δ = (γ' * ((1 - c) * J0)) / δ := by grind
    rw [hEq1, rat_eq_div_iff hδ0, hBase]
    have hReassoc : γ0 * J0 = γ' * ((1 - c) * J0) ↔ (γ' * (1 - c)) * J0 = γ0 * J0 := by grind
    rw [hReassoc, rat_mul_cancel_right hJ0, ← rat_eq_div_iff h1c]

/-! ## 9. Part I Hardware Physics Bounds: Cryogenic Wall-Plug & 3D Thermal Flux -/

/-- Wall-plug multiplier `1 + (T_hot - T_cold) / (η * T_cold)` for a cryogenic stage at `T_cold`
    operating at fraction `0 < η ≤ 1` of Carnot COP. -/
def cryoWallMultiplier (tCold tHot η : Rat) : Rat :=
  1 + (tHot - tCold) / (η * tCold)

/-- Cryogenic Landauer impossibility: for `0 < T_cold < T_hot` and `0 < η < 1`, effective
    wall-plug Landauer energy temperature `T_cold * cryoWallMultiplier` strictly exceeds
    room-temperature `T_hot` (and exceeds `587x` multiplier at `4.2 K, η = 0.12`). -/
theorem cryo_wall_landauer_penalty (tCold tHot η : Rat)
    (hCold : 0 < tCold) (hDiff : tCold < tHot) (hη0 : 0 < η) (hη1 : η < 1) :
    tHot < tCold * cryoWallMultiplier tCold tHot η ∧
    cryoWallMultiplier (21 / 5) 300 (12 / 100) > 587 := by
  unfold cryoWallMultiplier
  constructor
  · have hDen : 0 < η * tCold := rat_mul_pos hη0 hCold
    have hNumPos : 0 < tHot - tCold := by grind
    have hSubGt : tHot - tCold < (tHot - tCold) / η := by
      rw [Rat.lt_div_iff hη0]
      have hMul := Rat.mul_lt_mul_of_pos_left hη1 hNumPos
      grind
    have hScale : tCold * (1 + (tHot - tCold) / (η * tCold)) = tCold + (tHot - tCold) / η := by
      have h1 : ((tHot - tCold) / η) * η = tHot - tCold := (rat_eq_div_iff hη0).mp rfl
      have h2 : (((tHot - tCold) / (η * tCold)) * tCold) * η = tHot - tCold := by
        have hRaw : ((tHot - tCold) / (η * tCold)) * (η * tCold) = tHot - tCold :=
          (rat_eq_div_iff hDen).mp rfl
        grind
      have hEqDiv : ((tHot - tCold) / (η * tCold)) * tCold = (tHot - tCold) / η := by
        have hCancel := (rat_mul_cancel_right hη0).mp (h2.trans h1.symm)
        exact hCancel
      grind
    grind
  · grind

/-- Maximum steady-state heat flux per active tier in an `n`-tier 3D silicon stack under
    temperature budget `ΔT`, convective resistance `rConv`, and per-tier resistance `rTier`. -/
def perTierMaxFlux (dT rConv rTier : Rat) (n : Nat) : Rat :=
  dT / ((n : Rat) * (rConv + (((n + 1 : Nat) : Rat) / 2) * rTier))

/-- Adding active logic tiers strictly reduces maximum allowable power flux per tier. -/
theorem thermal_stack_flux_decay (dT rConv rTier : Rat) (n : Nat)
    (hdT : 0 < dT) (hConv : 0 < rConv) (hTier : 0 < rTier) (hn : 1 ≤ n) :
    perTierMaxFlux dT rConv rTier (n + 1) < perTierMaxFlux dT rConv rTier n := by
  unfold perTierMaxFlux
  have hnPos : (0 : Rat) < (n : Rat) := natCast_pos_rat (by omega)
  have hn1Pos : (0 : Rat) < ((n + 1 : Nat) : Rat) := natCast_pos_rat (by omega)
  have hn2Pos : (0 : Rat) < ((n + 2 : Nat) : Rat) := natCast_pos_rat (by omega)
  have hnStep : ((n + 1 : Nat) : Rat) = (n : Rat) + 1 := by grind
  have hn2Step : ((n + 2 : Nat) : Rat) = (n : Rat) + 2 := by grind
  have hTerm1 : 0 < rConv + (((n + 1 : Nat) : Rat) / 2) * rTier := by
    have hHalf : (0 : Rat) < ((n + 1 : Nat) : Rat) / 2 := by grind
    have hProd : 0 < (((n + 1 : Nat) : Rat) / 2) * rTier := rat_mul_pos hHalf hTier
    grind
  have hTerm2 : 0 < rConv + (((n + 2 : Nat) : Rat) / 2) * rTier := by
    have hHalf : (0 : Rat) < ((n + 2 : Nat) : Rat) / 2 := by grind
    have hProd : 0 < (((n + 2 : Nat) : Rat) / 2) * rTier := rat_mul_pos hHalf hTier
    grind
  have hDen1 : 0 < (n : Rat) * (rConv + (((n + 1 : Nat) : Rat) / 2) * rTier) :=
    rat_mul_pos hnPos hTerm1
  have hDen2 : 0 < ((n + 1 : Nat) : Rat) * (rConv + (((n + 2 : Nat) : Rat) / 2) * rTier) :=
    rat_mul_pos hn1Pos hTerm2
  rw [rat_div_lt_div_iff hDen2 hDen1]
  have hDenLt :
      (n : Rat) * (rConv + (((n + 1 : Nat) : Rat) / 2) * rTier) <
      ((n + 1 : Nat) : Rat) * (rConv + (((n + 2 : Nat) : Rat) / 2) * rTier) := by
    have hDiff :
        ((n + 1 : Nat) : Rat) * (rConv + (((n + 2 : Nat) : Rat) / 2) * rTier) -
        (n : Rat) * (rConv + (((n + 1 : Nat) : Rat) / 2) * rTier) =
        rConv + ((n : Rat) + 1) * rTier := by
      rw [hnStep, hn2Step]
      grind
    have hAddTier : 0 < ((n : Rat) + 1) * rTier := rat_mul_pos (by grind) hTier
    grind
  exact Rat.mul_lt_mul_of_pos_left hDenLt hdT

/-! ## 10. Axiom Audit (Adversarial Check V33: Zero `sorryAx`, Zero Custom Axioms) -/

#print axioms oring_pow_le
#print axioms oring_pow_antitone
#print axioms oring_20step_90pct_bound
#print axioms verifier_arbitrage_iff
#print axioms verifier_automatable_shrinking
#print axioms fin_pigeonhole
#print axioms lossy_state_collision_exists
#print axioms lossy_bittuple_collision_exists
#print axioms episodic_lookup_exact_recovery
#print axioms baumol_share_increases
#print axioms baumol_half_sigma_share_increases
#print axioms jevons_human_hours_expand_iff
#print axioms six_gate_half_obstruction
#print axioms autarky_chokepoint_cap
#print axioms observational_unidentifiability_900x
#print axioms steady_state_senior_stock
#print axioms cryo_wall_landauer_penalty
#print axioms thermal_stack_flux_decay
