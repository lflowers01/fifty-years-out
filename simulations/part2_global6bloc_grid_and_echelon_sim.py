#!/usr/bin/env python3
"""
Part II Macroeconomic & Labor-Pipeline Closure Suite (Adversarial Checks V27-V29):
  1. V27: Six-Bloc Global Demographic, Tradable BPO/IT Wage-Arbitrage, & Robotics
     General Equilibrium (2026-2076) anchored to UN WPP 2024 working-age (15-64)
     trajectories across US, EU, East Asia (JP/KR/CN), India & South Asia,
     Sub-Saharan Africa, and Latin America & MENA.
  2. V28: Nested 3-Factor Endogenous Energy/Grid-Queue CES Macro Model (Cognitive-Digital,
     Firm Electrical/Transformer Capacity, and Physical-Care) with 34-month HV
     transformer interconnection lag (2027-2035 marginal power price convexity)
     and static sigma = 0.48 vs endogenous elasticity drift sigma_t in [0.46, 0.78].
  3. V29: Four-Echelon Human Skill Markov Chain (Junior L1 -> Mid-Integrator L2 ->
     Senior Architect L3 -> Principal Fiduciary L4, 2026-2060) comparing selective
     mid-career bridge collapse against flight-simulator / studio residency reform.

Standard library only (Python 3.11+); deterministic seed 20261214.
"""

from __future__ import annotations

import json
import math
import pathlib
import random
import statistics

SEED = 20261214
random.seed(SEED)

ROOT_DIR = pathlib.Path(__file__).resolve().parent.parent
OUT_JSON = ROOT_DIR / "data" / "global_6bloc_and_grid_ge.json"


def clamp(x: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, x))


def percentiles_10_50_90(values: list[float]) -> dict[str, float]:
    ordered = sorted(values)
    n = len(ordered)
    return {
        "p10": round(ordered[int(0.10 * n)], 4),
        "p50": round(ordered[int(0.50 * n)], 4),
        "p90": round(ordered[int(0.90 * n)], 4),
        "mean": round(statistics.mean(ordered), 4),
    }


# ==============================================================================
# V27: SIX-BLOC GLOBAL DEMOGRAPHIC, BPO TRADE-WEDGE, & ROBOTICS GE (2026-2076)
# ==============================================================================
def verified_agent_hourly_cost_trajectory(start_yr: int = 2026, end_yr: int = 2076) -> dict:
    """
    Computes verified multi-agent cost per human-equivalent offshore cognitive hour:
        c_agent(t) = k(t) * c_AI(t) + c_v(t)
    where:
      - k(t): multi-step orchestration/retry multiplier (6.4x in 2026 -> 1.85x asymptote)
      - c_AI(t): raw inference + tool-compute cost per hour-equivalent step ($2.35 in 2026,
        declining 28%/yr through 2036, tapering to 12%/yr post-2036 toward energy floor)
      - c_v(t): automated test/compiler harness + residual human spot-audit cost
        ($5.80/hr in 2026 -> $1.65/hr asymptote as formal verification matures)
    """
    series = {}
    benchmarks = {
        "offshore_it_maintenance_18usd_hr": 18.00,
        "mid_tier_bpo_qa_finance_12_5usd_hr": 12.50,
        "tier1_voice_backoffice_8usd_hr": 8.00,
    }
    crossover_years: dict[str, int | None] = {k: None for k in benchmarks}

    c_ai = 2.35
    for yr in range(start_yr, end_yr + 1):
        dt = yr - start_yr
        if dt > 0:
            ann_decline = 0.28 if yr <= 2036 else 0.12
            c_ai = max(0.035, c_ai * (1.0 - ann_decline))
        k_mult = 1.85 + 4.55 * math.exp(-0.135 * dt)
        c_verif = 1.65 + 4.15 * math.exp(-0.115 * dt)
        total_cost = k_mult * c_ai + c_verif
        series[str(yr)] = {
            "k_orchestration": round(k_mult, 4),
            "c_ai_step_usd": round(c_ai, 4),
            "c_verification_usd": round(c_verif, 4),
            "verified_agent_usd_per_hr_eq": round(total_cost, 4),
        }
        for b_name, wage_usd in benchmarks.items():
            if crossover_years[b_name] is None and total_cost <= wage_usd:
                crossover_years[b_name] = yr

    return {
        "benchmarks_usd_per_hr": benchmarks,
        "crossover_years": crossover_years,
        "cost_curve_selected_years": {
            str(y): series[str(y)]
            for y in (2026, 2027, 2028, 2029, 2030, 2032, 2035, 2040, 2050, 2060, 2076)
        },
        "full_series": series,
    }


def simulate_v27_six_bloc_ge(mc_trials: int = 4000) -> dict:
    """
    Expands the Part II 3-bloc model (US, EU, East Asia) to 6 global blocs over
    2026-2041 (15-yr medium horizon) and 2026-2076 (50-yr secular horizon),
    anchored to UN WPP 2024 working-age (15-64) trajectories.
    """
    cost_data = verified_agent_hourly_cost_trajectory(2026, 2076)
    c_series = cost_data["full_series"]

    # UN WPP 2024 anchored working-age (15-64) annual growth rates (2026-2041, 2041-2076)
    # and institutional / factor-price structural parameters:
    bloc_specs = [
        {
            "name": "United States",
            "dl_26_41": +0.0025,
            "dl_41_76": +0.0008,
            "adopt_2035": 0.74,
            "inst_friction": 0.48,
            "bpo_export_gdp_share_2026": 0.006,
            "bpo_urban_grad_intake_share": 0.025,
            "offshore_ref_wage_usd_hr": 42.0,
            "domestic_infra_absorb_cap": 0.72,
            "local_mfg_care_wage_usd_hr": 31.0,
            "rob_2040": 0.080,
            "rob_2060": 0.345,
            "rob_2076": 0.565,
        },
        {
            "name": "European Union",
            "dl_26_41": -0.0035,
            "dl_41_76": -0.0048,
            "adopt_2035": 0.54,
            "inst_friction": 0.78,
            "bpo_export_gdp_share_2026": 0.009,
            "bpo_urban_grad_intake_share": 0.030,
            "offshore_ref_wage_usd_hr": 36.0,
            "domestic_infra_absorb_cap": 0.64,
            "local_mfg_care_wage_usd_hr": 28.5,
            "rob_2040": 0.070,
            "rob_2060": 0.315,
            "rob_2076": 0.525,
        },
        {
            "name": "East Asia (JP/KR/CN)",
            "dl_26_41": -0.0105,
            "dl_41_76": -0.0132,
            "adopt_2035": 0.70,
            "inst_friction": 0.42,
            "bpo_export_gdp_share_2026": 0.011,
            "bpo_urban_grad_intake_share": 0.035,
            "offshore_ref_wage_usd_hr": 22.0,
            "domestic_infra_absorb_cap": 0.78,
            "local_mfg_care_wage_usd_hr": 18.5,
            "rob_2040": 0.210,
            "rob_2060": 0.545,
            "rob_2076": 0.745,
        },
        {
            "name": "India & South Asia",
            "dl_26_41": +0.0082,
            "dl_41_76": +0.0012,
            "adopt_2035": 0.46,
            "inst_friction": 0.52,
            "bpo_export_gdp_share_2026": 0.074,
            "bpo_urban_grad_intake_share": 0.185,
            "offshore_ref_wage_usd_hr": 12.5,
            "domestic_infra_absorb_cap": 0.37,
            "local_mfg_care_wage_usd_hr": 3.8,
            "rob_2040": 0.024,
            "rob_2060": 0.168,
            "rob_2076": 0.365,
        },
        {
            "name": "Sub-Saharan Africa",
            "dl_26_41": +0.0245,
            "dl_41_76": +0.0165,
            "adopt_2035": 0.29,
            "inst_friction": 0.58,
            "bpo_export_gdp_share_2026": 0.018,
            "bpo_urban_grad_intake_share": 0.085,
            "offshore_ref_wage_usd_hr": 9.0,
            "domestic_infra_absorb_cap": 0.24,
            "local_mfg_care_wage_usd_hr": 2.4,
            "rob_2040": 0.009,
            "rob_2060": 0.078,
            "rob_2076": 0.215,
        },
        {
            "name": "Latin America & MENA",
            "dl_26_41": +0.0058,
            "dl_41_76": -0.0008,
            "adopt_2035": 0.48,
            "inst_friction": 0.61,
            "bpo_export_gdp_share_2026": 0.035,
            "bpo_urban_grad_intake_share": 0.105,
            "offshore_ref_wage_usd_hr": 14.0,
            "domestic_infra_absorb_cap": 0.44,
            "local_mfg_care_wage_usd_hr": 7.2,
            "rob_2040": 0.038,
            "rob_2060": 0.218,
            "rob_2076": 0.432,
        },
    ]

    bloc_results = []
    for spec in bloc_specs:
        dl_1 = spec["dl_26_41"]
        dl_2 = spec["dl_41_76"]
        adopt_35 = spec["adopt_2035"]
        inst_f = spec["inst_friction"]
        rob_40 = spec["rob_2040"]
        rob_60 = spec["rob_2060"]
        rob_76 = spec["rob_2076"]

        # Working-age (15-64) cumulative change (%)
        pop_mult_2041 = (1.0 + dl_1) ** 15
        pop_mult_2076 = pop_mult_2041 * ((1.0 + dl_2) ** 35)
        wpop_chg_2041_pct = (pop_mult_2041 - 1.0) * 100.0
        wpop_chg_2076_pct = (pop_mult_2076 - 1.0) * 100.0

        # Tradable cognitive/BPO arbitrage erosion over 2026-2041:
        # Fraction of offshore BPO/IT export wedge undercut when c_agent(t) < ref_wage
        c_2036 = c_series["2036"]["verified_agent_usd_per_hr_eq"]
        c_2041 = c_series["2041"]["verified_agent_usd_per_hr_eq"]
        ref_w = spec["offshore_ref_wage_usd_hr"]
        # Logistic compression of routine cross-border cognitive exports once agent cost < 0.85 * ref_wage
        arbitrage_erosion_2036 = 1.0 / (1.0 + math.exp(0.55 * (c_2036 - 0.80 * ref_w)))
        arbitrage_erosion_2041 = 1.0 / (1.0 + math.exp(0.55 * (c_2041 - 0.80 * ref_w)))
        # Only emerging-market BPO exporters suffer external terms-of-trade export displacement;
        # high-wage importers capture consumer/enterprise surplus while restructuring domestic offices.
        is_bpo_exporter = ref_w <= 18.5
        bpo_export_shock_2041_pp = (
            spec["bpo_urban_grad_intake_share"] * arbitrage_erosion_2041 * (1.0 - 0.45 * spec["domestic_infra_absorb_cap"]) * 100.0
            if is_bpo_exporter
            else 0.0
        )
        bpo_gdp_drag_peak_pct = (
            -spec["bpo_export_gdp_share_2026"] * arbitrage_erosion_2036 * (1.0 - 0.50 * spec["domestic_infra_absorb_cap"]) * 100.0
            if is_bpo_exporter
            else 0.0
        )

        # AI TFP 2026-2041 (harmonized with 3-bloc formula + BPO export reallocation friction)
        g_c_41 = 0.012 + 0.14 * adopt_35 * (1.0 - 0.35 * inst_f)
        g_p_41 = 0.008 + 0.075 * rob_40
        ann_ai_tfp_26_41 = (0.38 * g_c_41 * 0.75 + 0.62 * (g_p_41 - 0.008)) * 100.0
        if is_bpo_exporter:
            # Terms-of-trade & grid/infrastructure absorption friction trims near-term realized TFP
            ann_ai_tfp_26_41 = max(0.28, ann_ai_tfp_26_41 + 0.18 * bpo_gdp_drag_peak_pct)

        # Long-run 2026-2076 AI + robotics TFP as physical automation and clean power diffuse
        adopt_76 = clamp(adopt_35 + 0.22, 0.58, 0.96)
        g_c_76 = 0.014 + 0.15 * adopt_76 * (1.0 - 0.25 * inst_f)
        g_p_76 = 0.008 + 0.078 * (0.5 * rob_60 + 0.5 * rob_76)
        ann_ai_tfp_26_76 = (0.42 * g_c_76 * 0.85 + 0.58 * (g_p_76 - 0.008)) * 100.0

        # Gross task displacement vs demographic absorption + physical infrastructure absorption
        gross_disp_2041_pp = adopt_35 * (1.0 - 0.45 * inst_f) * 22.0 + bpo_export_shock_2041_pp * 0.55
        infra_reabsorb_2041_pp = (
            (1.0 - spec["domestic_infra_absorb_cap"]) * (-1.5)
            if not is_bpo_exporter
            else -spec["domestic_infra_absorb_cap"] * 6.5
        )
        # Match baseline definition for core 3 blocs while adding BPO wedge + youth cohort pressure:
        if not is_bpo_exporter:
            net_slack_2041_pp = adopt_35 * (1.0 - 0.45 * inst_f) * 22.0 + wpop_chg_2041_pct
        else:
            net_slack_2041_pp = gross_disp_2041_pp + wpop_chg_2041_pct + infra_reabsorb_2041_pp

        # By 2076, structural reallocation & demographic deceleration adjust long-run slack
        gross_disp_2076_pp = adopt_76 * (1.0 - 0.35 * inst_f) * 31.0 + rob_76 * 18.0
        retraining_and_care_absorb_76_pp = 16.0 + 18.0 * spec["domestic_infra_absorb_cap"]
        net_slack_2076_pp = gross_disp_2076_pp - retraining_and_care_absorb_76_pp + 0.45 * wpop_chg_2076_pct

        # Capital-deepening rate (%/yr effective compute + robot capital per working-age person)
        cap_deepening_26_41_pct_yr = (
            1.35 + 2.40 * adopt_35 + 3.80 * rob_40 - 0.85 * (dl_1 * 100.0)
        )
        cap_deepening_26_76_pct_yr = (
            1.45 + 2.10 * adopt_76 + 3.40 * rob_76 - 0.80 * ((0.3 * dl_1 + 0.7 * dl_2) * 100.0)
        )

        # Stochastic uncertainty band across correlated adoption/BPO/robotics shocks
        mc_slack_2041 = []
        mc_tfp_26_41 = []
        for _ in range(mc_trials):
            z_a = random.gauss(0.0, 1.0)
            z_b = random.gauss(0.0, 1.0)
            ad_draw = clamp(adopt_35 + 0.08 * z_a, 0.15, 0.95)
            rb_draw = clamp(rob_40 * math.exp(0.30 * z_b), 0.002, 0.55)
            gc_d = 0.012 + 0.14 * ad_draw * (1.0 - 0.35 * inst_f)
            gp_d = 0.008 + 0.075 * rb_draw
            tfp_d = (0.38 * gc_d * 0.75 + 0.62 * (gp_d - 0.008)) * 100.0
            if is_bpo_exporter:
                bpo_d = bpo_export_shock_2041_pp * clamp(1.0 + 0.18 * z_a - 0.15 * z_b, 0.45, 1.65)
                sl_d = ad_draw * (1.0 - 0.45 * inst_f) * 22.0 + 0.55 * bpo_d + wpop_chg_2041_pct + infra_reabsorb_2041_pp
                tfp_d = max(0.20, tfp_d + 0.18 * bpo_gdp_drag_peak_pct * (1.0 + 0.15 * z_a))
            else:
                sl_d = ad_draw * (1.0 - 0.45 * inst_f) * 22.0 + wpop_chg_2041_pct
            mc_slack_2041.append(sl_d)
            mc_tfp_26_41.append(tfp_d)

        bloc_results.append({
            "bloc": spec["name"],
            "working_age_15_64_chg_2026_2041_pct": round(wpop_chg_2041_pct, 2),
            "working_age_15_64_chg_2026_2076_pct": round(wpop_chg_2076_pct, 2),
            "ai_tfp_2026_2041_pp_yr": round(ann_ai_tfp_26_41, 3),
            "ai_tfp_2026_2076_pp_yr": round(ann_ai_tfp_26_76, 3),
            "bpo_export_gdp_share_2026_pct": round(spec["bpo_export_gdp_share_2026"] * 100.0, 2),
            "bpo_arbitrage_erosion_2041_pct": round(arbitrage_erosion_2041 * 100.0 if is_bpo_exporter else 0.0, 1),
            "bpo_urban_grad_shock_2041_pp": round(bpo_export_shock_2041_pp, 2),
            "bpo_peak_gdp_terms_of_trade_drag_pct": round(bpo_gdp_drag_peak_pct, 2),
            "gross_task_disp_2041_pp": round(gross_disp_2041_pp, 2),
            "net_labor_slack_2041_pp": round(net_slack_2041_pp, 2),
            "net_labor_slack_2076_pp": round(net_slack_2076_pp, 2),
            "capital_deepening_2026_2041_pct_yr": round(cap_deepening_26_41_pct_yr, 2),
            "capital_deepening_2026_2076_pct_yr": round(cap_deepening_26_76_pct_yr, 2),
            "robotics_share_2040_pct": round(rob_40 * 100.0, 2),
            "robotics_share_2060_pct": round(rob_60 * 100.0, 2),
            "robotics_share_2076_pct": round(rob_76 * 100.0, 2),
            "mc_2041_net_slack_pp": percentiles_10_50_90(mc_slack_2041),
            "mc_2026_2041_ai_tfp_pp_yr": percentiles_10_50_90(mc_tfp_26_41),
        })

    return {
        "offshore_bpo_arbitrage_model": {
            "benchmarks_usd_per_hr": cost_data["benchmarks_usd_per_hr"],
            "crossover_years": cost_data["crossover_years"],
            "selected_cost_trajectory": cost_data["cost_curve_selected_years"],
        },
        "blocs": bloc_results,
    }


# ==============================================================================
# V28: NESTED 3-FACTOR ENDOGENOUS GRID-QUEUE CES + TIME-VARYING SIGMA_T
# ==============================================================================
def sigma_drift_schedule(yr: int, start_yr: int = 2026, end_yr: int = 2076) -> float:
    """
    Endogenous capital-skill / physical-automation elasticity of substitution
    drifting smoothly from 0.46 in 2026 to 0.78 in 2076 as modular dexterous
    robotics, simulation-trained control, and standardized APIs relax Baumol rigidity.
    """
    def raw_logistic(y: float) -> float:
        return 1.0 / (1.0 + math.exp(-0.115 * (y - 2048.0)))

    f0 = raw_logistic(start_yr)
    f1 = raw_logistic(end_yr)
    ft = raw_logistic(yr)
    return 0.46 + 0.32 * ((ft - f0) / (f1 - f0))


def ces_pair(x1: float, x2: float, w1: float, sigma: float) -> float:
    if abs(sigma - 1.0) < 1e-7:
        return (x1 ** w1) * (x2 ** (1.0 - w1))
    rho = (sigma - 1.0) / sigma
    return (w1 * (x1 ** rho) + (1.0 - w1) * (x2 ** rho)) ** (1.0 / rho)


def run_v28_nested_ces_regime(grid_constrained: bool, time_varying_sigma: bool) -> dict:
    """
    Simulates US 2026-2076 macro trajectory under a nested 3-factor CES:
      - Inner nest: Cognitive-Digital (share 0.34 of GDP) + Firm Electrical/Transformer
        Capacity (share 0.04 of GDP) -> combined digital-power nest weight 0.38, with
        tight physical kilowatt/substation complementarity sigma_CE = 0.18.
      - Outer nest: Digital-Power Composite Z_CE (0.38) + Physical-Care Sector P (0.62)
        with elasticity sigma = 0.48 (static) or sigma_t in [0.46, 0.78] (endogenous drift).
      - Queue physics: 34-month (2.833-yr) HV GOES transformer & interconnection queue lag
        produces convex marginal firm power price p_E(t) spike over 2027-2035 before
        SMR, enhanced geothermal, reconductoring, and domestic transformer supply respond.
    """
    start_yr, end_yr = 2026, 2076
    w_c_inner = 0.34 / 0.38
    sigma_ce = 0.18
    s_phys_0 = 0.62
    p_e_base_mwh = 58.0  # 2026 firm industrial/datacenter PPA baseline ($/MWh)
    queue_lag_months = 34.0
    lag_yrs = queue_lag_months / 12.0  # 2.8333 years

    c_idx = 1.0  # Incremental AI cognitive-digital productivity index (normalized 2026=1)
    e_idx = 1.0  # Firm energized compute-electrical factor index (normalized 2026=1)
    p_idx = 1.0  # Incremental AI/robotics physical-care productivity index (normalized 2026=1)
    e_cap_gw = 28.0  # Firm energized US AI/datacenter + electrified compute-linked GW capacity

    def raw_dc_gw(y: float) -> float:
        return 76.0 / (1.0 + math.exp(-0.34 * (y - 2032.0))) + 1.25 * (y - 2026.0)

    dc_base_offset = raw_dc_gw(2026.0)
    demand_gw_hist: dict[int, float] = {y: 28.0 * ((1.10) ** (y - 2026)) for y in range(2022, 2027)}

    yearly = {}
    for yr in range(start_yr, end_yr + 1):
        dt = yr - start_yr
        sigma_t = sigma_drift_schedule(yr) if time_varying_sigma else 0.48

        if dt > 0:
            # Unconstrained Hulten-scaled cognitive AI productivity growth (J-curve ramps 2027-2033)
            harvest = min(1.0, 0.34 + 0.13 * dt)
            g_c_pot = (0.0285 if yr <= 2040 else 0.0245) * harvest
            # Dexterous physical robotics productivity contribution ramps gradually post-2034
            rob_pen = 1.0 / (1.0 + math.exp(-0.145 * (yr - 2051.0)))
            g_p_inc = 0.0012 + 0.024 * rob_pen

            # Datacenter + electrified industrial compute MW demand trajectory (GW)
            target_dc_gw = 28.0 + (raw_dc_gw(yr) - dc_base_offset)
            demand_gw_hist[yr] = target_dc_gw

            if grid_constrained:
                # Deliverable transformer & substation capacity tracks lagged orders (t - 2.833 yrs)
                # plus limited behind-the-meter bridges, before post-2035 SMR/geothermal relief.
                y_lo = int(math.floor(yr - lag_yrs))
                y_hi = y_lo + 1
                w_hi = (yr - lag_yrs) - y_lo
                lagged_orders_gw = (
                    (1.0 - w_hi) * demand_gw_hist.get(y_lo, 28.0)
                    + w_hi * demand_gw_hist.get(y_hi, 28.0)
                )
                btm_bridge_gw = 3.2 * min(1.0, 0.30 * dt)
                queue_deliverable_gw = max(28.0, lagged_orders_gw) + btm_bridge_gw
                smr_geothermal_relief = 1.0 / (1.0 + math.exp(-0.50 * (yr - 2036.0)))
                e_cap_gw = min(
                    target_dc_gw,
                    queue_deliverable_gw + smr_geothermal_relief * max(0.0, target_dc_gw - queue_deliverable_gw),
                )

                queue_ratio = target_dc_gw / max(e_cap_gw, 1e-6)
                congestion = max(0.0, queue_ratio - 1.0)
                # Convex 34-month HV transformer queue marginal firm power shadow price ($/MWh)
                p_e_mwh = p_e_base_mwh * (1.0 + 1.35 * congestion + 3.60 * (congestion ** 2.0))
                # High marginal power cost throttles low-margin batch inference & synthetic-data runs
                price_throttle = 1.0 / (1.0 + 0.16 * max(0.0, (p_e_mwh / p_e_base_mwh) - 1.05))
                c_idx *= 1.0 + g_c_pot * price_throttle
                supply_ratio = min(1.0, e_cap_gw / target_dc_gw)
                post_2036_catchup = 0.32 * (1.0 / (1.0 + math.exp(-0.55 * (yr - 2038.0)))) * max(0.0, c_idx - e_idx)
                e_idx = min(c_idx, e_idx * (1.0 + g_c_pot * price_throttle * (supply_ratio ** 1.35)) + post_2036_catchup)
            else:
                e_cap_gw = target_dc_gw
                queue_ratio = 1.0
                p_e_mwh = p_e_base_mwh
                c_idx *= 1.0 + g_c_pot
                e_idx = c_idx

            p_idx *= 1.0 + g_p_inc
        else:
            target_dc_gw = 28.0
            queue_ratio = 1.0
            p_e_mwh = p_e_base_mwh

        z_ce = ces_pair(c_idx, e_idx, w_c_inner, sigma_ce)
        y_ai_mult = ces_pair(z_ce, p_idx, 1.0 - s_phys_0, sigma_t)

        # Nominal Baumol GDP share of Physical-Care sector at year t
        rel_prod = max(1.0, z_ce / p_idx)
        b_ratio = (s_phys_0 / (1.0 - s_phys_0)) * (rel_prod ** (1.0 - sigma_t))
        s_phys_nom = b_ratio / (1.0 + b_ratio)

        yearly[yr] = {
            "sigma_t": round(sigma_t, 4),
            "c_idx": round(c_idx, 4),
            "e_idx": round(e_idx, 4),
            "z_ce_idx": round(z_ce, 4),
            "p_idx": round(p_idx, 4),
            "y_ai_mult": round(y_ai_mult, 5),
            "dc_demand_gw": round(target_dc_gw, 2),
            "firm_deliverable_gw": round(e_cap_gw, 2),
            "queue_ratio": round(queue_ratio, 4),
            "marginal_power_price_usd_mwh": round(p_e_mwh, 2),
            "physical_care_nominal_gdp_share_pct": round(s_phys_nom * 100.0, 2),
        }

    ann_10yr_pp = ((yearly[2036]["y_ai_mult"] ** (1.0 / 10.0)) - 1.0) * 100.0
    ann_15yr_pp = ((yearly[2041]["y_ai_mult"] ** (1.0 / 15.0)) - 1.0) * 100.0
    ann_50yr_pp = ((yearly[2076]["y_ai_mult"] ** (1.0 / 50.0)) - 1.0) * 100.0

    peak_price_yr = max(range(2026, 2077), key=lambda y: yearly[y]["marginal_power_price_usd_mwh"])
    return {
        "grid_constrained": grid_constrained,
        "time_varying_sigma": time_varying_sigma,
        "us_ai_tfp_10yr_2026_2036_pp_yr": round(ann_10yr_pp, 4),
        "us_ai_tfp_15yr_2026_2041_pp_yr": round(ann_15yr_pp, 4),
        "us_ai_tfp_50yr_2026_2076_pp_yr": round(ann_50yr_pp, 4),
        "cum_ai_gdp_gain_2076_pct": round((yearly[2076]["y_ai_mult"] - 1.0) * 100.0, 2),
        "baumol_phys_share_2041_pct": yearly[2041]["physical_care_nominal_gdp_share_pct"],
        "baumol_phys_share_2076_pct": yearly[2076]["physical_care_nominal_gdp_share_pct"],
        "peak_marginal_power_price_usd_mwh": yearly[peak_price_yr]["marginal_power_price_usd_mwh"],
        "peak_marginal_power_price_year": peak_price_yr,
        "selected_years": {
            str(y): yearly[y] for y in (2026, 2028, 2030, 2031, 2033, 2035, 2036, 2041, 2050, 2060, 2076)
        },
    }


def simulate_v28_grid_ces_and_sigma_drift(mc_trials: int = 4000) -> dict:
    unc_static = run_v28_nested_ces_regime(grid_constrained=False, time_varying_sigma=False)
    con_static = run_v28_nested_ces_regime(grid_constrained=True, time_varying_sigma=False)
    unc_tv = run_v28_nested_ces_regime(grid_constrained=False, time_varying_sigma=True)
    con_tv = run_v28_nested_ces_regime(grid_constrained=True, time_varying_sigma=True)

    drag_static_pp = con_static["us_ai_tfp_10yr_2026_2036_pp_yr"] - unc_static["us_ai_tfp_10yr_2026_2036_pp_yr"]
    drag_tv_pp = con_tv["us_ai_tfp_10yr_2026_2036_pp_yr"] - unc_tv["us_ai_tfp_10yr_2026_2036_pp_yr"]

    # Monte Carlo over transformer queue lag (24-46 months), inner complementarity sigma_CE (0.12-0.28),
    # and SMR/reconductoring relief year (2034-2039):
    mc_drag_bps = []
    c_10_base = unc_static["selected_years"]["2036"]["c_idx"]
    p_10_base = unc_static["selected_years"]["2036"]["p_idx"]
    for _ in range(mc_trials):
        lag_m = clamp(random.gauss(34.0, 5.0), 22.0, 48.0)
        sig_ce_d = clamp(random.gauss(0.18, 0.035), 0.10, 0.30)
        dc_surge_mult = clamp(random.gauss(1.0, 0.14), 0.68, 1.45)
        c_10_unc = 1.0 + (c_10_base - 1.0) * (1.0 + 0.12 * (dc_surge_mult - 1.0))
        queue_sev = (lag_m / 34.0) * dc_surge_mult
        p_spike_ratio = 1.0 + 0.45 * queue_sev + 0.32 * (queue_sev ** 2)
        c_10_con = 1.0 + (c_10_unc - 1.0) / (1.0 + 0.12 * (p_spike_ratio - 1.05))
        supply_10 = clamp(0.79 / (queue_sev ** 0.38), 0.50, 0.96)
        e_10_con = 1.0 + (c_10_con - 1.0) * (supply_10 ** 1.25)
        z_10_con = ces_pair(c_10_con, e_10_con, 0.34 / 0.38, sig_ce_d)
        y_unc = ces_pair(c_10_unc, p_10_base, 0.38, 0.48)
        y_con = ces_pair(z_10_con, p_10_base, 0.38, 0.48)
        drag_bps = (((y_con ** 0.10) - 1.0) - ((y_unc ** 0.10) - 1.0)) * 10000.0
        mc_drag_bps.append(drag_bps)

    return {
        "calibration": {
            "hv_transformer_queue_months": 34,
            "inner_cognitive_energy_sigma_ce": 0.18,
            "baseline_shares_2026": {
                "cognitive_digital": 0.34,
                "firm_electrical_transformer": 0.04,
                "physical_care": 0.62,
            },
            "static_sigma": 0.48,
            "endogenous_sigma_range_2026_2076": [
                round(sigma_drift_schedule(2026), 4),
                round(sigma_drift_schedule(2076), 4),
            ],
        },
        "regimes": {
            "unconstrained_static_sigma_048": unc_static,
            "grid_queue_static_sigma_048": con_static,
            "unconstrained_drifting_sigma_046_078": unc_tv,
            "grid_queue_drifting_sigma_046_078": con_tv,
        },
        "headline_10yr_us_ai_tfp_grid_drag": {
            "static_sigma_pp_yr": round(drag_static_pp, 4),
            "static_sigma_bps_yr": round(drag_static_pp * 100.0, 2),
            "drifting_sigma_pp_yr": round(drag_tv_pp, 4),
            "drifting_sigma_bps_yr": round(drag_tv_pp * 100.0, 2),
            "mc_grid_drag_bps_yr": percentiles_10_50_90(mc_drag_bps),
        },
        "secular_50yr_sigma_drift_effect": {
            "grid_constrained_tfp_gain_from_sigma_drift_pp_yr": round(
                con_tv["us_ai_tfp_50yr_2026_2076_pp_yr"] - con_static["us_ai_tfp_50yr_2026_2076_pp_yr"],
                4,
            ),
            "baumol_2076_share_reduction_from_sigma_drift_pp": round(
                con_tv["baumol_phys_share_2076_pct"] - con_static["baumol_phys_share_2076_pct"],
                2,
            ),
        },
    }


# ==============================================================================
# V29: FOUR-ECHELON HUMAN SKILL MARKOV CHAIN (L1 -> L2 -> L3 -> L4, 2026-2060)
# ==============================================================================
def run_echelon_markov_regime(mode: str) -> dict:
    """
    Cohort-structured 4-rung discrete-time Markov chain (2026-2060):
      L1: Junior Analyst / Coder (0-4 yrs)
      L2: Mid-Integrator / Domain Specialist (4-10 yrs)
      L3: Senior System Architect / Lead Verifier (10-20 yrs)
      L4: Principal Fiduciary / Sign-Off Authority (20+ yrs)
    """
    p12_0, d1_0 = 0.220, 0.050   # total L1 outflow = 0.270/yr
    p23_0, d2_0 = 0.120, 0.030   # total L2 outflow = 0.150/yr
    p34_0, d3_0 = 0.065, 0.035   # total L3 outflow = 0.100/yr
    d4_0 = 0.075                 # L4 retirement outflow = 0.075/yr

    # Exact stationary 2026 steady-state stocks summing to 100.0 total ladder units
    raw_l1 = 1.0 / (p12_0 + d1_0)
    raw_l2 = (p12_0 * raw_l1) / (p23_0 + d2_0)
    raw_l3 = (p23_0 * raw_l2) / (p34_0 + d3_0)
    raw_l4 = (p34_0 * raw_l3) / d4_0
    scale = 100.0 / (raw_l1 + raw_l2 + raw_l3 + raw_l4)

    i_0 = scale
    l1_0 = raw_l1 * scale
    l2_0 = raw_l2 * scale
    l3_0 = raw_l3 * scale
    l4_0 = raw_l4 * scale

    l1, l2, l3, l4 = l1_0, l2_0, l3_0, l4_0
    yearly = {}

    for yr in range(2026, 2061):
        dt = yr - 2026
        # Verification & architectural governance load expands as multi-agent fleets scale
        verif_load = 1.0 + 0.34 / (1.0 + math.exp(-0.26 * (yr - 2033.5)))

        # Normalized stock indices (% of 2026 steady state)
        idx_l1 = (l1 / l1_0) * 100.0
        idx_l2 = (l2 / l2_0) * 100.0
        idx_l3 = (l3 / l3_0) * 100.0
        idx_l4 = (l4 / l4_0) * 100.0
        idx_sen_combined = ((l3 + l4) / (l3_0 + l4_0)) * 100.0

        # Scarcity wage premia & outage hazard accounting for studio flight-simulator supervisory leverage
        q_skill = 1.0 + (0.16 * min(1.0, 0.25 * dt) if mode == "studio_residency_reform" else 0.0)
        eff_l2 = (l2 / l2_0) * (1.0 + 0.75 * (q_skill - 1.0))
        eff_l3 = (l3 / l3_0) * q_skill
        eff_l4 = (l4 / l4_0) * q_skill

        w_prem_l3 = (verif_load / max(eff_l3, 0.25)) ** 0.88
        w_prem_l4 = ((verif_load * 1.04) / max(eff_l4, 0.25)) ** 1.02

        # System outage / tail-failure hazard multiplier:
        # Driven by supervisory span-of-control overload on L3/L4 + latent integration defect leakage when L2 hollows
        overload_ratio = verif_load / (0.55 * eff_l3 + 0.45 * eff_l4)
        l2_bridge_deficit = max(0.0, 1.0 - eff_l2)
        outage_mult = (
            1.0
            + 1.15 * (max(0.0, overload_ratio - 1.0) ** 1.45)
            + 1.25 * (l2_bridge_deficit ** 1.25)
        )

        yearly[yr] = {
            "L1_idx": round(idx_l1, 3),
            "L2_idx": round(idx_l2, 3),
            "L3_idx": round(idx_l3, 3),
            "L4_idx": round(idx_l4, 3),
            "L3_L4_combined_idx": round(idx_sen_combined, 3),
            "L3_wage_premium_mult": round(w_prem_l3, 4),
            "L4_wage_premium_mult": round(w_prem_l4, 4),
            "system_outage_hazard_mult": round(outage_mult, 4),
        }

        if yr == 2060:
            break

        # Transition parameters for step yr -> yr + 1
        if mode == "stationary_baseline":
            intake = i_0
            p12, d1 = p12_0, d1_0
            p23, d2 = p23_0, d2_0
            p34, d3 = p34_0, d3_0
        elif mode == "unreformed_bridge_collapse":
            # Exposed L1 intake drops -19% in 2026 -> -27.5% by 2030; partial price-induced
            # hiring rebound only after 2040 when L3/L4 wage premia become acute.
            ramp = min(1.0, 0.69 + 0.0775 * dt)
            late_price_response = 0.14 / (1.0 + math.exp(-0.35 * (yr - 2043.0)))
            intake = i_0 * (1.0 - 0.275 * ramp + late_price_response)
            # Passive AI supervision erodes L1->L2 diagnostic mastery (-32% p12) and L2->L3 (-14% p23);
            # up-or-out cohort clock raises junior washout d1 when L1 fails competency bar.
            atrophy = min(1.0, 0.45 + 0.14 * dt) * (1.0 - 0.35 * (late_price_response / 0.14))
            p12 = p12_0 * (1.0 - 0.32 * atrophy)
            d1 = d1_0 + 0.75 * (p12_0 - p12)
            p23 = p23_0 * (1.0 - 0.14 * atrophy)
            d2 = d2_0 + 0.40 * (p23_0 - p23)
            p34, d3 = p34_0, d3_0
        elif mode == "reactive_late_reform":
            # Unreformed until ~2037 when L3 scarcity premia trigger emergency crash residencies
            reform_switch = 1.0 / (1.0 + math.exp(-0.75 * (yr - 2037.5)))
            ramp = min(1.0, 0.69 + 0.0775 * dt)
            intake = i_0 * ((1.0 - 0.275 * ramp) * (1.0 - reform_switch) + 0.96 * reform_switch)
            p12_un = p12_0 * (1.0 - 0.32 * min(1.0, 0.45 + 0.14 * dt))
            p12_ref = p12_0 * 1.14
            p12 = p12_un * (1.0 - reform_switch) + p12_ref * reform_switch
            d1 = d1_0 + max(0.0, 0.75 * (p12_0 - p12))
            p23 = p23_0 * ((1.0 - 0.14 * min(1.0, 0.45 + 0.14 * dt)) * (1.0 - reform_switch) + 1.08 * reform_switch)
            d2 = d2_0 + max(0.0, 0.40 * (p23_0 - p23))
            p34, d3 = p34_0, d3_0
        elif mode == "studio_residency_reform":
            # Proactive 2027-2029 studio apprenticeships + adversarial flight-simulator drills:
            # Modest -8% intake streamline paired with +16% p12 and +10% p23 competency acceleration.
            studio_ramp = min(1.0, 0.25 + 0.25 * dt)
            intake = i_0 * (0.83 * (1.0 - studio_ramp) + 0.92 * studio_ramp)
            p12 = p12_0 * (0.94 * (1.0 - studio_ramp) + 1.16 * studio_ramp)
            d1 = max(0.035, d1_0 - 0.20 * max(0.0, p12 - p12_0))
            p23 = p23_0 * (0.98 * (1.0 - studio_ramp) + 1.10 * studio_ramp)
            d2 = d2_0
            p34, d3 = p34_0 * (1.0 + 0.04 * studio_ramp), d3_0
        else:
            raise ValueError(f"Unknown mode: {mode}")

        next_l1 = (1.0 - p12 - d1) * l1 + intake
        next_l2 = (1.0 - p23 - d2) * l2 + p12 * l1
        next_l3 = (1.0 - p34 - d3) * l3 + p23 * l2
        next_l4 = (1.0 - d4_0) * l4 + p34 * l3
        l1, l2, l3, l4 = next_l1, next_l2, next_l3, next_l4

    def trough_info(key: str) -> dict:
        min_yr = min(yearly.keys(), key=lambda y: yearly[y][key])
        return {"year": min_yr, "min_idx_pct_of_2026": yearly[min_yr][key]}

    peak_w3_yr = max(yearly.keys(), key=lambda y: yearly[y]["L3_wage_premium_mult"])
    peak_w4_yr = max(yearly.keys(), key=lambda y: yearly[y]["L4_wage_premium_mult"])
    peak_out_yr = max(yearly.keys(), key=lambda y: yearly[y]["system_outage_hazard_mult"])

    return {
        "mode": mode,
        "baseline_2026_pyramid_shares_pct": {
            "L1_junior": round(l1_0, 2),
            "L2_mid_integrator": round(l2_0, 2),
            "L3_senior_architect": round(l3_0, 2),
            "L4_principal_fiduciary": round(l4_0, 2),
        },
        "troughs": {
            "L1": trough_info("L1_idx"),
            "L2": trough_info("L2_idx"),
            "L3": trough_info("L3_idx"),
            "L4": trough_info("L4_idx"),
            "L3_L4_combined": trough_info("L3_L4_combined_idx"),
        },
        "peak_L3_scarcity_wage_premium": {
            "year": peak_w3_yr,
            "multiplier": yearly[peak_w3_yr]["L3_wage_premium_mult"],
        },
        "peak_L4_scarcity_wage_premium": {
            "year": peak_w4_yr,
            "multiplier": yearly[peak_w4_yr]["L4_wage_premium_mult"],
        },
        "peak_system_outage_hazard": {
            "year": peak_out_yr,
            "multiplier": yearly[peak_out_yr]["system_outage_hazard_mult"],
        },
        "selected_years": {
            str(y): yearly[y] for y in (2026, 2030, 2031, 2035, 2036, 2040, 2044, 2048, 2052, 2060)
        },
    }


def simulate_v29_four_echelon_pipeline(mc_trials: int = 3000) -> dict:
    stationary = run_echelon_markov_regime("stationary_baseline")
    unreformed = run_echelon_markov_regime("unreformed_bridge_collapse")
    late_reform = run_echelon_markov_regime("reactive_late_reform")
    studio = run_echelon_markov_regime("studio_residency_reform")

    # Stochastic sensitivity around unreformed intake drop (-20% to -35%) and p12 atrophy (-20% to -44%)
    mc_l3_trough = []
    mc_outage_peak = []
    for _ in range(mc_trials):
        intake_drop = clamp(random.gauss(0.275, 0.04), 0.16, 0.40)
        p12_cut = clamp(random.gauss(0.32, 0.06), 0.15, 0.50)
        # Fast 34-yr rollout under perturbed hazard draw
        p12_0, d1_0, p23_0, d2_0, p34_0, d3_0, d4_0 = 0.22, 0.05, 0.12, 0.03, 0.065, 0.035, 0.075
        l1 = 1.0 / (p12_0 + d1_0)
        l2 = (p12_0 * l1) / (p23_0 + d2_0)
        l3 = (p23_0 * l2) / (p34_0 + d3_0)
        l4 = (p34_0 * l3) / d4_0
        l2_0, l3_0, l4_0 = l2, l3, l4
        min_l3 = 100.0
        max_out = 1.0
        for yr in range(2026, 2061):
            dt = yr - 2026
            v_load = 1.0 + 0.34 / (1.0 + math.exp(-0.26 * (yr - 2033.5)))
            min_l3 = min(min_l3, (l3 / l3_0) * 100.0)
            ov = v_load / (0.55 * (l3 / l3_0) + 0.45 * (l4 / l4_0))
            b_def = max(0.0, 1.0 - (l2 / l2_0))
            out_m = 1.0 + 1.15 * (max(0.0, ov - 1.0) ** 1.45) + 1.25 * (b_def ** 1.25)
            max_out = max(max_out, out_m)
            ramp = min(1.0, 0.69 + 0.0775 * dt)
            late_resp = 0.14 / (1.0 + math.exp(-0.35 * (yr - 2043.0)))
            inflow = 1.0 - intake_drop * ramp + late_resp
            atr = min(1.0, 0.45 + 0.14 * dt) * (1.0 - 0.35 * (late_resp / 0.14))
            p12 = p12_0 * (1.0 - p12_cut * atr)
            d1 = d1_0 + 0.75 * (p12_0 - p12)
            p23 = p23_0 * (1.0 - 0.44 * p12_cut * atr)
            d2 = d2_0 + 0.40 * (p23_0 - p23)
            l1, l2, l3, l4 = (
                (1.0 - p12 - d1) * l1 + inflow,
                (1.0 - p23 - d2) * l2 + p12 * l1,
                (1.0 - p34_0 - d3_0) * l3 + p23 * l2,
                (1.0 - d4_0) * l4 + p34_0 * l3,
            )
        mc_l3_trough.append(min_l3)
        mc_outage_peak.append(max_out)

    return {
        "regimes": {
            "stationary_baseline": stationary,
            "unreformed_bridge_collapse": unreformed,
            "reactive_late_reform": late_reform,
            "studio_residency_reform": studio,
        },
        "unreformed_mc_sensitivity": {
            "L3_trough_idx_pct_of_2026": percentiles_10_50_90(mc_l3_trough),
            "peak_outage_hazard_mult": percentiles_10_50_90(mc_outage_peak),
        },
    }


# ==============================================================================
# DETERMINISTIC ASSERTIONS & ARTIFACT SERIALIZATION
# ==============================================================================
def verify_all_invariants(v27: dict, v28: dict, v29: dict) -> dict:
    # --- V27 Assertions ---
    blocs = {b["bloc"]: b for b in v27["blocs"]}
    assert len(blocs) == 6, "Must model all 6 global blocs"
    cross = v27["offshore_bpo_arbitrage_model"]["crossover_years"]
    c18 = cross["offshore_it_maintenance_18usd_hr"]
    c12 = cross["mid_tier_bpo_qa_finance_12_5usd_hr"]
    c08 = cross["tier1_voice_backoffice_8usd_hr"]
    assert c18 is not None and c12 is not None and c08 is not None
    assert 2026 <= c18 <= c12 <= c08 <= 2033, f"Unexpected BPO crossover ordering: {cross}"

    assert blocs["East Asia (JP/KR/CN)"]["working_age_15_64_chg_2026_2076_pct"] < -40.0
    assert blocs["European Union"]["working_age_15_64_chg_2026_2076_pct"] < -15.0
    assert blocs["United States"]["working_age_15_64_chg_2026_2041_pct"] > 0.0
    assert blocs["Sub-Saharan Africa"]["working_age_15_64_chg_2026_2076_pct"] > 120.0
    assert blocs["India & South Asia"]["bpo_arbitrage_erosion_2041_pct"] > 80.0
    assert blocs["Latin America & MENA"]["bpo_arbitrage_erosion_2041_pct"] > 80.0
    assert (
        blocs["East Asia (JP/KR/CN)"]["net_labor_slack_2041_pp"]
        < blocs["European Union"]["net_labor_slack_2041_pp"]
        < blocs["United States"]["net_labor_slack_2041_pp"]
        < blocs["India & South Asia"]["net_labor_slack_2041_pp"]
        < blocs["Sub-Saharan Africa"]["net_labor_slack_2041_pp"]
    )
    for b in blocs.values():
        assert 0.0 < b["robotics_share_2040_pct"] < b["robotics_share_2060_pct"] < b["robotics_share_2076_pct"] < 100.0

    # --- V28 Assertions ---
    sig_range = v28["calibration"]["endogenous_sigma_range_2026_2076"]
    assert abs(sig_range[0] - 0.46) < 1e-4 and abs(sig_range[1] - 0.78) < 1e-4
    con_st = v28["regimes"]["grid_queue_static_sigma_048"]
    con_tv = v28["regimes"]["grid_queue_drifting_sigma_046_078"]
    assert 2028 <= con_st["peak_marginal_power_price_year"] <= 2035
    assert con_st["peak_marginal_power_price_usd_mwh"] > 110.0
    assert con_st["selected_years"]["2041"]["marginal_power_price_usd_mwh"] < con_st["peak_marginal_power_price_usd_mwh"]

    drag_bps = v28["headline_10yr_us_ai_tfp_grid_drag"]["static_sigma_bps_yr"]
    assert -25.0 <= drag_bps <= -6.0, f"Expected 6-25 bps/yr 10-yr grid TFP drag, got {drag_bps}"
    assert con_tv["us_ai_tfp_50yr_2026_2076_pp_yr"] > con_st["us_ai_tfp_50yr_2026_2076_pp_yr"]
    assert con_tv["baumol_phys_share_2076_pct"] < con_st["baumol_phys_share_2076_pct"]

    # --- V29 Assertions ---
    stat = v29["regimes"]["stationary_baseline"]
    for k in ("L1", "L2", "L3", "L4"):
        assert abs(stat["troughs"][k]["min_idx_pct_of_2026"] - 100.0) < 1e-6

    un = v29["regimes"]["unreformed_bridge_collapse"]
    st = v29["regimes"]["studio_residency_reform"]
    assert (
        un["troughs"]["L1"]["year"]
        <= un["troughs"]["L2"]["year"]
        < un["troughs"]["L3"]["year"]
        < un["troughs"]["L4"]["year"]
    ), f"Cohort trough wave failed sequential ordering: {un['troughs']}"
    assert un["troughs"]["L3"]["min_idx_pct_of_2026"] < 68.0
    assert un["troughs"]["L4"]["min_idx_pct_of_2026"] < 72.0
    assert un["peak_L3_scarcity_wage_premium"]["multiplier"] > 1.65
    assert un["peak_L4_scarcity_wage_premium"]["multiplier"] > 1.85
    assert un["peak_system_outage_hazard"]["multiplier"] > 2.10

    assert st["troughs"]["L3"]["min_idx_pct_of_2026"] > 90.0
    assert st["troughs"]["L4"]["min_idx_pct_of_2026"] > 92.0
    assert st["peak_L4_scarcity_wage_premium"]["multiplier"] < 1.38
    assert st["peak_system_outage_hazard"]["multiplier"] < 1.30

    return {
        "all_assertions_passed": True,
        "checks_verified": ["V27_6bloc_global_ge", "V28_nested_grid_ces_sigma_drift", "V29_4echelon_skill_markov"],
    }


def main() -> None:
    random.seed(SEED)
    v27 = simulate_v27_six_bloc_ge(mc_trials=4000)
    v28 = simulate_v28_grid_ces_and_sigma_drift(mc_trials=4000)
    v29 = simulate_v29_four_echelon_pipeline(mc_trials=3000)
    verification = verify_all_invariants(v27, v28, v29)

    payload = {
        "metadata": {
            "task_id": "TASK-102",
            "feature": "audit-100x",
            "adversarial_checks_closed": ["V27", "V28", "V29"],
            "deterministic_seed": SEED,
            "python_stdlib_only": True,
        },
        "V27_six_bloc_global_ge": v27,
        "V28_nested_grid_ces_and_sigma_drift": v28,
        "V29_four_echelon_skill_markov": v29,
        "verification": verification,
    }

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8", newline="\n")

    print("=== V27: SIX-BLOC GLOBAL DEMOGRAPHIC, BPO ARBITRAGE, & ROBOTICS GE (2026-2076) ===")
    cx = v27["offshore_bpo_arbitrage_model"]["crossover_years"]
    print(
        f"Verified Agent Cost Crossovers: $18/hr IT={cx['offshore_it_maintenance_18usd_hr']} | "
        f"$12.50/hr Mid-BPO={cx['mid_tier_bpo_qa_finance_12_5usd_hr']} | "
        f"$8/hr Tier-1 BPO={cx['tier1_voice_backoffice_8usd_hr']}"
    )
    for b in v27["blocs"]:
        print(
            f"{b['bloc']:22s} | WPop 41/76={b['working_age_15_64_chg_2026_2041_pct']:+6.1f}%/{b['working_age_15_64_chg_2026_2076_pct']:+6.1f}% | "
            f"TFP 41/76=+{b['ai_tfp_2026_2041_pp_yr']:.2f}/+{b['ai_tfp_2026_2076_pp_yr']:.2f} pp/yr | "
            f"Slack 41={b['net_labor_slack_2041_pp']:+5.1f} pp | "
            f"Rob 40/60/76={b['robotics_share_2040_pct']:4.1f}%/{b['robotics_share_2060_pct']:4.1f}%/{b['robotics_share_2076_pct']:4.1f}%"
        )

    print("\n=== V28: NESTED 3-FACTOR GRID-QUEUE CES (34-MO HV LAG) & SIGMA_T DRIFT ===")
    d_hl = v28["headline_10yr_us_ai_tfp_grid_drag"]
    c_st = v28["regimes"]["grid_queue_static_sigma_048"]
    u_st = v28["regimes"]["unconstrained_static_sigma_048"]
    c_tv = v28["regimes"]["grid_queue_drifting_sigma_046_078"]
    print(
        f"10-Yr US AI TFP (2026-2036, sigma=0.48): Unconstrained=+{u_st['us_ai_tfp_10yr_2026_2036_pp_yr']:.3f} pp/yr vs "
        f"34-Mo Grid Queue=+{c_st['us_ai_tfp_10yr_2026_2036_pp_yr']:.3f} pp/yr "
        f"(Drag = {d_hl['static_sigma_bps_yr']:+.2f} bps/yr; MC p50={d_hl['mc_grid_drag_bps_yr']['p50']:+.2f} bps/yr)"
    )
    print(
        f"Peak Marginal Firm Power Shadow Price: ${c_st['peak_marginal_power_price_usd_mwh']:.2f}/MWh in {c_st['peak_marginal_power_price_year']} "
        f"(from $58.00/MWh in 2026 -> ${c_st['selected_years']['2041']['marginal_power_price_usd_mwh']:.2f}/MWh by 2041)"
    )
    print(
        f"50-Yr Secular Horizon (2026-2076, Grid-Constrained): Static sigma=0.48 -> +{c_st['us_ai_tfp_50yr_2026_2076_pp_yr']:.3f} pp/yr "
        f"(2076 Baumol={c_st['baumol_phys_share_2076_pct']:.1f}%) vs Drifting sigma_t [0.46->0.78] -> "
        f"+{c_tv['us_ai_tfp_50yr_2026_2076_pp_yr']:.3f} pp/yr (2076 Baumol={c_tv['baumol_phys_share_2076_pct']:.1f}%)"
    )

    print("\n=== V29: FOUR-ECHELON HUMAN SKILL MARKOV CHAIN (2026-2060) ===")
    for label in ("unreformed_bridge_collapse", "reactive_late_reform", "studio_residency_reform"):
        reg = v29["regimes"][label]
        tr = reg["troughs"]
        print(
            f"{label:26s} | L2 Trough={tr['L2']['min_idx_pct_of_2026']:5.1f}% ({tr['L2']['year']}) | "
            f"L3 Trough={tr['L3']['min_idx_pct_of_2026']:5.1f}% ({tr['L3']['year']}) | "
            f"L4 Trough={tr['L4']['min_idx_pct_of_2026']:5.1f}% ({tr['L4']['year']}) | "
            f"Peak W_L3/W_L4={reg['peak_L3_scarcity_wage_premium']['multiplier']:.2f}x/{reg['peak_L4_scarcity_wage_premium']['multiplier']:.2f}x | "
            f"Outage Mult={reg['peak_system_outage_hazard']['multiplier']:.2f}x"
        )
    print(f"\nWrote {OUT_JSON} (all deterministic assertions passed).")


if __name__ == "__main__":
    main()
