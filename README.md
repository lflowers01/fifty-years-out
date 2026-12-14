# Fifty Years Out (2027-2076)

[![Interactive 50-Year Timeline](https://img.shields.io/badge/Interactive_50--Year_Timeline-lucasflowers.com-0f172a?style=for-the-badge)](https://www.lucasflowers.com/notes/fifty-years-out)
[![License: MIT](https://img.shields.io/badge/License-MIT-2563eb?style=for-the-badge)](LICENSE)
[![Quarterly Research Cadence](https://img.shields.io/badge/Quarterly_Audit-Next%3A_Q1_2027-16a34a?style=for-the-badge)](QUARTERLY-UPDATES.md)
[![PRs Welcome](https://img.shields.io/badge/Verified_Research_PRs-Welcome-d97706?style=for-the-badge)](CONTRIBUTING.md)

**Live year-by-year timeline:** [lucasflowers.com/notes/fifty-years-out](https://www.lucasflowers.com/notes/fifty-years-out)  
**Next scheduled research update:** `Q1 2027` (tracked in [QUARTERLY-UPDATES.md](QUARTERLY-UPDATES.md))

A calibrated 50-year forecast (`2027-2076`) of how AI affects jobs, macroeconomics, computer hardware, and daily life once software curves run into device physics and real labor bottlenecks.

---

## Why I built this

I started this project out of curiosity about where AI will actually take normal human life and jobs over the next 50 years (`2027-2076`) when you account for thermodynamics, memory bandwidth, power grids, liability rules, and how people build real expertise.

Most long-term AI forecasts either extrapolate benchmark curves straight into overnight human obsolescence, or assume AI stalls out into minor office software. Both skip the physical and institutional limits that set the actual pace.

To map those limits year by year, I ran an autonomous multi-agent research and simulation workflow from my computer at Purdue University. Subagents derived closed-form device-physics and multiphysics bounds (Landauer floors, 3D Cu-Cu hybrid bonding, Suhir CTE shear stress, frequency-domain backside PDN impedance, silicon microchannel cooling, co-packaged optics, and cryogenic photonics), modeled 6-bloc global demographics, robotics bill-of-materials (`BOM`), and transformer grid queues, pulled `256` dated primary sources (`222` unique works), ran `33` adversarial verification checks (`V1-V33`), proved `18` core domain bounds (`33` theorems) in **Lean 4** (`formal/FiftyYearsOutBounds.lean`, zero `sorry`), and evaluated **50,000-trial macro and 500,000-trial Sobol/game-theoretic tail-risk simulations**.

---

## Three probability-weighted scenarios (2027-2076)

| Scenario | Posterior probability | Core mechanism & timeline arc |
|---|---:|---|
| **Central forecast** (`Scenarios B + C`) | **`77.3%`** | Kremer's serial reliability math (`R = r^n`) and verifier cost split the economy in two. Work with cheap automated checks (code, SQL, accounting reconciliation, bounded drafting) automates fast; open-world clinical, legal, and messy physical work stays gated by human liability and Moravec's paradox (`47.4%` modal path + `29.9%` institutional friction path) until sub-`$25k` dexterous robots scale in the `2040s`. |
| **Early AGI & robotics** (`Scenario D`) | **`13.7%`** | Open-world single-step reliability crosses `99.7%` and tactile mobile manipulators clear the `$20,000` BOM threshold before `2041`, pulling broad wage compression, fiscal deficits, and sovereign compute/equity taxes forward by roughly a decade. |
| **Capability plateau** (`Scenario A`) | **`9.0%`** | Open-world reliability flattens near `~93%` outside formal sandboxes. AI diffuses at the pace of normal enterprise software while shrinking working-age populations in East Asia (`-14.6%` by `2041`) and Europe drive macro outcomes. |

---

## What stood out in the results

### 1. Physical, energy, and verification limits slow the curve (with a real tail risk)

Late-2026 GPU racks spend `85-94%` of their inference energy moving weights and KV state across 2D memory links rather than switching transistors, North American grid transformer queues sit past `34 months` (driving marginal firm shadow power prices from `$58/MWh` to `$111/MWh` around `2029` and trimming 10-year US AI TFP by `-7.5 bps/yr`), and multi-step unverified agents compound errors quickly (`0.91^20 = 15%`). Those bottlenecks make the central path much more gradual than standard doom or hype timelines (`+0.77 pp/yr` median 10-year US AI TFP boost; 80% CI `[+0.15, +1.60 pp/yr]`), while compressing cross-border routine BPO wage arbitrage (`$18/hr` to `$8/hr` crossed between `2027` and `2030`) before domestic physical infrastructure absorbs growing youth cohorts in South Asia and Sub-Saharan Africa.

Slower diffusion still leaves serious worst-case risks. Across `500,000` competing-risks draws through `2100` (audited with Duane-AMSAA reliability growth, an $N$-player treaty-inspection game, and exact Saltelli-Sobol / Shapley variance attribution), permanent AI-caused human extinction sits at **`2.77%` in our calibrated base (`4.84%` meta-Bayesian mean; `[0.58%, 24.37%]` credal bounds)**, while two-stage governance and civilizational catastrophe sits **`~5x` higher at `15.43%` (`18.04%` meta-mean)**. Hardware-attested compute verification (`pi_verify = 0.85`) cuts multipolar race risk by `64-71%`.

### 2. Cognitive offloading and the 2032-2038 senior-expert shortage

Offloading junior work to AI speeds up output right away (`+15-48%` in current workplace studies) while cutting into unassisted skill formation (`-17%` mastery when learners edit AI output instead of solving problems first). Entry-level white-collar hiring is already down `19%` for ages `22-25` in exposed roles and drops by **`~27%` around `2030`** in the central run.

Because experienced systems architects, trial lawyers, and diagnostic leads take a decade of hands-on reps to train, cutting junior hiring without building simulator-style apprenticeships creates a **`2032-2038` senior-expert shortage**, where experienced senior supply dips to **`~81%` of its 2026 baseline**.

### 3. Daily life, AI companions, and what stays scarce in 2076

For `80%+` of people, AI fades into background logistics while live music, handwritten blue-book exams, and in-person clubs carry higher social weight. In the isolated tail, **`~1 in 7` single young adults (`~14%`, `10-18%` range)** use voice and persistent-memory AI as a genuine daily companion by `2033`.

Even when raw cognitive output gets cheap by `2076`, four things stay scarce:
- **Energy, land, and physical hardware** (grid capacity, minerals, heat rejection, and real estate).
- **Cryptographic and institutional truth** (hardware-attested identity checks vs. synthetic noise on the open web).
- **Human legal and financial accountability** (someone with a license and real skin in the game signing off on high-stakes calls).
- **Unassisted skill and real human relationships** (built through deliberate effort over time).

---

## Quarterly research updates

Every quarter, I have an AI research workflow audit and update this repository against newly published papers, foundry silicon and co-packaged optics roadmaps, robotics BOM teardowns, power-grid data, and government labor releases (Census BTOS, BLS, BEA, OECD).

Every probability update, parameter change, and falsifier check gets appended to [QUARTERLY-UPDATES.md](QUARTERLY-UPDATES.md) without editing past entries, so you can compare the `2026-Q4` baseline against each quarterly pass starting in **`Q1 2027`**.

---

## Contributing verified research (PRs welcome)

Feel free to open a Pull Request and add your own **verified research**:

- Primary-source papers (DOIs, arXiv, NBER) and official statistical series.
- Empirical datasets, hardware BOM numbers, and historical adoption base rates.
- Data-backed counter-arguments or alternative model assumptions.
- Reproducible Python fixes or extensions in `simulations/`.

Check [CONTRIBUTING.md](CONTRIBUTING.md) for source formatting and review steps, or open a [Verified Research Update issue](.github/ISSUE_TEMPLATE/verified-research-update.md) to flag a paper or dataset for the next quarterly pass.

---

## Repository layout & quickstart

```text
fifty-years-out/
├── README.md                 # Overview, scenario probabilities, and quickstart
├── QUARTERLY-UPDATES.md      # Append-only quarterly update log (2026-Q4+)
├── CONTRIBUTING.md           # Verified-research guide for Pull Requests
├── CITATION.cff              # Citation metadata
├── LICENSE                   # MIT License
├── HARVEST-MANIFEST.json     # File inventory and SHA-256 provenance manifest
├── research/                 # Deep-dive markdown reports (physics, NCMs, labor, daily life)
├── formal/                   # Self-contained Lean 4 formal bounds proofs (zero sorry)
├── simulations/              # Standard-library Python 3 physics & Monte Carlo scripts
└── data/                     # Year-by-year 2027-2076 series and simulation outputs
```

### Run the simulations locally

All simulations use the **Python 3.11+ standard library** with no extra packages needed:

```bash
git clone https://github.com/lflowers01/fifty-years-out.git
cd fifty-years-out

# 1. Hardware Roofline, queuing, and device-physics bounds
python simulations/hardware_model_sim.py
python simulations/first_principles_bounds_audit.py

# 2. 50,000-trial labor/TFP Monte Carlo, 6-bloc GE, and Sobol/game tail-risk checks
python simulations/part2_montecarlo_and_regional_eq.py
python simulations/part2_global6bloc_grid_and_echelon_sim.py
python simulations/pdoom_sobol_and_game_audit.py

# 3. Full repository verification suite (all 21 domain/audit scripts + Lean 4 formal proofs + SHA-256 manifest)
python simulations/verify_100x_audit_suite.py
```

---

## License & citation

MIT License, Copyright (c) 2026 Lucas Daniel Flowers. See [CITATION.cff](CITATION.cff) for citation metadata, or browse the interactive timeline at [lucasflowers.com/notes/fifty-years-out](https://www.lucasflowers.com/notes/fifty-years-out).
