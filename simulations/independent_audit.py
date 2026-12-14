import math

K_B = 1.380649e-23  # J/K
C_LIGHT = 2.99792458e8  # m/s
LN2 = math.log(2.0)

def landauer_j(temp_k: float) -> float:
    return K_B * temp_k * LN2

def carnot_cop(t_cold: float, t_hot: float = 300.0) -> float:
    return t_cold / (t_hot - t_cold)

def cryo_wall_multiplier(t_cold: float, frac_carnot: float = 0.25, t_hot: float = 300.0) -> float:
    cop_real = carnot_cop(t_cold, t_hot) * frac_carnot
    return 1.0 + (1.0 / cop_real)

def adiabatic_vs_cmos(c_f: float, v_dd: float, r_ohm: float, freq_hz: float) -> dict:
    e_cmos = 0.5 * c_f * (v_dd ** 2)
    tau = 0.5 / freq_hz
    factor = (2.0 * r_ohm * c_f) / tau
    e_adiabatic = factor * c_f * (v_dd ** 2)
    return {"e_cmos_fJ": e_cmos * 1e15, "e_adiabatic_fJ": e_adiabatic * 1e15, "ratio_adiab_to_cmos": e_adiabatic / e_cmos}

def adc_energy_pj(fom_walden_fj: float, enob: float) -> float:
    return (fom_walden_fj * (2.0 ** enob)) * 1e-3

def ncm_breakeven_k(c_enc_tok: float, c_dec_tok: float, c_concept_step: float, c_tok_step: float, p_retry_tok: float, p_retry_ncm: float) -> float:
    expected_mult_tok = 1.0 / (1.0 - p_retry_tok)
    expected_mult_ncm = 1.0 / (1.0 - p_retry_ncm)
    effective_tok_budget = (c_tok_step * expected_mult_tok / expected_mult_ncm) - c_enc_tok - c_dec_tok
    if effective_tok_budget <= 0:
        return float('inf')
    return c_concept_step / effective_tok_budget

def serial_reliability(step_rel: float, steps: int, verifier_cov: float = 0.0, max_retries: int = 3) -> float:
    p_fail = 1.0 - step_rel
    p_unrecoverable = p_fail * ((1.0 - verifier_cov) + verifier_cov * (p_fail ** max_retries))
    return (1.0 - p_unrecoverable) ** steps

if __name__ == '__main__':
    print('=== Landauer & Cryogenic Wall-Plug Bounds ===')
    for t, eff in [(300.0, 1.0), (77.0, 0.28), (40.0, 0.20), (4.2, 0.12)]:
        e_l = landauer_j(t)
        mult = 1.0 if t >= 300.0 else cryo_wall_multiplier(t, eff)
        print(f'T={t:5.1f} K | Landauer={e_l:.3e} J | Wall mult={mult:6.2f}x | Effective wall Landauer={e_l*mult:.3e} J')

    print('\n=== Adiabatic vs Standard CMOS Gate Switching (C=0.4 fF, Vdd=0.55 V, R=1.5 kOhm) ===')
    for f_ghz in [0.05, 0.2, 0.5, 1.0, 2.5, 5.0]:
        res = adiabatic_vs_cmos(0.4e-15, 0.55, 1500.0, f_ghz * 1e9)
        print(f'f={f_ghz:4.2f} GHz | CMOS={res["e_cmos_fJ"]:.4f} fJ | Adiabatic={res["e_adiabatic_fJ"]:.4f} fJ | Ratio={res["ratio_adiab_to_cmos"]:.3f}')

    print('\n=== Photonic/Analog ADC Conversion Energy (Walden FoM=15 fJ/conv-step) ===')
    for bits in [4, 6, 8, 10, 12]:
        print(f'ENOB={bits:2d} | E_ADC={adc_energy_pj(15.0, bits):.3f} pJ/sample')

    print('\n=== NCM Compression Break-Even k* Sweep ===')
    for ratio_step in [2.0, 4.0, 8.0]:
        for p_ncm in [0.05, 0.15, 0.30]:
            k_star = ncm_breakeven_k(0.08, 0.12, ratio_step, 1.0, 0.05, p_ncm)
            print(f'ConceptStep/TokStep={ratio_step:.1f}x, p_retry_ncm={p_ncm:.2f} -> min k*={k_star:.2f} tokens/concept')

    print('\n=== O-Ring Multi-Step Reliability (20 steps) ===')
    for r in [0.85, 0.92, 0.97, 0.99]:
        raw = serial_reliability(r, 20, verifier_cov=0.0)
        ver = serial_reliability(r, 20, verifier_cov=0.90, max_retries=3)
        print(f'Step r={r:.2f} | Unverified 20-step={raw:.3f} | With 90% verifier (3 retries)={ver:.3f}')
