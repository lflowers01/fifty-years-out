import math

# Stage B: Hardware-Model Co-Design & Sensitivity Sweep
# Separates (1) Work Reduction (algorithmic steps, active bytes, KV reads, retry overhead)
# from (2) Faster Execution (hardware Roofline, bisection latency, pJ/byte, wall-plug PUE/COP).

HARDWARE = {
    "H0_GB200_NVL72": {
        "eff_flops": 160e15 * 0.45,
        "weight_bw": 64e12,
        "kv_bw": 64e12,
        "serial_layer_lat_s": 3.8e-6,
        "e_flop_j": 0.18e-15,
        "e_w_byte_j": 3.2e-12,
        "e_kv_byte_j": 28.0e-12,
        "static_w": 14.5e3,
        "wall_mult": 1.12,
    },
    "H2_3D_Wafer_Optical": {
        "eff_flops": 2400e15 * 0.58,
        "weight_bw": 420e15,
        "kv_bw": 65e15,
        "serial_layer_lat_s": 0.22e-6,
        "e_flop_j": 0.08e-15,
        "e_w_byte_j": 0.18e-12,
        "e_kv_byte_j": 1.20e-12,
        "static_w": 18.0e3,
        "wall_mult": 1.06,
    },
    "H3_Cryo40K_3D_Photonic": {
        "eff_flops": 6400e15 * 0.62,
        "weight_bw": 1100e15,
        "kv_bw": 180e15,
        "serial_layer_lat_s": 0.09e-6,
        "e_flop_j": 0.018e-15,
        "e_w_byte_j": 0.035e-12,
        "e_kv_byte_j": 0.25e-12,
        "static_w": 0.85e3,
        "wall_mult": 33.5,
    },
}

MODELS = {
    "M0_Dense_512B": {
        "active_p": 512e9, "layers": 80, "attn_layers": 80,
        "kv_b_per_tok": 160 * 1024, "rec_state_b": 0,
        "tok_per_step": 1.0, "step_compute_mult": 1.0, "enc_dec_overhead_frac": 0.0,
        "p_retry": {"W1": 0.04, "W2": 0.06, "W3": 0.06},
        "passes_w2_gate": True,
    },
    "M1_MoE_Hybrid_Token": {
        "active_p": 32e9, "layers": 64, "attn_layers": 8,
        "kv_b_per_tok": 16 * 1024, "rec_state_b": 64 * 1024 * 1024,
        "tok_per_step": 1.0, "step_compute_mult": 1.0, "enc_dec_overhead_frac": 0.0,
        "p_retry": {"W1": 0.04, "W2": 0.08, "W3": 0.06},
        "passes_w2_gate": True,
    },
    "M2_MoE_Hybrid_TreeSpec": {
        "active_p": 32e9, "layers": 64, "attn_layers": 8,
        "kv_b_per_tok": 16 * 1024, "rec_state_b": 64 * 1024 * 1024,
        "tok_per_step": 3.6, "step_compute_mult": 5.4, "enc_dec_overhead_frac": 0.05,
        "p_retry": {"W1": 0.04, "W2": 0.08, "W3": 0.06},
        "passes_w2_gate": True,
    },
    "M3_Fixed_Span_NCM_NoEpisodic": {
        # LCM-style sentence/fixed-span vector NCM (k=10 tok/concept), heavy diffusion step, lossy exact recall!
        "active_p": 48e9, "layers": 48, "attn_layers": 12,
        "kv_b_per_tok": 2 * 1024, "rec_state_b": 16 * 1024 * 1024,
        "tok_per_step": 10.0, "step_compute_mult": 2.8, "enc_dec_overhead_frac": 0.24,
        "p_retry": {"W1": 0.14, "W2": 0.85, "W3": 0.34},
        "passes_w2_gate": False,  # Fails exact identifier/citation audit gate unless full-text fallback re-runs!
    },
    "M4_Pure_Recurrent_SSM": {
        "active_p": 32e9, "layers": 64, "attn_layers": 0,
        "kv_b_per_tok": 0, "rec_state_b": 128 * 1024 * 1024,
        "tok_per_step": 1.0, "step_compute_mult": 0.95, "enc_dec_overhead_frac": 0.0,
        "p_retry": {"W1": 0.05, "W2": 0.72, "W3": 0.15},
        "passes_w2_gate": False,  # Fixed-state memory bottleneck fails 1M-token exact needle audit!
    },
    "M5_DualMem_Entropy_NCM_Spec": {
        # Entropy-gated variable-span concept workspace (k_eff=5.2 tok/concept) + sparse top-k episodic KV lookup
        # + parallel speculative token readout; preserves exact recall via sparse addressable episodic memory.
        "active_p": 24e9, "layers": 40, "attn_layers": 4,
        "kv_b_per_tok": 1.5 * 1024,  # Sparse top-k episodic patch index read per concept step (not full L scan!)
        "rec_state_b": 48 * 1024 * 1024,
        "tok_per_step": 5.2, "step_compute_mult": 1.65, "enc_dec_overhead_frac": 0.16,
        "p_retry": {"W1": 0.04, "W2": 0.07, "W3": 0.05},
        "passes_w2_gate": True,
    },
}

WORKLOADS = [
    ("W1", 4096, 512, 1),
    ("W2", 1000000, 1024, 2),
    ("W3", 32768, 16384, 8),
]

def evaluate(hw_key: str, mod_key: str, w_name: str, l_in: int, l_out: int, n_ver: int):
    h = HARDWARE[hw_key]
    m = MODELS[mod_key]
    # Prefill/encoding work (including boundary patching/concept formation if NCM)
    enc_mult = 1.0 + 0.5 * m["enc_dec_overhead_frac"]
    # Sparse block/patch attention caps quadratic prefill on M5; standard attn_layers pay quadratic on full L
    eff_attn_q = (l_in * min(l_in, 8192)) if mod_key == "M5_DualMem_Entropy_NCM_Spec" else (l_in ** 2)
    flops_prefill = 2.0 * m["active_p"] * l_in * enc_mult + m["attn_layers"] * 4.0 * 4096.0 * eff_attn_q
    bytes_prefill = 512e9 * 0.25 + l_in * max(m["kv_b_per_tok"], 2048.0)
    t_prefill = max(flops_prefill / h["eff_flops"], bytes_prefill / h["kv_bw"]) + m["layers"] * h["serial_layer_lat_s"]

    # Sequential generation steps
    n_steps_raw = l_out / m["tok_per_step"]
    avg_ctx = l_in + 0.5 * l_out
    # Weight bytes read per step: tree spec amortizes single weight read over draft tree! Concept step reads concept core + amortizes decoder.
    bytes_w_per_step = m["active_p"] * (1.0 + m["enc_dec_overhead_frac"])
    bytes_kv_per_step = avg_ctx * m["kv_b_per_tok"] + m["rec_state_b"]
    flops_per_step = 2.0 * m["active_p"] * m["step_compute_mult"]

    t_step_mem = (bytes_w_per_step / h["weight_bw"]) + (bytes_kv_per_step / h["kv_bw"])
    t_step_comp = flops_per_step / h["eff_flops"]
    t_step_serial = m["layers"] * h["serial_layer_lat_s"] * (1.0 + 0.35 * m["enc_dec_overhead_frac"])
    t_step = max(t_step_comp, t_step_mem) + t_step_serial

    retry_mult = 1.0 / (1.0 - min(0.92, m["p_retry"][w_name])) if n_ver > 0 else 1.0
    if n_ver > 1:
        retry_mult = 1.0 + n_ver * m["p_retry"][w_name] / max(0.15, 1.0 - m["p_retry"][w_name])
    n_steps_eff = n_steps_raw * retry_mult
    t_total = t_prefill + n_steps_eff * t_step

    e_dyn = (
        (flops_prefill + n_steps_eff * flops_per_step) * h["e_flop_j"]
        + (n_steps_eff * bytes_w_per_step) * h["e_w_byte_j"]
        + (bytes_prefill + n_steps_eff * bytes_kv_per_step) * h["e_kv_byte_j"]
    )
    e_wall = (e_dyn + h["static_w"] * t_total) * h["wall_mult"]
    return {
        "t_total_s": t_total,
        "t_prefill_ms": t_prefill * 1e3,
        "ms_per_tok_eq": (n_steps_eff * t_step / l_out) * 1e3,
        "e_wall_j": e_wall,
        "valid": m["passes_w2_gate"] if w_name == "W2" else True,
    }

if __name__ == '__main__':
    for w_name, lin, lout, nver in WORKLOADS:
        print(f'=== STAGE B CO-DESIGN: {w_name} (Lin={lin}, Lout={lout}, Verifiers={nver}) ===')
        base = evaluate("H0_GB200_NVL72", "M1_MoE_Hybrid_Token", w_name, lin, lout, nver)
        for hk in ["H0_GB200_NVL72", "H2_3D_Wafer_Optical", "H3_Cryo40K_3D_Photonic"]:
            for mk in MODELS:
                r = evaluate(hk, mk, w_name, lin, lout, nver)
                sp = base["t_total_s"] / r["t_total_s"]
                ej = base["e_wall_j"] / r["e_wall_j"]
                flag = "PASS" if r["valid"] else "FAIL-GATE"
                print(f'{hk:23s} | {mk:28s} | {flag:9s} | T={r["t_total_s"]:8.4f}s ({sp:6.1f}x) | ms/tok={r["ms_per_tok_eq"]:6.4f} | E={r["e_wall_j"]:9.1f}J ({ej:6.1f}x)')
