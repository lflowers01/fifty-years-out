#!/usr/bin/env python3
r"""
47-Year Career Lifecycle Simulator (2026 -> 2073, Age 18 -> 65)
Grounded in the Hulten-Calibrated Scenario Posteriors from Part II:
  - Scenario A (Stall/Fizzle): 9.0%
  - Scenario B (Verifier-Led + Baumol Stratification): 47.4%
  - Scenario C (Fast AI + Institutional/Physical Gridlock): 29.9%
  - Scenario D (Full AGI + Dexterous Robotics Sweep): 13.7%

Computes Expected Terminal Net Worth at 65 (2026 real USD, 22% savings + equity
ownership compounding at r_cap > g) AND Expected Lifecycle Happiness/Well-Being
Index (autonomy, mastery, human connection, low burnout/surveillance, downside floor).
"""

import math

POSTERIORS = {"A": 0.090, "B": 0.474, "C": 0.299, "D": 0.137}

# Career archetypes:
# (train_yrs, debt_k, start_inc_k, peak_sal_k, eq_upside_mult_by_scen, survival_mult_by_scen,
#  autonomy, mastery, connection, physical_burnout_pen, admin_surveillance_pen)
PATHS = {
    "1. Physical-World Systems & Power/Hardware Engineering -> Equity Owner": {
        # EE / Power Systems / Semiconductor Packaging / Robotics Controls + PE stamp -> Technical Founder / Specialist Firm Owner
        "train_yrs": 4, "debt_k": 35.0, "start_k": 105.0, "peak_k": 340.0,
        "eq_mult": {"A": 1.35, "B": 2.40, "C": 2.65, "D": 2.90},   # Owns compute/power/physical bottleneck assets!
        "surv":    {"A": 1.00, "B": 1.08, "C": 1.12, "D": 0.78},
        "autonomy": 8.8, "mastery": 9.4, "connection": 8.0, "phys_wear": 1.0, "surv_pen": 0.8,
    },
    "2. Procedural / Interventional Medicine -> Physician-Owner Practice": {
        # Surgery / Interventional Radiology / Procedural Specialty (Baumol + statutory license + Moravec shield)
        "train_yrs": 11, "debt_k": 240.0, "start_k": 72.0, "peak_k": 610.0,
        "eq_mult": {"A": 1.25, "B": 1.55, "C": 1.70, "D": 1.30},
        "surv":    {"A": 1.00, "B": 1.05, "C": 1.10, "D": 0.72},
        "autonomy": 7.2, "mastery": 9.5, "connection": 8.8, "phys_wear": 2.6, "surv_pen": 2.2,  # Residency gruel + insurer friction
    },
    "3. Master Electrical / Grid / HVAC Trade -> AI-Leveraged Multi-Crew Contractor": {
        # Zero debt, earns at 18, owns regional grid/electrification/HVAC firm by 27
        "train_yrs": 0, "debt_k": 0.0, "start_k": 58.0, "peak_k": 260.0,
        "eq_mult": {"A": 1.40, "B": 2.35, "C": 2.55, "D": 1.65},   # Business equity + early compounding!
        "surv":    {"A": 1.00, "B": 1.12, "C": 1.15, "D": 0.58},   # Protected until late-2040s robotics, pivots to capital owner by 38
        "autonomy": 8.9, "mastery": 8.5, "connection": 8.4, "phys_wear": 1.8, "surv_pen": 0.5,  # Transitions off tools to owner by ~30
    },
    "4. Pure Routine Software / CRUD / Back-Office Coding (Wage Only)": {
        # Hits -27.5% junior entry squeeze in 2026-2032; high Jevons ceiling for top 10% architects, harsh squeeze for median
        "train_yrs": 4, "debt_k": 40.0, "start_k": 82.0, "peak_k": 210.0,
        "eq_mult": {"A": 1.20, "B": 1.15, "C": 0.95, "D": 0.75},
        "surv":    {"A": 0.95, "B": 0.68, "C": 0.48, "D": 0.25},
        "autonomy": 6.2, "mastery": 6.5, "connection": 5.2, "phys_wear": 0.6, "surv_pen": 3.2,
    },
    "5. Corporate Law / Investment Banking Pyramid": {
        # Severe 1st-year pyramid narrowing (-43% corporate entry), extreme hours hurt 20s-30s happiness
        "train_yrs": 7, "debt_k": 190.0, "start_k": 145.0, "peak_k": 520.0,
        "eq_mult": {"A": 1.30, "B": 1.60, "C": 1.55, "D": 1.15},
        "surv":    {"A": 0.95, "B": 0.72, "C": 0.62, "D": 0.35},
        "autonomy": 5.4, "mastery": 7.8, "connection": 6.0, "phys_wear": 1.8, "surv_pen": 3.4,
    },
}

# Real return on invested capital/equity rises in high-AI scenarios (capital share rises!)
R_CAP = {"A": 0.052, "B": 0.068, "C": 0.074, "D": 0.092}

def eval_path(p: dict) -> dict:
    nw_by_scen = {}
    for sc, prob in POSTERIORS.items():
        r = R_CAP[sc]
        wealth = -p["debt_k"] * 1e3
        for yr in range(47):  # Age 18..64
            if yr < p["train_yrs"]:
                # Residency vs undergrad
                earn = (68e3 if (p["train_yrs"] > 7 and yr >= 8) else 0.0)
                wealth = wealth * 1.04 + earn * 0.08
            else:
                exp_yr = yr - p["train_yrs"]
                ramp = min(1.0, 0.28 + 0.72 * (1.0 - math.exp(-exp_yr / 8.5)))
                # Apply scenario labor survival after yr 10 if D hits
                scen_labor = p["surv"][sc] if exp_yr >= 6 else min(1.0, p["surv"][sc] + 0.12)
                inc = (p["start_k"] + (p["peak_k"] - p["start_k"]) * ramp) * 1e3 * scen_labor
                save_rate = 0.24 if inc < 200e3 else 0.32
                wealth = wealth * (1.0 + r) + (inc * save_rate) * p["eq_mult"][sc]
        nw_by_scen[sc] = wealth / 1e6  # $M in 2026 real dollars

    exp_nw_m = sum(POSTERIORS[s] * nw_by_scen[s] for s in POSTERIORS)
    min_nw_m = min(nw_by_scen.values())

    # Eudaimonic + Hedonic Happiness Score (0..10): Self-Determination Theory (Autonomy + Mastery + Connection)
    # + log-wealth security saturation (diminishing marginal utility above ~$4-6M) - burnout/surveillance
    fin_security = min(10.0, 3.6 * math.log10(max(0.5, exp_nw_m) * 4.0))
    happiness = (
        0.26 * p["autonomy"]
        + 0.24 * p["mastery"]
        + 0.24 * p["connection"]
        + 0.26 * fin_security
        - 0.18 * p["phys_wear"]
        - 0.20 * p["surv_pen"]
    )
    return {"exp_nw_m": exp_nw_m, "min_nw_m": min_nw_m, "nw_scen": nw_by_scen, "happiness": happiness}

if __name__ == "__main__":
    rows = []
    for name, spec in PATHS.items():
        r = eval_path(spec)
        rows.append((name, r))
    rows.sort(key=lambda x: 0.5 * (x[1]["happiness"]) + 0.5 * math.log1p(x[1]["exp_nw_m"]), reverse=True)
    for name, r in rows:
        sc_str = ", ".join(f"{k}:${v:.1f}M" for k, v in r["nw_scen"].items())
        print(f"{name}\n  Expected Age-65 Real Net Worth: ${r['exp_nw_m']:5.1f}M (Worst-case floor: ${r['min_nw_m']:4.1f}M | {sc_str})\n  Lifecycle Happiness Index: {r['happiness']:.2f}/10\n")
