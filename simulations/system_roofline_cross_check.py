import math

# Independent end-to-end Roofline, serial-latency, bisection, and energy cross-check
# Reference frontier model for Stage A (same-model hardware isolation):
# 512B total params, 32B active params/token, 64 layers, FP8 weights (1 B/param),
# Hybrid KV state: 8 full-attention layers (GQA 8 KV heads, d_head=128 -> 2 KB/tok/layer = 16 KB/tok total)
# + 56 Gated-DeltaNet recurrent layers (~64 MB fixed recurrent state per sequence).

ACTIVE_PARAMS = 32e9
TOTAL_PARAMS = 512e9
LAYERS = 64
KV_BYTES_PER_TOK = 16 * 1024  # 16 KB/token across 8 sparse global attention layers
RECURRENT_STATE_BYTES = 64 * 1024 * 1024  # 64 MB fixed fast state

HARDWARE = {
    "H0_GB200_NVL72": {
        "name": "Baseline GPU Rack (GB200 NVL72-class)",
        "peak_fp8_tflops": 1440e3,          # 72 GPUs * ~20 PFLOPS dense-equiv / rack pool; use 8-GPU TP slice = 160 PFLOPS
        "slice_fp8_tflops": 160e3,          # 8-GPU low-latency slice (160 PFLOPS FP8 effective -> 80 PFLOPS sustained)
        "sustained_util": 0.45,
        "weight_bw_tbps": 64.0,             # 8x B200 HBM3e (~8 TB/s each)
        "kv_bw_tbps": 64.0,
        "allreduce_lat_us_per_layer": 3.8,  # NVLink 5 switch hop + SerDes + collective per layer
        "e_mac_fj": 0.18,                   # 2 ops (mul+add) -> ~0.09 pJ/MAC incl local regfile
        "e_weight_read_pj_per_byte": 3.2,   # HBM3e ~4 pJ/bit = 32 pJ/byte; amortized/cached effective
        "e_kv_read_pj_per_byte": 28.0,
        "static_power_kw": 14.5,            # 8-GPU slice + Grace + NVLink switches + cooling
        "wall_mult": 1.12,                  # liquid-cooled facility PUE
    },
    "H1_2D_Wafer_Cluster": {
        "name": "2D Wafer-Scale SRAM Cluster (12x WSE-class wafers)",
        "slice_fp8_tflops": 1500e3,
        "sustained_util": 0.40,
        "weight_bw_tbps": 250e3,            # Distributed on-wafer SRAM (12 * 21 PB/s)
        "kv_bw_tbps": 12.0,                 # Off-wafer memoryx/DRAM spill needed for 1M context + full 512B capacity
        "allreduce_lat_us_per_layer": 2.6,  # Multi-wafer die-to-die + inter-wafer fabric hops
        "e_mac_fj": 0.16,
        "e_weight_read_pj_per_byte": 0.9,   # Local SRAM read + 2D wafer mesh hops
        "e_kv_read_pj_per_byte": 22.0,      # External memory spill for long context
        "static_power_kw": 280.0,           # 12 wafers * ~23 kW
        "wall_mult": 1.15,
    },
    "H2_3D_Wafer_Optical": {
        "name": "3D SoIC-on-SoW Wafer + 3D-SRAM/DRAM + CPO + Si Microchannels (Practical Bet)",
        "slice_fp8_tflops": 2400e3,         # Single 300mm 3D wafer assembly (~42,000 mm2 active silicon)
        "sustained_util": 0.58,
        "weight_bw_tbps": 420e3,            # 3D Cu-Cu stacked SRAM-on-logic (>64 GB on-wafer SRAM + 512 GB 3D-DRAM)
        "kv_bw_tbps": 65e3,                 # Tiered 3D-SRAM + ultra-wide 3D-DRAM on-wafer
        "allreduce_lat_us_per_layer": 0.22, # 3D vertical bond + reticle-crossing co-packaged optical waveguide
        "e_mac_fj": 0.08,                   # 2nm/A16 + ultra-short 3D local operand delivery
        "e_weight_read_pj_per_byte": 0.18,  # ~22 fJ/bit across 3D Cu-Cu hybrid bond + bank sense
        "e_kv_read_pj_per_byte": 1.20,      # 3D stacked DRAM/SRAM hybrid tier (~0.15 pJ/bit)
        "static_power_kw": 18.0,            # 1 wafer assembly idle/leakage + lasers + 100W microchannel pump
        "wall_mult": 1.06,                  # Direct warm-water silicon microchannels
    },
    "H3_Cryo40K_3D_Photonic": {
        "name": "40K Cryo-CMOS 3D Stack + Optical Crossbar + Photonic Tensor Cores (Long Shot)",
        "slice_fp8_tflops": 6400e3,
        "sustained_util": 0.62,
        "weight_bw_tbps": 1100e3,
        "kv_bw_tbps": 180e3,
        "allreduce_lat_us_per_layer": 0.09, # Ballistic optical crossbar + steeper subthreshold cryo-CMOS
        "e_mac_fj": 0.018,                  # Cold energy before cryo multiplier (incl amortized 6-8b DAC/ADC)
        "e_weight_read_pj_per_byte": 0.035, # Cold 3D SRAM read at Vdd=0.28V
        "e_kv_read_pj_per_byte": 0.25,
        "static_power_kw": 0.85,            # Cold-stage static dissipation (before ~33.5x wall-plug multiplier)
        "wall_mult": 33.5,                  # 40 K Brayton/Gifford-McMahon cryoplant at 20% of Carnot
    },
}

def eval_stage_a_workload(hw_key: str, l_in: int, l_out: int, n_verify: int = 1, p_retry: float = 0.08):
    h = HARDWARE[hw_key]
    eff_flops = h["slice_fp8_tflops"] * 1e12 * h["sustained_util"]
    # Prefill FLOPs: 2 * ACTIVE_PARAMS * l_in + attention quadratic on 8 global layers
    flops_prefill = 2.0 * ACTIVE_PARAMS * l_in + 8.0 * 4.0 * 4096.0 * (l_in ** 2)
    bytes_prefill = TOTAL_PARAMS * 0.25 + l_in * KV_BYTES_PER_TOK
    t_prefill_comp = flops_prefill / eff_flops
    t_prefill_mem = bytes_prefill / (h["kv_bw_tbps"] * 1e12)
    t_prefill = max(t_prefill_comp, t_prefill_mem) + LAYERS * h["allreduce_lat_us_per_layer"] * 1e-6

    # Decode per-token latency (batch=1 single-user responsiveness)
    avg_ctx = l_in + 0.5 * l_out
    bytes_w_step = ACTIVE_PARAMS * 1.0  # FP8 active weights
    bytes_kv_step = avg_ctx * KV_BYTES_PER_TOK + RECURRENT_STATE_BYTES
    t_step_mem = (bytes_w_step / (h["weight_bw_tbps"] * 1e12)) + (bytes_kv_step / (h["kv_bw_tbps"] * 1e12))
    t_step_comp = (2.0 * ACTIVE_PARAMS) / eff_flops
    t_step_serial = LAYERS * h["allreduce_lat_us_per_layer"] * 1e-6
    t_per_tok = max(t_step_comp, t_step_mem) + t_step_serial

    retry_mult = 1.0 + n_verify * p_retry
    t_total = t_prefill + (l_out * t_per_tok * retry_mult)

    # Dynamic + static wall-plug energy
    e_dyn_cold_j = (
        (flops_prefill + 2.0 * ACTIVE_PARAMS * l_out * retry_mult) * (h["e_mac_fj"] * 1e-15)
        + (bytes_w_step * l_out * retry_mult) * (h["e_weight_read_pj_per_byte"] * 1e-12)
        + (bytes_kv_step * l_out * retry_mult + bytes_prefill) * (h["e_kv_read_pj_per_byte"] * 1e-12)
    )
    e_static_cold_j = h["static_power_kw"] * 1e3 * t_total
    e_wall_j = (e_dyn_cold_j + e_static_cold_j) * h["wall_mult"]
    return {"t_prefill_ms": t_prefill * 1e3, "ms_per_tok": t_per_tok * 1e3, "t_total_s": t_total, "e_wall_j": e_wall_j}

if __name__ == '__main__':
    workloads = [
        ("W1_Interactive_4K_512", 4096, 512, 1, 0.04),
        ("W2_LongAudit_1M_1K", 1000000, 1024, 2, 0.08),
        ("W3_Reasoning_32K_16K_8Tools", 32768, 16384, 8, 0.06),
    ]
    for w_name, lin, lout, nv, pr in workloads:
        print(f'=== {w_name} ===')
        base = eval_stage_a_workload("H0_GB200_NVL72", lin, lout, nv, pr)
        for hk in HARDWARE:
            r = eval_stage_a_workload(hk, lin, lout, nv, pr)
            sp = base["t_total_s"] / r["t_total_s"]
            ej = base["e_wall_j"] / r["e_wall_j"]
            print(f'{hk:24s} | Prefill={r["t_prefill_ms"]:8.2f} ms | Decode={r["ms_per_tok"]:6.3f} ms/tok | Total={r["t_total_s"]:8.3f} s ({sp:6.1f}x) | Energy={r["e_wall_j"]:9.1f} J ({ej:5.1f}x)')
