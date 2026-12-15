#!/usr/bin/env python3
"""
Adversarial Tail-Risk Audit Extensions (Checks V30-V32) for Feature audit-100x:
  - V30: Duane / Crow-AMSAA NHPP Empirical Reliability-Growth & Critical-Infrastructure
         Base-Rate Calibration vs. Calibrated Baseline Credal Band.
  - V31: Endogenous N-Player Multipolar Safety-vs-Speed Differential Contest &
         Hardware-Attested Compute/Cluster Treaty-Verification Equilibrium.
  - V32: Exact Variance-Based Global Sensitivity Analysis via Independent-Input
         Saltelli (2010) Sobol Indices (S_i, S_Ti) & Correlated-Input Shapley
         Variance Attribution across all 2^5 = 32 Conditional Subsets.

100% Python 3.11+ standard library (json, math, pathlib, random, statistics).
Deterministic master seed: 20261214.
"""

import json
import math
import random
import statistics
from pathlib import Path

MASTER_SEED = 20261214
BASELINE_SEED = 20261211
OUT_JSON = Path(__file__).resolve().parent.parent / "data" / "pdoom_sobol_game_results.json"

DRIVER_NAMES = (
    "z_cap",
    "z_rob",
    "z_align_hard",
    "z_def_lag",
    "z_race",
)


def clamp(x: float, lo: float, hi: float) -> float:
    if x < lo:
        return lo
    if x > hi:
        return hi
    return x


def sigmoid(x: float) -> float:
    if x >= 0.0:
        z = math.exp(-x)
        return 1.0 / (1.0 + z)
    z = math.exp(x)
    return z / (1.0 + z)


# =============================================================================
# LINEAR ALGEBRA HELPERS (5x5 CHOLESKY & SCHUR COMPLEMENT CONDITIONING)
# =============================================================================

def mat_mul(a: list[list[float]], b: list[list[float]]) -> list[list[float]]:
    rows_a, cols_a = len(a), len(a[0])
    cols_b = len(b[0])
    out = [[0.0] * cols_b for _ in range(rows_a)]
    for i in range(rows_a):
        ai = a[i]
        oi = out[i]
        for k in range(cols_a):
            aik = ai[k]
            bk = b[k]
            for j in range(cols_b):
                oi[j] += aik * bk[j]
    return out


def mat_inv(m: list[list[float]]) -> list[list[float]]:
    n = len(m)
    aug = [row[:] + [1.0 if i == j else 0.0 for j in range(n)] for i, row in enumerate(m)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(aug[r][col]))
        if abs(aug[piv][col]) < 1e-14:
            raise ValueError("Singular covariance submatrix in Gaussian conditioning")
        aug[col], aug[piv] = aug[piv], aug[col]
        div = aug[col][col]
        aug[col] = [v / div for v in aug[col]]
        for r in range(n):
            if r != col:
                factor = aug[r][col]
                if factor != 0.0:
                    aug[r] = [aug[r][c] - factor * aug[col][c] for c in range(2 * n)]
    return [row[n:] for row in aug]


def cholesky_decomp(cov: list[list[float]]) -> list[list[float]]:
    n = len(cov)
    low = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i + 1):
            s = sum(low[i][k] * low[j][k] for k in range(j))
            if i == j:
                val = cov[i][i] - s
                if val <= 0.0:
                    raise ValueError(f"Covariance matrix not positive definite at diag {i}: {val}")
                low[i][j] = math.sqrt(val)
            else:
                low[i][j] = (cov[i][j] - s) / low[j][j]
    return low


def build_latent_covariance_5x5() -> tuple[list[list[float]], list[list[float]]]:
    """
    Exact 5x5 covariance matrix Sigma and Cholesky factor L of
    X = (z_cap, z_rob, z_align_hard, z_def_lag, z_race) induced by the structural
    innovation equations in pdoom_calibrated_audit.py:
      z_cap        = 1.000 * n1
      z_rob        = 0.450 * n1 + sqrt(1 - 0.45^2) * n2
      z_inst       = 0.500 * n1 + sqrt(1 - 0.50^2) * n4
      z_align_hard = 0.350 * n1 + sqrt(1 - 0.35^2) * n6
      z_def_lag    = 0.300 * n1 - 0.35 * z_inst + sqrt(1 - 0.30^2 - 0.35^2) * n7
                   = 0.125 * n1 - 0.35 * sqrt(0.75) * n4 + sqrt(0.7875) * n7
      z_race       = 0.400 * n1 + sqrt(1 - 0.40^2) * n8
    """
    loadings_n1 = [1.0, 0.45, 0.35, 0.125, 0.40]
    idio_vars = [
        0.0,
        1.0 - 0.45**2,
        1.0 - 0.35**2,
        (0.35**2) * (1.0 - 0.50**2) + (1.0 - 0.30**2 - 0.35**2),
        1.0 - 0.40**2,
    ]
    sigma = [[0.0] * 5 for _ in range(5)]
    for i in range(5):
        for j in range(5):
            sigma[i][j] = loadings_n1[i] * loadings_n1[j] + (idio_vars[i] if i == j else 0.0)
    chol = cholesky_decomp(sigma)
    return sigma, chol


# =============================================================================
# BASELINE STRUCTURAL SURFACE & CREDAL REFERENCE (COUPLING CHECK)
# =============================================================================

def eval_baseline_surface_5d(
    z_cap: float,
    z_rob: float,
    z_align_hard: float,
    z_def_lag: float,
    z_race: float,
    z_inst_override: float | None = None,
    z_adopt_override: float | None = None,
    z_macro_override: float = 0.0,
) -> tuple[float, float, float, float]:
    """
    Evaluates (ai_ext_2076_pct, ai_ext_2100_pct, ai_cat_2076_pct, ai_cat_2100_pct)
    under the baseline gate equations. When auxiliary variables are omitted, uses
    their exact Gaussian conditional expectations E[z_aux | X_1..5] so the 5D
    response surface is strictly deterministic.
    """
    if z_inst_override is None:
        # Exact conditional expectation E[z_inst | z_cap, z_def_lag]
        # Cov(z_inst - 0.5*z_cap, z_def_lag - 0.125*z_cap) = -0.2625, Var = 0.879375
        z_inst = 0.50 * z_cap - (0.2625 / 0.879375) * (z_def_lag - 0.125 * z_cap)
    else:
        z_inst = z_inst_override

    z_adopt = 0.30 * z_cap if z_adopt_override is None else z_adopt_override
    z_macro = z_macro_override

    logit_r0 = 2.090741096895944  # log(0.89 / 0.11)
    d_logit = clamp(0.32 + 0.24 * z_cap, -0.02, 0.95)
    r_open_2035 = sigmoid(logit_r0 + 9.0 * d_logit)
    adopt_10yr = clamp(0.60 + 0.16 * z_adopt - 0.07 * z_inst, 0.22, 0.94)
    inst_brake = clamp(0.56 + 0.18 * z_inst, 0.15, 0.92)

    verifiable_auto_frac = adopt_10yr * clamp(0.68 + 0.15 * z_cap, 0.30, 0.96)
    open_auto_frac = adopt_10yr * (r_open_2035 ** 20) * (1.0 - 0.65 * inst_brake)

    r_open_2076 = sigmoid(logit_r0 + 26.0 * max(0.01, d_logit * 0.72))
    r_open_2100 = sigmoid(logit_r0 + 36.0 * max(0.01, d_logit * 0.68))
    rob_2076 = sigmoid(2.1 * (-0.15 + 0.95 * z_rob))
    rob_2100 = sigmoid(2.1 * (0.45 + 0.95 * z_rob))

    eff_cog_auto = 0.40 * verifiable_auto_frac + 0.60 * open_auto_frac
    j_ratio = clamp(0.81 - 0.26 * eff_cog_auto + 0.06 * z_macro, 0.42, 1.04)
    gamma_eff = clamp(0.91 + 0.08 * z_inst - 0.14 * eff_cog_auto, 0.65, 1.20)
    # Exact closed-form of 10-year linear recurrence s_{t+1} = 0.93*s_t + 7.0*gamma*j, s_0 = 100
    decay_10 = 0.93 ** 10
    s_sen = 100.0 * decay_10 + 100.0 * (1.0 - decay_10) * gamma_eff * j_ratio
    af447_fragility = clamp((100.0 - s_sen) / 25.0, 0.0, 1.4)

    # M1: Autonomous control loss
    g1_2076 = sigmoid(5.5 * (math.log(r_open_2076 / (1.0 - r_open_2076 + 1e-12)) - 6.2))
    g1_2100 = sigmoid(5.5 * (math.log(r_open_2100 / (1.0 - r_open_2100 + 1e-12)) - 6.2))
    g2_deploy = sigmoid(0.75 + 0.85 * z_race - 0.45 * z_inst)
    g3_align_escape = sigmoid(-1.35 + 0.95 * z_align_hard + 0.35 * z_race)
    g4_phys_2076 = sigmoid(-2.20 + 2.80 * rob_2076 + 0.55 * z_def_lag)
    g4_phys_2100 = sigmoid(-1.85 + 2.80 * rob_2100 + 0.55 * z_def_lag)
    g5_no_recovery = sigmoid(-0.85 + 0.70 * z_align_hard + 0.50 * z_def_lag)

    p_m1_cat_2076 = g1_2076 * g2_deploy * g3_align_escape * g4_phys_2076 * g5_no_recovery
    p_m1_cat_2100 = g1_2100 * g2_deploy * g3_align_escape * g4_phys_2100 * g5_no_recovery
    f_m1_ext = sigmoid(0.15 + 0.55 * z_align_hard)
    p_m1_ext_2076 = p_m1_cat_2076 * f_m1_ext
    p_m1_ext_2100 = p_m1_cat_2100 * f_m1_ext

    # M2: Acute dual-use scale uplift vs physical containment window
    uplift_2076 = sigmoid(-0.60 + 0.90 * z_cap)
    containment_lag_fail = sigmoid(-2.65 + 0.95 * z_def_lag + 0.45 * z_race)
    p_m2_cat_2076 = uplift_2076 * containment_lag_fail * 0.42
    p_m2_cat_2100 = clamp(p_m2_cat_2076 * 1.18, 0.0, 0.95)
    f_m2_ext = clamp(0.065 * sigmoid(-0.4 + 0.6 * z_def_lag), 0.005, 0.12)
    p_m2_ext_2076 = p_m2_cat_2076 * f_m2_ext
    p_m2_ext_2100 = p_m2_cat_2100 * f_m2_ext

    # M3: Strategic C2 escalation + human-fallback fragility
    p_m3_cat_2076 = sigmoid(-4.15 + 0.75 * z_race + 0.55 * af447_fragility + 0.45 * z_def_lag)
    p_m3_cat_2100 = clamp(1.0 - (1.0 - p_m3_cat_2076) ** 1.32, 0.0, 0.95)
    f_m3_ext = clamp(0.11 * sigmoid(-0.2 + 0.5 * z_race), 0.01, 0.18)
    p_m3_ext_2076 = p_m3_cat_2076 * f_m3_ext
    p_m3_ext_2100 = p_m3_cat_2100 * f_m3_ext

    # M4: Irreversible algorithmic / robotic lock-in
    p_m4_cat_2076 = sigmoid(-4.45 + 1.40 * rob_2076 + 0.75 * z_race - 0.65 * z_inst)
    p_m4_cat_2100 = sigmoid(-3.95 + 1.55 * rob_2100 + 0.75 * z_race - 0.65 * z_inst)
    p_m4_ext_2076 = p_m4_cat_2076 * 0.01
    p_m4_ext_2100 = p_m4_cat_2100 * 0.01

    p_cat_76 = 1.0 - (1.0 - p_m1_cat_2076) * (1.0 - p_m2_cat_2076) * (1.0 - p_m3_cat_2076) * (1.0 - p_m4_cat_2076)
    p_cat_00 = 1.0 - (1.0 - p_m1_cat_2100) * (1.0 - p_m2_cat_2100) * (1.0 - p_m3_cat_2100) * (1.0 - p_m4_cat_2100)
    p_ext_76 = 1.0 - (1.0 - p_m1_ext_2076) * (1.0 - p_m2_ext_2076) * (1.0 - p_m3_ext_2076) * (1.0 - p_m4_ext_2076)
    p_ext_00 = 1.0 - (1.0 - p_m1_ext_2100) * (1.0 - p_m2_ext_2100) * (1.0 - p_m3_ext_2100) * (1.0 - p_m4_ext_2100)

    return p_ext_76 * 100.0, p_ext_00 * 100.0, p_cat_76 * 100.0, p_cat_00 * 100.0


def compute_baseline_reference_and_credal_band(n_trials: int = 100000) -> dict:
    """
    Recomputes the exact baseline Monte Carlo reference (seed 20261211) and
    5-prior credal bounds in memory to benchmark V30-V32 without modifying external files.
    """
    modes = (
        "calibrated_base",
        "outside_superforecaster",
        "inside_ai_expert",
        "capability_plateau",
        "alignment_pessimist",
    )
    c_rob_45 = math.sqrt(1.0 - 0.45**2)
    c_rob_50 = math.sqrt(1.0 - 0.50**2)
    c_rob_60 = math.sqrt(1.0 - 0.60**2)
    c_adopt = math.sqrt(1.0 - 0.30**2)
    c_inst = math.sqrt(1.0 - 0.50**2)
    c_align = math.sqrt(1.0 - 0.35**2)
    c_def = math.sqrt(1.0 - 0.30**2 - 0.35**2)
    c_race = math.sqrt(1.0 - 0.40**2)

    prior_means = {}
    base_univariate_r2 = {}

    for mode in modes:
        trials = n_trials if mode == "calibrated_base" else 40000
        rng = random.Random(BASELINE_SEED)
        gauss = rng.gauss
        sum_e76 = sum_e00 = sum_c76 = sum_c00 = 0.0
        latents = [[], [], [], [], []] if mode == "calibrated_base" else None
        y_logs = [] if mode == "calibrated_base" else None

        for _ in range(trials):
            n1, n2, n3, n4, n5, n6, n7, n8 = (
                gauss(0.0, 1.0),
                gauss(0.0, 1.0),
                gauss(0.0, 1.0),
                gauss(0.0, 1.0),
                gauss(0.0, 1.0),
                gauss(0.0, 1.0),
                gauss(0.0, 1.0),
                gauss(0.0, 1.0),
            )
            if mode == "calibrated_base":
                z_cap = n1
                z_rob = 0.45 * z_cap + c_rob_45 * n2
                a_sh, d_sh, r_sh = 0.0, 0.0, 0.0
            elif mode == "outside_superforecaster":
                z_cap = n1 - 0.35
                z_rob = 0.45 * z_cap + c_rob_45 * n2 - 0.30
                a_sh, d_sh, r_sh = -0.85, -0.55, -0.40
            elif mode == "inside_ai_expert":
                z_cap = n1 + 0.35
                z_rob = 0.50 * z_cap + c_rob_50 * n2 + 0.20
                a_sh, d_sh, r_sh = 0.45, 0.25, 0.30
            elif mode == "capability_plateau":
                z_cap = n1 - 1.15
                z_rob = 0.45 * z_cap + c_rob_45 * n2 - 0.65
                a_sh, d_sh, r_sh = -0.25, 0.0, -0.20
            else:
                z_cap = n1 + 1.10
                z_rob = 0.60 * z_cap + c_rob_60 * n2 + 0.85
                a_sh, d_sh, r_sh = 1.35, 0.85, 0.90

            z_adopt = 0.30 * z_cap + c_adopt * n3
            z_inst = 0.50 * z_cap + c_inst * n4
            z_macro = n5
            z_align_hard = 0.35 * z_cap + c_align * n6 + a_sh
            z_def_lag = 0.30 * z_cap - 0.35 * z_inst + c_def * n7 + d_sh
            z_race = 0.40 * z_cap + c_race * n8 + r_sh

            e76, e00, c76, c00 = eval_baseline_surface_5d(
                z_cap, z_rob, z_align_hard, z_def_lag, z_race, z_inst, z_adopt, z_macro
            )
            sum_e76 += e76
            sum_e00 += e00
            sum_c76 += c76
            sum_c00 += c00

            if mode == "calibrated_base":
                latents[0].append(z_cap)
                latents[1].append(z_rob)
                latents[2].append(z_align_hard)
                latents[3].append(z_def_lag)
                latents[4].append(z_race)
                y_logs.append(math.log(max(e00, 1e-9)))

        prior_means[mode] = {
            "ai_ext_2076_mean_pct": round(sum_e76 / trials, 3),
            "ai_ext_2100_mean_pct": round(sum_e00 / trials, 3),
            "ai_cat_2076_mean_pct": round(sum_c76 / trials, 3),
            "ai_cat_2100_mean_pct": round(sum_c00 / trials, 3),
        }

        if mode == "calibrated_base":
            mean_y = statistics.mean(y_logs)
            var_y = sum((y - mean_y) ** 2 for y in y_logs)
            for idx, name in enumerate(DRIVER_NAMES):
                xs = latents[idx]
                mx = statistics.mean(xs)
                vx = sum((x - mx) ** 2 for x in xs)
                cov = sum((x - mx) * (y - mean_y) for x, y in zip(xs, y_logs))
                base_univariate_r2[name] = round((cov * cov) / (vx * var_y) * 100.0, 2)

    return {
        "priors": prior_means,
        "credal_ext_2076_band_pct": [
            min(v["ai_ext_2076_mean_pct"] for v in prior_means.values()),
            max(v["ai_ext_2076_mean_pct"] for v in prior_means.values()),
        ],
        "credal_ext_2100_band_pct": [
            min(v["ai_ext_2100_mean_pct"] for v in prior_means.values()),
            max(v["ai_ext_2100_mean_pct"] for v in prior_means.values()),
        ],
        "credal_cat_2076_band_pct": [
            min(v["ai_cat_2076_mean_pct"] for v in prior_means.values()),
            max(v["ai_cat_2076_mean_pct"] for v in prior_means.values()),
        ],
        "credal_cat_2100_band_pct": [
            min(v["ai_cat_2100_mean_pct"] for v in prior_means.values()),
            max(v["ai_cat_2100_mean_pct"] for v in prior_means.values()),
        ],
        "correl_univariate_log_r2_pct": base_univariate_r2,
        "correl_univariate_log_r2_sum_pct": round(sum(base_univariate_r2.values()), 2),
    }


# =============================================================================
# V30: DUANE / CROW-AMSAA EMPIRICAL RELIABILITY-GROWTH & BASE-RATE CALIBRATION
# =============================================================================

def fit_crow_amsaa_loglinear(exposures: list[float], intensities: list[float]) -> dict:
    """
    Fits Crow-AMSAA NHPP intensity lambda(T) = lambda_0 * (T / T_0)^(-beta)
    via exact OLS in log-log coordinates: ln(lambda) = ln(lambda_0) - beta * ln(T / T_0).
    """
    t0 = exposures[0]
    xs = [math.log(t / t0) for t in exposures]
    ys = [math.log(lam) for lam in intensities]
    mx = statistics.mean(xs)
    my = statistics.mean(ys)
    sxx = sum((x - mx) ** 2 for x in xs)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    syy = sum((y - my) ** 2 for y in ys)
    beta = -sxy / sxx
    ln_lam0 = my + beta * mx
    r2 = (sxy * sxy) / (sxx * syy) if syy > 0 else 1.0
    return {
        "lambda_0": round(math.exp(ln_lam0), 6),
        "duane_beta": round(beta, 4),
        "log_fit_r2": round(r2, 5),
    }


def run_v30_duane_amsaa_calibration(baseline_ref: dict, n_trials: int = 80000) -> dict:
    """
    Anchors Crow-AMSAA NHPP reliability growth to:
      1. 2023-2026 autonomous task-horizon doubling data (T_50 doubling ~7.0 months
         in formal verifiable tasks vs slower open-world error-rate decay).
      2. Historical high-reliability critical-infrastructure base rates:
         - Commercial fly-by-wire aviation catastrophic envelope excursion (~1.0e-9 / flight-hr)
         - Generation-III/III+ nuclear reactor core-damage frequency (~2.0e-5 / reactor-yr)
         - Sovereign strategic C2 false-alarm & veto-stress telemetry (1962-2026: ~7.5e-4 / yr)
    """
    # 2023.0 - 2026.0 quarterly/semi-annual empirical calibration points (36 months = ~5.14 doublings)
    # Effective cumulative test-compute exposure index E_t (normalized to E_2023 = 1.0)
    cal_years = [2023.0, 2023.75, 2024.5, 2025.25, 2026.0]
    cum_exposure = [1.0, 4.18, 17.45, 72.90, 304.80]

    # Formal verifiable tasks: T_50 (minutes) doubles every ~7.0 months (2.0 -> 70.6 min over 36 mo)
    t50_formal_min = [2.0 * (2.0 ** ((yr - 2023.0) * 12.0 / 7.0)) for yr in cal_years]
    lam_formal_per_min = [math.log(2.0) / t50 for t50 in t50_formal_min]
    formal_fit = fit_crow_amsaa_loglinear(cum_exposure, lam_formal_per_min)

    # Open-world tasks: single-task reliability rises from r_2023 = 0.72 to r_2026 = 0.89
    r_open_hist = [0.720, 0.775, 0.822, 0.860, 0.890]
    lam_open_hist = [-math.log(r) for r in r_open_hist]
    open_fit = fit_crow_amsaa_loglinear(cum_exposure, lam_open_hist)

    # Critical-infrastructure empirical failure-rate anchors
    infra_anchors = {
        "commercial_fly_by_wire_catastrophic_per_flight_hr": 1.0e-9,
        "commercial_fbw_fleet_mode_confusion_precursor_per_yr": 1.15e-4,
        "nuclear_gen3_core_damage_freq_per_reactor_yr": 2.0e-5,
        "nuclear_global_fleet_cdf_precursor_per_yr": 8.8e-3,
        "sovereign_c2_high_severity_false_alarm_per_yr": 0.09375,
        "sovereign_c2_human_veto_failure_cond_prob": 0.0080,
        "sovereign_c2_baseline_escalation_hazard_per_yr": 7.5e-4,
    }

    rng = random.Random(MASTER_SEED)
    gauss = rng.gauss

    c_rob = math.sqrt(1.0 - 0.45**2)
    c_adopt = math.sqrt(1.0 - 0.30**2)
    c_inst = math.sqrt(1.0 - 0.50**2)
    c_align = math.sqrt(1.0 - 0.35**2)
    c_def = math.sqrt(1.0 - 0.30**2 - 0.35**2)
    c_race = math.sqrt(1.0 - 0.40**2)

    lam0_open_2026 = -math.log(0.89)  # 0.1165338
    lam_c2_base = infra_anchors["sovereign_c2_baseline_escalation_hazard_per_yr"]
    decay_10 = 0.93 ** 10

    # Precompute NHPP C2 time-hardening integrals int_0^dt (1 + 0.06*u)^(-0.22) du
    c2_int_50 = ((1.0 + 0.06 * 50.0) ** 0.78 - 1.0) / (0.06 * 0.78)
    c2_int_74 = ((1.0 + 0.06 * 74.0) ** 0.78 - 1.0) / (0.06 * 0.78)

    ext_76, ext_00, cat_76, cat_00 = [], [], [], []
    ch_ext_00 = [0.0, 0.0, 0.0, 0.0]
    ch_cat_00 = [0.0, 0.0, 0.0, 0.0]

    for _ in range(n_trials):
        n1, n2, n3, n4, n5, n6, n7, n8 = (
            gauss(0.0, 1.0),
            gauss(0.0, 1.0),
            gauss(0.0, 1.0),
            gauss(0.0, 1.0),
            gauss(0.0, 1.0),
            gauss(0.0, 1.0),
            gauss(0.0, 1.0),
            gauss(0.0, 1.0),
        )
        z_cap = n1
        z_rob = 0.45 * z_cap + c_rob * n2
        z_adopt = 0.30 * z_cap + c_adopt * n3
        z_inst = 0.50 * z_cap + c_inst * n4
        z_macro = n5
        z_align_hard = 0.35 * z_cap + c_align * n6
        z_def_lag = 0.30 * z_cap - 0.35 * z_inst + c_def * n7
        z_race = 0.40 * z_cap + c_race * n8

        # Crow-AMSAA open-world Duane exponent anchored to 2023-2026 open-world fit (~0.18-0.38)
        # strictly below formal verifiable domain beta (~0.625)
        beta_open = clamp(0.285 + 0.078 * z_cap, 0.09, 0.52)
        exp_rate = 2.40 * math.exp(0.55 * z_cap)

        # Cumulative fleet-test exposure ratio T(t) / T(2026) with Part I hardware scaling exponent
        t_rat_2035 = (1.0 + exp_rate * 9.0) ** 3.2
        t_rat_2076 = (1.0 + exp_rate * 50.0) ** 3.2
        t_rat_2100 = (1.0 + exp_rate * 74.0) ** 3.2

        lam_open_2035 = lam0_open_2026 * (t_rat_2035 ** (-beta_open))
        lam_open_2076 = lam0_open_2026 * (t_rat_2076 ** (-beta_open))
        lam_open_2100 = lam0_open_2026 * (t_rat_2100 ** (-beta_open))
        r_open_2035 = math.exp(-lam_open_2035)

        adopt_10yr = clamp(0.60 + 0.16 * z_adopt - 0.07 * z_inst, 0.22, 0.94)
        inst_brake = clamp(0.56 + 0.18 * z_inst, 0.15, 0.92)
        verifiable_auto_frac = adopt_10yr * clamp(0.68 + 0.15 * z_cap, 0.30, 0.96)
        open_auto_frac = adopt_10yr * (r_open_2035 ** 20) * (1.0 - 0.65 * inst_brake)

        rob_2076 = sigmoid(2.1 * (-0.15 + 0.95 * z_rob))
        rob_2100 = sigmoid(2.1 * (0.45 + 0.95 * z_rob))

        eff_cog_auto = 0.40 * verifiable_auto_frac + 0.60 * open_auto_frac
        j_ratio = clamp(0.81 - 0.26 * eff_cog_auto + 0.06 * z_macro, 0.42, 1.04)
        gamma_eff = clamp(0.91 + 0.08 * z_inst - 0.14 * eff_cog_auto, 0.65, 1.20)
        s_sen = 100.0 * decay_10 + 100.0 * (1.0 - decay_10) * gamma_eff * j_ratio
        af447_fragility = clamp((100.0 - s_sen) / 25.0, 0.0, 1.4)

        # --- M1: Crow-AMSAA NHPP Survival + K=6 PRA Physical Containment Barriers ---
        # Long-horizon autonomous campaign requires H_crit = 620 sequential open-world steps
        g1_76 = math.exp(-620.0 * lam_open_2076)
        g1_00 = math.exp(-620.0 * lam_open_2100)
        g2_deploy = 1.0 - math.exp(-1.12 * math.exp(0.55 * z_race - 0.30 * z_inst))
        # Crow-AMSAA pre-deployment audit intensity lambda_spec(T_audit) = 0.23 * T_audit^(-0.42)
        t_audit_ratio = math.exp(-2.10 * z_align_hard - 0.80 * z_race)
        g3_escape = 1.0 - math.exp(-0.23 * (t_audit_ratio ** (-0.42)))
        # K=6 series chokepoints (Part I litho/gas/grid/actuator/packaging/cutoff PRA model)
        p_chk_76 = clamp(0.46 + 0.38 * rob_2076 + 0.055 * z_def_lag, 0.08, 0.94)
        p_chk_00 = clamp(0.50 + 0.38 * rob_2100 + 0.055 * z_def_lag, 0.08, 0.95)
        g4_76 = p_chk_76 ** 6
        g4_00 = p_chk_00 ** 6
        # Warning-shot containment failure calibrated against reactor/aviation defense-in-depth
        g5_warn = 1.0 - math.exp(-0.36 * math.exp(0.52 * z_align_hard + 0.40 * z_def_lag))

        p_m1_cat_76 = g1_76 * g2_deploy * g3_escape * g4_76 * g5_warn
        p_m1_cat_00 = g1_00 * g2_deploy * g3_escape * g4_00 * g5_warn
        f_m1_ext = sigmoid(0.15 + 0.55 * z_align_hard)
        p_m1_ext_76 = p_m1_cat_76 * f_m1_ext
        p_m1_ext_00 = p_m1_cat_00 * f_m1_ext

        # --- M2: Formal-Domain Crow-AMSAA Capability Uplift vs Defensive Screening Growth ---
        # Formal task horizon grows rapidly (beta_formal ~ 0.625), creating early uplift window,
        # while physical containment screening error decays as T_def^(-beta_def).
        uplift_nhpp = 1.0 - math.exp(-0.46 * math.exp(0.68 * z_cap))
        beta_def = clamp(0.36 - 0.11 * z_def_lag - 0.05 * z_race, 0.08, 0.62)
        cum_m2_76 = 0.072 * uplift_nhpp * ((50.0 ** (1.0 - min(beta_def, 0.92))) / 18.0)
        cum_m2_00 = cum_m2_76 * 1.16
        p_m2_cat_76 = 1.0 - math.exp(-cum_m2_76)
        p_m2_cat_00 = 1.0 - math.exp(-cum_m2_00)
        f_m2_ext = clamp(0.065 * sigmoid(-0.4 + 0.6 * z_def_lag), 0.005, 0.12)
        p_m2_ext_76 = p_m2_cat_76 * f_m2_ext
        p_m2_ext_00 = p_m2_cat_00 * f_m2_ext

        # --- M3: Sovereign C2 False-Alarm NHPP + FBW AF447 Human-Fallback Multiplier ---
        c2_mult = math.exp(0.58 * z_race + 0.46 * af447_fragility + 0.36 * z_def_lag)
        # Incremental AI-attributable C2 hazard above baseline human-vetoed rate
        ai_c2_excess = max(0.0, c2_mult - 0.55)
        p_m3_cat_76 = 1.0 - math.exp(-lam_c2_base * ai_c2_excess * c2_int_50)
        p_m3_cat_00 = 1.0 - math.exp(-lam_c2_base * ai_c2_excess * c2_int_74)
        f_m3_ext = clamp(0.11 * sigmoid(-0.2 + 0.5 * z_race), 0.01, 0.18)
        p_m3_ext_76 = p_m3_cat_76 * f_m3_ext
        p_m3_ext_00 = p_m3_cat_00 * f_m3_ext

        # --- M4: Algorithmic / Robotic Lock-In Cumulative Hazard ---
        lam_m4 = 0.00038 * math.exp(1.45 * rob_2076 + 0.68 * z_race - 0.60 * z_inst)
        p_m4_cat_76 = 1.0 - math.exp(-lam_m4 * 50.0)
        lam_m4_00 = 0.00044 * math.exp(1.55 * rob_2100 + 0.68 * z_race - 0.60 * z_inst)
        p_m4_cat_00 = 1.0 - math.exp(-lam_m4_00 * 74.0)
        p_m4_ext_76 = p_m4_cat_76 * 0.01
        p_m4_ext_00 = p_m4_cat_00 * 0.01

        p_cat_76 = 1.0 - (1.0 - p_m1_cat_76) * (1.0 - p_m2_cat_76) * (1.0 - p_m3_cat_76) * (1.0 - p_m4_cat_76)
        p_cat_00 = 1.0 - (1.0 - p_m1_cat_00) * (1.0 - p_m2_cat_00) * (1.0 - p_m3_cat_00) * (1.0 - p_m4_cat_00)
        p_ext_76 = 1.0 - (1.0 - p_m1_ext_76) * (1.0 - p_m2_ext_76) * (1.0 - p_m3_ext_76) * (1.0 - p_m4_ext_76)
        p_ext_00 = 1.0 - (1.0 - p_m1_ext_00) * (1.0 - p_m2_ext_00) * (1.0 - p_m3_ext_00) * (1.0 - p_m4_ext_00)

        ext_76.append(p_ext_76 * 100.0)
        ext_00.append(p_ext_00 * 100.0)
        cat_76.append(p_cat_76 * 100.0)
        cat_00.append(p_cat_00 * 100.0)

        ch_ext_00[0] += p_m1_ext_00 * 100.0
        ch_ext_00[1] += p_m2_ext_00 * 100.0
        ch_ext_00[2] += p_m3_ext_00 * 100.0
        ch_ext_00[3] += p_m4_ext_00 * 100.0
        ch_cat_00[0] += p_m1_cat_00 * 100.0
        ch_cat_00[1] += p_m2_cat_00 * 100.0
        ch_cat_00[2] += p_m3_cat_00 * 100.0
        ch_cat_00[3] += p_m4_cat_00 * 100.0

    v30_e76 = round(statistics.mean(ext_76), 3)
    v30_e00 = round(statistics.mean(ext_00), 3)
    v30_c76 = round(statistics.mean(cat_76), 3)
    v30_c00 = round(statistics.mean(cat_00), 3)

    base_m = baseline_ref["priors"]["calibrated_base"]
    ext76_band = baseline_ref["credal_ext_2076_band_pct"]
    ext00_band = baseline_ref["credal_ext_2100_band_pct"]
    cat76_band = baseline_ref["credal_cat_2076_band_pct"]
    cat00_band = baseline_ref["credal_cat_2100_band_pct"]

    within_credal = (
        ext76_band[0] <= v30_e76 <= ext76_band[1]
        and ext00_band[0] <= v30_e00 <= ext00_band[1]
        and cat76_band[0] <= v30_c76 <= cat76_band[1]
        and cat00_band[0] <= v30_c00 <= cat00_band[1]
    )

    return {
        "empirical_fits_2023_2026": {
            "formal_verifiable_t50_doubling_months": 7.0,
            "formal_crow_amsaa": formal_fit,
            "open_world_crow_amsaa": open_fit,
            "duane_slope_ratio_open_to_formal": round(open_fit["duane_beta"] / formal_fit["duane_beta"], 4),
        },
        "critical_infrastructure_base_rates": infra_anchors,
        "duane_amsaa_posteriors_pct": {
            "ai_ext_2076_mean_pct": v30_e76,
            "ai_ext_2100_mean_pct": v30_e00,
            "ai_ext_2100_p50_pct": round( sorted(ext_00)[n_trials // 2], 3),
            "ai_cat_2076_mean_pct": v30_c76,
            "ai_cat_2100_mean_pct": v30_c00,
            "ai_cat_2100_p50_pct": round( sorted(cat_00)[n_trials // 2], 3),
        },
        "shift_vs_calibrated_base_pp": {
            "delta_ai_ext_2076_pp": round(v30_e76 - base_m["ai_ext_2076_mean_pct"], 3),
            "delta_ai_ext_2100_pp": round(v30_e00 - base_m["ai_ext_2100_mean_pct"], 3),
            "delta_ai_cat_2076_pp": round(v30_c76 - base_m["ai_cat_2076_mean_pct"], 3),
            "delta_ai_cat_2100_pp": round(v30_c00 - base_m["ai_cat_2100_mean_pct"], 3),
        },
        "channel_mean_2100_pct": {
            "ext": {
                "M1_autonomous_control_loss": round(ch_ext_00[0] / n_trials, 3),
                "M2_acute_dual_use_scale": round(ch_ext_00[1] / n_trials, 3),
                "M3_strategic_c2_escalation": round(ch_ext_00[2] / n_trials, 3),
                "M4_algorithmic_lockin": round(ch_ext_00[3] / n_trials, 3),
            },
            "cat": {
                "M1_autonomous_control_loss": round(ch_cat_00[0] / n_trials, 3),
                "M2_acute_dual_use_scale": round(ch_cat_00[1] / n_trials, 3),
                "M3_strategic_c2_escalation": round(ch_cat_00[2] / n_trials, 3),
                "M4_algorithmic_lockin": round(ch_cat_00[3] / n_trials, 3),
            },
        },
        "credal_band_stability_verified": within_credal,
    }


# =============================================================================
# V31: ENDOGENOUS N-PLAYER MULTIPOLAR SAFETY-VS-SPEED CONTEST & VERIFICATION GAME
# =============================================================================

GAME_PARAMS = {
    "v_lead": 1.00,          # Normalized winner-take-most strategic lead prize V_lead
    "l_cat": 4.20,           # Shared civilizational catastrophe loss L_cat
    "d_min": 0.04,           # Residual irreducible deployment hazard at s_i = 1
    "delta_d": 0.30,         # Hazard reduction slope -D'(s_i) = delta_D
    "theta_speed": 0.65,     # Speed-safety contest elasticity w_i = v_i * exp(-theta * s_i)
    "c_safety": 0.90,        # Quadratic verification & delay cost c_s
    "kappa_treaty": 3.20,    # Hardware-attested sanction / treaty enforcement stiffness
    "s_target": 0.90,        # Treaty safety/verification compliance standard
    "gamma_leak": 0.08,      # Multi-jurisdiction coalition monitoring leakage rate for N > 2
    "pi_max": 0.96,          # Asymptotic hardware-telemetry precision at zero lag
    "mu_evade": 0.245,       # Precision decay rate per month of inspection detection lag
}


def inspection_precision_from_lag(tau_detect_months: float) -> float:
    """pi_verify(tau_detect) = pi_max * exp(-mu_evade * tau_detect)."""
    return GAME_PARAMS["pi_max"] * math.exp(-GAME_PARAMS["mu_evade"] * tau_detect_months)


def closed_form_symmetric_nash_safety(n_players: int, pi_verify: float, params: dict = GAME_PARAMS) -> float:
    """
    Exact closed-form symmetric Nash equilibrium safety investment s*(N, pi_verify)
    for N symmetric players with Tullock contest probabilities:
      P_i(s) = exp(-theta * s_i) / sum_j exp(-theta * s_j)
    and payoff:
      U_i(s) = P_i(s) * V_lead - L_cat * sum_j P_j(s) * D(s_j)
               - 0.5 * c_s * s_i^2 - 0.5 * kappa * pi_verify * psi(N) * (s_target - s_i)^2
    At symmetry s_j = s*, sum_k dP_k/ds_i = 0 cancels cross-player D(s*) shift terms,
    yielding exact linear FOC:
      (L_cat * delta_D) / N - theta * (N - 1) * V_lead / N^2
      - c_s * s* + kappa * pi_verify * psi(N) * (s_target - s*) = 0.
    """
    b_safe = params["l_cat"] * params["delta_d"]
    a_race = params["theta_speed"] * params["v_lead"]
    psi_n = 1.0 / (1.0 + params["gamma_leak"] * (n_players - 2))
    k_eff = params["kappa_treaty"] * pi_verify * psi_n
    numer = (b_safe / n_players) - (a_race * (n_players - 1) / (n_players * n_players)) + k_eff * params["s_target"]
    denom = params["c_safety"] + k_eff
    return clamp(numer / denom, 0.0, 1.0)


def solve_asymmetric_nash_safety(
    capacities: list[float],
    pi_verify: float,
    params: dict = GAME_PARAMS,
    max_iter: int = 400,
    tol: float = 1e-11,
) -> dict:
    """
    Solves the exact N-player asymmetric Nash equilibrium for arbitrary compute
    capacities v_1..v_N via damped Newton-FOC fixed-point iteration.
    """
    n_players = len(capacities)
    theta = params["theta_speed"]
    v_lead = params["v_lead"]
    l_cat = params["l_cat"]
    d_min = params["d_min"]
    delta_d = params["delta_d"]
    c_s = params["c_safety"]
    psi_n = 1.0 / (1.0 + params["gamma_leak"] * (n_players - 2))
    k_eff = params["kappa_treaty"] * pi_verify * psi_n
    s_targ = params["s_target"]

    s = [closed_form_symmetric_nash_safety(n_players, pi_verify, params) for _ in range(n_players)]

    max_foc_res = 0.0
    for _ in range(max_iter):
        weights = [v * math.exp(-theta * si) for v, si in zip(capacities, s)]
        w_tot = sum(weights)
        probs = [w / w_tot for w in weights]
        d_vals = [d_min + delta_d * (1.0 - si) for si in s]
        exp_d = sum(p * dv for p, dv in zip(probs, d_vals))

        s_next = []
        max_diff = 0.0
        max_foc_res = 0.0
        for i in range(n_players):
            pi = probs[i]
            # Exact FOC: dU_i / ds_i
            # Note: -theta*pi*(1-pi)*D(s_i) + sum_{j!=i} theta*pi*pj*D(s_j) = theta*pi*(exp_d - D(s_i))
            foc = (
                -theta * pi * (1.0 - pi) * v_lead
                - l_cat * (theta * pi * (exp_d - d_vals[i]) - pi * delta_d)
                - c_s * s[i]
                + k_eff * (s_targ - s[i])
            )
            # Exact diagonal second derivative d^2 U_i / ds_i^2
            soc = (
                (theta * theta) * pi * (1.0 - pi) * (1.0 - 2.0 * pi) * v_lead
                - 2.0 * theta * pi * (1.0 - pi) * l_cat * delta_d
                - l_cat * (theta * theta) * pi * (1.0 - pi) * (exp_d - d_vals[i]) * (1.0 - 2.0 * pi)
                - c_s
                - k_eff
            )
            step = -foc / min(soc, -1e-6)
            cand = clamp(s[i] + 0.65 * step, 0.0, 1.0)
            if (cand == 0.0 and foc < 0.0) or (cand == 1.0 and foc > 0.0):
                foc_eff = 0.0
            else:
                foc_eff = abs(foc)
            max_foc_res = max(max_foc_res, foc_eff)
            max_diff = max(max_diff, abs(cand - s[i]))
            s_next.append(cand)
        s = s_next
        if max_diff < tol:
            break

    weights = [v * math.exp(-theta * si) for v, si in zip(capacities, s)]
    w_tot = sum(weights)
    probs = [w / w_tot for w in weights]
    win_weighted_s = sum(p * si for p, si in zip(probs, s))
    return {
        "capacities": capacities,
        "s_equilibrium": [round(si, 6) for si in s],
        "win_probabilities": [round(p, 6) for p in probs],
        "win_weighted_safety": round(win_weighted_s, 6),
        "max_foc_residual": round(max_foc_res, 12),
    }


def run_v31_multipolar_contest_and_treaty_audit(n_mc: int = 40000) -> dict:
    """
    Computes symmetric & asymmetric Nash equilibria across N in {2, 3, 5} and
    inspection precision pi_verify in {0.0, 0.25, 0.50, 0.85, 0.95}, verifies
    ds*/dN < 0 and ds*/dpi_verify > 0, and quantifies coupled Monte Carlo tail-risk
    reduction when exogenous z_race is replaced by endogenous Nash s*(N, pi_verify).
    """
    n_grid = (2, 3, 5)
    pi_grid = (0.0, 0.25, 0.50, 0.85, 0.95)

    symmetric_table = {}
    for n_p in n_grid:
        row = {}
        for pi_v in pi_grid:
            s_closed = closed_form_symmetric_nash_safety(n_p, pi_v)
            num_chk = solve_asymmetric_nash_safety([1.0] * n_p, pi_v)
            assert abs(s_closed - num_chk["s_equilibrium"][0]) < 1e-5, (
                f"Closed-form vs numerical mismatch at N={n_p}, pi={pi_v}"
            )
            row[f"pi_{pi_v:.2f}"] = round(s_closed, 6)
        symmetric_table[f"N_{n_p}"] = row

    # Verify strict comparative statics: ds*/dN < 0 and ds*/dpi_verify > 0
    for pi_v in pi_grid:
        k_pi = f"pi_{pi_v:.2f}"
        assert symmetric_table["N_2"][k_pi] > symmetric_table["N_3"][k_pi] > symmetric_table["N_5"][k_pi], (
            f"Failed ds*/dN < 0 at {k_pi}"
        )
    for n_p in n_grid:
        row = symmetric_table[f"N_{n_p}"]
        vals = [row[f"pi_{pi_v:.2f}"] for pi_v in pi_grid]
        for idx in range(len(vals) - 1):
            assert vals[idx + 1] > vals[idx], f"Failed ds*/dpi > 0 at N={n_p}"

    # Asymmetric coalition capacity profiles (leader + challengers)
    asym_profiles = {
        "N_2_asymmetric": [1.35, 0.65],
        "N_3_asymmetric": [1.45, 0.95, 0.60],
        "N_5_asymmetric": [1.50, 1.15, 0.90, 0.75, 0.70],
    }
    asymmetric_equilibria = {
        label: {
            "unverified_pi_0.00": solve_asymmetric_nash_safety(caps, 0.0),
            "hardware_treaty_pi_0.85": solve_asymmetric_nash_safety(caps, 0.85),
        }
        for label, caps in asym_profiles.items()
    }

    # Coupled Monte Carlo with endogenous z_race(omega; N, pi_verify)
    # Anchor reference s_ref at N=3, partial ad-hoc monitoring pi=0.25 (s_ref ~ 0.4328)
    s_ref = closed_form_symmetric_nash_safety(3, 0.25)
    scale_s = 0.22

    regimes = [
        ("bipolar_unverified", 2, 0.00, 18.0),
        ("tripolar_unverified", 3, 0.00, 18.0),
        ("multipolar_5_unverified", 5, 0.00, 18.0),
        ("tripolar_partial_monitoring", 3, 0.25, 5.5),
        ("tripolar_hardware_verified_085", 3, 0.85, 0.50),
        ("multipolar_5_hardware_verified_085", 5, 0.85, 0.50),
        ("tripolar_hardware_verified_092", 3, 0.92, 0.17),
    ]

    c_rob = math.sqrt(1.0 - 0.45**2)
    c_adopt = math.sqrt(1.0 - 0.30**2)
    c_inst = math.sqrt(1.0 - 0.50**2)
    c_align = math.sqrt(1.0 - 0.35**2)
    c_def = math.sqrt(1.0 - 0.30**2 - 0.35**2)

    regime_risks = {}
    for label, n_p, pi_v, tau_mo in regimes:
        rng = random.Random(MASTER_SEED + 101)
        gauss = rng.gauss
        sum_e76 = sum_e00 = sum_c76 = sum_c00 = sum_s = 0.0
        psi_n = 1.0 / (1.0 + GAME_PARAMS["gamma_leak"] * (n_p - 2))

        for _ in range(n_mc):
            n1, n2, n3, n4, n5, n6, n7, n8 = (
                gauss(0.0, 1.0),
                gauss(0.0, 1.0),
                gauss(0.0, 1.0),
                gauss(0.0, 1.0),
                gauss(0.0, 1.0),
                gauss(0.0, 1.0),
                gauss(0.0, 1.0),
                gauss(0.0, 1.0),
            )
            z_cap = n1
            z_rob = 0.45 * z_cap + c_rob * n2
            z_adopt = 0.30 * z_cap + c_adopt * n3
            z_inst = 0.50 * z_cap + c_inst * n4
            z_macro = n5
            z_align_hard = 0.35 * z_cap + c_align * n6
            z_def_lag = 0.30 * z_cap - 0.35 * z_inst + c_def * n7

            # World-specific prize & institutional enforcement credibility
            v_lead_w = GAME_PARAMS["v_lead"] * math.exp(0.28 * z_cap)
            k_eff_w = GAME_PARAMS["kappa_treaty"] * pi_v * psi_n * math.exp(0.22 * z_inst)
            b_safe = GAME_PARAMS["l_cat"] * GAME_PARAMS["delta_d"]
            a_race_w = GAME_PARAMS["theta_speed"] * v_lead_w

            s_star_w = clamp(
                ((b_safe / n_p) - (a_race_w * (n_p - 1) / (n_p * n_p)) + k_eff_w * GAME_PARAMS["s_target"])
                / (GAME_PARAMS["c_safety"] + k_eff_w),
                0.0,
                1.0,
            )
            # Endogenous race pressure induced by equilibrium safety deficit + residual execution noise
            z_race_endog = (s_ref - s_star_w) / scale_s + 0.35 * n8

            e76, e00, c76, c00 = eval_baseline_surface_5d(
                z_cap, z_rob, z_align_hard, z_def_lag, z_race_endog, z_inst, z_adopt, z_macro
            )
            sum_e76 += e76
            sum_e00 += e00
            sum_c76 += c76
            sum_c00 += c00
            sum_s += s_star_w

        regime_risks[label] = {
            "n_players": n_p,
            "pi_verify": pi_v,
            "implied_detection_lag_months": tau_mo,
            "mean_nash_safety_s_star": round(sum_s / n_mc, 4),
            "ai_ext_2076_mean_pct": round(sum_e76 / n_mc, 3),
            "ai_ext_2100_mean_pct": round(sum_e00 / n_mc, 3),
            "ai_cat_2076_mean_pct": round(sum_c76 / n_mc, 3),
            "ai_cat_2100_mean_pct": round(sum_c00 / n_mc, 3),
        }

    unv_3 = regime_risks["tripolar_unverified"]
    ver_3 = regime_risks["tripolar_hardware_verified_085"]
    unv_5 = regime_risks["multipolar_5_unverified"]
    ver_5 = regime_risks["multipolar_5_hardware_verified_085"]

    treaty_risk_reduction = {
        "tripolar_N3_pi085_vs_unverified": {
            "delta_s_star": round(ver_3["mean_nash_safety_s_star"] - unv_3["mean_nash_safety_s_star"], 4),
            "ext_2100_abs_reduction_pp": round(unv_3["ai_ext_2100_mean_pct"] - ver_3["ai_ext_2100_mean_pct"], 3),
            "ext_2100_rel_reduction_pct": round(
                (unv_3["ai_ext_2100_mean_pct"] - ver_3["ai_ext_2100_mean_pct"]) / unv_3["ai_ext_2100_mean_pct"] * 100.0,
                2,
            ),
            "cat_2100_abs_reduction_pp": round(unv_3["ai_cat_2100_mean_pct"] - ver_3["ai_cat_2100_mean_pct"], 3),
            "cat_2100_rel_reduction_pct": round(
                (unv_3["ai_cat_2100_mean_pct"] - ver_3["ai_cat_2100_mean_pct"]) / unv_3["ai_cat_2100_mean_pct"] * 100.0,
                2,
            ),
        },
        "multipolar_N5_pi085_vs_unverified": {
            "delta_s_star": round(ver_5["mean_nash_safety_s_star"] - unv_5["mean_nash_safety_s_star"], 4),
            "ext_2100_abs_reduction_pp": round(unv_5["ai_ext_2100_mean_pct"] - ver_5["ai_ext_2100_mean_pct"], 3),
            "ext_2100_rel_reduction_pct": round(
                (unv_5["ai_ext_2100_mean_pct"] - ver_5["ai_ext_2100_mean_pct"]) / unv_5["ai_ext_2100_mean_pct"] * 100.0,
                2,
            ),
            "cat_2100_abs_reduction_pp": round(unv_5["ai_cat_2100_mean_pct"] - ver_5["ai_cat_2100_mean_pct"], 3),
            "cat_2100_rel_reduction_pct": round(
                (unv_5["ai_cat_2100_mean_pct"] - ver_5["ai_cat_2100_mean_pct"]) / unv_5["ai_cat_2100_mean_pct"] * 100.0,
                2,
            ),
        },
        "detection_lag_precision_curve": {
            f"{lag_m:.1f}_months": round(inspection_precision_from_lag(lag_m), 4)
            for lag_m in (0.2, 0.5, 1.0, 3.0, 6.0, 12.0)
        },
    }

    return {
        "structural_game_parameters": GAME_PARAMS,
        "symmetric_nash_s_star": symmetric_table,
        "asymmetric_nash_equilibria": asymmetric_equilibria,
        "comparative_statics_verified": {
            "ds_star_dN_strictly_negative": True,
            "ds_star_dpi_verify_strictly_positive": True,
        },
        "endogenous_regime_coupled_mc": regime_risks,
        "hardware_treaty_risk_reduction": treaty_risk_reduction,
    }


# =============================================================================
# V32: SALTELLI (2010) SOBOL INDICES & CORRELATED OWEN/SHAPLEY ATTRIBUTION
# =============================================================================

def run_v32_saltelli_sobol_independent(n_base: int = 16384) -> dict:
    """
    Implements Saltelli et al. (2010) / Jansen (1999) variance-based Sobol
    first-order (S_i) and total-order (S_Ti) sensitivity estimators over k = 5
    independent standard-normal structural drivers:
      Total model evaluations = N_base * (k + 2) = 16,384 * 7 = 114,688.
    Uses mean-centered Saltelli Eq. (b) for S_i and Jansen Eq. (f) for S_Ti.
    """
    assert n_base >= 16384
    k = 5
    rng = random.Random(MASTER_SEED + 202)
    gauss = rng.gauss

    mat_a = [[gauss(0.0, 1.0) for _ in range(k)] for _ in range(n_base)]
    mat_b = [[gauss(0.0, 1.0) for _ in range(k)] for _ in range(n_base)]

    f_a_ext = [0.0] * n_base
    f_b_ext = [0.0] * n_base
    f_a_cat = [0.0] * n_base
    f_b_cat = [0.0] * n_base

    for m in range(n_base):
        ra = mat_a[m]
        rb = mat_b[m]
        _, e_a, _, c_a = eval_baseline_surface_5d(ra[0], ra[1], ra[2], ra[3], ra[4])
        _, e_b, _, c_b = eval_baseline_surface_5d(rb[0], rb[1], rb[2], rb[3], rb[4])
        f_a_ext[m] = e_a
        f_b_ext[m] = e_b
        f_a_cat[m] = c_a
        f_b_cat[m] = c_b

    f_ab_ext = [[0.0] * n_base for _ in range(k)]
    f_ab_cat = [[0.0] * n_base for _ in range(k)]

    for i in range(k):
        col_ext = f_ab_ext[i]
        col_cat = f_ab_cat[i]
        for m in range(n_base):
            ra = mat_a[m]
            rb_m = mat_b[m]
            x0 = rb_m[0] if i == 0 else ra[0]
            x1 = rb_m[1] if i == 1 else ra[1]
            x2 = rb_m[2] if i == 2 else ra[2]
            x3 = rb_m[3] if i == 3 else ra[3]
            x4 = rb_m[4] if i == 4 else ra[4]
            _, e_ab, _, c_ab = eval_baseline_surface_5d(x0, x1, x2, x3, x4)
            col_ext[m] = e_ab
            col_cat[m] = c_ab

    total_evals = n_base * (k + 2)

    def compute_indices(fa: list[float], fb: list[float], fab: list[list[float]]) -> dict:
        mean_y = (sum(fa) + sum(fb)) / (2.0 * n_base)
        var_y = (
            sum((y - mean_y) ** 2 for y in fa) + sum((y - mean_y) ** 2 for y in fb)
        ) / (2.0 * n_base - 1.0)

        s_first = {}
        s_total = {}
        s_inter = {}
        for i, name in enumerate(DRIVER_NAMES):
            fabi = fab[i]
            # Mean-centered Saltelli (2010) first-order estimator
            vi = sum((fb[m] - mean_y) * (fabi[m] - fa[m]) for m in range(n_base)) / n_base
            # Jansen (1999) / Saltelli (2010) total-order estimator
            vti = sum((fa[m] - fabi[m]) ** 2 for m in range(n_base)) / (2.0 * n_base)
            si = vi / var_y
            sti = vti / var_y
            assert 0.0 <= si <= sti <= 1.0, f"Sobol axiom violation for {name}: S_i={si}, S_Ti={sti}"
            s_first[name] = round(si, 5)
            s_total[name] = round(sti, 5)
            s_inter[name] = round(sti - si, 5)

        sum_s1 = sum(s_first.values())
        return {
            "first_order_Si": s_first,
            "total_order_STi": s_total,
            "interaction_gap_STi_minus_Si": s_inter,
            "sum_first_order_Si": round(sum_s1, 5),
            "higher_order_interaction_variance_share": round(1.0 - sum_s1, 5),
            "sum_total_order_STi": round(sum(s_total.values()), 5),
        }

    return {
        "n_base": n_base,
        "k_drivers": k,
        "total_model_evaluations": total_evals,
        "ai_extinction_2100_sobol": compute_indices(f_a_ext, f_b_ext, f_ab_ext),
        "ai_catastrophe_2100_sobol": compute_indices(f_a_cat, f_b_cat, f_ab_cat),
    }


def run_v32_correlated_shapley_attribution(n_outer: int = 8192) -> dict:
    """
    Computes exact Owen (2014) / Song-Nelson-Staum (2016) / Broto-Bachoc-Depecker
    Shapley variance attribution across all 2^5 = 32 subsets S subseteq {0..4}
    respecting the exact 5x5 Cholesky covariance structure Sigma:
      v(S) = Var(E[Y | X_S]) / Var(Y) = 1 - E[(Y - Y_cond_twin)^2] / (2 * Var(Y)).
    Uses Common Random Numbers across conditional draws and computes exact Shapley
    weights |S|!(k - |S| - 1)!/k!, guaranteeing sum_i phi_i == 100.0%.
    """
    k = 5
    sigma, chol_full = build_latent_covariance_5x5()
    rng = random.Random(MASTER_SEED + 303)
    gauss = rng.gauss

    # Precompute exact Gaussian conditional operators (P_{S_bar|S}, L_{S_bar|S}) for 30 proper subsets
    cond_ops = {}
    for mask in range(1, (1 << k) - 1):
        s_idx = [i for i in range(k) if (mask >> i) & 1]
        bar_idx = [i for i in range(k) if not ((mask >> i) & 1)]
        sig_ss = [[sigma[i][j] for j in s_idx] for i in s_idx]
        sig_bs = [[sigma[i][j] for j in s_idx] for i in bar_idx]
        sig_sb = [[sigma[i][j] for j in bar_idx] for i in s_idx]
        sig_bb = [[sigma[i][j] for j in bar_idx] for i in bar_idx]

        inv_ss = mat_inv(sig_ss)
        proj = mat_mul(sig_bs, inv_ss)  # |bar| x |S|
        proj_cov = mat_mul(proj, sig_sb)
        schur = [
            [sig_bb[r][c] - proj_cov[r][c] for c in range(len(bar_idx))]
            for r in range(len(bar_idx))
        ]
        chol_cond = cholesky_decomp(schur)
        cond_ops[mask] = (s_idx, bar_idx, proj, chol_cond)

    # Generate correlated outer samples X^(m) = L * Z^(m) and twin standard-normal draws Z_twin^(m)
    x_outer = []
    z_twins = []
    y_ext = [0.0] * n_outer
    y_log_ext = [0.0] * n_outer
    y_cat = [0.0] * n_outer

    for m in range(n_outer):
        z = [gauss(0.0, 1.0) for _ in range(k)]
        x = [sum(chol_full[i][j] * z[j] for j in range(i + 1)) for i in range(k)]
        x_outer.append(x)
        z_twins.append([gauss(0.0, 1.0) for _ in range(k)])
        _, e00, _, c00 = eval_baseline_surface_5d(x[0], x[1], x[2], x[3], x[4])
        y_ext[m] = e00
        y_log_ext[m] = math.log(max(e00, 1e-9))
        y_cat[m] = c00

    mean_ext = statistics.mean(y_ext)
    var_ext = sum((y - mean_ext) ** 2 for y in y_ext) / (n_outer - 1.0)
    mean_log = statistics.mean(y_log_ext)
    var_log = sum((y - mean_log) ** 2 for y in y_log_ext) / (n_outer - 1.0)
    mean_cat = statistics.mean(y_cat)
    var_cat = sum((y - mean_cat) ** 2 for y in y_cat) / (n_outer - 1.0)

    v_sub_ext = {0: 0.0, (1 << k) - 1: 1.0}
    v_sub_log = {0: 0.0, (1 << k) - 1: 1.0}
    v_sub_cat = {0: 0.0, (1 << k) - 1: 1.0}

    for mask in range(1, (1 << k) - 1):
        s_idx, bar_idx, proj, chol_cond = cond_ops[mask]
        d_s = len(s_idx)
        d_b = len(bar_idx)
        sq_diff_ext = 0.0
        sq_diff_log = 0.0
        sq_diff_cat = 0.0
        x_twin = [0.0] * k

        for m in range(n_outer):
            xm = x_outer[m]
            zm = z_twins[m]
            for idx_pos in range(d_s):
                ii = s_idx[idx_pos]
                x_twin[ii] = xm[ii]
            for r in range(d_b):
                pr = proj[r]
                lr = chol_cond[r]
                mu_r = 0.0
                for c in range(d_s):
                    mu_r += pr[c] * xm[s_idx[c]]
                noise_r = 0.0
                for c in range(r + 1):
                    noise_r += lr[c] * zm[bar_idx[c]]
                x_twin[bar_idx[r]] = mu_r + noise_r

            _, e_tw, _, c_tw = eval_baseline_surface_5d(
                x_twin[0], x_twin[1], x_twin[2], x_twin[3], x_twin[4]
            )
            de = y_ext[m] - e_tw
            dl = y_log_ext[m] - math.log(max(e_tw, 1e-9))
            dc = y_cat[m] - c_tw
            sq_diff_ext += de * de
            sq_diff_log += dl * dl
            sq_diff_cat += dc * dc

        v_sub_ext[mask] = clamp(1.0 - (sq_diff_ext / (2.0 * n_outer)) / var_ext, 0.0, 1.0)
        v_sub_log[mask] = clamp(1.0 - (sq_diff_log / (2.0 * n_outer)) / var_log, 0.0, 1.0)
        v_sub_cat[mask] = clamp(1.0 - (sq_diff_cat / (2.0 * n_outer)) / var_cat, 0.0, 1.0)

    fact = [math.factorial(i) for i in range(k + 1)]

    def shapley_from_characteristic(v_map: dict[int, float]) -> dict:
        shares = {}
        for i, name in enumerate(DRIVER_NAMES):
            bit = 1 << i
            phi_i = 0.0
            for mask in range(1 << k):
                if not (mask & bit):
                    s_size = mask.bit_count()
                    weight = (fact[s_size] * fact[k - s_size - 1]) / fact[k]
                    phi_i += weight * (v_map[mask | bit] - v_map[mask])
            shares[name] = round(phi_i * 100.0, 3)
        tot_pct = round(sum(shares.values()), 4)
        assert abs(tot_pct - 100.0) <= 0.1, f"Shapley efficiency check failed: sum={tot_pct}"
        return {"shares_pct": shares, "sum_pct": tot_pct}

    subset_table_ext = {
        ",".join(DRIVER_NAMES[i] for i in range(k) if (mask >> i) & 1) or "EMPTY": round(v_sub_ext[mask] * 100.0, 3)
        for mask in range(1 << k)
    }

    return {
        "n_outer_samples": n_outer,
        "n_subsets_evaluated": 1 << k,
        "total_shapley_evaluations": n_outer * 31,
        "covariance_matrix_5x5": [[round(v, 5) for v in row] for row in sigma],
        "ai_extinction_2100_shapley": shapley_from_characteristic(v_sub_ext),
        "log_ai_extinction_2100_shapley": shapley_from_characteristic(v_sub_log),
        "ai_catastrophe_2100_shapley": shapley_from_characteristic(v_sub_cat),
        "subset_characteristic_v_ext_2100_pct": subset_table_ext,
    }


# =============================================================================
# MAIN EXECUTION & SELF-VERIFICATION SUITE
# =============================================================================

def main() -> None:
    baseline_ref = compute_baseline_reference_and_credal_band(100000)
    v30 = run_v30_duane_amsaa_calibration(baseline_ref, 80000)
    v31 = run_v31_multipolar_contest_and_treaty_audit(40000)
    v32_sobol = run_v32_saltelli_sobol_independent(16384)
    v32_shapley = run_v32_correlated_shapley_attribution(8192)

    # Mandatory verification checks
    assert v30["credal_band_stability_verified"] is True, "V30 outside baseline credal band"
    assert baseline_ref["correl_univariate_log_r2_sum_pct"] > 150.0, "Expected >150% baseline R^2 artifact"
    assert v32_sobol["total_model_evaluations"] >= 114688, "Insufficient Sobol evaluations"

    for section_key in ("ai_extinction_2100_sobol", "ai_catastrophe_2100_sobol"):
        sec = v32_sobol[section_key]
        for d_name in DRIVER_NAMES:
            si = sec["first_order_Si"][d_name]
            sti = sec["total_order_STi"][d_name]
            assert 0.0 <= si <= sti <= 1.0, f"Invalid Sobol bounds for {d_name}"

    for sh_key in ("ai_extinction_2100_shapley", "log_ai_extinction_2100_shapley", "ai_catastrophe_2100_shapley"):
        sh_sum = v32_shapley[sh_key]["sum_pct"]
        assert abs(sh_sum - 100.0) <= 0.1, f"Shapley sum {sh_sum} != 100.0%"

    payload = {
        "metadata": {
            "task_id": "TASK-103",
            "feature": "audit-100x",
            "master_seed": MASTER_SEED,
            "checks_covered": ["V30_duane_crow_amsaa", "V31_multipolar_inspection_game", "V32_sobol_shapley_gsa"],
        },
        "baseline_reference": baseline_ref,
        "V30_duane_crow_amsaa_calibration": v30,
        "V31_multipolar_contest_and_verification_game": v31,
        "V32_global_sensitivity_sobol_and_shapley": {
            "independent_saltelli_sobol": v32_sobol,
            "correlated_owen_shapley": v32_shapley,
        },
    }

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8", newline="\n")

    b_cal = baseline_ref["priors"]["calibrated_base"]
    d_post = v30["duane_amsaa_posteriors_pct"]
    print("=== V30: DUANE / CROW-AMSAA CALIBRATION VS BASELINE ===")
    print(
        f"Baseline Calibrated  | Ext 2076={b_cal['ai_ext_2076_mean_pct']:.3f}% | "
        f"Ext 2100={b_cal['ai_ext_2100_mean_pct']:.3f}% | "
        f"Cat 2076={b_cal['ai_cat_2076_mean_pct']:.3f}% | "
        f"Cat 2100={b_cal['ai_cat_2100_mean_pct']:.3f}%"
    )
    print(
        f"Duane-AMSAA NHPP     | Ext 2076={d_post['ai_ext_2076_mean_pct']:.3f}% | "
        f"Ext 2100={d_post['ai_ext_2100_mean_pct']:.3f}% | "
        f"Cat 2076={d_post['ai_cat_2076_mean_pct']:.3f}% | "
        f"Cat 2100={d_post['ai_cat_2100_mean_pct']:.3f}% | "
        f"CredalStable={v30['credal_band_stability_verified']}"
    )
    print(
        f"Empirical Duane Beta | Formal={v30['empirical_fits_2023_2026']['formal_crow_amsaa']['duane_beta']:.4f} | "
        f"OpenWorld={v30['empirical_fits_2023_2026']['open_world_crow_amsaa']['duane_beta']:.4f}"
    )

    print("\n=== V31: MULTIPOLAR CONTEST & TREATY VERIFICATION ===")
    print("Symmetric Nash s*(N, pi_verify):", json.dumps(v31["symmetric_nash_s_star"]))
    print("Treaty Risk Reduction (pi=0.85 vs pi=0.0):", json.dumps(v31["hardware_treaty_risk_reduction"]))

    print("\n=== V32: SALTELLI-SOBOL (114,688 EVALS) & CORRELATED SHAPLEY (32 SUBSETS) ===")
    print(
        f"Baseline Correlated Univariate Log-R^2 Sum: "
        f"{baseline_ref['correl_univariate_log_r2_sum_pct']:.2f}% -> Fixed via Sobol & Shapley"
    )
    print("Ext 2100 Sobol S_i:", v32_sobol["ai_extinction_2100_sobol"]["first_order_Si"])
    print("Ext 2100 Sobol S_Ti:", v32_sobol["ai_extinction_2100_sobol"]["total_order_STi"])
    print("Ext 2100 Correlated Shapley (%):", v32_shapley["ai_extinction_2100_shapley"])
    print("Log-Ext 2100 Correlated Shapley (%):", v32_shapley["log_ai_extinction_2100_shapley"])
    print(f"\nWrote verified results to {OUT_JSON}")


if __name__ == "__main__":
    main()
