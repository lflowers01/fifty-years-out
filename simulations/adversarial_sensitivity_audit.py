import dataclasses
import json
import math
import pathlib
import sys

SIM_DIR = pathlib.Path(__file__).resolve().parent
if str(SIM_DIR) not in sys.path:
    sys.path.insert(0, str(SIM_DIR))
import hardware_model_sim as sim

# 1. Fix H3 Cryogenic + Room-Temp Laser Thermodynamic Accounting:
# In hardware_model_sim.py, effective_e_flop_pj() divided optical wave energy by room-temp
# laser WPE (0.22) and then evaluate_task multiplied ALL dynamic cold energy by wallplug_multiplier()
# = pue * (1 + 1/cryo_cop) = 14.175x, double-penalizing 300K external laser waste heat!
# Physically:
#   - External 300K CW comb laser electrical input = E_opt_wave / WPE_laser * PUE (dissipated at 300K!)
#   - Cold-stage 55K absorbed photon + cryo DAC/ADC/TIA heat = (f_abs * E_opt_wave + E_conv_cold) * PUE * (1 + 1/COP)

def eval_h3_thermodynamically_corrected(model_code: str, wl_code: str, cryo_cop: float = 0.08, f_abs_cold: float = 0.35, adc_enob: float = 7.5):
    hws = sim.build_hardware_platforms()
    models = sim.build_models()
    wls = sim.build_workloads()
    h3 = dataclasses.replace(hws['H3'], cryo_cop=cryo_cop, adc_enob=adc_enob)
    m = models[model_code]
    wl = wls[wl_code]

    raw = sim.evaluate_task(h3, m, wl, batch_size=1)
    loaded = sim.compute_pareto_and_loaded_metrics(h3, m, wl)

    # Recompute exact FLOP energy split between 300K laser rack and 55K cold head
    e_opt_wave_pj = h3.e_flop_pj  # 0.006 pJ/FLOP optical wave energy
    e_conv_cold_pj = (1.35 * (h3.adc_fom_walden_fj * 1e-3) * (2.0 ** h3.adc_enob)) / (2.0 * h3.optical_vec_k)
    e_flop_cold_only_pj = f_abs_cold * e_opt_wave_pj + e_conv_cold_pj
    e_flop_rt_laser_wall_pj = (e_opt_wave_pj / h3.laser_wallplug_eff) * h3.pue

    # Subtract over-counted cold FLOP energy and replace with exact split
    old_eff_pj = h3.effective_e_flop_pj()
    wall_mult = h3.wallplug_multiplier()
    flops = raw['total_flops_per_task']
    overcounted_j = flops * (old_eff_pj * 1e-12) * wall_mult
    corrected_flop_wall_j = flops * ((e_flop_cold_only_pj * 1e-12) * wall_mult + (e_flop_rt_laser_wall_pj * 1e-12))

    corr_b1_e_j = raw['energy_wall_j'] - overcounted_j + corrected_flop_wall_j
    corr_loaded_e_j = loaded['loaded_energy_j'] - overcounted_j + corrected_flop_wall_j
    return {
        'model': model_code,
        'workload': wl_code,
        'old_b1_e_j': raw['energy_wall_j'],
        'corr_b1_e_j': corr_b1_e_j,
        'old_loaded_e_j': loaded['loaded_energy_j'],
        'corr_loaded_e_j': corr_loaded_e_j,
        'b1_lat_s': raw['latency_s'],
        'e_conv_cold_pj_per_flop': e_conv_cold_pj,
        'e_rt_laser_pj_per_flop': e_flop_rt_laser_wall_pj,
    }

# 2. Superconducting 4.2 K AQFP/RSFQ Long-Shot Quantitative Elimination Check
def eval_superconducting_4k_vs_h2_h3():
    # At 4.2 K: Carnot COP = 4.2 / (300 - 4.2) = 0.01419; large Linde/Cryomech plant ~18% Carnot -> COP = 0.00255 (~392 W/W)
    cop_4k = (4.2 / (300.0 - 4.2)) * 0.18
    wall_mult_4k = 1.05 * (1.0 + 1.0 / cop_4k)
    # RSFQ/AQFP logic switching is tiny (~0.1 aJ/gate -> ~0.2 fJ/FLOP cold), BUT JJ SRAM density is ~1-4 MB/cm2
    # Requiring >= 512 GB FP8 weights forces cryogenic CMOS DRAM/SRAM bridge at 4K/77K or >12,000 wafers!
    jj_sram_mb_per_cm2 = 2.0
    area_cm2_for_512gb = (512 * 1024) / jj_sram_mb_per_cm2
    wafers_300mm = area_cm2_for_512gb / 462.25
    return {
        'cop_4k': cop_4k,
        'wall_mult_4k': wall_mult_4k,
        'jj_sram_wafers_for_512gb': wafers_300mm,
    }

if __name__ == '__main__':
    print('=== H3 THERMODYNAMIC AUDIT (300K Laser vs 55K Cryostat Split) ===')
    hws = sim.build_hardware_platforms()
    models = sim.build_models()
    wls = sim.build_workloads()
    for wc in ('W1', 'W2', 'W3'):
        h2_m9 = sim.compute_pareto_and_loaded_metrics(hws['H2'], models['M9'], wls[wc])
        c = eval_h3_thermodynamically_corrected('M9', wc)
        print(f"{wc} | H2+M9 LoadE={h2_m9['loaded_energy_j']:7.2f} J | H3+M9 Old LoadE={c['old_loaded_e_j']:7.2f} J -> Corrected LoadE={c['corr_loaded_e_j']:7.2f} J (B=1: {c['old_b1_e_j']:7.2f} -> {c['corr_b1_e_j']:7.2f} J)")
    sc = eval_superconducting_4k_vs_h2_h3()
    print(f"\n=== 4.2K SUPERCONDUCTING RSFQ/AQFP CHECK ===\nCOP_4K={sc['cop_4k']:.5f} | Wall-plug mult={sc['wall_mult_4k']:.1f}x | 300mm wafers for 512GB JJ-SRAM={sc['jj_sram_wafers_for_512gb']:.0f}")
