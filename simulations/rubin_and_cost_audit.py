import dataclasses
import math
import pathlib
import sys

SIM_DIR = pathlib.Path(__file__).resolve().parent
if str(SIM_DIR) not in sys.path:
    sys.path.insert(0, str(SIM_DIR))
import hardware_model_sim as sim
import adversarial_sensitivity_audit as adv

hws = sim.build_hardware_platforms()
models = sim.build_models()
wls = sim.build_workloads()

# 1. Late-2026 Vera Rubin NVL72 16-GPU HBM4 Domain (H0_VR) & TPU7x Ironwood 32-pkg Slice (H0_TPU7)
h0_vr = sim.HardwareSpec(
    code='H0_VR',
    name='Vera Rubin NVL72 Domain (16x Rubin GPU, 3nm, HBM4 @ 20.5 TB/s/GPU + NVLink6)',
    temp_k=332.0,
    unit_flops_fp8=126.0e15,        # 16 * 17.5 PFLOPS dense FP8 * 0.45 sustained
    clk_ghz=2.15,
    e_flop_pj=0.24,
    sram_cap_bytes=1.5e9,
    sram_bw_bps=192.0e12,
    e_sram_pj_per_byte=1.7,
    dram_cap_bytes=16 * 288.0e9,    # 4.608 TB HBM4
    dram_bw_bps=16 * 20.5e12,       # 328 TB/s HBM4 (midpoint of 19.2-22 TB/s spec/blog)
    e_dram_pj_per_byte=18.0,        # ~2.25 pJ/bit 2048-bit HBM4
    fabric_bw_bps=16 * 1.65e12,     # 26.4 TB/s uni-dir NVLink 6
    e_fabric_pj_per_bit=1.15,
    hop_latency_s=380e-9,
    prop_speed_mps=1.5e8,
    characteristic_path_m=1.1,
    die_area_mm2=16 * 1650.0,
    max_flux_w_per_mm2=1.60,
    static_power_w=5600.0,          # 350 W static/idle per 1.8-2.3kW Rubin slice
    pue=1.10,
)

print('=== 1. LATE-2026 VERA RUBIN HBM4 (H0_VR) VS GB200 (H0) VS H2 & H3 ===')
for wc in ('W1', 'W2', 'W3'):
    r_h0_ref = sim.compute_pareto_and_loaded_metrics(hws['H0'], models['M_REF'], wls[wc])
    r_vr_ref = sim.compute_pareto_and_loaded_metrics(h0_vr, models['M_REF'], wls[wc])
    r_h2_ref = sim.compute_pareto_and_loaded_metrics(hws['H2'], models['M_REF'], wls[wc])
    r_h2_m9 = sim.compute_pareto_and_loaded_metrics(hws['H2'], models['M9'], wls[wc])
    r_vr_m9 = sim.compute_pareto_and_loaded_metrics(h0_vr, models['M9'], wls[wc])
    print(
        f"{wc} | Same-Model (M_REF) B=1: H0={r_h0_ref['b1_latency_s']:.4f}s, H0_VR={r_vr_ref['b1_latency_s']:.4f}s, H2={r_h2_ref['b1_latency_s']:.4f}s "
        f"(H2/H0={r_h0_ref['b1_latency_s']/r_h2_ref['b1_latency_s']:.1f}x, H2/VR={r_vr_ref['b1_latency_s']/r_h2_ref['b1_latency_s']:.1f}x)"
    )
    print(
        f"   | Co-Design (H2+M9 vs H0+M_REF / VR+M_REF): B=1 Lat={r_h2_m9['b1_latency_s']:.4f}s "
        f"({r_h0_ref['b1_latency_s']/r_h2_m9['b1_latency_s']:.1f}x vs H0, {r_vr_ref['b1_latency_s']/r_h2_m9['b1_latency_s']:.1f}x vs VR) | "
        f"LoadTput={r_h2_m9['loaded_tput_tasks_s']:.2f}/s ({r_h2_m9['loaded_tput_tasks_s']/r_h0_ref['loaded_tput_tasks_s']:.1f}x vs H0, {r_h2_m9['loaded_tput_tasks_s']/r_vr_ref['loaded_tput_tasks_s']:.1f}x vs VR) | "
        f"LoadE={r_h2_m9['loaded_energy_j']:.1f}J ({r_h0_ref['loaded_energy_j']/r_h2_m9['loaded_energy_j']:.1f}x vs H0, {r_vr_ref['loaded_energy_j']/r_h2_m9['loaded_energy_j']:.1f}x vs VR)"
    )

# 2. Murphy Yield & 3-Year TCO / CapEx Model for H0, H0_VR, H1, H2, H3
print('\n=== 2. WAFER YIELD, SYSTEM POWER, CAPEX, AND 3-YEAR TCO ($ / 1M VERIFIED W3 TASKS) ===')
def murphy_yield(area_cm2: float, d0_per_cm2: float) -> float:
    x = area_cm2 * d0_per_cm2
    return ((1.0 - math.exp(-x)) / x) ** 2 if x > 1e-6 else 1.0

# Disaggregated KGD tile for H2: 360 mm2 (3.6 cm2) 2nm logic die (D0=0.07/cm2) + 3D-SRAM KGD (D0=0.04/cm2) + 99.2% SoIC bond yield per tile
y_logic_tile = murphy_yield(3.6, 0.07)
y_sram_tile = murphy_yield(3.6, 0.04)
# With 8% spare tiles/lanes per 120-tile CoW-SoW assembly, binomial KGD assembly yield > 96%
print(f'H2 KGD Logic Tile Yield (3.6 cm2, D0=0.07)={y_logic_tile*100:.1f}% | 3D-SRAM Tile Yield={y_sram_tile*100:.1f}%')

systems_econ = [
    ('H0 + M_REF (16x B200 Slice)', 0.95e6, 1.35e6, 18.5, 24.0, sim.compute_pareto_and_loaded_metrics(hws['H0'], models['M_REF'], wls['W3'])),
    ('H0_VR + M_REF (16x Rubin HBM4 Slice)', 1.25e6, 1.75e6, 32.0, 44.0, sim.compute_pareto_and_loaded_metrics(h0_vr, models['M_REF'], wls['W3'])),
    ('H1 + M_REF (14x 2D WSE Cluster)', 28.0e6, 42.0e6, 310.0, 360.0, sim.compute_pareto_and_loaded_metrics(hws['H1'], models['M_REF'], wls['W3'])),
    ('H2 + M9 (2-Wafer 3D SoIC-SoW + CPO Pod)', 3.2e6, 5.8e6, 26.0, 48.0, sim.compute_pareto_and_loaded_metrics(hws['H2'], models['M9'], wls['W3'])),
    ('H3 + M9 (55K Cryo-Photonic 2-Wafer Pod)', 12.0e6, 24.0e6, 42.0, 85.0, sim.compute_pareto_and_loaded_metrics(hws['H3'], models['M9'], wls['W3'])),
]
sec_3yr = 3.0 * 365.25 * 86400.0 * 0.85  # 85% fleet availability
elec_usd_per_kwh = 0.08
for name, cap_lo, cap_hi, kw_lo, kw_hi, met in systems_econ:
    tput = met['loaded_tput_tasks_s']
    tasks_3yr_m = (tput * sec_3yr) / 1e6
    opex_lo = kw_lo * (3 * 8766 * 0.85) * elec_usd_per_kwh + 0.12 * cap_lo
    opex_hi = kw_hi * (3 * 8766 * 0.85) * elec_usd_per_kwh + 0.15 * cap_hi
    usd_per_1m_lo = (cap_lo + opex_lo) / tasks_3yr_m
    usd_per_1m_hi = (cap_hi + opex_hi) / tasks_3yr_m
    print(f'{name:40s} | CapEx=${cap_lo/1e6:4.1f}-{cap_hi/1e6:4.1f}M | Power={kw_lo:5.1f}-{kw_hi:5.1f}kW | Tput={tput:6.2f}/s | Cost=${usd_per_1m_lo:8.1f}-${usd_per_1m_hi:8.1f} / 1M W3 tasks')

# 3. Granular End-to-End W3 Trace on H2+M9 and H3+M9 (Corrected Cryo/Laser)
print('\n=== 3. GRANULAR END-TO-END W3 TRACE (B=1, 32,768 In -> 16,384 Latent Reason -> 8 Tool Checks -> 2,048 Verified Out) ===')
for hc in ('H2', 'H3'):
    r = sim.evaluate_task(hws[hc], models['M9'], wls['W3'], batch_size=1)
    corr_e = r['energy_wall_j'] if hc == 'H2' else adv.eval_h3_thermodynamically_corrected('M9', 'W3')['corr_b1_e_j']
    print(
        f"{hc}+M9 | Total={r['latency_s']*1e3:7.2f} ms | Encode(32K->5,462 concepts)={r['t_encode_s']*1e3:6.2f} ms | "
        f"Step(2,731 latent + 342 out concepts)={r['t_concept_or_tok_step_s']*1e3:6.2f} ms | "
        f"Episodic(top-256)={r['t_episodic_s']*1e3:6.3f} ms | Decode(2,048 tok @ tau=5)={r['t_decode_s']*1e3:6.2f} ms | "
        f"Tools+Retry(8x20ms * {r['retry_mult']:.3f})={r['t_retry_and_tools_s']*1e3:6.2f} ms | WallE={corr_e:7.1f} J"
    )
