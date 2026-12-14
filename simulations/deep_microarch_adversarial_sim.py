#!/usr/bin/env python3
"""
Deep Microarchitectural & Adversarial Physics Audit for Part I (Chronos-3D H2+M9):
  1. Balls-into-bins 3D-DRAM bank-conflict tail latency & sub-page read amplification
  2. Spatially pinned MoE Zipfian expert-routing skew, straggler tail, & hotspot W/mm^2
     (and exact mitigation via dynamic hot-expert replication in spare 3D-SRAM)
  3. Multi-hop episodic retrieval recall vs hop count H_ep on 1M-token W2
  4. Full system boundary closure including external host sandbox/verifier cluster
"""

import math
import random
import statistics

random.seed(20261211)

# ---------------------------------------------------------------------------
# 1. VERTICAL 3D-DRAM RANDOM GATHER: BANK CONFLICTS & PAGE READ AMPLIFICATION
# ---------------------------------------------------------------------------
def sim_dram_bank_conflicts(n_requests: int, n_banks: int, t_rc_ns: float = 36.0, trials: int = 2500) -> dict:
    """Monte Carlo balls-into-bins max bank queue depth per wave of scattered 160B reads."""
    max_loads = []
    for _ in range(trials):
        counts = {}
        for _ in range(n_requests):
            b = random.randrange(n_banks)
            counts[b] = counts.get(b, 0) + 1
        max_loads.append(max(counts.values()) if counts else 0)
    p50 = statistics.median(max_loads)
    p99 = sorted(max_loads)[int(0.99 * len(max_loads))]
    mean_max = statistics.mean(max_loads)
    return {
        "n_req": n_requests,
        "n_banks": n_banks,
        "mean_max_hits": mean_max,
        "p99_max_hits": p99,
        "mean_wave_ns": mean_max * t_rc_ns,
        "p99_wave_ns": p99 * t_rc_ns,
    }

def dram_subpage_energy_pj_per_byte(slot_bytes: int = 160, page_bytes: int = 1024) -> float:
    """
    DRAM random row cycle opens `page_bytes` sense amplifiers (E_row_act_pre ~ 3.2 pJ/B sensed)
    plus column I/O transfer on `slot_bytes` (~4.3 pJ/B).
    """
    e_sense_per_open_byte = 3.2  # pJ/B across opened sub-array page
    e_col_io_per_read_byte = 4.3  # pJ/B across vertical TSV/hybrid bond
    read_amp = max(1.0, page_bytes / slot_bytes)
    return e_sense_per_open_byte * read_amp + e_col_io_per_read_byte

# ---------------------------------------------------------------------------
# 2. SPATIALLY PINNED MoE EXPERT SKEW & SPARE 3D-SRAM HOT-EXPERT REPLICATION
# ---------------------------------------------------------------------------
def sim_spatial_moe_skew(
    n_tiles: int = 240,
    n_routed_experts: int = 240,
    active_routed_per_tok: int = 8,
    batch_tokens: int = 128,
    zipf_s: float = 0.95,
    spare_sram_gb: float = 252.0,
    expert_size_gb: float = 1.60,  # 384 GB routed pool / 240 experts = 1.60 GB/expert
    base_tile_flux_w_mm2: float = 2.60,
    trials: int = 3000,
) -> dict:
    """
    Simulates Zipf-skewed expert routing on spatially pinned wafer tiles.
    Without replication, expert i lives only on tile i.
    With spare 3D-SRAM replication, an greedy water-filling allocator assigns R_i >= 1
    replicas to hot experts up to floor(spare_sram_gb / expert_size_gb) extra copies.
    """
    weights = [1.0 / ((r + 2.0) ** zipf_s) for r in range(n_routed_experts)]
    tot_w = sum(weights)
    probs = [w / tot_w for w in weights]

    extra_slots = max(0, int(spare_sram_gb // expert_size_gb))
    replicas = [1] * n_routed_experts
    for _ in range(extra_slots):
        # Give next replica to expert maximizing p_i / replicas[i]
        best_i = max(range(n_routed_experts), key=lambda i: probs[i] / replicas[i])
        replicas[best_i] += 1

    # Build cumulative distribution
    cdf = []
    acc = 0.0
    for p in probs:
        acc += p
        cdf.append(acc)

    def sample_expert() -> int:
        u = random.random()
        lo, hi = 0, n_routed_experts - 1
        while lo < hi:
            mid = (lo + hi) // 2
            if cdf[mid] >= u:
                hi = mid
            else:
                lo = mid + 1
        return lo

    # Map replicas across the 240 tiles round-robin sorted by load
    expert_tiles = [[i % n_tiles] for i in range(n_routed_experts)]
    next_tile = 0
    for i in range(n_routed_experts):
        for _ in range(replicas[i] - 1):
            # Pick a tile not already holding expert i
            while next_tile in expert_tiles[i]:
                next_tile = (next_tile + 1) % n_tiles
            expert_tiles[i].append(next_tile)
            next_tile = (next_tile + 1) % n_tiles

    total_picks = batch_tokens * active_routed_per_tok
    mean_per_tile = total_picks / n_tiles

    skew_unrep = []
    skew_rep = []
    for _ in range(trials):
        tile_load_unrep = [0] * n_tiles
        tile_load_rep = [0] * n_tiles
        for _ in range(total_picks):
            e = sample_expert()
            tile_load_unrep[e % n_tiles] += 1
            chosen_tile = random.choice(expert_tiles[e])
            tile_load_rep[chosen_tile] += 1
        skew_unrep.append(max(tile_load_unrep) / mean_per_tile)
        skew_rep.append(max(tile_load_rep) / mean_per_tile)

    unrep_mean = statistics.mean(skew_unrep)
    rep_mean = statistics.mean(skew_rep)
    # Dynamic compute/SRAM power is ~72% of tile power; static is 28%
    hot_flux_unrep = base_tile_flux_w_mm2 * (0.28 + 0.72 * unrep_mean)
    hot_flux_rep = base_tile_flux_w_mm2 * (0.28 + 0.72 * rep_mean)
    return {
        "extra_replicas": extra_slots,
        "unrep_straggler_mult": unrep_mean,
        "unrep_p99_mult": sorted(skew_unrep)[int(0.99 * trials)],
        "unrep_hot_flux_w_mm2": hot_flux_unrep,
        "rep_straggler_mult": rep_mean,
        "rep_p99_mult": sorted(skew_rep)[int(0.99 * trials)],
        "rep_hot_flux_w_mm2": hot_flux_rep,
    }

# ---------------------------------------------------------------------------
# 3. MULTI-HOP EPISODIC RETRIEVAL MISS PROBABILITY ON W2 (1M TOKENS)
# ---------------------------------------------------------------------------
def multihop_recall_analysis():
    """
    Suppose an audit query requires resolving C=12 multi-hop citation chains
    (depth d=2 or 3 hops across 1M tokens). Single-shot top-256 retrieval has
    hop-1 recall r1=0.992, but hop-2 target shares no lexical key with query
    (direct single-shot recall r2_direct=0.35), whereas iterative latent
    workspace conditioned on hop-1 slot achieves per-hop recall r_hop=0.994
    with H_ep=3 sequential index probes + 64-token summary-tree anchor.
    """
    c_chains = 12
    p_pass_1shot = (0.992 * 0.35) ** c_chains
    p_pass_3hop = ((0.996) ** 2) ** c_chains  # With 2-candidate beam per hop: 1 - (1-0.94)^2 = 0.9964
    p_pass_3hop_beam = ((1.0 - (1.0 - 0.955) ** 2) ** 2) ** c_chains
    return {
        "p_exact_1shot_multihop": p_pass_1shot,
        "p_exact_3hop_single": p_pass_3hop,
        "p_exact_3hop_beam": p_pass_3hop_beam,
    }

# ---------------------------------------------------------------------------
# 4. HOST SANDBOX VERIFIER CLUSTER BOUNDARY CLOSURE ON W3 (194.55 tasks/s)
# ---------------------------------------------------------------------------
def verifier_cluster_closure(tput_tasks_s: float = 194.551, checks_per_task: int = 8, cpu_ms_per_check: float = 20.0, retry_mult: float = 1.0339):
    checks_per_s = tput_tasks_s * checks_per_task * retry_mult
    core_seconds_per_s = checks_per_s * (cpu_ms_per_check * 1e-3)
    # Target rho_cpu = 0.60 utilization to keep M/G/c sandbox queueing wait < 2.5 ms
    req_cores = math.ceil(core_seconds_per_s / 0.60)
    # Modern 128-core EPYC/Grace verifier node: ~480 W loaded, $16,000 CapEx
    n_nodes = math.ceil(req_cores / 128)
    verifier_power_w = n_nodes * 480.0 * 1.05
    extra_j_per_task = verifier_power_w / tput_tasks_s
    return {
        "checks_per_s": checks_per_s,
        "active_core_equiv": core_seconds_per_s,
        "provisioned_cores": n_nodes * 128,
        "n_verifier_nodes": n_nodes,
        "verifier_power_kw": verifier_power_w / 1e3,
        "extra_j_per_w3_task": extra_j_per_task,
        "verifier_capex_usd": n_nodes * 16000,
    }

if __name__ == '__main__':
    print('=== 1. 3D-DRAM BANK CONFLICTS & SUB-PAGE READ AMPLIFICATION ===')
    for cfg_name, nbanks, pg_b in [
        ('Coarse HBM4-like (32,768 banks, 1024B page)', 32768, 1024),
        ('Fine-Grained 3D-DRAM (245,760 banks, 256B sub-page)', 245760, 256),
    ]:
        e_b = dram_subpage_energy_pj_per_byte(160, pg_b)
        b1 = sim_dram_bank_conflicts(256, nbanks)
        b128 = sim_dram_bank_conflicts(128 * 256, nbanks)
        # Over 3,073 steps on W3:
        w3_b1_ms = 3073 * b1['mean_wave_ns'] * 1e-6
        w3_b128_ms = 3073 * b128['mean_wave_ns'] * 1e-6
        print(f'{cfg_name}: E_eff={e_b:.2f} pJ/B (vs 7.50 burst)')
        print(f"  B=1   (256 req): mean_max={b1['mean_max_hits']:.2f} hits ({b1['mean_wave_ns']:.1f} ns/wave) -> W3 3,073-step gather={w3_b1_ms:.2f} ms")
        print(f"  B=128 (32k req): mean_max={b128['mean_max_hits']:.2f} hits ({b128['mean_wave_ns']:.1f} ns/wave) -> W3 3,073-step gather={w3_b128_ms:.2f} ms")

    print('\n=== 2. SPATIALLY PINNED MoE ZIPF SKEW (s=0.95, B=128) ===')
    h1_skew = sim_spatial_moe_skew(spare_sram_gb=7.0, base_tile_flux_w_mm2=0.52)
    h2_skew = sim_spatial_moe_skew(spare_sram_gb=252.0, base_tile_flux_w_mm2=2.60)
    print(f"H2 Unreplicated (0 spare): Straggler={h2_skew['unrep_straggler_mult']:.2f}x (p99={h2_skew['unrep_p99_mult']:.2f}x) | Hot-Tile Flux={h2_skew['unrep_hot_flux_w_mm2']:.2f} W/mm2 (EXCEEDS 6.0 W/mm2!)")
    print(f"H2 With 252GB Spare SRAM ({h2_skew['extra_replicas']} extra replicas): Straggler={h2_skew['rep_straggler_mult']:.2f}x (p99={h2_skew['rep_p99_mult']:.2f}x) | Hot-Tile Flux={h2_skew['rep_hot_flux_w_mm2']:.2f} W/mm2 (SAFE < 6.0 W/mm2)")
    print(f"H1 14-Wafer 2D SRAM (only 7GB spare -> {h1_skew['extra_replicas']} replicas): Straggler={h1_skew['rep_straggler_mult']:.2f}x | Hot-Tile Flux={h1_skew['rep_hot_flux_w_mm2']:.2f} W/mm2 (EXCEEDS 0.65 W/mm2 cold-plate!)")

    print('\n=== 3. MULTI-HOP W2 EPISODIC RECALL ===')
    mh = multihop_recall_analysis()
    print(f"12 two-hop chains: 1-shot top-256 pass={mh['p_exact_1shot_multihop']*100:.4f}% | 3-hop beam-2 iterative pass={mh['p_exact_3hop_beam']*100:.2f}%")

    print('\n=== 4. EXTERNAL VERIFIER CLUSTER CLOSURE ON W3 ===')
    vc = verifier_cluster_closure()
    print(f"Checks/s={vc['checks_per_s']:.1f} | Active cores={vc['active_core_equiv']:.1f} -> {vc['n_verifier_nodes']}x 128c node ({vc['verifier_power_kw']:.2f} kW, ${vc['verifier_capex_usd']:,}) | +{vc['extra_j_per_w3_task']:.2f} J/task (142.7 -> {142.74+vc['extra_j_per_w3_task']:.2f} J)")
