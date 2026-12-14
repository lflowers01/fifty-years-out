import dataclasses
import json
import math
import pathlib
import sys

SIM_DIR = pathlib.Path(__file__).resolve().parent
if str(SIM_DIR) not in sys.path:
    sys.path.insert(0, str(SIM_DIR))
import hardware_model_sim as sim
import adversarial_sensitivity_audit as adv

DATA_PAYLOAD = SIM_DIR.parent / 'data' / 'hardware_sim_payload.json'
if DATA_PAYLOAD.exists():
    payload = json.loads(DATA_PAYLOAD.read_text(encoding='utf-8'))
else:
    payload = {'sensitivity_sweeps': sim.run_sensitivity_sweeps(sim.build_hardware_platforms(), sim.build_models(), sim.build_workloads())}
hws = sim.build_hardware_platforms()
models = sim.build_models()
wls = sim.build_workloads()

print('=== 1. NCM LIFECYCLE BREAKDOWN (B=1, seconds) ===')
for wc in ('W1', 'W2', 'W3'):
    print(f'-- Workload {wc} --')
    for hc in ('H0', 'H2', 'H3'):
        for mc in ('M_REF', 'M4', 'M7', 'M8', 'M9'):
            r = sim.evaluate_task(hws[hc], models[mc], wls[wc], batch_size=1)
            print(
                f"{hc} {mc:<5} | Total={r['latency_s']:8.4f}s | Enc={r['t_encode_s']:8.4f}s | "
                f"Step={r['t_concept_or_tok_step_s']:8.4f}s | Epis={r['t_episodic_s']:8.5f}s | "
                f"Dec={r['t_decode_s']:8.4f}s | Retry+Tool={r['t_retry_and_tools_s']:8.4f}s | "
                f"p_fail={r['p_stage_fail']:.3f}"
            )

print('\n=== 2. U-SHAPED CONCEPT SPAN k SWEEP ON W3 (H2: M7 Lossy vs M9 Dual-Mem vs M4=0.2134s) ===')
for row in payload['sensitivity_sweeps']['k_sweep_w3_h2']:
    print(
        f"k={row['k']:4.1f} | M7_lat={row['m7_lat_s']:.4f}s (p_fail={row['m7_p_fail']:.3f}, E={row['m7_energy_j']:.1f}J) | "
        f"M9_lat={row['m9_lat_s']:.4f}s (p_fail={row['m9_p_fail']:.3f}, E={row['m9_energy_j']:.1f}J)"
    )

# Find exact k window on W3 (H2) where M7 beats or loses to M4
m4_w3_lat = sim.evaluate_task(hws['H2'], models['M4'], wls['W3'], 1)['latency_s']
k_over_hi = sim.bisect_crossover(
    lambda kv: sim.evaluate_task(hws['H2'], dataclasses.replace(models['M7'], concept_k=kv), wls['W3'], 1)['latency_s'] - m4_w3_lat,
    4.0, 10.0
)
k_over_lo = sim.bisect_crossover(
    lambda kv: sim.evaluate_task(hws['H2'], dataclasses.replace(models['M7'], concept_k=kv), wls['W3'], 1)['latency_s'] - m4_w3_lat,
    1.0, 4.0
)
print(f'M4 W3 H2 latency = {m4_w3_lat:.4f}s | M7 faster than M4 only for k in [{k_over_lo}, {k_over_hi}]')

print('\n=== 3. CORRECTED M7 EXACT-RECALL SHORTFALL ON W2 (Clustered IDs in k=10 Spans) ===')
# In technical/legal corpora, 50,000 exact ID tokens cluster in ~10,000 citation/table spans (~5 IDs = 80 bits/span).
# A semantic sentence vector (SONAR/LCM) retains ~24 bits of literal lexical identity per span -> 56/80 = 70% bit shortfall!
shortfall_m7 = 1.0 - (24.0 / 80.0)
rescan_m7_corr = 1.5 * shortfall_m7  # 1.05 extra chunked re-scan passes required to pass exact-citation audit
for hc in ('H0', 'H2', 'H3'):
    r_m7_raw = sim.evaluate_task(hws[hc], models['M7'], wls['W2'], 1)
    r_m9 = sim.evaluate_task(hws[hc], models['M9'], wls['W2'], 1)
    corr_lat = r_m7_raw['latency_s'] + rescan_m7_corr * r_m7_raw['t_encode_s']
    corr_e = r_m7_raw['energy_wall_j'] + rescan_m7_corr * (r_m7_raw['t_encode_s'] / r_m7_raw['latency_s']) * r_m7_raw['energy_wall_j']
    print(f"{hc} W2 | M7 unpenalized={r_m7_raw['latency_s']:.4f}s -> M7 exact-verified={corr_lat:.4f}s ({corr_e:.1f}J) vs M9={r_m9['latency_s']:.4f}s ({r_m9['energy_wall_j']:.1f}J)")

print('\n=== 4. CORRECTED H3 (55K CRYO + 300K LASER) BREAK-EVEN CROSSOVERS VS H2 (W3, M9) ===')
h2_w3_load_e = sim.compute_pareto_and_loaded_metrics(hws['H2'], models['M9'], wls['W3'])['loaded_energy_j']
cop_corr_loaded = sim.bisect_crossover(
    lambda cop: adv.eval_h3_thermodynamically_corrected('M9', 'W3', cryo_cop=cop)['corr_loaded_e_j'] - h2_w3_load_e,
    0.02, 0.50
)
enob_corr_cop012 = sim.bisect_crossover(
    lambda enob: adv.eval_h3_thermodynamically_corrected('M9', 'W3', cryo_cop=0.12, adc_enob=enob)['corr_loaded_e_j'] - h2_w3_load_e,
    4.0, 14.0
)
print(f'Corrected H3 vs H2 W3 loaded energy break-even COP* = {cop_corr_loaded:.4f} (at ENOB=7.5)')
print(f'Corrected H3 vs H2 W3 loaded energy max ENOB* (at COP=0.12) = {enob_corr_cop012:.2f} bits')

print('\n=== 5. SRAM CAPACITY & OPTICAL pJ/BIT SWEEPS (H2 + M9) ===')
for s in payload['sensitivity_sweeps']['sram_sweep_w3_h2']:
    print(f"3D-SRAM={s['sram_gb']:4d} GB | W3 B=1 Lat={s['lat_s']:.4f}s | DynE={s['dyn_energy_j']:.2f}J")
for o in payload['sensitivity_sweeps']['optical_pj_sweep_w2_h2']:
    print(f"CPO Fabric={o['pj_per_bit']:4.2f} pJ/bit | W2 B=1 DynE={o['w2_dyn_energy_j']:.2f}J")
