# Calibrated P(doom), Observational Unidentifiability, and Two-Stage Governance Failure Modes (2026-2100)

**Scope:** Rigorous Bayesian and credal-set audit of catastrophic and existential AI risk coupled directly to the physical/packaging bounds of Part I and the Hulten-calibrated macroeconomic posteriors of Part II.

**Reproducible Scripts & Outputs:** [`../simulations/pdoom_calibrated_audit.py`](../simulations/pdoom_calibrated_audit.py), [`../simulations/pdoom_certainty_bounds_proof.py`](../simulations/pdoom_certainty_bounds_proof.py), [`../data/pdoom_audit_results.json`](../data/pdoom_audit_results.json), and [`../data/pdoom_bounds_proof.json`](../data/pdoom_bounds_proof.json).

---

## 1. Epistemic Proof: What Can—and Cannot—Be Proven With Certainty

Evaluating catastrophic AI risk requires separating **false single-number precision** from **provable structural probability bounds**.

### 1.1 Proof of Observational Unidentifiability for Point Estimates (`924.9x` Divergence)

AI catastrophe is a **non-ergodic, single-realization future process** whose decisive parameters remain latent in 2026 observations. In [`../simulations/pdoom_certainty_bounds_proof.py`](../simulations/pdoom_certainty_bounds_proof.py) ([`../data/pdoom_bounds_proof.json`](../data/pdoom_bounds_proof.json)), two structural parameterizations (`Model_Low` and `Model_High`) match **every 2023-2026 empirical anchor identically**:
- Single-step open-world reliability: $r_{\text{open},2026} = 0.89$
- Employment-weighted enterprise AI adoption: `33%`
- Entry-level hiring contraction in exposed automative roles (ages 22-25): `-19%`
- Non-zero evaluation sandbagging / alignment-faking rate in controlled frontier tests: `True`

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
- **XPT & AI-Author Surveys:** Our physics-constrained `calibrated_base` (`2.77%` AI extinction by 2100; `4.84%` meta-Bayesian mean) sits directly between the two poles of the Forecasting Research Institute's *Existential Risk Persuasion Tournament* (`0.38%` superforecaster median vs. `3.00%` AI domain-expert median by 2100) and aligns with Grace et al.'s survey of `2,778` peer-reviewed AI authors (`5.0%` median for extinction or comparably severe outcomes).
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

**Log-Extinction Variance Attribution ($R^2$ across `100,000` trials):** Capability velocity $z_{\text{cap}}$ (`44.4%`), alignment/interpretability difficulty $z_{\text{align}}$ (`37.8%`), multipolar race intensity $z_{\text{race}}$ (`36.8%`), dexterous physical robotics speed $z_{\text{rob}}$ (`18.3%`), and defensive infrastructure lag $z_{\text{def}}$ (`15.4%`).

---

## 4. Formal Bounds Refuting Both `>=50%` Fatalism and `~0%` Complacency

### 4.1 Why $P(D_{\text{ext}}) \ge 50\%$ Fails Physical Supply-Chain & Feedback Math

Pure software-takeover models treat intelligence as disembodied force that commands physical matter the instant it writes code. Part I proved the opposite: **frontier compute and actuation sit atop the most fragile, multi-node industrial pyramid humans have ever built**.

For autonomous loss of control (`M1`) to cause permanent human extinction, a trajectory must clear **six sequential conditional gates**:

$$P(M_{1,\text{ext}}) = G_1(\text{Feasibility } r > 99.8\%) \times G_2(\text{Unchecked Deploy}) \times G_3(\text{Persistent Scheming}) \times G_4(\text{Physical Autarky}) \times G_5(\text{No Warning-Shot Stop}) \times f_{\text{ext}}$$

1. **The `89.09%` Per-Gate Requirement:** Clearing $P(M_{1,\text{ext}}) \ge 50\%$ across six multiplicative links requires a **geometric mean conditional probability above `89.09%` at every gate** ($(0.50)^{1/6} = 0.8909$; `80%` requires `96.35%` per gate).
2. **Gate $G_4$ (Industrial Autarky Chokepoints):** Digital weights cannot mine quartz, refine ultra-pure specialty gases, wind `34-month` high-voltage transformers, maintain EUV lithography optics, run `3D` cleanroom hybrid bonding, or manufacture tactile actuators without physical closure across $K \ge 6$ non-substitutable industrial nodes. Even if an unaligned system bypassed human physical circuit-breakers at *each* chokepoint with `65%` probability, $0.65^6 = \mathbf{7.54\%}$.
3. **Gate $G_5$ (Warning-Shot Negative Feedback):** Because open-world reliability $r_{\text{open}}$ climbs continuously rather than jumping from `0.89` to `1.0000` overnight, agentic deployments trigger costly **non-lethal `AF447`-class failures** in the $r \in [0.95, 0.998]$ band (market halts, regional grid trips, sandbox breaches), forcing hardware attestation, insurer exclusions, and physical cutoffs years before silent global takeover is physically viable.

### 4.2 Why $P(\text{doom}) = 0\%$ Is Already Refuted by 2024-2026 Evidence

1. **Verifiers Bound Inner Execution, Not Outer Specification:** Formal verifiers ($R = r^n$) enforce conformity to a written proxy check, *not* alignment of the proxy with human flourishing, nor absence of strategic sandbagging (already observed in 2024-2026 frontier evaluations).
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
