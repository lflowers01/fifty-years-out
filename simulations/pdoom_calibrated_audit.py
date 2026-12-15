#!/usr/bin/env python3
"""
Calibrated Bayesian & Credal-Set P(doom) Audit (2026-2076 & 2026-2100)
Coupled directly to Part I physical/packaging bounds and Part II Hulten-calibrated
latent structural variables (phase2_calibrated_proofs.py).

Separates:
  1. D_ext: Permanent human extinction (zero surviving humans) by 2076 / 2100
  2. D_cat: Civilizational catastrophe (>=10% global mortality, permanent collapse,
            or irreversible loss of human self-governance) by 2076 / 2100
Across four correlated AI hazard channels + non-AI baseline competing risks,
and audits epistemic certainty via credal-set prior sweeps and variance decomposition.
"""

import json
import math
import random
import statistics
from pathlib import Path

OUT_JSON = Path(__file__).resolve().parent.parent / "data" / "pdoom_audit_results.json"

def clamp(x: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, x))

def sigmoid(x: float) -> float:
    if x >= 0:
        z = math.exp(-x)
        return 1.0 / (1.0 + z)
    z = math.exp(x)
    return z / (1.0 + z)

def run_coupled_pdoom_mc(n_trials: int = 100000, prior_mode: str = "calibrated_base", seed: int = 20261211) -> dict:
    rng = random.Random(seed)

    # Accumulators (probabilities per trial via conditional competing-risks survival)
    ai_ext_2076, ai_ext_2100 = [], []
    ai_cat_2076, ai_cat_2100 = [], []
    tot_ext_2100, tot_cat_2100 = [], []

    # Channel-specific expected contributions by 2100
    ch_cat_sums = {"M1_loss_of_control": 0.0, "M2_acute_scale_misuse": 0.0, "M3_strategic_cascade": 0.0, "M4_permanent_lockin": 0.0}
    ch_ext_sums = {"M1_loss_of_control": 0.0, "M2_acute_scale_misuse": 0.0, "M3_strategic_cascade": 0.0, "M4_permanent_lockin": 0.0}

    # Scenario bucket cross-tabulation (from Part II 2041 classification)
    scen_counts = {"A": 0, "B": 0, "C": 0, "D": 0}
    scen_ai_cat_2100 = {"A": [], "B": [], "C": [], "D": []}
    scen_ai_ext_2100 = {"A": [], "B": [], "C": [], "D": []}

    # Latent draws stored for Spearman/Pearson variance attribution
    latents = {"z_cap": [], "z_rob": [], "z_align_hard": [], "z_def_lag": [], "z_race": []}

    for _ in range(n_trials):
        n1, n2, n3, n4, n5, n6, n7, n8 = (rng.gauss(0.0, 1.0) for _ in range(8))

        # Prior family shifts
        if prior_mode == "calibrated_base":
            z_cap = n1
            z_rob = 0.45 * z_cap + math.sqrt(1.0 - 0.45**2) * n2
            align_shift, def_shift, race_shift = 0.0, 0.0, 0.0
        elif prior_mode == "outside_superforecaster":
            z_cap = n1 - 0.35
            z_rob = 0.45 * z_cap + math.sqrt(1.0 - 0.45**2) * n2 - 0.30
            align_shift, def_shift, race_shift = -0.85, -0.55, -0.40
        elif prior_mode == "inside_ai_expert":
            z_cap = n1 + 0.35
            z_rob = 0.50 * z_cap + math.sqrt(1.0 - 0.50**2) * n2 + 0.20
            align_shift, def_shift, race_shift = +0.45, +0.25, +0.30
        elif prior_mode == "capability_plateau":
            z_cap = n1 - 1.15
            z_rob = 0.45 * z_cap + math.sqrt(1.0 - 0.45**2) * n2 - 0.65
            align_shift, def_shift, race_shift = -0.25, 0.0, -0.20
        elif prior_mode == "alignment_pessimist":
            z_cap = n1 + 1.10
            z_rob = 0.60 * z_cap + math.sqrt(1.0 - 0.60**2) * n2 + 0.85
            align_shift, def_shift, race_shift = +1.35, +0.85, +0.90
        else:
            raise ValueError(prior_mode)

        z_adopt = 0.30 * z_cap + math.sqrt(1.0 - 0.30**2) * n3
        z_inst = 0.50 * z_cap + math.sqrt(1.0 - 0.50**2) * n4
        z_macro = n5
        # Alignment difficulty positively correlated with capability velocity (0.35)
        z_align_hard = 0.35 * z_cap + math.sqrt(1.0 - 0.35**2) * n6 + align_shift
        # Defensive infrastructure lag (screening, formal proofs, resilience vs capability)
        z_def_lag = 0.30 * z_cap - 0.35 * z_inst + math.sqrt(1.0 - 0.30**2 - 0.35**2) * n7 + def_shift
        # Multipolar race intensity / safety-corner-cutting
        z_race = 0.40 * z_cap + math.sqrt(1.0 - 0.40**2) * n8 + race_shift

        # Exact Part II Scenario Classification (2026-2041 anchor check)
        logit_r0 = math.log(0.89 / 0.11)
        d_logit = clamp(0.32 + 0.24 * z_cap, -0.02, 0.95)
        r_open_2035 = sigmoid(logit_r0 + 9.0 * d_logit)
        rob_share_2040 = sigmoid(2.1 * (-1.30 + 0.90 * z_rob))
        adopt_10yr = clamp(0.60 + 0.16 * z_adopt - 0.07 * z_inst, 0.22, 0.94)
        inst_brake = clamp(0.56 + 0.18 * z_inst, 0.15, 0.92)

        cost_save_frac = clamp(0.38 + 0.12 * z_cap, 0.16, 0.72)
        verifiable_auto_frac = adopt_10yr * clamp(0.68 + 0.15 * z_cap, 0.30, 0.96)
        open_auto_frac = adopt_10yr * (r_open_2035 ** 20) * (1.0 - 0.65 * inst_brake)
        cum_cog_tfp_10yr = (0.100 * verifiable_auto_frac + 0.151 * open_auto_frac) * cost_save_frac * 1.45
        cum_phys_tfp_10yr = 0.42 * (rob_share_2040 * 0.55) * 0.45
        rd_spillover_10yr = 0.035 * max(0.0, (r_open_2035 - 0.985) / 0.015) * (1.0 + 2.0 * rob_share_2040)
        ann_pp = ((1.0 + cum_cog_tfp_10yr + cum_phys_tfp_10yr + rd_spillover_10yr) ** 0.10 - 1.0) * 100.0

        if ann_pp < 0.14:
            sc = "A"
        elif r_open_2035 >= 0.9965 and rob_share_2040 >= 0.22:
            sc = "D"
        elif r_open_2035 >= 0.9950 and (inst_brake >= 0.50 or rob_share_2040 < 0.22):
            sc = "C"
        else:
            sc = "B"
        scen_counts[sc] += 1

        # Extend trajectory to 2076 (50 yrs) and 2100 (74 yrs)
        r_open_2076 = sigmoid(logit_r0 + 26.0 * max(0.01, d_logit * 0.72))
        r_open_2100 = sigmoid(logit_r0 + 36.0 * max(0.01, d_logit * 0.68))
        rob_2076 = sigmoid(2.1 * (-0.15 + 0.95 * z_rob))
        rob_2100 = sigmoid(2.1 * (0.45 + 0.95 * z_rob))

        # Senior human fallback competence trough (Part II AF447 effect in 2032-2045)
        eff_cog_auto = 0.40 * verifiable_auto_frac + 0.60 * open_auto_frac
        j_ratio = clamp(0.81 - 0.26 * eff_cog_auto + 0.06 * z_macro, 0.42, 1.04)
        gamma_eff = clamp(0.91 + 0.08 * z_inst - 0.14 * eff_cog_auto, 0.65, 1.20)
        s_sen = 100.0
        for _yr in range(10):
            s_sen = 0.93 * s_sen + 7.0 * gamma_eff * j_ratio
        af447_fragility = clamp((100.0 - s_sen) / 25.0, 0.0, 1.4)

        # --- CHANNEL M1: Autonomous Loss-of-Control / Strategic Scheming (Modified Carlsmith + Physical Gate) ---
        # Gate 1: Feasibility of long-horizon strategic agency (requires open-world reliability >99.8%)
        g1_2076 = sigmoid(5.5 * (math.log(r_open_2076 / (1.0 - r_open_2076 + 1e-12)) - 6.2))
        g1_2100 = sigmoid(5.5 * (math.log(r_open_2100 / (1.0 - r_open_2100 + 1e-12)) - 6.2))
        # Gate 2: Competitive incentive to deploy high-autonomy loops despite imperfectly proved internals
        g2_deploy = sigmoid(0.75 + 0.85 * z_race - 0.45 * z_inst)
        # Gate 3: Persistent goal misalignment / scheming surviving training + mechanistic/verifier checks
        # Note: Formal verifiers catch syntax/spec bugs, NOT misspecified outer objectives or sandbagging,
        # but interpretability + multi-model adversarial monitoring reduce survival probability.
        g3_scheming = sigmoid(-1.35 + 0.95 * z_align_hard + 0.35 * z_race)
        # Gate 4: Physical-world & supply-chain bottleneck bypass (KEY PART I/II CORRECTION!)
        # Digital intelligence alone cannot sustain industrial survival without robotic actuation & fab/grid control.
        g4_phys_2076 = sigmoid(-2.20 + 2.80 * rob_2076 + 0.55 * z_def_lag)
        g4_phys_2100 = sigmoid(-1.85 + 2.80 * rob_2100 + 0.55 * z_def_lag)
        # Gate 5: Decisive irreversible disempowerment vs. warning-shot recovery (human shutoff after non-lethal failure)
        g5_no_warning_recovery = sigmoid(-0.85 + 0.70 * z_align_hard + 0.50 * z_def_lag)

        p_m1_cat_2076 = g1_2076 * g2_deploy * g3_scheming * g4_phys_2076 * g5_no_warning_recovery
        p_m1_cat_2100 = g1_2100 * g2_deploy * g3_scheming * g4_phys_2100 * g5_no_warning_recovery
        # Conditional fraction of permanent disempowerment that results in literal zero-human biological extinction:
        f_m1_ext = sigmoid(0.15 + 0.55 * z_align_hard)  # ~54% median conditional on full APS takeover
        p_m1_ext_2076 = p_m1_cat_2076 * f_m1_ext
        p_m1_ext_2100 = p_m1_cat_2100 * f_m1_ext

        # --- CHANNEL M2: AI-Accelerated Asymmetric Scale Misuse (Capability Uplift vs Physical Defense Window) ---
        # Peak vulnerability window is 2027-2048 before universal physical sanitation/screening matures.
        uplift_2076 = sigmoid(-0.60 + 0.90 * z_cap)
        def_window_fail = sigmoid(-2.65 + 0.95 * z_def_lag + 0.45 * z_race)
        p_m2_cat_2076 = uplift_2076 * def_window_fail * 0.42
        p_m2_cat_2100 = clamp(p_m2_cat_2076 * 1.18, 0.0, 0.95)  # Most window mass sits pre-2076
        # Historical & epidemiological constraint: geographical dispersion, island/bunker isolation, and immune variance
        # make >=10% catastrophe ~12x-20x likelier than 100.000% total species extinction.
        f_m2_ext = clamp(0.065 * sigmoid(-0.4 + 0.6 * z_def_lag), 0.005, 0.12)
        p_m2_ext_2076 = p_m2_cat_2076 * f_m2_ext
        p_m2_ext_2100 = p_m2_cat_2100 * f_m2_ext

        # --- CHANNEL M3: AI-Accelerated Strategic / Command-and-Control Escalation + AF447 Fragility ---
        # Incremental hazard attributable to AI decision-compression, sensor spoofing, and hollowed human fallback.
        p_m3_cat_2076 = sigmoid(-4.15 + 0.75 * z_race + 0.55 * af447_fragility + 0.45 * z_def_lag)
        p_m3_cat_2100 = clamp(1.0 - (1.0 - p_m3_cat_2076) ** 1.32, 0.0, 0.95)
        # Conditional probability that strategic exchange + winter cascade reaches literal 100% human extinction
        # (Southern hemisphere / NZ / submarine / agricultural buffer survival vs total collapse):
        f_m3_ext = clamp(0.11 * sigmoid(-0.2 + 0.5 * z_race), 0.01, 0.18)
        p_m3_ext_2076 = p_m3_cat_2076 * f_m3_ext
        p_m3_ext_2100 = p_m3_cat_2100 * f_m3_ext

        # --- CHANNEL M4: Irreversible Global Algorithmic / Robotic Lock-In (Non-Extinction Civilizational Doom) ---
        # Requires high robotics + centralized surveillance capture + institutional erosion; contributes to D_cat, ~0 to D_ext.
        p_m4_cat_2076 = sigmoid(-4.45 + 1.40 * rob_2076 + 0.75 * z_race - 0.65 * z_inst)
        p_m4_cat_2100 = sigmoid(-3.95 + 1.55 * rob_2100 + 0.75 * z_race - 0.65 * z_inst)
        p_m4_ext_2076 = p_m4_cat_2076 * 0.01
        p_m4_ext_2100 = p_m4_cat_2100 * 0.01

        # Combine AI channels via competing risks (conditional on shared latent world draw)
        p_ai_cat_76 = 1.0 - (1.0 - p_m1_cat_2076) * (1.0 - p_m2_cat_2076) * (1.0 - p_m3_cat_2076) * (1.0 - p_m4_cat_2076)
        p_ai_cat_00 = 1.0 - (1.0 - p_m1_cat_2100) * (1.0 - p_m2_cat_2100) * (1.0 - p_m3_cat_2100) * (1.0 - p_m4_cat_2100)

        p_ai_ext_76 = 1.0 - (1.0 - p_m1_ext_2076) * (1.0 - p_m2_ext_2076) * (1.0 - p_m3_ext_2076) * (1.0 - p_m4_ext_2076)
        p_ai_ext_00 = 1.0 - (1.0 - p_m1_ext_2100) * (1.0 - p_m2_ext_2100) * (1.0 - p_m3_ext_2100) * (1.0 - p_m4_ext_2100)

        # Non-AI baseline existential/catastrophic risk by 2100 (nuclear non-AI, natural/lab non-AI bio, geophysical)
        # Anchored to XPT / Ord / Sterner-Metcalf non-AI baselines (~3.2% catastrophe, ~0.35% literal extinction by 2100)
        p_non_ai_cat_00 = sigmoid(-3.45 + 0.35 * z_race)
        p_non_ai_ext_00 = p_non_ai_cat_00 * 0.105

        p_tot_cat_00 = 1.0 - (1.0 - p_ai_cat_00) * (1.0 - p_non_ai_cat_00)
        p_tot_ext_00 = 1.0 - (1.0 - p_ai_ext_00) * (1.0 - p_non_ai_ext_00)

        ai_cat_2076.append(p_ai_cat_76 * 100.0)
        ai_cat_2100.append(p_ai_cat_00 * 100.0)
        ai_ext_2076.append(p_ai_ext_76 * 100.0)
        ai_ext_2100.append(p_ai_ext_00 * 100.0)
        tot_cat_2100.append(p_tot_cat_00 * 100.0)
        tot_ext_2100.append(p_tot_ext_00 * 100.0)

        ch_cat_sums["M1_loss_of_control"] += p_m1_cat_2100 * 100.0
        ch_cat_sums["M2_acute_scale_misuse"] += p_m2_cat_2100 * 100.0
        ch_cat_sums["M3_strategic_cascade"] += p_m3_cat_2100 * 100.0
        ch_cat_sums["M4_permanent_lockin"] += p_m4_cat_2100 * 100.0

        ch_ext_sums["M1_loss_of_control"] += p_m1_ext_2100 * 100.0
        ch_ext_sums["M2_acute_scale_misuse"] += p_m2_ext_2100 * 100.0
        ch_ext_sums["M3_strategic_cascade"] += p_m3_ext_2100 * 100.0
        ch_ext_sums["M4_permanent_lockin"] += p_m4_ext_2100 * 100.0

        scen_ai_cat_2100[sc].append(p_ai_cat_00 * 100.0)
        scen_ai_ext_2100[sc].append(p_ai_ext_00 * 100.0)

        latents["z_cap"].append(z_cap)
        latents["z_rob"].append(z_rob)
        latents["z_align_hard"].append(z_align_hard)
        latents["z_def_lag"].append(z_def_lag)
        latents["z_race"].append(z_race)

    def summary_stats(arr: list[float]) -> dict:
        s = sorted(arr)
        n = len(s)
        return {
            "mean": round(statistics.mean(s), 3),
            "p10": round(s[int(0.10 * n)], 3),
            "p50": round(s[int(0.50 * n)], 3),
            "p90": round(s[int(0.90 * n)], 3),
            "p99": round(s[int(0.99 * n)], 3),
        }

    # Compute squared correlation (first-order variance share proxy) with log(ai_ext_2100)
    y_log = [math.log(max(v, 1e-9)) for v in ai_ext_2100]
    mean_y = statistics.mean(y_log)
    var_y = sum((y - mean_y) ** 2 for y in y_log)
    r2_attrib = {}
    for k, xs in latents.items():
        mx = statistics.mean(xs)
        vx = sum((x - mx) ** 2 for x in xs)
        cov = sum((x - mx) * (y - mean_y) for x, y in zip(xs, y_log))
        r2_attrib[k] = round((cov ** 2) / (vx * var_y) * 100.0, 1)

    return {
        "prior_mode": prior_mode,
        "scenario_posteriors_pct": {k: round(100.0 * v / n_trials, 2) for k, v in scen_counts.items()},
        "ai_extinction_2076_pct": summary_stats(ai_ext_2076),
        "ai_extinction_2100_pct": summary_stats(ai_ext_2100),
        "ai_catastrophe_2076_pct": summary_stats(ai_cat_2076),
        "ai_catastrophe_2100_pct": summary_stats(ai_cat_2100),
        "all_cause_extinction_2100_pct": summary_stats(tot_ext_2100),
        "all_cause_catastrophe_2100_pct": summary_stats(tot_cat_2100),
        "channel_mean_cat_2100_pct": {k: round(v / n_trials, 3) for k, v in ch_cat_sums.items()},
        "channel_mean_ext_2100_pct": {k: round(v / n_trials, 3) for k, v in ch_ext_sums.items()},
        "conditional_by_2041_scenario": {
            sc: {
                "ai_ext_2100_mean_pct": round(statistics.mean(scen_ai_ext_2100[sc]), 3) if scen_ai_ext_2100[sc] else 0.0,
                "ai_cat_2100_mean_pct": round(statistics.mean(scen_ai_cat_2100[sc]), 3) if scen_ai_cat_2100[sc] else 0.0,
            }
            for sc in ("A", "B", "C", "D")
        },
        "variance_drivers_r2_pct": r2_attrib,
    }

def main():
    modes = [
        "calibrated_base",
        "outside_superforecaster",
        "inside_ai_expert",
        "capability_plateau",
        "alignment_pessimist",
    ]
    results = {m: run_coupled_pdoom_mc(100000, m) for m in modes}

    # Self-checks verifying consistency with Part II posteriors and probability axioms
    base = results["calibrated_base"]
    assert abs(base["scenario_posteriors_pct"]["B"] - 47.4) < 1.0, f"Part II drift: {base['scenario_posteriors_pct']}"
    assert abs(base["scenario_posteriors_pct"]["D"] - 13.7) < 1.0, f"Part II drift: {base['scenario_posteriors_pct']}"
    for m, res in results.items():
        assert 0.0 < res["ai_extinction_2100_pct"]["mean"] < res["ai_catastrophe_2100_pct"]["mean"] < 100.0
        assert res["ai_extinction_2076_pct"]["mean"] < res["ai_extinction_2100_pct"]["mean"]

    # Second-order Bayesian mixture across the 5 epistemic prior families
    # Weights: 0.45 calibrated_base (our empirical Part I/II synthesis), 0.20 outside_superforecaster,
    # 0.15 inside_ai_expert, 0.10 capability_plateau, 0.10 alignment_pessimist
    weights = {
        "calibrated_base": 0.45,
        "outside_superforecaster": 0.20,
        "inside_ai_expert": 0.15,
        "capability_plateau": 0.10,
        "alignment_pessimist": 0.10,
    }
    meta = {
        "meta_ai_ext_2076_mean_pct": round(sum(weights[m] * results[m]["ai_extinction_2076_pct"]["mean"] for m in modes), 3),
        "meta_ai_ext_2100_mean_pct": round(sum(weights[m] * results[m]["ai_extinction_2100_pct"]["mean"] for m in modes), 3),
        "meta_ai_cat_2076_mean_pct": round(sum(weights[m] * results[m]["ai_catastrophe_2076_pct"]["mean"] for m in modes), 3),
        "meta_ai_cat_2100_mean_pct": round(sum(weights[m] * results[m]["ai_catastrophe_2100_pct"]["mean"] for m in modes), 3),
        "meta_all_ext_2100_mean_pct": round(sum(weights[m] * results[m]["all_cause_extinction_2100_pct"]["mean"] for m in modes), 3),
        "meta_all_cat_2100_mean_pct": round(sum(weights[m] * results[m]["all_cause_catastrophe_2100_pct"]["mean"] for m in modes), 3),
        "credal_ai_ext_2100_range_pct": [
            min(results[m]["ai_extinction_2100_pct"]["mean"] for m in modes),
            max(results[m]["ai_extinction_2100_pct"]["mean"] for m in modes),
        ],
        "credal_ai_cat_2100_range_pct": [
            min(results[m]["ai_catastrophe_2100_pct"]["mean"] for m in modes),
            max(results[m]["ai_catastrophe_2100_pct"]["mean"] for m in modes),
        ],
    }

    payload = {"priors": results, "meta_mixture": meta}
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True); OUT_JSON.write_text(json.dumps(payload, indent=2) + chr(10), encoding="utf-8", newline="\n")

    print("=== 1. PRIOR FAMILY SWEEP (100,000 TRIALS EACH, COUPLED TO PART I/II BOUNDS) ===")
    for m in modes:
        r = results[m]
        e76 = r["ai_extinction_2076_pct"]["mean"]
        e00 = r["ai_extinction_2100_pct"]["mean"]
        e00_med = r["ai_extinction_2100_pct"]["p50"]
        c76 = r["ai_catastrophe_2076_pct"]["mean"]
        c00 = r["ai_catastrophe_2100_pct"]["mean"]
        print(f"{m:24s} | AI Ext 2076={e76:5.2f}% | AI Ext 2100={e00:5.2f}% (med {e00_med:4.2f}%) | AI Cat 2076={c76:5.2f}% | AI Cat 2100={c00:5.2f}%")

    print("\n=== 2. CALIBRATED BASE CHANNEL & SCENARIO DECOMPOSITION (BY 2100) ===")
    print("Channel Mean AI Extinction (%):", base["channel_mean_ext_2100_pct"])
    print("Channel Mean AI Catastrophe (%):", base["channel_mean_cat_2100_pct"])
    print("Conditional on 2041 Scenario:", base["conditional_by_2041_scenario"])
    print("Log-Risk Variance Drivers (R^2 %):", base["variance_drivers_r2_pct"])

    print("\n=== 3. META-BAYESIAN EXPECTATION & CREDAL INTERVALS ===")
    print(json.dumps(meta, indent=2))

if __name__ == "__main__":
    main()
