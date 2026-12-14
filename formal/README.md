# Machine-Checked Lean 4 Formal Bounds

This folder holds the self-contained Lean 4 formalization ([`FiftyYearsOutBounds.lean`](FiftyYearsOutBounds.lean)) for the core mathematical theorems in `fifty-years-out` (`Adversarial Check V33`).

Every proof uses only Lean 4's core standard library (`Rat`, `Nat`, `Bool`, `Fin`, and inductive bit-tuples) so you can check the entire file in a few seconds without downloading external package caches:

```bash
lean formal/FiftyYearsOutBounds.lean
```

At the bottom of [`FiftyYearsOutBounds.lean`](FiftyYearsOutBounds.lean), `#print axioms` audits all 18 exported domain theorems (33 total machine-checked `theorem` declarations including 15 helper theorems) to confirm zero `sorryAx` dependencies and zero custom axioms.

## Verified Theorem Inventory

| Section | Theorem(s) | Machine-Checked Guarantee |
|---|---|---|
| **1. Kremer O-Ring Decay** | `oring_pow_le`, `oring_pow_antitone`, `oring_20step_90pct_bound` | Serial unverified reliability $r^n$ decays monotonically with step count $n$. At $r = 9/10$, a 20-step unverified chain drops below `13%` (`12.16%`), while 3 verified retries per step reach `99.9%` per step and stay above `98%` across 20 steps. |
| **2. Verifier Arbitrage** | `verifier_arbitrage_iff`, `verifier_automatable_shrinking` | AI retry compute plus verification cost ($k c_{\text{AI}} + c_v < w_H$) shrinks monotonically as verification cost $c_v$ rises, and no task automates profitably once $c_v \ge w_H$. |
| **3. Fixed-State Recall Bound** | `fin_pigeonhole`, `lossy_state_collision_exists`, `lossy_bittuple_collision_exists`, `episodic_lookup_exact_recovery` | Whenever exact identifier states exceed $2^B$ ($M > 2^B$), every encoder into $B$ bits has a distinct-input collision and every decoder makes at least one exact-recall error. Pairing the summary with an indexed episodic dictionary restores zero-error recovery. |
| **4. Baumol Shift** | `nominalShare_strictMono`, `baumol_share_increases`, `baumol_half_sigma_share_increases` | Under gross complementarity ($\sigma < 1$, including exact rational $\sigma = 1/2$), faster cognitive growth ($G_C > G_P > 0$) strictly raises both the physical/care expenditure ratio $R$ and its nominal GDP share $R / (1 + R)$. |
| **5. Jevons Elasticity** | `jevons_human_hours_expand_iff` | Under price drop $1/s$ and automated task share $\alpha \in (0, 1)$, human labor $(1 - \alpha) s^\varepsilon$ expands above baseline iff $s^\varepsilon > (1 - \alpha)^{-1}$ (contracting to `4/5` at $\alpha = 3/5, s = 2, \varepsilon = 1$ and expanding to `8/5` at $\varepsilon = 2$). |
| **6. Six-Gate P(doom) Cap** | `six_gate_half_obstruction`, `autarky_chokepoint_cap` | Reaching $\prod_{i=1}^6 g_i \ge 1/2$ requires at least one gate with $g_i^6 \ge 1/2$ (`89.09%`); if all gates sit at $\le 89/100$, the product stays strictly below `1/2`. Across 6 physical supply-chain chokepoints at $\le 65\%$ each, full industrial autarky stays strictly below `7.6%` (`7.54%`). |
| **7. 2026 Unidentifiability** | `worldLow_high_obs_defeq`, `observational_unidentifiability_900x` | Two valid structural parameter vectors (`worldLow` and `worldHigh`) with definitionally identical 2026 empirical observables (`r = 0.89`, `33%` adoption, `-19%` young-worker gap, observed sandbagging) diverge by `> 900x` (`924.9x`) in terminal extinction probability. |
| **8. Apprenticeship Equilibrium** | `steady_state_senior_stock` | Linear stock-flow $S_{t+1} = (1 - \delta) S_t + \gamma J$ has unique steady state $S^* = (\gamma J)/\delta$, and cutting junior intake by fraction $c$ preserves senior stock iff maturation efficiency scales to $\gamma' = \gamma_0 / (1 - c)$. |
| **9. Cryo & 3D Thermal Physics** | `cryo_wall_landauer_penalty`, `thermal_stack_flux_decay` | Any sub-Carnot cryocooler ($0 < \eta < 1$) pays a wall-plug Landauer energy strictly higher than room temperature (`> 587x` cold lift at `4.2 K`, $\eta = 0.12$), and stacking more active 3D silicon tiers strictly lowers maximum allowable heat flux per tier. |
