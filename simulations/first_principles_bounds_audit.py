import math

# 1. Corrected Adiabatic vs Standard CMOS with finite resonator Q and subthreshold leakage
def cmos_vs_realistic_adiabatic(alpha=0.15, c_gate_f=0.4e-15, v_dd=0.55, r_on_ohm=1500.0, i_leak_a=2.0e-9):
    print('=== 1. Realistic Adiabatic CMOS (Finite Q + Leakage) vs Standard 2nm/3nm CMOS ===')
    c_clk_f = 0.5 * c_gate_f
    for f_ghz in [0.05, 0.1, 0.25, 0.5, 1.0, 2.5]:
        f = f_ghz * 1e9
        tau = 1.0 / (4.0 * f)  # 4-phase trapezoidal clock ramp
        e_cmos_dyn = alpha * c_gate_f * (v_dd ** 2)
        e_leak = (i_leak_a * v_dd) / f
        e_cmos_tot = e_cmos_dyn + e_leak
        row = [f'f={f_ghz:4.2f} GHz | CMOS={e_cmos_tot*1e15:.4f} fJ (leak={e_leak*1e15:.4f} fJ)']
        for q_tank in [20.0, 40.0, 100.0]:
            e_chan = alpha * (2.0 * r_on_ohm * c_gate_f / tau) * c_gate_f * (v_dd ** 2)
            e_tank = (math.pi / (2.0 * q_tank)) * c_clk_f * (v_dd ** 2)
            e_adiab_tot = e_chan + e_tank + e_leak
            row.append(f'Adiab(Q={int(q_tank)})={e_adiab_tot*1e15:.4f} fJ ({e_adiab_tot/e_cmos_tot:.2f}x)')
        print(' | '.join(row))

# 2. Electrical vs Co-Packaged Optical Interconnect Distance Crossover
def interconnect_crossover():
    print('\n=== 2. Interconnect Energy & Latency vs Distance ===')
    # Repeated on-die/wafer Cu wire: c_w = 0.18 pF/mm, V = 0.55 V, repeater factor 1.35
    e_cu_wafer_pj_per_mm = 1.35 * 0.5 * 0.18 * (0.55 ** 2)  # pJ/bit/mm
    # Package/organic SerDes trace: ~0.08 pJ/bit/mm + 0.25 pJ/bit endpoint
    # 3D Hybrid Cu-Cu vertical bond (<5 um pitch, ~15 um TSV/pad): C ~ 2.5 fF, V = 0.5 V
    e_3d_bond_pj = 0.5 * 0.0025 * (0.5 ** 2)  # pJ/bit
    # Co-packaged optics (CW laser WPE=20%, 4.5 dB path loss, modulator+tuning+TIA+gearbox)
    for label, e_opt_fixed_pj in [('Optimistic CPO (0.45 pJ/b)', 0.45), ('Conservative CPO (1.10 pJ/b)', 1.10)]:
        l_star_mm = e_opt_fixed_pj / e_cu_wafer_pj_per_mm
        print(f'{label}: 3D-bond={e_3d_bond_pj:.5f} pJ/b | Wafer-Cu={e_cu_wafer_pj_per_mm:.4f} pJ/b/mm | Crossover L*={l_star_mm:.1f} mm')
    for dist_mm in [0.05, 2.0, 10.0, 25.0, 100.0, 300.0]:
        t_rc_ps = 32.0 * dist_mm
        t_smf_ps = 4.90 * dist_mm
        t_hcf_ps = 3.34 * dist_mm
        e_cu_pj = e_cu_wafer_pj_per_mm * dist_mm
        print(f'd={dist_mm:6.2f} mm | E_Cu={e_cu_pj:6.3f} pJ/b | t_RC={t_rc_ps:7.1f} ps | t_SMF={t_smf_ps:6.1f} ps | t_HCF={t_hcf_ps:6.1f} ps')

# 3. 3D Silicon Stack Thermal Flux Bound
def thermal_stack_bounds(delta_t_max_k=55.0):
    print('\n=== 3. 3D Stack Max Heat Flux (Delta_T_max = 55 K, thinned 15 um Si tiers) ===')
    # R''_tier = t_si / k_si + R''_bond; t_si=15e-6 m = 0.0015 cm, k_si=1.30 W/(cm*K)
    r_si_cm2_k_w = 0.0015 / 1.30
    r_bond_cm2_k_w = 0.005
    r_per_tier = r_si_cm2_k_w + r_bond_cm2_k_w
    for cool_name, h_w_cm2_k in [('Cold-Plate Liquid (h=2.5 W/cm2K)', 2.5), ('Embedded Si Microchannel (h=15.0 W/cm2K)', 15.0)]:
        r_conv = 1.0 / h_w_cm2_k
        for n_tiers in [1, 2, 4, 8]:
            # Bottom tier closest to cooler vs uniform power across n_tiers: R_eff = r_conv + (n_tiers + 1)/2 * r_per_tier
            r_eff_uniform = r_conv + 0.5 * (n_tiers + 1) * r_per_tier
            q_total_max = delta_t_max_k / r_eff_uniform
            q_per_active_tier = q_total_max / n_tiers
            print(f'{cool_name} | Active Logic Tiers={n_tiers} | Max Total Flux={q_total_max:6.1f} W/cm2 | Per-Tier={q_per_active_tier:6.1f} W/cm2')

# 4. Fano Inequality Exact-Recall Error Floor for Fixed-State NCM/SSM
def fano_exact_recall_floor():
    print('\n=== 4. Fano Exact-Recall Error Bound on 1M-Token Audit (M=50,000 facts x 64 bits = 3.2 Mbits) ===')
    total_info_bits = 50000 * 64
    for name, state_bytes in [
        ('Single LCM Concept Vector (d=4096 FP16)', 4096 * 2),
        ('16-Concept Workspace (16 x 4096 FP16)', 16 * 4096 * 2),
        ('Small Recurrent State (128 KB)', 128 * 1024),
        ('Large Recurrent/SSM State (16 MB, unindexed decay)', 16 * 1024 * 1024),
    ]:
        state_bits = state_bytes * 8
        p_err_min = max(0.0, 1.0 - (state_bits + 1.0) / total_info_bits)
        print(f'{name:50s} | Capacity={state_bytes/1024:8.1f} KB | Info-Theoretic Min Recall Error >= {p_err_min*100:5.1f}%')

# 5. Jevons Demand Elasticity Threshold for Human Labor Expansion vs Compression
def jevons_labor_threshold():
    print('\n=== 5. Task Cost Reduction (s) & AI Share (alpha_AI) -> Min Demand Elasticity (eps*) to Preserve Human Hours ===')
    for s in [2.0, 5.0, 10.0]:
        for alpha_ai in [0.30, 0.60, 0.85]:
            eps_star = -math.log(1.0 - alpha_ai) / math.log(s)
            print(f'Cost drop s={s:4.1f}x | AI task share={alpha_ai:4.2f} | Break-even demand elasticity eps*={eps_star:.3f}')

if __name__ == '__main__':
    cmos_vs_realistic_adiabatic()
    interconnect_crossover()
    thermal_stack_bounds()
    fano_exact_recall_floor()
    jevons_labor_threshold()
