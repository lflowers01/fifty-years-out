#!/usr/bin/env python3
"""
Part II Probabilistic Proof & Regional General-Equilibrium Simulator:
  1. 50,000-trial correlated structural Monte Carlo over 2026-2041 (15 years)
     mapping continuous trajectories into Scenarios A, B, C, D + sensitivity to priors
  2. Three-Bloc Demographic & Institutional Model: United States vs European Union
     vs East Asia (Japan / South Korea / China shrinking working-age labor supply)
"""

import math
import random

random.seed(20261211)

def clamp(x: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, x))

def run_monte_carlo(n_trials: int = 50000, prior_mode: str = "empirical_base") -> dict:
    """
    Draws correlated structural latent variables per trial:
      z_cap   ~ N(0,1): Frontier AI cognitive/reliability progress rate
      z_rob   = 0.45*z_cap + sqrt(1-0.45^2)*N(0,1): Dexterous robotics progress (AI helps, hardware still hard)
      z_adopt = 0.30*z_cap + sqrt(1-0.30^2)*N(0,1): Enterprise workflow & data-plumbing diffusion speed
      z_inst  = 0.50*z_cap + sqrt(1-0.50^2)*N(0,1): Endogenous regulatory, liability, licensing & union friction
      z_macro ~ N(0,1): Baumol gross complementarity & Jevons demand elasticity draw
    """
    counts = {"A_Fizzle": 0, "B_Verifier_Baumol": 0, "C_FastCap_Gridlock": 0, "D_Full_AGI_Sweep": 0}
    tfp_10yr_list = []
    junior_gap_2031_list = []
    senior_stock_2036_list = []
    baumol_share_2041_list = []

    for _ in range(n_trials):
        n1 = random.gauss(0.0, 1.0)
        n2 = random.gauss(0.0, 1.0)
        n3 = random.gauss(0.0, 1.0)
        n4 = random.gauss(0.0, 1.0)
        n5 = random.gauss(0.0, 1.0)

        if prior_mode == "empirical_base":
            z_cap = n1
            z_rob = 0.45 * z_cap + math.sqrt(1.0 - 0.45**2) * n2
        elif prior_mode == "skeptical_stall":
            z_cap = n1 - 0.90
            z_rob = 0.45 * z_cap + math.sqrt(1.0 - 0.45**2) * n2 - 0.50
        elif prior_mode == "agi_bull":
            z_cap = n1 + 1.10
            z_rob = 0.60 * z_cap + math.sqrt(1.0 - 0.60**2) * n2 + 0.80
        else:
            raise ValueError(prior_mode)

        z_adopt = 0.30 * z_cap + math.sqrt(1.0 - 0.30**2) * n3
        z_inst = 0.50 * z_cap + math.sqrt(1.0 - 0.50**2) * n4
        z_macro = n5

        # Map latent draws to structural parameters:
        # 1. Open-world single-step reliability r_open in 2035 (starts at r_2026 ~ 0.90)
        # Log-odds reliability improvement rate:
        logit_r0 = math.log(0.90 / 0.10)  # 2.197
        annual_logit_gain = clamp(0.28 + 0.16 * z_cap, 0.02, 0.85)
        logit_r_2035 = logit_r0 + 9.0 * annual_logit_gain
        r_open_2035 = 1.0 / (1.0 + math.exp(-logit_r_2035))

        # 2. Unstructured physical robotics penetration in construction/nursing/trades by 2040
        # Requires crossing BOM < $25k AND 99.99% physical safety:
        rob_score = -1.35 + 0.85 * z_rob
        rob_share_2040 = 1.0 / (1.0 + math.exp(-2.2 * rob_score))  # median ~4.8%, 90th ~24%

        # 3. Organizational adoption fraction of cognitive tasks by 2035 (starts 0.33 emp-weighted in 2026)
        adopt_2035 = clamp(0.68 + 0.12 * z_adopt - 0.06 * z_inst, 0.36, 0.95)
        inst_brake = clamp(0.55 + 0.18 * z_inst, 0.15, 0.92)  # fraction of open-world roles requiring human fiduciary stamp

        # 4. Cognitive vs Physical TFP growth rates (2026-2036)
        # Verifiable cognitive slice (~42% of cognitive work) automates even at modest r_open; open-world slice gated by r_open^20 & inst_brake
        p_20step_open = r_open_2035 ** 20
        eff_open_auto = p_20step_open * (1.0 - 0.65 * inst_brake)
        eff_cog_auto = adopt_2035 * (0.42 * clamp(0.72 + 0.12 * z_cap, 0.45, 0.96) + 0.58 * eff_open_auto)

        # Cognitive sector annual TFP gain g_C; Physical/care sector annual TFP gain g_P
        g_c = 0.012 + 0.16 * eff_cog_auto  # 2% to ~15%/yr in digital/cognitive tasks
        g_p = 0.008 + 0.075 * rob_share_2040  # ~0.8% to ~7%/yr depending on robotics

        # CES Baumol aggregation (sigma_ces in [0.35, 0.65])
        sigma_ces = clamp(0.48 + 0.08 * z_macro, 0.32, 0.70)
        s_phys = 0.62
        cum_agg_tfp = 1.0
        s_senior = 100.0
        j_gap_2031 = 0.0

        for yr in range(1, 16):
            # Intangible J-curve harvest factor ramps over 2027-2031
            harvest = min(1.0, 0.30 + 0.16 * yr)
            g_agg_yr = ((1.0 - s_phys) * g_c * harvest) + (s_phys * (g_p - 0.008))
            if yr <= 10:
                cum_agg_tfp *= (1.0 + g_agg_yr)
            # Update Baumol nominal share
            rel_tfp_step = (1.0 + g_c * harvest) / (1.0 + g_p)
            ratio = (s_phys / (1.0 - s_phys)) * (rel_tfp_step ** (1.0 - sigma_ces))
            s_phys = ratio / (1.0 + ratio)

            # Junior hiring inflow (2026 baseline -19% in exposed jobs)
            j_inflow_ratio = clamp(0.81 - 0.28 * eff_cog_auto + 0.08 * z_macro, 0.35, 1.05)
            if yr == 5:
                j_gap_2031 = (j_inflow_ratio - 1.0) * 100.0
            # Without universal studio redesign, average learning efficiency gamma drops slightly unless guarded
            gamma_eff = clamp(0.92 + 0.10 * z_inst - 0.12 * eff_cog_auto, 0.65, 1.25)
            s_senior = 0.93 * s_senior + 7.0 * gamma_eff * j_inflow_ratio
            if yr == 10:
                senior_2036 = s_senior

        ann_ai_tfp_10yr = (cum_agg_tfp ** 0.10 - 1.0) * 100.0  # percentage points/yr
        tfp_10yr_list.append(ann_ai_tfp_10yr)
        junior_gap_2031_list.append(j_gap_2031)
        senior_stock_2036_list.append(senior_2036)
        baumol_share_2041_list.append(s_phys * 100.0)

        # Mutually exclusive & collectively exhaustive (MECE) scenario classification:
        if ann_ai_tfp_10yr < 0.15 and eff_cog_auto < 0.24:
            counts["A_Fizzle"] += 1
        elif r_open_2035 >= 0.996 and rob_share_2040 >= 0.22 and ann_ai_tfp_10yr >= 1.25:
            counts["D_Full_AGI_Sweep"] += 1
        elif r_open_2035 >= 0.994 and (inst_brake >= 0.55 or rob_share_2040 < 0.22):
            counts["C_FastCap_Gridlock"] += 1
        else:
            counts["B_Verifier_Baumol"] += 1

    def pcts(arr):
        s = sorted(arr)
        n = len(s)
        return (s[int(0.10 * n)], s[int(0.50 * n)], s[int(0.90 * n)])

    return {
        "mode": prior_mode,
        "probs": {k: 100.0 * v / n_trials for k, v in counts.items()},
        "tfp_10yr_p10_p50_p90": pcts(tfp_10yr_list),
        "junior_gap_2031_p10_p50_p90": pcts(junior_gap_2031_list),
        "senior_2036_p10_p50_p90": pcts(senior_stock_2036_list),
        "baumol_2041_p10_p50_p90": pcts(baumol_share_2041_list),
    }

def simulate_three_blocs():
    """
    15-year (2026-2041) regional demographic + institutional comparison:
      - US: +0.25%/yr working-age growth, low ex-ante statutory friction, high VC/compute, post-hoc tort
      - EU: -0.35%/yr working-age shrink, strict ex-ante AI Act + PLD + works councils, high labor tax share
      - East Asia (JP/KR/CN weighted industrial avg): -1.05%/yr working-age shrink, high manufacturing/robotics subsidy, lower service union block
    """
    blocs = [
        ("United States", +0.0025, 0.74, 0.48, 0.08),
        ("European Union", -0.0035, 0.54, 0.78, 0.07),
        ("East Asia (JP/KR/CN)", -0.0105, 0.70, 0.42, 0.21),
    ]
    rows = []
    for name, dl_pop, adopt_35, inst_f, rob_40 in blocs:
        cum_labor_supply = ((1.0 + dl_pop) ** 15 - 1.0) * 100.0
        g_c = 0.012 + 0.14 * adopt_35 * (1.0 - 0.35 * inst_f)
        g_p = 0.008 + 0.075 * rob_40
        ann_ai_tfp = (0.38 * g_c * 0.75 + 0.62 * (g_p - 0.008)) * 100.0
        # Net displacement pressure vs demographic labor shrinkage:
        gross_task_disp_15yr = adopt_35 * (1.0 - 0.45 * inst_f) * 22.0  # % of 2026 hours displaced net of Jevons
        net_slack_pp = gross_task_disp_15yr + cum_labor_supply  # if negative/near-zero, demographics absorb displacement!
        rows.append((name, cum_labor_supply, ann_ai_tfp, gross_task_disp_15yr, net_slack_pp, rob_40 * 100.0))
    return rows

if __name__ == '__main__':
    print('=== 1. 50,000-TRIAL CORRELATED MONTE CARLO SCENARIO & METRIC DISTRIBUTIONS ===')
    for mode in ("empirical_base", "skeptical_stall", "agi_bull"):
        res = run_monte_carlo(50000, mode)
        p = res["probs"]
        t10, t50, t90 = res["tfp_10yr_p10_p50_p90"]
        j10, j50, j90 = res["junior_gap_2031_p10_p50_p90"]
        s10, s50, s90 = res["senior_2036_p10_p50_p90"]
        b10, b50, b90 = res["baumol_2041_p10_p50_p90"]
        print(f"Prior={mode:15s} | A={p['A_Fizzle']:5.1f}% | B={p['B_Verifier_Baumol']:5.1f}% | C={p['C_FastCap_Gridlock']:5.1f}% | D={p['D_Full_AGI_Sweep']:5.1f}%")
        print(f"   10yr AI TFP (+pp/yr): p10={t10:.2f}, p50={t50:.2f}, p90={t90:.2f} | 2031 Junior Gap: [{j10:.1f}%, {j50:.1f}%, {j90:.1f}%]")
        print(f"   2036 Senior Stock (% of 2026): [{s10:.1f}%, {s50:.1f}%, {s90:.1f}%] | 2041 Baumol Share: [{b10:.1f}%, {b50:.1f}%, {b90:.1f}%]")

    print('\n=== 2. THREE-BLOC DEMOGRAPHIC & INSTITUTIONAL EQUILIBRIUM (2026-2041) ===')
    for name, lsup, tfp, disp, slack, rob in simulate_three_blocs():
        print(f"{name:22s} | 15yr Working-Age Pop={lsup:+6.1f}% | AI TFP=+{tfp:.2f} pp/yr | Gross Task Disp={disp:4.1f}% | Net Labor Slack={slack:+5.1f} pp | 2040 Robotics={rob:4.1f}%")
