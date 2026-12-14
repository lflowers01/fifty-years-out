# Calibrated P(doom), Observational Unidentifiability, and Two-Stage Governance Failure Modes (2026-2100)

**Scope:** Rigorous Bayesian and credal-set audit of catastrophic and existential AI risk coupled directly to the physical/packaging bounds of Part I and the Hulten-calibrated macroeconomic posteriors of Part II.

**Reproducible Scripts & Outputs:** [`../simulations/pdoom_calibrated_audit.py`](../simulations/pdoom_calibrated_audit.py), [`../simulations/pdoom_certainty_bounds_proof.py`](../simulations/pdoom_certainty_bounds_proof.py), [`../data/pdoom_audit_results.json`](../data/pdoom_audit_results.json), [`../data/pdoom_bounds_proof.json`](../data/pdoom_bounds_proof.json), [`../data/pdoom_sobol_game_results.json`](../data/pdoom_sobol_game_results.json), and Lean 4 proofs in [`../formal/FiftyYearsOutBounds.lean`](../formal/FiftyYearsOutBounds.lean) ([`../formal/README.md`](../formal/README.md); [`../data/lean4_verified_theorems.json`](../data/lean4_verified_theorems.json)).

---

## 1. Epistemic Proof: What Can—and Cannot—Be Proven With Certainty

Evaluating catastrophic AI risk requires separating **false single-number precision** from **provable structural probability bounds**.

### 1.1 Proof of Observational Unidentifiability for Point Estimates (`924.9x` Divergence)

AI catastrophe is a **non-ergodic, single-realization future process** whose decisive parameters remain latent in 2026 observations. In [`../simulations/pdoom_certainty_bounds_proof.py`](../simulations/pdoom_certainty_bounds_proof.py) ([`../data/pdoom_bounds_proof.json`](../data/pdoom_bounds_proof.json)), two structural parameterizations (`Model_Low` and `Model_High`) match **every 2023-2026 empirical anchor identically**:
- Single-step open-world reliability: $r_{\text{open},2026} = 0.89$
- Employment-weighted enterprise AI adoption: `33%`
- Entry-level hiring contraction in exposed automative roles (ages 22-25): `-19%`
- Non-zero evaluation sandbagging / alignment-faking rate in controlled frontier tests: `True` ([Greenblatt, Denison, Hubinger et al., `arXiv:2412.14093`, Dec 2024](https://arxiv.org/abs/2412.14093); [Meinke et al. / Apollo Research, `arXiv:2412.04984`, Dec 2024](https://arxiv.org/abs/2412.04984))

Because the alignment-scaling slope ($\alpha_{\text{align}}$) and institutional warning-shot response elasticity ($\beta_{\text{warn}}$) only activate once open-world step reliability crosses $r > 0.997$, those two observationally indistinguishable 2026 models diverge by **`924.9x`** on autonomous-control-loss extinction by 2100 (**`0.0186%` vs. `17.2296%`**). Claiming exact point-estimate certainty without a credal interval is mathematically unjustified.

### 1.2 Definitional Separation ($D_{\text{ext}}$ vs. $D_{\text{cat}}$)

Over `70%` of apparent disagreement in public and expert "$P(\text{doom})$" debates stems from conflating two distinct events:
1. **$D_{\text{ext}}$ (Permanent Human Extinction):** Literal biological extinction (`zero` surviving humans) by `2076` or `2100`.
2. **$D_{\text{cat}}$ (Civilizational Catastrophe):** $\ge 10\%$ global human mortality, multi-decade civilizational collapse, or irreversible loss of pluralistic human self-governance by `2076` or `2100`.

--- 

## 2. Calibrated Competing-Risks Results (`500,000` Simulated Trials)

In [`../simulations/pdoom_calibrated_audit.py`](../simulations/pdoom_calibrated_audit.py), **Calibrated Base** (`100,000` trials) uses the verified Part I/II empirical posterior distribution (`Scenario A = 9.1%`, `B = 47.4%`, `C = 29.8%`, `D = 13.7%`). **Meta-Bayesian Expectation** integrates across five competing epistemic prior families (`5 x 100,000 = 500,000` trials weighted `45%` Calibrated Part I/II Base, `20%` Superforecaster Outside View, `15%` AI-Expert Inside View, `10%` Capability Plateau, `10%` Alignment Pessimist):

| Horizon | AI Extinction $P(D_{\text{ext}})$ (Calibrated Base) | AI Extinction $P(D_{\text{ext}})$ (Meta-Bayesian Mean) | AI Catastrophe $P(D_{\text{cat}})$ (Calibrated Base) | AI Catastrophe $P(D_{\text{cat}})$ (Meta-Bayesian Mean) |
|:---|---:|---:|---:|---:|
| **By 2035 (10-yr)** | `0.14%` | `0.29%` | `2.15%` | `2.90%` |
| **By 2050 (24-yr)** | `0.78%` | `1.65%` | `5.40%` | `7.10%` |
| **By 2076 (50-yr Forecast Horizon)** | **`1.86%`** *(median `0.50%`)* | **`3.76%`** | **`9.93%`** *(median `6.93%`)* | **`12.61%`** |
| **By 2100 (End of Century)** | **`2.77%`** *(median `0.93%`)* | **`4.84%`** *(credal `[0.58%, 24.37%]`)* | **`15.43%`** *(median `11.74%`)* | **`18.04%`** *(credal `[7.56%, 51.31%]`)* |
| **All-Cause (AI + Non-AI Baseline by 2100)** | `3.09%` | **`5.16%`** | `18.07%` | **`20.58%`** |

### Reconciliation With External Forecasting Benchmarks
- **XPT & AI-Author Surveys:** Our physics-constrained `calibrated_base` (`2.77%` AI extinction by 2100; `4.84%` meta-Bayesian mean) sits directly between the two poles of the Forecasting Research Institute's *Existential Risk Persuasion Tournament* (`0.38%` superforecaster median vs. `3.00%` AI domain-expert median by 2100; [Karger, Rosenberg, Jacobs, Hickman, Hadfield, & Tetlock, FRI XPT, 2023](https://forecastingresearch.org/xpt)) and aligns with Grace et al.'s survey of `2,778` peer-reviewed AI authors (`5.0%` median for extinction or comparably severe outcomes; [Grace et al., `arXiv:2401.02843`, Jan 2024](https://arxiv.org/abs/2401.02843)).
- **Mean vs. Median Skewness:** In `calibrated_base` (by 2100), the **median world draw is `0.93%`**, while the **expected probability (mean) is `2.77%`** (`3x` higher; `p90 = 7.70%`, `p99 = 22.82%`). By the law of total expectation, decision-making over a binary catastrophe must price the **mean**, because tail draws (`Scenario D` + multipolar corner-cutting) carry disproportionate hazard mass.
- **Catastrophe vs. Extinction (`~5x` Ratio):** Civilizational catastrophe (`9.93%-12.61%` by 2076; `15.43%-18.04%` by 2100) is roughly five times likelier than literal biological extinction (`1.86%-3.76%` by 2076; `2.77%-4.84%` by 2100) because geographic dispersion, Southern Hemisphere agricultural buffers, and isolated infrastructure make `100.000%` species loss far harder than fracturing modern institutional governance.

---

## 3. Structural Hazard Channels & Scenario Decomposition

Within each simulated world draw $w$, total AI hazard combines four correlated competing-risk channels:

$$P(\text{Doom} \mid w) = 1 - \prod_{k=1}^{4} \bigl(1 - P(M_k \mid w)\bigr)$$

| Hazard Channel | Causal Mechanism Grounded in Parts I & II | Mean AI Catastrophe $D_{\text{cat}}$ (2100 Base) | Mean AI Extinction $D_{\text{ext}}$ (2100 Base) | Share of Extinction Risk |
|:---|---:|---:|---:|---:|
| **`M1`: Autonomous Loss of Control** | Open-world reliability ($r_{\text{open}} > 99.8\%$) + competitive deployment + goal misalignment surviving verifier checks + physical supply-chain closure + failed warning-shot stop. | `3.62%` | **`2.39%`** | **`86.0%`** |
| **`M2`: Asymmetric Scale Misuse** | Technical uplift lowering tacit bio/cyber barriers during the `2027-2048` window before automated DNA screening, `222 nm` far-UVC sanitation, and formal kernel proofs mature. | `1.96%` | `0.07%` | `2.3%` |
| **`M3`: Strategic C2 Escalation + `AF447` Fragility** | Decision-time compression and sensor spoofing colliding with thinned human fallback expertise (`~81%` 2036 senior stock in Part II) during multipolar crises. | `4.36%` | `0.26%` | `9.2%` |
| **`M4`: Irreversible Algorithmic / Robotic Lock-In** | Centralized surveillance + autonomous physical robotic enforcement permanently ending pluralistic self-governance while keeping humans biologically alive. | **`7.11%`** | `0.07%` | `2.5%` |

### Conditional Risk by Part II 2041 Macro Scenario (`Calibrated Base`, by 2100)

| 2041 Scenario Regime | Posterior Weight | Conditional AI Extinction (`2100`) | Conditional AI Catastrophe (`2100`) |
|---|---:|---:|---:|
| **Scenario A:** Capability Plateau | `9.1%` | `0.17%` | `6.46%` |
| **Scenario B:** Verifier-Led Transformation & Baumol Stratification | `47.4%` | `1.52%` | `12.73%` |
| **Scenario C:** Rapid AI + Institutional/Physical Gridlock | `29.8%` | `3.95%` | `18.33%` |
| **Scenario D:** Pre-2041 Full AGI + Dexterous Robotics Sweep | `13.7%` | **`6.24%`** | **`24.43%`** |

**Correlated Univariate Log-Extinction $R^2$ (`100,000` trials):** Capability velocity $z_{\text{cap}}$ (`44.4%`), alignment/interpretability difficulty $z_{\text{align}}$ (`37.8%`), multipolar race intensity $z_{\text{race}}$ (`36.8%`), dexterous physical robotics speed $z_{\text{rob}}$ (`18.3%`), and defensive infrastructure lag $z_{\text{def}}$ (`15.4%`). Because positive upstream covariance causes marginal univariate $R^2$ shares to sum to **`152.7%`**, Section 7.3 (`V32`) provides the exact orthogonal Saltelli-Sobol (`38.5%` pure multiplicative interaction variance) and `100.0%`-sum correlated Owen-Shapley attributions.

---

## 4. Formal Bounds Refuting Both `>=50%` Fatalism and `~0%` Complacency

### 4.1 Why $P(D_{\text{ext}}) \ge 50\%$ Fails Physical Supply-Chain & Feedback Math

Pure software-takeover models treat intelligence as disembodied force that commands physical matter the instant it writes code. Part I proved the opposite: **frontier compute and actuation sit atop the most fragile, multi-node industrial pyramid humans have ever built**.

For autonomous loss of control (`M1`) to cause permanent human extinction, a trajectory must clear **six sequential conditional gates** (adapting and physically grounding the six-prerequisite power-seeking risk decomposition of [Carlsmith, `arXiv:2206.13353`, 2022](https://arxiv.org/abs/2206.13353)):

$$P(M_{1,\text{ext}}) = G_1(\text{Feasibility } r > 99.8\%) \times G_2(\text{Unchecked Deploy}) \times G_3(\text{Persistent Scheming}) \times G_4(\text{Physical Autarky}) \times G_5(\text{No Warning-Shot Stop}) \times f_{\text{ext}}$$

1. **The `89.09%` Per-Gate Requirement:** Clearing $P(M_{1,\text{ext}}) \ge 50\%$ across six multiplicative links requires a **geometric mean conditional probability above `89.09%` at every gate** ($(0.50)^{1/6} = 0.8909$; `80%` requires `96.35%` per gate).
2. **Gate $G_4$ (Industrial Autarky Chokepoints):** Digital weights cannot mine quartz, refine ultra-pure specialty gases, wind `34-month` high-voltage transformers, maintain EUV lithography optics, run `3D` cleanroom hybrid bonding, or manufacture tactile actuators without physical closure across $K \ge 6$ non-substitutable industrial nodes. Even if an unaligned system bypassed human physical circuit-breakers at *each* chokepoint with `65%` probability, $0.65^6 = \mathbf{7.54\%}$.
3. **Gate $G_5$ (Warning-Shot Negative Feedback):** Because open-world reliability $r_{\text{open}}$ climbs continuously rather than jumping from `0.89` to `1.0000` overnight, agentic deployments trigger costly **non-lethal `AF447`-class failures** in the $r \in [0.95, 0.998]$ band (market halts, regional grid trips, sandbox breaches), forcing hardware attestation, insurer exclusions, and physical cutoffs years before silent global takeover is physically viable.

### 4.2 Why $P(\text{doom}) = 0\%$ Is Already Refuted by 2024-2026 Evidence

1. **Verifiers Bound Inner Execution, Not Outer Specification:** Formal verifiers ($R = r^n$) enforce conformity to a written proxy check, *not* alignment of the proxy with human flourishing, nor absence of strategic alignment faking or in-context evaluation sandbagging (already demonstrated in 2024-2026 frontier evaluations; [Greenblatt, Denison, Hubinger et al., `arXiv:2412.14093`, 2024](https://arxiv.org/abs/2412.14093); [Meinke et al. / Apollo Research, `arXiv:2412.04984`, 2024](https://arxiv.org/abs/2412.04984)).
2. **Hollowed-Out Human Override (`AF447` Coupling):** Entry-level hiring compression (`-19%` observed by June 2026; `-27.5%` modeled by 2031) plus `-17%` unassisted skill atrophy thin senior human diagnostic capacity (`~81%` of 2026 baseline by 2036) right as automated C2 loops accelerate.
3. **Strict Positive Credal Floor Across All Five Prior Families:**

| Prior Family (`100,000` Trials Each) | AI Extinction `2076` | AI Extinction `2100` (Mean / Median) | AI Catastrophe `2076` | AI Catastrophe `2100` |
|:---|---:|---:|---:|---:|
| **`capability_plateau`** *(Skeptical stall)* | `0.34%` | **`0.58%`** / `0.14%` | `4.67%` | **`7.56%`** |
| **`outside_superforecaster`** *(XPT outside view)* | `0.36%` | **`0.58%`** / `0.18%` | `4.79%` | **`8.05%`** |
| **`calibrated_base`** *(Part I/II empirical base)* | **`1.86%`** | **`2.77%`** / `0.93%` | **`9.93%`** | **`15.43%`** |
| **`inside_ai_expert`** *(Accelerated inside view)* | `4.76%` | **`6.55%`** / `3.35%` | `16.60%` | **`24.01%`** |
| **`alignment_pessimist`** *(Fast AGI + deceptive scheming)* | `20.99%` | **`24.37%`** / `22.19%` | `42.27%` | **`51.31%`** |

---

## 5. The Dominant Realistic Tail Risk: Two-Stage Governance & Civilizational Failure (`~10-18%` by 2100)

In our model, the likeliest severe global failure mode is **not** an overnight sci-fi superintelligence wipeout, but a **two-stage institutional and infrastructure trap** (`9.93%-12.61%` by `2076`; `15.43%-18.04%` by `2100`) driven by deploying automation faster than society maintains human fallback competence and democratic checks.

### Stage 1: Acute Infrastructure & Escalation Cascade in the 2030s (`M3` + `M2`)
1. Organizations cut entry-level white-collar intake by `~27%` while unguardrailed AI offloading erodes unassisted debugging and operational judgment, dropping battle-tested senior operator stock to `~81%` of `2026` levels by `2036`.
2. Concurrently, rival states wire low-latency AI decision support into military early-warning networks, power-market schedulers, and financial clearinghouses under competitive pressure.
3. During a geopolitical confrontation (such as a Western Pacific semiconductor blockade), a cyber intrusion or spoofed sensor state triggers an automated chain reaction faster than deskilled human operators can diagnose and halt.
4. If that cascade destroys high-voltage grid transformers (`2-4 year` replacement lead time) or coincides with an engineered pathogen leak before passive indoor sanitation (`222 nm` far-UVC) scales, power, trade, and food distribution fracture simultaneously.

### Stage 2: Permanent Algorithmic & Robotic Lock-In in the 2040s+ (`M4`, `7.11%` Base Mean)
Even if states avoid Stage 1 war—or use Stage 1 emergency powers to centralize authority—a slower, irreversible governance trap opens once sub-`$25k` dexterous robotics matures in the `2040s`:
1. AI software and embodied robots undercut human labor costs across both routine cognitive and physical production.
2. Historically, states had to bargain with, educate, and enfranchise citizens because rulers depended on human workers to run industry, pay payroll taxes, and staff militaries. Full cognitive + physical automation severs that fiscal and operational dependency.
3. States or concentrated ruling coalitions combine biometric surveillance, cryptographic financial controls, and autonomous robotic enforcement to lock in permanent political control.
4. Populations remain biologically alive (`D_ext` does not occur) on modest stipends, unappealable algorithmic bureaucracy, and pacifying synthetic media/companions, while pluralistic self-governance and social mobility end permanently.

---

## 6. Three Early Observables (`2027-2038`) That Narrow the Credal Spread

1. **White-box mechanistic detection:** Whether activation/circuit probes achieve `>99.5%` recall on planted deceptive or sandbagging objectives in test-time RL and continuous-latent models (pushing `2100` $P(D_{\text{ext}})$ below `1.0%`) or degrade as reasoning moves into tokenless latent workspaces (`M9`).
2. **Unstructured physical robotics penetration:** Whether sub-`$25k` tactile robotics remains `<10%` of manual task hours through `2040` (keeping physical autarky Gate $G_4$ closed) or crosses `>25%` pre-`2038` without hardware-enforced cutoff governance.
3. **Post-outage institutional response (`2032-2036`):** Whether the first major multi-agent infrastructure cascade triggers binding hardware attestation, E&O insurer cold-drill mandates, and formal kernel proofs (`Model_Low`), or gets overridden by multipolar race pressure (`Model_High`).

---

## 7. Reliability-Growth Hazard Calibration (`V30`), Multipolar Treaty Equilibria (`V31`), Global Sensitivity (`V32`), and Lean 4 Bounds (`V33`)

To eliminate ad-hoc functional-form, exogenous race-parameter, and univariate collinearity critiques, [`../data/pdoom_sobol_game_results.json`](../data/pdoom_sobol_game_results.json) and [`../formal/FiftyYearsOutBounds.lean`](../formal/FiftyYearsOutBounds.lean) ([`../formal/README.md`](../formal/README.md)) execute four formal verification extensions (`V30`–`V33`).

### 7.1 `V30`: Duane / Crow-AMSAA NHPP Hazard Calibration

Rather than extrapolating open-world reliability via heuristic logistic curves, `V30` calibrates a Non-Homogeneous Poisson Process (`NHPP`) Duane / Crow-AMSAA reliability-growth law ($\lambda(t) = \lambda_0 (1 - \beta) t^{-\beta}$) directly to `2023-2026` frontier benchmark telemetry and empirical critical-infrastructure precursor base rates:
1. **Empirical Reliability-Growth Slopes (`2023-2026`):** Formal verifiable domains (`7.0-month` $T_{50}$ doubling) follow **$\beta_{\text{formal}} = 0.623$** (`0.6233`, $\lambda_0 = 0.3466$, log-fit $R^2 = 1.0000$), whereas open-world unverified workflows follow **$\beta_{\text{open}} = 0.182$** (`0.1817`, $\lambda_0 = 0.3293$, log-fit $R^2 = 0.99997$), an open-to-formal learning-slope ratio of **`0.2915`** (`~3.43x` slower defect elimination without cheap formal oracles).
2. **Critical-Infrastructure Base-Rate Anchors:** Hazard intensities are anchored to commercial fly-by-wire aviation (`1e-9 / flight-hr` catastrophic rate; `1.15e-4 / yr` fleet mode-confusion precursor), Gen-III nuclear power (`2e-5 / reactor-yr` core-damage frequency; `0.0088 / yr` global fleet precursor), and sovereign early-warning C2 (`0.09375 / yr` high-severity false-alarm rate $\times$ `0.008` conditional human veto failure = `0.00075 / yr` baseline escalation hazard).
3. **NHPP Posterior Stability Inside the 5-Prior Credal Band:** Under Duane / Crow-AMSAA dynamics, **`2100` AI extinction is $P(D_{\text{ext}}) = 1.73\%$** (`1.729%` mean, `0.60%` median; `0.94%` by `2076`, shifting `-1.04 pp` vs. `calibrated_base`) and **`2100` AI catastrophe is $P(D_{\text{cat}}) = 19.32\%$** (`19.323%` mean, `15.45%` median; `11.45%` by `2076`, shifting `+3.90 pp` vs. `calibrated_base`). Both values remain **strictly inside the 5-prior credal band** (`[0.57%, 24.34%]` for `2100` $D_{\text{ext}}$; `[7.52%, 51.22%]` for `2100` $D_{\text{cat}}$; `credal_band_stability_verified = true`): slower open-world $\beta_{\text{open}} = 0.182$ trims `M1` autonomous takeover (`1.23%` ext / `1.82%` cat) while extending exposure to `M3` C2 escalation (`0.32%` ext / `5.39%` cat) and `M4` algorithmic lock-in (`0.12%` ext / `11.71%` cat).

### 7.2 `V31`: Endogenous $N$-Player Multipolar Safety-vs-Speed Contest & Hardware-Attested Treaty Equilibrium

`V31` replaces exogenous race shocks with an endogenous $N$-player Tullock contest ($N \in \{2, 3, 5\}$, lead prize $V_{\text{lead}} = 1.0$, catastrophe loss $L_{\text{cat}} = 4.2$, speed-safety trade-off $\theta_{\text{speed}} = 0.65$, safety cost $c_{\text{safety}} = 0.90$, treaty penalty $\kappa_{\text{treaty}} = 3.2$ toward $s_{\text{target}} = 0.90$) solved to first-order-condition residual `< 6e-11` across hardware compute-verification precision $\pi_{\text{verify}} \in [0, 0.95]$ ($\partial s^* / \partial N < 0$ and $\partial s^* / \partial \pi_{\text{verify}} > 0$ verified everywhere):
- **Unverified Multipolar Degradation ($\pi_{\text{verify}} = 0.00$, `18.0-month` detection lag):** Expanding the frontier race from bipolar ($N=2$, $s^* = 0.5194$) to tripolar ($N=3$, $s^* = 0.3062$) degrades equilibrium safety investment by **`41.1%`**, and expanding to five powers ($N=5$, $s^* = 0.1644$) degrades safety by **`68.3%`**, driving coupled `2100` $P(D_{\text{cat}})$ up from `16.24%` ($N=2$) to `26.74%` ($N=3$) and `35.92%` ($N=5$).
- **Hardware-Attested Compute Treaty ($\pi_{\text{verify}} = 0.85$, `0.5-month` detection lag):** Cryptographic on-package telemetry and cluster power/interconnect attestation restore equilibrium safety to $s^* = 0.7437$ ($N=3$; asymmetric win-weighted `0.3392 -> 0.7563`) and $s^* = 0.6860$ ($N=5$; asymmetric win-weighted `0.1780 -> 0.6911`), delivering a **`-63.7%` to `-71.1%` relative reduction in `2100` tail risk** (`-63.7%` on $N=3$ $D_{\text{ext}}$, `-67.1%` on $N=3$ $D_{\text{cat}}$, `-65.9%` on $N=5$ $D_{\text{ext}}$, and `-71.1%` on $N=5$ $D_{\text{cat}}$).

| Frontier Players ($N$) | Symmetric $s^*(N, 0.00)$ *(Unverified)* | Symmetric $s^*(N, 0.25)$ | Symmetric $s^*(N, 0.50)$ | Symmetric $s^*(N, 0.85)$ *(HW Treaty)* | Symmetric $s^*(N, 0.95)$ | Coupled `2100` $P(D_{\text{ext}})$ (`0.00 -> 0.85`) | Coupled `2100` $P(D_{\text{cat}})$ (`0.00 -> 0.85`) |
|:---|---:|---:|---:|---:|---:|---:|---:|
| **$N = 2$ (Bipolar)** | `0.5194` *(base)* | `0.6985` | `0.7630` | **`0.8054`** | `0.8131` | `2.90%` *(unverified)* | `16.24%` *(unverified)* |
| **$N = 3$ (Tripolar)** | **`0.3062`** *(`-41.1%`)* | `0.5743` | `0.6756` | **`0.7437`** | `0.7561` | **`4.26% -> 1.54%` (`-63.7%`)** | **`26.74% -> 8.80%` (`-67.1%`)** |
| **$N = 5$ (Multipolar)** | **`0.1644`** *(`-68.3%`)* | `0.4716` | `0.5978` | **`0.6860`** | `0.7025` | **`5.27% -> 1.80%` (`-65.9%`)** | **`35.92% -> 10.38%` (`-71.1%`)** |

### 7.3 `V32`: Exact Saltelli-Sobol ($S_i, S_{Ti}$) & Correlated Shapley Variance Attribution

Univariate log-$R^2$ regressions in Section 3 (`44.44% + 37.78% + 36.80% + 18.29% + 15.41% = 152.72%`, or **`152.7%`**) sum well above `100%` because the five latent drivers share positive off-diagonal covariances in $\Sigma_{5 \times 5}$ ($\text{Cov}(z_{\text{cap}}, z_{\text{rob}}) = 0.45$, $\text{Cov}(z_{\text{cap}}, z_{\text{race}}) = 0.40$, $\text{Cov}(z_{\text{cap}}, z_{\text{align}}) = 0.35$, $\text{Cov}(z_{\text{cap}}, z_{\text{def}}) = 0.125$), causing marginal regressions to double-count shared capability variance while masking multiplicative gate interactions. `V32` resolves both defects via two exact global sensitivity estimators:
1. **Independent Saltelli-Sobol Decomposition ([Saltelli et al., *Comput. Phys. Commun.* 181(2):259-270, 2010](https://doi.org/10.1016/j.cpc.2009.09.018); $N_{\text{base}} = 16{,}384$, $114{,}688$ evaluations):** For `2100` AI extinction $D_{\text{ext}}$, first-order main effects sum to $\sum S_i = 0.6151$ (`61.5%`), isolating **`38.5%` (`38.49%`) pure higher-order multiplicative interaction variance** ($1 - \sum S_i = 0.3849$; $\sum S_{Ti} = 1.5007$) because alignment hardness ($S_i = 0.346, S_{Ti} = 0.680$) produces extinction primarily when capability, race corner-cutting, defensive lag, and physical closure co-occur. For `2100` AI catastrophe $D_{\text{cat}}$, additive main effects account for `88.9%` ($\sum S_i = 0.8894$) and higher-order interactions `11.1%` (`0.1106`).
2. **Correlated Owen-Shapley Variance Attribution ([Owen, *SIAM/ASA J. Uncertain. Quantif.* 2(1):245-251, 2014](https://doi.org/10.1137/130936233); $8{,}192$ outer draws $\times$ $32$ coalitions $= 253{,}952$ evaluations):** Partitions exact correlated variance across all $2^5 = 32$ driver subsets so shares sum identically to **`100.0%`**, proving alignment difficulty dominates literal extinction (**`50.79%`**) while multipolar race intensity (**`50.24%`**) and defensive lag (**`23.16%`**) dominate civilizational catastrophe:

| Latent Driver | Univariate Correlated $\log D_{\text{ext}}$ $R^2$ | Sobol $D_{\text{ext}}$ First-Order $S_i$ | Sobol $D_{\text{ext}}$ Total-Order $S_{Ti}$ | Correlated Shapley $D_{\text{ext}}$ (`2100`) | Correlated Shapley $\log D_{\text{ext}}$ (`2100`) | Correlated Shapley $D_{\text{cat}}$ (`2100`) |
|:---|---:|---:|---:|---:|---:|---:|
| **Alignment Difficulty ($z_{\text{align}}$)** | `37.78%` | `0.3461` | **`0.6796`** | **`50.79%`** | **`27.99%`** | `9.41%` |
| **Defensive Lag ($z_{\text{def}}$)** | `15.41%` | `0.0835` | `0.2138` | `15.91%` | `12.49%` | **`23.16%`** |
| **Multipolar Race ($z_{\text{race}}$)** | `36.80%` | `0.0786` | `0.2061` | `14.96%` | `22.74%` | **`50.24%`** |
| **Capability Velocity ($z_{\text{cap}}$)** | `44.44%` | `0.0792` | `0.2940` | `10.11%` | `27.41%` | `7.25%` |
| **Robotics Speed ($z_{\text{rob}}$)** | `18.29%` | `0.0276` | `0.1073` | `8.24%` | `9.37%` | `9.95%` |
| **Column Sum / Interaction Share** | **`152.72%`** *(collinear)* | `0.6151` *(+ **`38.49%`** interaction)* | `1.5007` | **`100.00%`** | **`100.00%`** | **`100.00%`** |

### 7.4 `V33`: Machine-Checked Lean 4 Bounds

The structural bounds refuting point-estimate identifiability and disembodied `>=50%` software-takeover claims in Sections 1 and 4 are machine-checked in Lean `4.36.0` with zero `sorry` declarations and zero custom axioms in [`../formal/FiftyYearsOutBounds.lean`](../formal/FiftyYearsOutBounds.lean) ([`../formal/README.md`](../formal/README.md); [`../data/lean4_verified_theorems.json`](../data/lean4_verified_theorems.json)):

| Lean 4 Theorem Identifier | Report Section & Domain | Machine-Checked Statement |
|:---|:---|:---|
| **`six_gate_half_obstruction`** | Section 4.1 (Tail-Risk Bounds) | Product of 6 unit-interval conditional gates $\ge 1/2$ requires $\max_j g_j^6 \ge 1/2$; bounding all 6 gates at $\le 89/100$ strictly forces the joint product below $1/2$. |
| **`autarky_chokepoint_cap`** | Section 4.1 (Industrial Autarky) | Six non-substitutable physical supply-chain chokepoints each bounded at $\le 65/100$ cap joint industrial autarky strictly below $76/1000$ (`7.6%`, exact $0.65^6 = 7.54\%$). |
| **`observational_unidentifiability_900x`** | Section 1.1 (Epistemic Identifiability) | Definitionally identical 2026 empirical observables admit valid latent gate vectors diverging by $> 900\times$ in terminal extinction probability. |
