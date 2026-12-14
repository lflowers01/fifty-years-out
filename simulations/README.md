# Physics, Macroeconomic, & Tail-Risk Simulations

Every quantitative claim in [`../research/`](../research/README.md) and [`../data/`](../data/README.md) is backed by an executable **Python 3.11+ standard-library** script in this directory (zero external packages required; see [`requirements.txt`](requirements.txt)).

All scripts use deterministic random seeds (`20261211`) and portable relative paths, and can be executed directly from the repository root:

```bash
python simulations/hardware_model_sim.py
python simulations/phase2_calibrated_proofs.py
python simulations/pdoom_calibrated_audit.py
```

---

## 1. Device Physics, Packaging, & Next-Concept Co-Design (Part I)

| Script | Models & Equations Verified | Coupled Data / Output |
|---|---|---|
| [`hardware_model_sim.py`](hardware_model_sim.py) | Flagship Stage A (same-model hardware isolation, `M_REF`) and Stage B (`M1`-`M9` co-design) simulator across `H0` (GB200), `H1` (2D WSE cluster), `H2` (`Chronos-3D` 3D SoIC-SoW + CPO + microchannels), and `H3` (`Boreas-55K` cryo-photonic pod) on workloads `W1`-`W3`. Enforces Landauer floors, Amdahl serial critical paths, Shannon-Fano exact-recall rescans, Pollaczek-Khinchine $M/G/1$ queuing, and bisection crossovers. | Optional CLI path writes [`../data/hardware_sim_payload.json`](../data/hardware_sim_payload.json) |
| [`first_principles_bounds_audit.py`](first_principles_bounds_audit.py) | Finite-$Q$ (`Q = 20-100`) adiabatic vs. 2nm CMOS switching + leakage, copper-to-optical crossover distance $L^*$, 3D silicon stack thermal flux limits, Fano exact-recall error lower bounds, and Jevons labor-expansion demand elasticity thresholds $\varepsilon^*$. | Console tables + assertions |
| [`verified_physics_and_forecast_models.py`](verified_physics_and_forecast_models.py) | Boltzmann subthreshold slope $SS(T)$ (`300 K` to `4.2 K`), Rent's rule 2D perimeter vs. `3 um` Cu-Cu 3D wafer bisection (`1,911x`), backside nano-TSV `BSPDN` IR drop (`3.99 mV` at `120 kW`), `1550 nm` CPO shot/thermal link budget, apprenticeship stock-flow dynamics, and Baumol CES expenditure shifts. | Console tables |
| [`adversarial_sensitivity_audit.py`](adversarial_sensitivity_audit.py) | Adversarial Check `V1`: separates external `300 K` CW comb-laser waste heat (`PUE = 1.05`) from `55 K` cryostat heat lift (`14.175x`), and proves `4.2 K` superconducting `RSFQ/AQFP` elimination (`>560` 300 mm wafers for `512 GB` JJ-SRAM + `~412x` cryoplant multiplier). | Imports `hardware_model_sim.py` |
| [`lifecycle_and_trace_audit.py`](lifecycle_and_trace_audit.py) | Granular `B=1` NCM lifecycle breakdown ($T_{\text{encode}}, T_{\text{step}}, T_{\text{episodic}}, T_{\text{decode}}, T_{\text{retry+tools}}$), U-shaped compression ratio $k$ sweep, clustered-ID exact-recall shortfall (`V2`), and `COP*`/`ENOB*`/SRAM/CPO sweeps. | Reads [`../data/hardware_sim_payload.json`](../data/hardware_sim_payload.json) |
| [`rubin_and_cost_audit.py`](rubin_and_cost_audit.py) | Adversarial Check `V4`: models Jan 2026 `NVIDIA Vera Rubin NVL72` HBM4 (`H0_VR`, `20.5 TB/s/GPU`, `NVLink 6`), Murphy Known-Good-Die (`KGD`) `360 mm^2` tile yields (`78.1%` logic, `86.7%` SRAM), and 3-year CapEx/OpEx TCO per `1M` verified `W3` tasks (`$232-$432` on `H2 + M9`). | Imports `hardware_model_sim.py` & `adversarial_sensitivity_audit.py` |
| [`deep_microarch_adversarial_sim.py`](deep_microarch_adversarial_sim.py) | Adversarial Checks `V15`-`V17`: Monte Carlo balls-into-bins vertical `3D-DRAM` bank conflicts & `256 B` sub-page read amplification (`9.42 pJ/B` vs. `24.78 pJ/B` on `1 KB` pages), Zipfian MoE tile-skew hotspots & `252 GB` spare-SRAM hot-expert replication, multi-hop `W2` recall, and external `128`-core host sandbox verifier sizing. | Console tables |
| [`system_roofline_cross_check.py`](system_roofline_cross_check.py) | Independent simplified Stage A Roofline cross-check across `H0`, `H1`, `H2`, and `H3` verifying order-of-magnitude latency and energy invariance. | Standalone cross-check |
| [`stage_b_codesign_sweep.py`](stage_b_codesign_sweep.py) | Independent simplified Stage B co-design cross-check isolating algorithmic work reduction from physical execution acceleration across 6 sequence model families. | Standalone cross-check |
| [`independent_audit.py`](independent_audit.py) | Compact closed-form Landauer/Carnot bounds, Walden $2^{\text{ENOB}}$ ADC energy, NCM break-even compression $k^*$, and Kremer O-Ring 20-step verified vs. unverified survival. | Standalone cross-check |

---

## 2. Macroeconomics, Labor Pipelines, & 50-Year Timeline (Part II)

| Script | Models & Equations Verified | Coupled Data / Output |
|---|---|---|
| [`part2_montecarlo_and_regional_eq.py`](part2_montecarlo_and_regional_eq.py) | `50,000`-trial correlated structural Monte Carlo (`2026-2041`) across capability, robotics, adoption, institutional friction, and CES complementarity, plus Three-Bloc (`US`, `EU`, `East Asia`) demographic working-age and robotics equilibrium. | Console tables |
| [`phase2_calibrated_proofs.py`](phase2_calibrated_proofs.py) | Power-of-two-choices (`P2C`) optical replica dispatch (`4.48 W/mm^2 < 6.0 W/mm^2`), `4`-hop beam-`3` iterative episodic recall (`99.67%` 12-chain pass), and Hulten-calibrated `50,000`-trial incremental AI TFP (`p50 = +0.77 pp/yr`, Scenarios `B + C = 77.3%`) across three opposing priors (`V18`). | [`../data/macro_montecarlo_and_regional_summary.json`](../data/macro_montecarlo_and_regional_summary.json) |
| [`phase3_coupled_closure_audit.py`](phase3_coupled_closure_audit.py) | Adversarial Checks `V19`-`V21`: wafer-scale `SDC`/`SECDED` + `ABFT` (`MTBF` `732 s` -> `232.1 yrs`) + `+35 mV` $L\,dI/dt$ simultaneous all-penalties stress test (`171.10 tasks/s`), `300 mm` Darcy-Weisbach `250 um` manifold hydraulics (`<250 W` vs. `2,208 bar` unsegmented), `516 GB` hot-swap (`3.02 ms`) & online `LoRA`/`TTT` (`0.22 ms`), and Kaleckian MPC consumption drag (`-2.43%` GDP) + `-0.058` TFR fertility drag. | Imports `hardware_model_sim.py` |
| [`career_lifecycle_2073_sim.py`](career_lifecycle_2073_sim.py) | 47-year (`2026-2073`) expected real net-worth and Self-Determination Theory well-being comparison across five occupational archetypes weighted by Scenario `A-D` posteriors (`r_cap > g`). | Console ranking |
| [`generate_50yr_timeline_data.py`](generate_50yr_timeline_data.py) | Reproduces and validates the 50-year (`2027-2076`) annual scenario series (`central`, `agi`, `stall`) and exports flat year-level and tidy long-format CSV tables from [`../data/timeline_2027_2076.json`](../data/timeline_2027_2076.json). | [`../data/timeline_2027_2076_years.csv`](../data/timeline_2027_2076_years.csv), [`../data/timeline_2027_2076_scenarios_long.csv`](../data/timeline_2027_2076_scenarios_long.csv) |

---

## 3. Calibrated Tail Risk & Observational Bounds

| Script | Models & Equations Verified | Coupled Data / Output |
|---|---|---|
| [`pdoom_calibrated_audit.py`](pdoom_calibrated_audit.py) | `500,000`-trial (`5 x 100,000`) Bayesian competing-risks survival model (`2026-2076` & `2026-2100`) separating permanent human extinction ($D_{\text{ext}}$) from civilizational catastrophe ($D_{\text{cat}}$) across four hazard channels (`M1`-`M4`) and five epistemic prior families, coupled to Part I physical autarky gates and Part II scenario posteriors. | Writes [`../data/pdoom_audit_results.json`](../data/pdoom_audit_results.json) |
| [`pdoom_certainty_bounds_proof.py`](pdoom_certainty_bounds_proof.py) | Proves `924.9x` observational unidentifiability across identical `2023-2026` empirical anchors, `89.09%` per-gate geometric-mean requirement for `>=50%` `M1` extinction (`7.54%` 6-chokepoint industrial autarky cap), and strict positive credal floors (`>=0.58%` extinction, `>=7.56%` catastrophe by `2100`). | Reads `pdoom_audit_results.json`, writes [`../data/pdoom_bounds_proof.json`](../data/pdoom_bounds_proof.json) |
