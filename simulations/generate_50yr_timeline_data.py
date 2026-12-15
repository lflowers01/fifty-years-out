#!/usr/bin/env python3
"""
Reproduce, validate, and export the 50-year (2027-2076) forecast timeline datasets.

Verifies that the structured JSON dataset (`data/timeline_2027_2076.json`) matches
the closed-form scenario trajectory equations across all 50 years and 3 probability
regimes (`central` 77.3%, `agi` 13.7%, `stall` 9.0%), and writes clean CSV exports:
  - `data/timeline_2027_2076_years.csv` (50 rows: qualitative cards + all scenario metrics)
  - `data/timeline_2027_2076_scenarios_long.csv` (150 rows: tidy scenario x year panel)
"""

import csv
import json
import math
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = REPO_ROOT / "data"
TIMELINE_JSON = DATA_DIR / "timeline_2027_2076.json"
YEARS_CSV = DATA_DIR / "timeline_2027_2076_years.csv"
LONG_CSV = DATA_DIR / "timeline_2027_2076_scenarios_long.csv"

POSTERIORS_PCT = {"central": 77.3, "agi": 13.7, "stall": 9.0}


def compute_trajectories() -> dict:
    """Compute calibrated annual trajectories (2027..2076) across the 3 scenario regimes."""
    scenarios = {
        "central": {
            "label": "Central forecast (77.3%)",
            "sub": "Verifier-led transformation & Baumol stratification (Scenarios B + C)",
            "r_gain": 0.30,
            "rob_mid": 2047.5,
            "rob_k": 0.19,
            "rob_max": 52.0,
            "j_floor": 0.725,
            "gamma_dip": 0.89,
        },
        "agi": {
            "label": "Early AGI & robotics (13.7%)",
            "sub": "Scenario D: Open-world >99.7% reliability & sub-$20k dexterous robotics pre-2041",
            "r_gain": 0.56,
            "rob_mid": 2038.5,
            "rob_k": 0.31,
            "rob_max": 78.0,
            "j_floor": 0.45,
            "gamma_dip": 0.80,
        },
        "stall": {
            "label": "Capability plateau (9.0%)",
            "sub": "Scenario A: Reliability stalls near ~93% outside formal code; slow utility diffusion",
            "r_gain": 0.08,
            "rob_mid": 2058.0,
            "rob_k": 0.12,
            "rob_max": 24.0,
            "j_floor": 0.90,
            "gamma_dip": 0.97,
        },
    }
    out = {}
    for key, cfg in scenarios.items():
        logit_r0 = math.log(0.90 / 0.10)
        s_phys = 0.62
        s_senior = 100.0
        series = []
        for idx in range(50):
            yr = 2027 + idx
            t = idx + 1  # years elapsed since 2026
            # 1. Open-world single-step reliability (%)
            logit_r = logit_r0 + min(8.2, t * cfg["r_gain"] * (1.0 / (1.0 + 0.018 * t)))
            r_step = 100.0 / (1.0 + math.exp(-logit_r))
            # 2. Unstructured physical robotics task share (%)
            rob_share = cfg["rob_max"] / (1.0 + math.exp(-cfg["rob_k"] * (yr - cfg["rob_mid"])))
            # 3. Baumol physical/care/fiduciary nominal GDP share (%)
            harvest = min(1.0, 0.32 + 0.15 * t)
            g_c = (0.048 if key == "central" else (0.095 if key == "agi" else 0.016)) * harvest
            g_p = 0.008 + 0.0012 * rob_share
            rel_step = (1.0 + g_c) / (1.0 + g_p)
            ratio = (s_phys / (1.0 - s_phys)) * (rel_step ** (1.0 - 0.48))
            s_phys = min(0.855, max(0.56, ratio / (1.0 + ratio)))
            if rob_share > 18.0:
                bend = 0.0022 * ((rob_share - 18.0) / 35.0)
                s_phys = max(0.64, s_phys - bend)
            # 4. Battle-tested human senior architect stock (% of 2026 baseline = 100)
            if yr <= 2032:
                j_in = 1.0 - (1.0 - cfg["j_floor"]) * min(1.0, t / 4.5)
                gamma = cfg["gamma_dip"]
            else:
                rec = min(1.0, (yr - 2032) / 14.0)
                j_in = cfg["j_floor"] + (0.90 - cfg["j_floor"]) * rec * (0.75 if key == "agi" else 1.0)
                gamma = cfg["gamma_dip"] + (1.16 - cfg["gamma_dip"]) * rec
            s_senior = 0.93 * s_senior + 7.0 * gamma * j_in
            series.append({
                "year": yr,
                "rStep": round(r_step, 2),
                "seniorStock": round(s_senior, 1),
                "baumolShare": round(s_phys * 100.0, 1),
                "roboticsShare": round(rob_share, 1),
            })
        out[key] = {"label": cfg["label"], "sub": cfg["sub"], "series": series}
    return out


def main() -> None:
    assert TIMELINE_JSON.exists(), f"Missing timeline JSON: {TIMELINE_JSON}"
    data = json.loads(TIMELINE_JSON.read_text(encoding="utf-8"))
    years = data["years"]
    scenarios = data["scenarios"]

    assert len(years) == 50, f"Expected 50 annual entries, got {len(years)}"
    assert [row["year"] for row in years] == list(range(2027, 2077)), "Non-contiguous years"

    headlines = set()
    required_keys = ("year", "era", "tag", "headline", "ai", "econ", "life", "world", "watch")
    for row in years:
        for k in required_keys:
            assert k in row and str(row[k]).strip(), f"Missing {k} in {row.get('year')}"
        assert row["tag"] in ("ai", "econ", "society", "world"), f"Invalid tag {row['tag']}"
        assert row["headline"] not in headlines, f"Duplicate headline: {row['headline']}"
        headlines.add(row["headline"])

    expected_traj = compute_trajectories()
    for skey in ("central", "agi", "stall"):
        assert skey in scenarios, f"Missing scenario {skey}"
        actual_series = scenarios[skey]["series"]
        exp_series = expected_traj[skey]["series"]
        assert len(actual_series) == 50
        for a, e in zip(actual_series, exp_series):
            assert a == e, f"Scenario {skey} mismatch at {a['year']}: {a} != {e}"

    # Write wide 50-row CSV
    wide_fields = [
        "year", "era", "tag", "headline", "ai", "econ", "life", "world", "watch",
        "central_r_step_pct", "central_senior_stock_idx", "central_baumol_gdp_pct", "central_robotics_share_pct",
        "agi_r_step_pct", "agi_senior_stock_idx", "agi_baumol_gdp_pct", "agi_robotics_share_pct",
        "stall_r_step_pct", "stall_senior_stock_idx", "stall_baumol_gdp_pct", "stall_robotics_share_pct",
    ]
    with YEARS_CSV.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=wide_fields, lineterminator="\n")
        writer.writeheader()
        for idx, yrow in enumerate(years):
            c_pt = scenarios["central"]["series"][idx]
            d_pt = scenarios["agi"]["series"][idx]
            a_pt = scenarios["stall"]["series"][idx]
            writer.writerow({
                "year": yrow["year"],
                "era": yrow["era"],
                "tag": yrow["tag"],
                "headline": yrow["headline"],
                "ai": yrow["ai"],
                "econ": yrow["econ"],
                "life": yrow["life"],
                "world": yrow["world"],
                "watch": yrow["watch"],
                "central_r_step_pct": c_pt["rStep"],
                "central_senior_stock_idx": c_pt["seniorStock"],
                "central_baumol_gdp_pct": c_pt["baumolShare"],
                "central_robotics_share_pct": c_pt["roboticsShare"],
                "agi_r_step_pct": d_pt["rStep"],
                "agi_senior_stock_idx": d_pt["seniorStock"],
                "agi_baumol_gdp_pct": d_pt["baumolShare"],
                "agi_robotics_share_pct": d_pt["roboticsShare"],
                "stall_r_step_pct": a_pt["rStep"],
                "stall_senior_stock_idx": a_pt["seniorStock"],
                "stall_baumol_gdp_pct": a_pt["baumolShare"],
                "stall_robotics_share_pct": a_pt["roboticsShare"],
            })

    # Write tidy 150-row scenario x year CSV
    long_fields = [
        "scenario", "posterior_pct", "year", "r_step_pct",
        "unverified_20step_survival_pct", "senior_stock_idx_2026_100",
        "baumol_share_gdp_pct", "robotics_share_pct",
    ]
    with LONG_CSV.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=long_fields, lineterminator="\n")
        writer.writeheader()
        for skey in ("central", "agi", "stall"):
            post = POSTERIORS_PCT[skey]
            for pt in scenarios[skey]["series"]:
                surv_20 = round(((pt["rStep"] / 100.0) ** 20) * 100.0, 2)
                writer.writerow({
                    "scenario": skey,
                    "posterior_pct": post,
                    "year": pt["year"],
                    "r_step_pct": pt["rStep"],
                    "unverified_20step_survival_pct": surv_20,
                    "senior_stock_idx_2026_100": pt["seniorStock"],
                    "baumol_share_gdp_pct": pt["baumolShare"],
                    "robotics_share_pct": pt["roboticsShare"],
                })

    print("=== 50-YEAR TIMELINE DATA VERIFIED (2027-2076) ===")
    for yr in (2027, 2030, 2036, 2040, 2050, 2058, 2076):
        pt = scenarios["central"]["series"][yr - 2027]
        print(
            f"  {yr} (central): rStep={pt['rStep']:6.2f}% | seniorStock={pt['seniorStock']:5.1f} | "
            f"baumolShare={pt['baumolShare']:4.1f}% | roboticsShare={pt['roboticsShare']:4.1f}%"
        )
    print(f"Wrote {YEARS_CSV.relative_to(REPO_ROOT)} (50 rows) & {LONG_CSV.relative_to(REPO_ROOT)} (150 rows)")


if __name__ == "__main__":
    main()
