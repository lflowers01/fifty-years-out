#!/usr/bin/env python3
"""
First-Principles Physics & Workload Analytical Simulator for Post-Transformer
and Next-Concept Modeling (NCM) Hardware-Model Co-Design.

Units convention (strictly SI decimal throughout):
  - Capacity / Traffic : Bytes (B), GB = 1e9 B, TB = 1e12 B, PB = 1e15 B
  - Compute            : FLOP, TFLOPS = 1e12 FLOP/s, PFLOPS = 1e15 FLOP/s
  - Time               : seconds (s), ms = 1e-3 s, us = 1e-6 s, ns = 1e-9 s
  - Energy / Power     : Joules (J), pJ = 1e-12 J, Watts (W = J/s)
  - Temperature        : Kelvin (K)

No ML benchmark scores are invented; quality gates are enforced analytically via
Shannon/Fano mutual-information bounds, linear associative rank bounds, and
verifier-guided retry mechanics.
"""

from __future__ import annotations
from dataclasses import dataclass, replace
import json
import math
import sys
from typing import Callable, Dict, List, Tuple

K_BOLTZMANN = 1.380649e-23  # J / K
C_VACUUM = 2.99792458e8     # m / s


def landauer_joules_per_bit(temp_k: float) -> float:
    return K_BOLTZMANN * temp_k * math.log(2.0)


@dataclass(frozen=True)
class HardwareSpec:
    code: str
    name: str
    temp_k: float
    # Compute & clock
    unit_flops_fp8: float          # Sustained dense-equiv FLOP/s per unit (rack/wafer/pod)
    clk_ghz: float                 # Logic clock frequency (GHz)
    e_flop_pj: float               # Cold/die energy per FP8 FLOP (pJ/FLOP)
    # Tier-1 local SRAM (on-die or 3D-stacked SRAM-on-logic)
    sram_cap_bytes: float          # Per-unit Tier-1 SRAM capacity (B)
    sram_bw_bps: float             # Per-unit Tier-1 SRAM bandwidth (B/s)
    e_sram_pj_per_byte: float      # Energy per byte accessed in Tier-1 SRAM (pJ/B)
    # Tier-2 capacity memory (HBM3e / off-wafer MemoryX / vertical 3D-DRAM)
    dram_cap_bytes: float          # Per-unit Tier-2 DRAM capacity (B)
    dram_bw_bps: float             # Per-unit Tier-2 DRAM bandwidth (B/s)
    e_dram_pj_per_byte: float      # Energy per byte accessed in Tier-2 DRAM (pJ/B)
    # Scale-up / Inter-unit / NoC collective fabric
    fabric_bw_bps: float           # Collective bisection bandwidth per unit (B/s)
    e_fabric_pj_per_bit: float     # Interconnect energy (pJ/bit)
    hop_latency_s: float           # Per-hop router/SerDes/E-O-E latency (s)
    prop_speed_mps: float          # Signal propagation speed across module (m/s)
    characteristic_path_m: float   # Typical collective reduction path length (m)
    # Thermal, packaging, cryogenic & photonic conversion parameters
    die_area_mm2: float            # Active cooled silicon footprint per unit (mm^2)
    max_flux_w_per_mm2: float      # Max removable thermal flux (W/mm^2)
    static_power_w: float          # Idle/leakage cold-stage power per active unit (W)
    pue: float                     # Facility / warm-loop PUE multiplier (>= 1.0)
    is_cryo: bool = False
    cryo_cop: float = 1e9          # Cryocooler COP = Q_cold / W_compressor
    rt_ancillary_w: float = 0.0    # Room-temp laser/control ancillary static power (W)
    is_photonic_mac: bool = False
    adc_enob: float = 8.0          # Photonic readout ADC effective bits
    adc_fom_walden_fj: float = 12.0  # Walden FoM (fJ / conversion-step)
    optical_vec_k: int = 256       # Inner product dimension amortized per DAC/ADC event
    laser_wallplug_eff: float = 0.22

    def effective_e_flop_pj(self) -> float:
        """Cold-stage (or room-temp die) dynamic energy per FLOP, excluding external 300K laser input."""
        if not self.is_photonic_mac:
            return self.e_flop_pj
        # Only absorbed on-die optical wave fraction (~35%) + cold-stage DAC/ADC conversion
        # dissipates inside the cryostat; external 300K comb-laser WPE is accounted via rt_laser_e_flop_pj().
        e_abs_cold_pj = 0.35 * self.e_flop_pj if self.is_cryo else (self.e_flop_pj / max(self.laser_wallplug_eff, 1e-3))
        e_conv_pj = 1.35 * (self.adc_fom_walden_fj * 1e-3) * (2.0 ** self.adc_enob)
        e_conv_per_flop_cold_pj = e_conv_pj / (2.0 * self.optical_vec_k)
        return e_abs_cold_pj + e_conv_per_flop_cold_pj

    def rt_laser_e_flop_pj(self) -> float:
        """Room-temperature external CW laser electrical input per photonic FLOP (not cryocooled)."""
        if not (self.is_photonic_mac and self.is_cryo):
            return 0.0
        return self.e_flop_pj / max(self.laser_wallplug_eff, 1e-3)

    def wallplug_multiplier(self) -> float:
        """Converts cold-stage dissipated Joules to wall-plug Joules."""
        if self.is_cryo:
            return self.pue * (1.0 + 1.0 / max(self.cryo_cop, 1e-4))
        return self.pue

    def max_thermal_power_w(self) -> float:
        return self.die_area_mm2 * self.max_flux_w_per_mm2


@dataclass(frozen=True)
class WorkloadSpec:
    code: str
    name: str
    l_in: int                  # Input context token-equivalents
    l_reason: int              # Internal reasoning token-equivalents
    l_out: int                 # Verified output token-equivalents
    n_verifier_stages: int     # External verifier / tool checks
    tool_ext_latency_s: float  # External sandbox/tool latency per check (s)
    exact_id_tokens: int       # Count of incompressible exact-recall tokens in input
    bits_per_id_token: float   # Entropy per exact identifier token (bits)
    base_stage_fail_p: float   # Baseline algorithmic mistake prob per verifier stage


@dataclass(frozen=True)
class ModelSpec:
    code: str
    name: str
    paradigm: str
    total_params: float            # Total weight parameters (1 byte/param in FP8)
    active_params: float           # Active backbone parameters per step
    n_layers: int                  # Sequential block depth per forward pass
    n_attn_layers: int             # Layers with growing token/concept KV cache
    n_ssm_layers: int              # Layers with fixed-size linear/recurrent matrix state
    kv_bytes_per_tok_layer: float  # KV cache bytes per token (or concept) per attn layer
    ssm_state_bytes_layer: float   # Fixed recurrent state bytes per SSM layer
    ssm_exact_slots_layer: int     # Orthogonal associative slots per SSM layer (n_heads*d_k)
    # NCM / Hierarchical Concept lifecycle parameters
    is_ncm: bool = False
    concept_k: float = 1.0         # Mean tokens per concept patch/span
    enc_params: float = 0.0        # Local token->concept encoder params
    dec_params: float = 0.0        # Local concept->token decoder params
    latent_reasoning: bool = False # True if reasoning stays in latent space without token decode
    # Episodic sparse addressable memory (Dual-Memory NCM / PKM)
    has_episodic_mem: bool = False
    episodic_bytes_per_tok: float = 0.0  # Addressable compressed KV slot bytes per raw token
    episodic_topk_tokens: int = 0        # Sparse retrieved token slots per concept step
    pkm_lookup_bytes_step: float = 0.0   # Product-key million-expert retrieval bytes/step
    # Parallel / Speculative / Block-Diffusion decoding parameters
    spec_accept_len: float = 1.0   # Accepted tokens (or concepts) per verification pass
    spec_verify_width: int = 1     # Parallel candidate nodes evaluated per pass
    spec_draft_overhead: float = 0.0  # Fractional compute/BW overhead of drafter
    block_diff_size: int = 1       # Block diffusion block width (tokens)
    block_diff_steps: int = 1      # Denoising steps per block
    # Reliability / lossy compression penalty
    lossy_fail_coeff: float = 0.0  # Retry prob sensitivity to (k - 1) on exactness checks
    irregular_gather_pen: float = 1.0  # Bandwidth efficiency penalty on coarse-line HBM


def build_hardware_platforms() -> Dict[str, HardwareSpec]:
    return {
        # H0: Frontier GPU Rack (16-GPU NVLink5 domain slice of GB200 NVL72;
        # holds 3.07 TB HBM3e, 128 TB/s HBM3e, 36 PFLOPS sustained dense FP8)
        "H0": HardwareSpec(
            code="H0",
            name="GB200-NVL72 GPU Domain (16x B200, HBM3e + Elec NVLink5)",
            temp_k=335.0,
            unit_flops_fp8=36.0e15,
            clk_ghz=1.95,
            e_flop_pj=0.34,
            sram_cap_bytes=1.0e9,          # ~64 MB L2/shared SRAM per GPU x 16 = 1.0 GB
            sram_bw_bps=112.0e12,          # ~7 TB/s on-die L2 aggregate
            e_sram_pj_per_byte=2.2,
            dram_cap_bytes=3072.0e9,       # 192 GB HBM3e x 16 = 3.072 TB
            dram_bw_bps=128.0e12,          # 8 TB/s x 16 = 128 TB/s
            e_dram_pj_per_byte=28.0,       # ~3.5 pJ/bit HBM3e + PHY
            fabric_bw_bps=14.4e12,         # 900 GB/s uni-dir NVLink5 x 16
            e_fabric_pj_per_bit=1.50,      # Electrical SerDes + NVSwitch
            hop_latency_s=550e-9,          # NVSwitch hop + SerDes framing
            prop_speed_mps=1.5e8,          # Copper/PCB trace propagation
            characteristic_path_m=1.2,
            die_area_mm2=16 * 1600.0,      # 16 dual-reticle Blackwell packages
            max_flux_w_per_mm2=1.20,       # Direct cold-plate liquid cooling
            static_power_w=4800.0,         # 300 W idle/static per GPU slice
            pue=1.12,
        ),
        # H1: Monolithic 2D Wafer-Scale SRAM Cluster (WSE-3-class per wafer;
        # simulator scales wafer count W >= ceil(weights/44GB) automatically)
        "H1": HardwareSpec(
            code="H1",
            name="2D Wafer-Scale SRAM Cluster (WSE-3-class Multi-Wafer)",
            temp_k=330.0,
            unit_flops_fp8=62.5e15,        # Dense-equiv FP8 per wafer
            clk_ghz=1.10,
            e_flop_pj=0.24,
            sram_cap_bytes=44.0e9,         # 44 GB on-wafer distributed SRAM
            sram_bw_bps=21.0e15,           # 21 PB/s on-wafer SRAM bandwidth
            e_sram_pj_per_byte=1.6,
            dram_cap_bytes=2048.0e9,       # Off-wafer MemoryX DRAM shelf
            dram_bw_bps=1.2e12,            # 1.2 TB/s off-wafer SwarmX/MemoryX I/O cliff!
            e_dram_pj_per_byte=42.0,       # Off-wafer SerDes + DRAM read energy
            fabric_bw_bps=1.2e12,          # Inter-wafer bisection bandwidth per wafer
            e_fabric_pj_per_bit=2.40,      # Off-wafer electrical cabling
            hop_latency_s=950e-9,          # Inter-wafer SwarmX router + link hop
            prop_speed_mps=0.7e8,          # Repeated 2D on-wafer metal mesh
            characteristic_path_m=0.30,
            die_area_mm2=46225.0,
            max_flux_w_per_mm2=0.65,       # Planar cold-plate wafer limit (~30 kW/wafer)
            static_power_w=7500.0,         # Per-wafer static/clock grid draw
            pue=1.10,
        ),
        # H2: 3D-Stacked Wafer-Scale Distributed SRAM-on-Logic + Tiered 3D-DRAM
        # + Co-Packaged Optical (CPO) NoC + Microchannel Silicon Cooling (2-wafer pod)
        "H2": HardwareSpec(
            code="H2",
            name="3D Wafer-Scale SRAM-on-Logic + 3D-DRAM + CPO NoC + Microchannel",
            temp_k=315.0,
            unit_flops_fp8=320.0e15,       # 2-wafer 3D logic pod (160 PFLOPS/wafer)
            clk_ghz=2.20,
            e_flop_pj=0.13,
            sram_cap_bytes=768.0e9,        # 384 GB/wafer x 2 = 768 GB 3D hybrid-bonded SRAM
            sram_bw_bps=180.0e15,          # 180 PB/s vertical Cu-Cu hybrid bond SRAM BW
            e_sram_pj_per_byte=0.85,       # Ultra-short <5 um vertical TSV/hybrid-bond
            dram_cap_bytes=8192.0e9,       # 4 TB/wafer x 2 = 8 TB vertical 3D-DRAM/HBM4
            dram_bw_bps=192.0e12,          # 96 TB/s/wafer x 2 vertical 3D-DRAM BW
            e_dram_pj_per_byte=7.5,        # BoW/hybrid-bond 3D-DRAM (~0.94 pJ/bit)
            fabric_bw_bps=64.0e12,         # 64 TB/s Co-Packaged Optical waveguide NoC
            e_fabric_pj_per_bit=0.25,      # Silicon photonic micro-ring CPO link
            hop_latency_s=35e-9,           # Direct optical waveguide E-O-E pass
            prop_speed_mps=2.0e8,          # c / n_eff in SiO2/SiN waveguide
            characteristic_path_m=0.22,
            die_area_mm2=2 * 46225.0,
            max_flux_w_per_mm2=6.00,       # Etched in-silicon microchannel cooling
            static_power_w=6200.0,
            pue=1.05,
        ),
        # H3: Long-Shot Cryogenic (55 K) 3D Ultra-Low-Vdd/Adiabatic CMOS
        # + Optical Crossbar + Photonic Coherent Tensor Cores
        "H3": HardwareSpec(
            code="H3",
            name="Cryo (55K) 3D Adiabatic CMOS + Optical Crossbar + Photonic Cores",
            temp_k=55.0,
            unit_flops_fp8=900.0e15,       # High-clock coherent photonic tensor cores
            clk_ghz=8.00,                  # Optical modulation rate / cryo CMOS control
            e_flop_pj=0.006,               # Optical wave energy before laser/ADC overhead
            sram_cap_bytes=1024.0e9,       # 1 TB 3D cryo-SRAM (zero-refresh/ultra-low leak)
            sram_bw_bps=320.0e15,
            e_sram_pj_per_byte=0.18,       # Cold-stage low-Vdd (0.22V) 3D SRAM
            dram_cap_bytes=8192.0e9,       # 8 TB cryo-3D-DRAM (long retention at 55K)
            dram_bw_bps=256.0e12,
            e_dram_pj_per_byte=1.60,       # Cold-stage 3D cryo-DRAM
            fabric_bw_bps=160.0e12,        # Passive AWGR optical crossbar
            e_fabric_pj_per_bit=0.05,      # Cold stage optical crossbar
            hop_latency_s=12e-9,           # All-optical crossbar flight + cryo TIA
            prop_speed_mps=2.0e8,
            characteristic_path_m=0.18,
            die_area_mm2=2 * 46225.0,
            max_flux_w_per_mm2=0.35,       # Cryogenic cold-head heat lift limit!
            static_power_w=420.0,          # Steep subthreshold slope slashes leakage at 55K
            pue=1.05,
            is_cryo=True,
            cryo_cop=0.08,                 # Realistic 55K->300K cryocooler (~36% of Carnot 0.224)
            rt_ancillary_w=3200.0,         # Room-temp comb laser & cryo electronics housekeeping
            is_photonic_mac=True,
            adc_enob=7.5,
            adc_fom_walden_fj=10.0,
            optical_vec_k=256,
            laser_wallplug_eff=0.22,
        ),
    }


def build_workloads() -> Dict[str, WorkloadSpec]:
    return {
        "W1": WorkloadSpec(
            code="W1",
            name="Interactive Turn (4K -> 512 verified tok)",
            l_in=4_096,
            l_reason=0,
            l_out=512,
            n_verifier_stages=1,
            tool_ext_latency_s=0.0,
            exact_id_tokens=32,
            bits_per_id_token=16.0,
            base_stage_fail_p=0.015,
        ),
        "W2": WorkloadSpec(
            code="W2",
            name="Long-Context Audit (1M -> 1K exact citation/ID recall)",
            l_in=1_000_000,
            l_reason=0,
            l_out=1_024,
            n_verifier_stages=1,
            tool_ext_latency_s=0.0,
            exact_id_tokens=50_000,        # 5% of 1M tokens are arbitrary citations/UUIDs/nums
            bits_per_id_token=16.0,        # 800,000 bits of incompressible exact-ID entropy
            base_stage_fail_p=0.020,
        ),
        "W3": WorkloadSpec(
            code="W3",
            name="Multi-Step Reasoning & Action (32K + 16K reason + 8 checks)",
            l_in=32_768,
            l_reason=16_384,
            l_out=2_048,
            n_verifier_stages=8,
            tool_ext_latency_s=0.020,      # 20 ms external tool/sandbox check per stage
            exact_id_tokens=1_024,
            bits_per_id_token=16.0,
            base_stage_fail_p=0.025,
        ),
    }


def build_models() -> Dict[str, ModelSpec]:
    # Reference frontier scale: 512B total / 32B active (or 512B dense baseline),
    # 64 layers, FP8 (1 byte/param).
    # MLA compressed KV: d_c=512 + d_R=64 = 576 B/tok/layer.
    # GQA-8 KV: 2 * 8 * 128 = 2048 B/tok/layer.
    # Gated-DeltaNet matrix state: 64 heads * 128 * 128 * 2B = 2,097,152 B/layer (8192 exact slots/layer).
    return {
        "M_REF": ModelSpec(
            code="M_REF",
            name="Ref Frontier Sparse MoE-Hybrid (512B/32B, 1:3 MLA+GDN, AR)",
            paradigm="Comparison-A Reference MoE-Hybrid",
            total_params=512e9,
            active_params=32e9,
            n_layers=64,
            n_attn_layers=16,
            n_ssm_layers=48,
            kv_bytes_per_tok_layer=576.0,
            ssm_state_bytes_layer=2.097e6,
            ssm_exact_slots_layer=2048,
        ),
        "M1": ModelSpec(
            code="M1",
            name="Dense Transformer (512B Dense, GQA-8, Standard AR)",
            paradigm="Dense Transformer",
            total_params=512e9,
            active_params=512e9,
            n_layers=64,
            n_attn_layers=64,
            n_ssm_layers=0,
            kv_bytes_per_tok_layer=2048.0,
            ssm_state_bytes_layer=0.0,
            ssm_exact_slots_layer=0,
        ),
        "M2": ModelSpec(
            code="M2",
            name="Fine-Grained MoE + MLA + Million-Expert PEER/PKM (512B+256B/32B)",
            paradigm="Sparse MoE + MLA + PKM/PEER",
            total_params=768e9,            # 512B MoE + 256B product-key memory bank
            active_params=32e9,
            n_layers=64,
            n_attn_layers=64,
            n_ssm_layers=0,
            kv_bytes_per_tok_layer=576.0,
            ssm_state_bytes_layer=0.0,
            ssm_exact_slots_layer=0,
            pkm_lookup_bytes_step=32.0e6,  # Scattered tiny-expert product-key fetches/step
            irregular_gather_pen=1.35,
        ),
        "M3": ModelSpec(
            code="M3",
            name="Pure Recurrent Gated-DeltaNet / TTT MoE (512B/32B, Fixed State)",
            paradigm="Pure Linear/SSM/TTT Recurrent",
            total_params=512e9,
            active_params=32e9,
            n_layers=64,
            n_attn_layers=0,
            n_ssm_layers=64,
            kv_bytes_per_tok_layer=0.0,
            ssm_state_bytes_layer=2.097e6,
            ssm_exact_slots_layer=2048,    # 64*128 rank capacity per layer << 50,000 exact IDs!
        ),
        "M4": ModelSpec(
            code="M4",
            name="Hybrid MoE + 3:1 GDN/MLA + EAGLE-3 Tree SpecVerify (512B/32B)",
            paradigm="Hybrid MoE-GDN/MLA + Tree Speculative",
            total_params=512e9,
            active_params=32e9,
            n_layers=64,
            n_attn_layers=16,
            n_ssm_layers=48,
            kv_bytes_per_tok_layer=576.0,
            ssm_state_bytes_layer=2.097e6,
            ssm_exact_slots_layer=2048,
            spec_accept_len=4.2,
            spec_verify_width=8,
            spec_draft_overhead=0.06,
        ),
        "M5": ModelSpec(
            code="M5",
            name="Block-Diffusion / Mercury-Style Parallel LLM (512B/32B, B_blk=32)",
            paradigm="Parallel Block-Diffusion / Jacobi",
            total_params=512e9,
            active_params=32e9,
            n_layers=64,
            n_attn_layers=16,
            n_ssm_layers=48,
            kv_bytes_per_tok_layer=576.0,
            ssm_state_bytes_layer=2.097e6,
            ssm_exact_slots_layer=2048,
            block_diff_size=32,
            block_diff_steps=6,            # 32 tokens / 6 denoising steps = 5.33 tok/step
        ),
        "M6": ModelSpec(
            code="M6",
            name="Event-Driven Contextual Sparse + Hybrid MoE (512B/14B active)",
            paradigm="Event-Driven Sparse Activation",
            total_params=512e9,
            active_params=14e9,            # Dynamic thresholded neuron/channel gating
            n_layers=64,
            n_attn_layers=16,
            n_ssm_layers=48,
            kv_bytes_per_tok_layer=576.0,
            ssm_state_bytes_layer=2.097e6,
            ssm_exact_slots_layer=2048,
            spec_accept_len=3.6,
            spec_verify_width=12,
            spec_draft_overhead=0.08,
            irregular_gather_pen=1.45,     # Unstructured sparse gather hurts HBM cachelines
        ),
        "M7": ModelSpec(
            code="M7",
            name="NCM-a: Sentence-Span Continuous NCM (LCM-style, k=10, Lossy)",
            paradigm="NCM (a) Fixed/Sentence-Span Continuous",
            total_params=516e9,
            active_params=32e9,
            n_layers=64,
            n_attn_layers=16,              # Attends only over compressed sentence vectors!
            n_ssm_layers=48,
            kv_bytes_per_tok_layer=576.0,  # Stored per concept (1/k of token length)
            ssm_state_bytes_layer=2.097e6,
            ssm_exact_slots_layer=2048,
            is_ncm=True,
            concept_k=10.0,
            enc_params=2.0e9,
            dec_params=2.0e9,
            latent_reasoning=True,
            has_episodic_mem=False,
            lossy_fail_coeff=0.022,        # Sentence vector bottleneck loses exact literals/IDs
        ),
        "M8": ModelSpec(
            code="M8",
            name="NCM-b: Entropy-Gated Variable-Patch NCM (BLT/H-Net-style, k=5.5)",
            paradigm="NCM (b) Entropy-Gated Hierarchical Patch",
            total_params=516e9,
            active_params=32e9,
            n_layers=64,
            n_attn_layers=16,
            n_ssm_layers=48,
            kv_bytes_per_tok_layer=576.0,
            ssm_state_bytes_layer=2.097e6,
            ssm_exact_slots_layer=2048,
            is_ncm=True,
            concept_k=5.5,                 # High-entropy spans stay k~1-2; predictable spans k~9
            enc_params=2.0e9,
            dec_params=2.0e9,
            latent_reasoning=False,        # Decodes hierarchical byte/token patches via local model
            has_episodic_mem=True,
            episodic_bytes_per_tok=192.0,  # Lightweight local encoder byte/token cross-attn cache
            episodic_topk_tokens=512,
            lossy_fail_coeff=0.0035,
        ),
        "M9": ModelSpec(
            code="M9",
            name="NCM-c: Latent Workspace + Sparse Episodic Mem + Draft-Verify (k=6)",
            paradigm="NCM (c) Dual-Memory Latent + Draft-Verify",
            total_params=516e9,
            active_params=32e9,
            n_layers=64,
            n_attn_layers=8,               # Fast local concept workspace attention
            n_ssm_layers=56,               # Fast recurrent latent state in Tier-1 3D SRAM
            kv_bytes_per_tok_layer=576.0,
            ssm_state_bytes_layer=2.097e6,
            ssm_exact_slots_layer=2048,
            is_ncm=True,
            concept_k=6.0,
            enc_params=2.0e9,
            dec_params=2.0e9,
            latent_reasoning=True,         # Internal thoughts stay in continuous latent workspace
            has_episodic_mem=True,
            episodic_bytes_per_tok=160.0,  # Indexed compressed MLA episodic slots across 8 anchor layers
            episodic_topk_tokens=256,      # Content-addressable top-256 exact token retrieval/step
            spec_accept_len=5.0,           # Concept-conditioned parallel draft-verify acceptance
            spec_verify_width=8,
            spec_draft_overhead=0.05,
            lossy_fail_coeff=0.0012,       # Addressable episodic memory + token verifier preserves exactness
        ),
    }


def compute_unit_scaling(hw: HardwareSpec, model: ModelSpec, batch_size: int, seq_len: int) -> Tuple[int, float]:
    """
    Determines number of hardware units required (critical for H1 2D multi-wafer
    scaling) and fraction of active weights/state resident in Tier-1 SRAM vs Tier-2 DRAM.
    """
    weight_bytes = model.total_params * 1.0  # FP8 = 1 B/param
    eff_seq = seq_len / model.concept_k if model.is_ncm else float(seq_len)
    kv_per_req = (
        model.n_attn_layers * model.kv_bytes_per_tok_layer * eff_seq
        + model.n_ssm_layers * model.ssm_state_bytes_layer
        + (model.episodic_bytes_per_tok * seq_len if model.has_episodic_mem else 0.0)
    )
    total_state_bytes = batch_size * kv_per_req

    if hw.code == "H1":
        # Monolithic 2D Wafer-Scale engines keep weights on-wafer across W wafers;
        # reserve 15% of each wafer's 44 GB SRAM for activations/workspace.
        usable_sram_per_wafer = 0.85 * hw.sram_cap_bytes
        n_units = max(1, math.ceil(weight_bytes / usable_sram_per_wafer))
        rem_sram = n_units * hw.sram_cap_bytes - weight_bytes
        sram_state_frac = min(1.0, max(0.0, rem_sram) / max(total_state_bytes, 1.0))
        return n_units, sram_state_frac

    # H0, H2, H3: single rack-slice / 3D pod unless total memory exceeds Tier1+Tier2
    total_mem_needed = weight_bytes + total_state_bytes
    per_unit_cap = hw.sram_cap_bytes + hw.dram_cap_bytes
    n_units = max(1, math.ceil(total_mem_needed / (0.90 * per_unit_cap)))
    return n_units, 0.0


def serial_step_floor_s(hw: HardwareSpec, n_layers: int, n_units: int, vec_dim: int = 8192) -> float:
    """
    Amdahl irreducible sequential critical-path latency per forward pass:
      n_layers * (attn_sublayer + moe_sublayer + 2 collectives + wire_ToF).
    """
    clk_s = 1.0 / (hw.clk_ghz * 1e9)
    # 2 sublayers/block (Attention/SSM + MoE Router/FFN):
    # ~168 sequential pipeline/gate stages + 4*ceil(log2(vec_dim)) reduction tree stages
    red_stages = 4 * math.ceil(math.log2(max(vec_dim, 2)))
    t_logic_per_layer = (168 + red_stages) * clk_s
    # 2 collectives per Transformer/MoE block; multi-unit adds log2(n_units) inter-unit hops
    n_hops_per_col = 1 if n_units == 1 else (1 + math.ceil(math.log2(n_units)))
    t_flight = hw.characteristic_path_m / hw.prop_speed_mps
    t_collective_per_layer = 2.0 * (0.65 * hw.hop_latency_s * n_hops_per_col + 0.5 * t_flight)
    return n_layers * (t_logic_per_layer + t_collective_per_layer)


def exact_recall_shortfall_rescan_factor(
    model: ModelSpec, wl: WorkloadSpec
) -> Tuple[float, float, float]:
    """
    Information-theoretic & associative-rank exact recall check.
    Returns (mutual_info_cap_bits, required_exact_bits, fallback_rescan_passes).
      1) Shannon/Fano bound: I(X_{1:L}; State) <= B_addressable_bits.
      2) Linear matrix RNN rank bound: exact interference-free key recall in
         sum_t alpha_t v_t k_t^T is bounded by rank <= n_heads * d_k per layer.
    If a model lacks full/episodic token-addressable KV and fails the exact-ID
    entropy requirement on W2, passing the verified-output quality gate forces
    chunked context re-scans / retrieval retries.
    """
    req_bits = wl.exact_id_tokens * wl.bits_per_id_token
    if req_bits <= 0:
        return 1e18, 0.0, 0.0

    # Full attention KV or addressable episodic memory scales O(L) with input!
    if not model.is_ncm and model.n_attn_layers > 0:
        cap_bits = model.n_attn_layers * model.kv_bytes_per_tok_layer * wl.l_in * 8.0
        return cap_bits, req_bits, 0.0

    if model.is_ncm and model.has_episodic_mem:
        cap_bits = model.episodic_bytes_per_tok * wl.l_in * 8.0
        return cap_bits, req_bits, 0.0

    # Otherwise: Pure fixed-state SSM (M3) or Lossy Sentence-Span NCM without episodic mem (M7)
    if model.n_attn_layers == 0:
        # Pure SSM: raw state bits = n_ssm_layers * ssm_state_bytes_layer * 8,
        # BUT exact orthogonal key-value capacity is rank-bounded by ssm_exact_slots_layer
        # across independent retrieval subspaces (~4 layers of distinct summary subspaces).
        eff_exact_tokens = 4.0 * model.ssm_exact_slots_layer
        eff_bits = eff_exact_tokens * wl.bits_per_id_token
    else:
        # Sentence-span NCM (M7): SONAR-like semantic sentence vector discards verbatim UUID/citation
        # surface strings, retaining at most ~2.5 bits/token of type/topic cue on arbitrary identifiers.
        eff_bits = wl.exact_id_tokens * 2.5

    if eff_bits >= req_bits:
        return eff_bits, req_bits, 0.0

    # Fano lower bound on exact-block error rate p_err >= 1 - eff_bits / req_bits;
    # to satisfy verified exact citation audit, system must run targeted re-scan pass(es).
    shortfall_ratio = 1.0 - (eff_bits / req_bits)
    rescan_passes = 1.5 * shortfall_ratio  # Targeted chunk re-read + verify overhead
    return eff_bits, req_bits, rescan_passes


def memory_access_cost(
    hw: HardwareSpec,
    n_units: int,
    weight_bytes_accessed: float,
    fast_state_bytes: float,
    cold_state_bytes: float,
    irregular_pen: float = 1.0,
) -> Tuple[float, float]:
    """
    Places total model weights + fast state into Tier-1 SRAM up to capacity,
    spilling remaining weights and cold episodic/KV traffic to Tier-2 DRAM.
    Returns (t_mem_seconds, e_mem_cold_joules).
    """
    sram_cap = n_units * hw.sram_cap_bytes
    sram_bw = n_units * hw.sram_bw_bps
    dram_bw = n_units * hw.dram_bw_bps

    # Fast recurrent/workspace state gets priority in Tier-1 SRAM
    sram_used_state = min(fast_state_bytes, 0.35 * sram_cap)
    state_spill_dram = max(0.0, fast_state_bytes - sram_used_state) + cold_state_bytes

    rem_sram_for_weights = max(0.0, sram_cap - sram_used_state)
    # Fraction of model weights that fit persistently in Tier-1 SRAM
    # (weights accessed are proportional to resident fraction when tiled across layers)
    sram_weight_bytes = min(weight_bytes_accessed, rem_sram_for_weights)
    dram_weight_bytes = max(0.0, weight_bytes_accessed - sram_weight_bytes)

    # Irregular sparse / product-key gather degrades coarse-cacheline DRAM efficiency on H0/H1,
    # mitigated on fine-grained 3D hybrid-bonded H2/H3.
    eff_pen = irregular_pen if hw.code in ("H0", "H1") else (1.0 + 0.25 * (irregular_pen - 1.0))
    dram_total_bytes = dram_weight_bytes + state_spill_dram * eff_pen
    sram_total_bytes = sram_weight_bytes + sram_used_state

    t_sram = sram_total_bytes / max(sram_bw, 1.0)
    t_dram = dram_total_bytes / max(dram_bw, 1.0)
    # Tier-1 and Tier-2 channels operate concurrently across layers
    t_mem = max(t_sram, t_dram)

    e_mem_j = (
        sram_total_bytes * hw.e_sram_pj_per_byte
        + dram_total_bytes * hw.e_dram_pj_per_byte
    ) * 1e-12
    return t_mem, e_mem_j


def evaluate_task(
    hw: HardwareSpec,
    model: ModelSpec,
    wl: WorkloadSpec,
    batch_size: int = 1,
) -> Dict[str, float]:
    """
    Analytical Roofline + Amdahl + Memory-Hierarchy + Verifier-Retry evaluation
    of `batch_size` concurrent tasks of workload `wl`, normalized per verified task.
    """
    total_seq = wl.l_in + wl.l_reason + wl.l_out
    n_units, _ = compute_unit_scaling(hw, model, batch_size, total_seq)
    peak_flops = n_units * hw.unit_flops_fp8
    e_flop_j = hw.effective_e_flop_pj() * 1e-12
    e_fab_byte_j = hw.e_fabric_pj_per_bit * 8.0 * 1e-12

    # ---- 1. PREFILL / CONCEPT ENCODING PHASE (T_encode) ----
    k = model.concept_k if model.is_ncm else 1.0
    l_in_backbone = wl.l_in / k
    # Quadratic attention term during prefill (d_attn_eff = 4096)
    d_attn = 4096.0
    attn_prefill_flops_req = 2.0 * model.n_attn_layers * d_attn * (l_in_backbone ** 2)
    backbone_prefill_flops_req = 2.0 * model.active_params * l_in_backbone
    enc_flops_req = (2.0 * model.enc_params * wl.l_in) if model.is_ncm else 0.0
    prefill_flops_batch = batch_size * (enc_flops_req + backbone_prefill_flops_req + attn_prefill_flops_req)

    # Prefill streams weights once for the batch + writes KV / episodic slots + flash-attn SRAM tiles
    kv_written_batch = batch_size * (
        model.n_attn_layers * model.kv_bytes_per_tok_layer * l_in_backbone
        + (model.episodic_bytes_per_tok * wl.l_in if model.has_episodic_mem else 0.0)
    )
    fast_prefill_state = batch_size * model.n_ssm_layers * model.ssm_state_bytes_layer
    t_mem_pre, e_mem_pre = memory_access_cost(
        hw, n_units, model.total_params + model.enc_params, fast_prefill_state, kv_written_batch, model.irregular_gather_pen
    )
    # All-reduce / expert dispatch traffic across fabric (~2 * d_model * L * n_layers * 2 bytes)
    fab_bytes_pre = batch_size * l_in_backbone * model.n_layers * 8192.0 * 2.0 * (0.25 if n_units == 1 else 1.0)
    t_fab_pre = fab_bytes_pre / max(n_units * hw.fabric_bw_bps, 1.0)
    t_comp_pre = prefill_flops_batch / peak_flops
    # Chunked prefill serial floor (1 pass per ~4096 backbone tokens)
    n_pre_chunks = max(1, math.ceil(l_in_backbone / 4096.0))
    t_ser_pre = n_pre_chunks * serial_step_floor_s(hw, model.n_layers, n_units)
    t_encode_batch = max(t_ser_pre, max(t_comp_pre, t_mem_pre, t_fab_pre) + 0.35 * t_ser_pre)
    e_encode_cold_batch = prefill_flops_batch * e_flop_j + e_mem_pre + fab_bytes_pre * e_fab_byte_j

    # Check W2 exact-recall information bound (pure SSM / lossy NCM must re-scan chunks on W2)
    cap_bits, req_bits, rescan_passes = exact_recall_shortfall_rescan_factor(model, wl)
    if rescan_passes > 0.0:
        t_encode_batch *= (1.0 + rescan_passes)
        e_encode_cold_batch *= (1.0 + rescan_passes)

    # ---- 2. INTERNAL REASONING + OUTPUT GENERATION STEPS ----
    def eval_generation_segment(n_raw_tokens: int, is_internal_reasoning: bool, avg_ctx_raw: float) -> Tuple[float, float, float, float, float]:
        """Returns (t_step_total, t_episodic_part, t_decode_part, e_cold_total, flops_total) for batch."""
        if n_raw_tokens <= 0:
            return 0.0, 0.0, 0.0, 0.0, 0.0

        avg_ctx_backbone = avg_ctx_raw / k
        # Determine number of sequential backbone passes and parallel tokens evaluated per pass
        if model.is_ncm:
            n_concepts = n_raw_tokens / k
            if is_internal_reasoning and model.latent_reasoning:
                n_passes = n_concepts
                width_per_pass = 1.0
                draft_mult = 1.0
            else:
                # Output concept steps + concept-conditioned draft-verify
                n_passes = n_concepts
                width_per_pass = 1.0
                draft_mult = 1.0 + model.spec_draft_overhead
        elif model.block_diff_size > 1:
            n_passes = (n_raw_tokens / model.block_diff_size) * model.block_diff_steps
            width_per_pass = float(model.block_diff_size)
            draft_mult = 1.0
        else:
            n_passes = n_raw_tokens / model.spec_accept_len
            width_per_pass = float(model.spec_verify_width)
            draft_mult = 1.0 + model.spec_draft_overhead

        # Per-pass compute across batch
        tokens_eval_batch = batch_size * width_per_pass
        attn_step_flops = 2.0 * model.n_attn_layers * d_attn * avg_ctx_backbone * tokens_eval_batch
        episodic_flops = (
            2.0 * 8 * d_attn * model.episodic_topk_tokens * tokens_eval_batch
            if model.has_episodic_mem else 0.0
        )
        backbone_step_flops = 2.0 * model.active_params * tokens_eval_batch * draft_mult
        flops_per_pass = backbone_step_flops + attn_step_flops + episodic_flops

        # Per-pass weights read: Sparse MoE union of routed experts across `tokens_eval_batch`
        if model.active_params >= 0.95 * model.total_params:
            weights_read_pass = model.total_params
        else:
            # Coupon-collector union of active experts: intra-sequence draft/block tokens share ~65% locality
            eff_draws = batch_size * (1.0 + 0.35 * max(0.0, width_per_pass - 1.0))
            shared_w = 0.25 * model.active_params
            routed_pool = model.total_params - shared_w - model.pkm_lookup_bytes_step
            p_single_expert = (0.75 * model.active_params) / max(routed_pool, 1.0)
            union_frac = 1.0 - ((1.0 - p_single_expert) ** max(1.0, eff_draws))
            weights_read_pass = shared_w + routed_pool * union_frac + tokens_eval_batch * model.pkm_lookup_bytes_step

        # State read per pass: fast SSM + local concept KV vs cold growing KV / sparse episodic lookup
        fast_state_pass = batch_size * (
            model.n_ssm_layers * model.ssm_state_bytes_layer
            + (model.n_attn_layers * model.kv_bytes_per_tok_layer * avg_ctx_backbone if model.is_ncm else 0.0)
        )
        cold_kv_pass = batch_size * (
            (0.0 if model.is_ncm else model.n_attn_layers * model.kv_bytes_per_tok_layer * avg_ctx_backbone)
            + (model.episodic_bytes_per_tok * model.episodic_topk_tokens if model.has_episodic_mem else 0.0)
        )
        t_mem_pass, e_mem_pass = memory_access_cost(
            hw, n_units, weights_read_pass, fast_state_pass, cold_kv_pass, model.irregular_gather_pen
        )
        # Sparse episodic index probe + DRAM random subarray activation latency per concept step
        ep_bank_lat_s = {"H0": 320e-9, "H1": 480e-9, "H2": 38e-9, "H3": 14e-9}.get(hw.code, 100e-9)
        t_ep_only = (
            ep_bank_lat_s + (batch_size * model.episodic_bytes_per_tok * model.episodic_topk_tokens * model.irregular_gather_pen) / max(n_units * hw.dram_bw_bps, 1.0)
        ) if model.has_episodic_mem else 0.0
        t_mem_pass += t_ep_only

        fab_bytes_pass = tokens_eval_batch * model.n_layers * 8192.0 * 2.0 * (0.20 if n_units == 1 else 1.0)
        t_fab_pass = fab_bytes_pass / max(n_units * hw.fabric_bw_bps, 1.0)
        t_comp_pass = flops_per_pass / peak_flops
        t_ser_pass = serial_step_floor_s(hw, model.n_layers, n_units)

        t_single_pass = max(t_ser_pass, max(t_comp_pass, t_mem_pass, t_fab_pass) + 0.35 * t_ser_pass)
        t_backbone_seg = n_passes * t_single_pass
        e_backbone_seg = n_passes * (flops_per_pass * e_flop_j + e_mem_pass + fab_bytes_pass * e_fab_byte_j)
        total_flops_seg = n_passes * flops_per_pass

        # NCM Local Concept -> Verified Token Decoding cost (skipped during pure latent reasoning!)
        t_dec_seg = 0.0
        if model.is_ncm and not (is_internal_reasoning and model.latent_reasoning):
            dec_passes = n_raw_tokens / max(model.spec_accept_len, 1.0)
            dec_width = float(max(model.spec_verify_width, 1))
            # Local decoder + exact target boundary verification every k tokens
            dec_flops_pass = 2.0 * model.dec_params * batch_size * dec_width
            t_dec_mem, e_dec_mem = memory_access_cost(
                hw, n_units, model.dec_params, batch_size * 16e6, 0.0, 1.0
            )
            t_dec_ser = serial_step_floor_s(hw, 8, 1)
            t_dec_pass = max(t_dec_ser, max(dec_flops_pass / peak_flops, t_dec_mem) + 0.25 * t_dec_ser)
            # If target-model exactness verification is enabled (M9), run 1 parallel target verify pass per concept
            t_verify_add = 0.0
            e_verify_add = 0.0
            if model.spec_accept_len > 1.5:
                verify_passes = (n_raw_tokens / k) * 0.35  # Sparse uncertain-span target verify
                t_verify_add = verify_passes * t_single_pass
                e_verify_add = verify_passes * (flops_per_pass * e_flop_j + e_mem_pass)
                total_flops_seg += verify_passes * flops_per_pass
            t_dec_seg = dec_passes * t_dec_pass + t_verify_add
            e_backbone_seg += dec_passes * (dec_flops_pass * e_flop_j + e_dec_mem) + e_verify_add
            total_flops_seg += dec_passes * dec_flops_pass

        return t_backbone_seg + t_dec_seg, n_passes * t_ep_only, t_dec_seg, e_backbone_seg, total_flops_seg

    t_reas, t_ep_r, t_dec_r, e_reas_cold, flops_r = eval_generation_segment(
        wl.l_reason, True, wl.l_in + 0.5 * wl.l_reason
    )
    t_out, t_ep_o, t_dec_o, e_out_cold, flops_o = eval_generation_segment(
        wl.l_out, False, wl.l_in + wl.l_reason + 0.5 * wl.l_out
    )

    # ---- 3. VERIFIER / RETRY PENALTY WHEN LOSSY COMPRESSION CAUSES ERRORS ----
    # Lossy concept span error grows with (k - 1); amplified on exact-ID heavy W2 & multi-tool W3
    id_density_mult = 1.8 if wl.code == "W2" else (1.3 if wl.code == "W3" else 0.7)
    delta_p_lossy = model.lossy_fail_coeff * max(0.0, k - 1.0) * id_density_mult
    p_stage_fail = min(0.88, wl.base_stage_fail_p + delta_p_lossy)
    # Expected attempts per verifier stage = 1 / (1 - p_stage_fail)
    retry_mult = 1.0 / (1.0 - p_stage_fail)

    # Each retry re-runs stage reasoning + decode + external verifier check
    # (and for lossy NCM without episodic memory, also re-fetches raw span tokens)
    raw_span_refetch_t = 0.0
    raw_span_refetch_e = 0.0
    if model.is_ncm and not model.has_episodic_mem and delta_p_lossy > 0:
        raw_span_refetch_t = 0.12 * t_encode_batch * (retry_mult - 1.0)
        raw_span_refetch_e = 0.12 * e_encode_cold_batch * (retry_mult - 1.0)

    t_gen_verified_batch = (t_reas + t_out) * retry_mult + raw_span_refetch_t
    t_ext_tools = wl.n_verifier_stages * wl.tool_ext_latency_s * retry_mult
    t_total_batch_raw = t_encode_batch + t_gen_verified_batch + t_ext_tools

    e_dyn_cold_batch = e_encode_cold_batch + (e_reas_cold + e_out_cold) * retry_mult + raw_span_refetch_e

    # ---- 4. THERMAL FLUX THROTTLING & STATIC/WALL-PLUG POWER ACCOUNTING ----
    t_compute_active = max(t_total_batch_raw - t_ext_tools, 1e-9)
    avg_cold_dyn_power_w = e_dyn_cold_batch / t_compute_active
    total_cold_power_w = avg_cold_dyn_power_w + n_units * hw.static_power_w
    max_cold_power_w = n_units * hw.max_thermal_power_w()

    thermal_throttle = max(1.0, total_cold_power_w / max_cold_power_w)
    t_total_batch = (t_total_batch_raw - t_ext_tools) * thermal_throttle + t_ext_tools

    # Static cold energy + room-temperature ancillary energy over actual elapsed batch duration
    total_flops_batch = prefill_flops_batch + (flops_r + flops_o) * retry_mult
    e_rt_laser_wall_batch = total_flops_batch * (hw.rt_laser_e_flop_pj() * 1e-12) * hw.pue
    e_static_cold_batch = n_units * hw.static_power_w * t_total_batch
    e_cold_total_batch = e_dyn_cold_batch + e_static_cold_batch
    e_wallplug_batch = (
        e_cold_total_batch * hw.wallplug_multiplier()
        + e_rt_laser_wall_batch
        + n_units * hw.rt_ancillary_w * hw.pue * t_total_batch
    )

    total_flops_task = total_flops_batch / batch_size
    retry_time_s = t_total_batch - (t_encode_batch + t_reas + t_out + wl.n_verifier_stages * wl.tool_ext_latency_s)

    return {
        "hw": hw.code,
        "model": model.code,
        "workload": wl.code,
        "batch_size": batch_size,
        "n_units": n_units,
        "latency_s": t_total_batch,
        "throughput_tasks_per_s": batch_size / t_total_batch,
        "energy_wall_j": e_wallplug_batch / batch_size,
        "energy_dyn_wall_j": (e_dyn_cold_batch * hw.wallplug_multiplier() + e_rt_laser_wall_batch) / batch_size,
        "energy_static_wall_j": (e_wallplug_batch - e_dyn_cold_batch * hw.wallplug_multiplier()) / batch_size,
        "avg_wall_power_w": e_wallplug_batch / t_total_batch,
        "thermal_throttle": thermal_throttle,
        "total_flops_per_task": total_flops_task,
        "p_stage_fail": p_stage_fail,
        "retry_mult": retry_mult,
        "rescan_passes": rescan_passes,
        "t_encode_s": t_encode_batch * thermal_throttle,
        "t_concept_or_tok_step_s": ((t_reas - t_dec_r) + (t_out - t_dec_o)) * thermal_throttle,
        "t_episodic_s": (t_ep_r + t_ep_o) * thermal_throttle,
        "t_decode_s": (t_dec_r + t_dec_o) * thermal_throttle,
        "t_retry_and_tools_s": max(0.0, retry_time_s) + wl.n_verifier_stages * wl.tool_ext_latency_s,
    }


def compute_pareto_and_loaded_metrics(
    hw: HardwareSpec, model: ModelSpec, wl: WorkloadSpec
) -> Dict[str, float]:
    """
    Evaluates batch=1 single-user responsiveness AND sweeps batch B in {1..128}
    with Pollaczek-Khinchine M/G/1 queuing (C_s^2 = 0.25) to find:
      - Peak sustainable throughput (tasks/s)
      - Loaded SLA operating point (rho = 0.70 at optimal batch B* keeping service latency <= 2.5x B=1)
    """
    b1 = evaluate_task(hw, model, wl, batch_size=1)
    candidates = []
    for b in (1, 2, 4, 8, 16, 32, 64, 128):
        r = evaluate_task(hw, model, wl, batch_size=b)
        # Only keep single-pod/same-unit batch scaling (avoid buying extra racks just to inflate throughput)
        if r["n_units"] > b1["n_units"]:
            break
        candidates.append(r)

    peak_r = max(candidates, key=lambda x: x["throughput_tasks_per_s"])
    # SLA-constrained loaded operating point: service latency <= 2.5 * b1 latency, rho = 0.70
    sla_cands = [c for c in candidates if c["latency_s"] <= 2.5 * b1["latency_s"]]
    opt_r = max(sla_cands or [b1], key=lambda x: x["throughput_tasks_per_s"])
    rho = 0.70
    cs2 = 0.25  # Moderately regular verified workload service variance
    # Batch M/G/1 mean response time = T_service(B*) + (rho/(1-rho))*((1+cs2)/2)*(T_service(B*)/B*)*B* * 0.5
    q_wait_s = (rho / (1.0 - rho)) * ((1.0 + cs2) / 2.0) * (opt_r["latency_s"] / math.sqrt(opt_r["batch_size"]))
    loaded_p50_s = opt_r["latency_s"] + q_wait_s
    loaded_tput = rho * opt_r["throughput_tasks_per_s"]
    # Under rho=0.70 load, idle fraction 0.30 still burns static + ancillary power
    idle_power_w = opt_r["n_units"] * (
        hw.static_power_w * hw.wallplug_multiplier() + hw.rt_ancillary_w * hw.pue
    )
    loaded_energy_j = opt_r["energy_wall_j"] + ((1.0 - rho) / rho) * (idle_power_w / opt_r["throughput_tasks_per_s"])

    return {
        "b1_latency_s": b1["latency_s"],
        "b1_energy_j": b1["energy_wall_j"],
        "b1_dyn_energy_j": b1["energy_dyn_wall_j"],
        "b1_flops": b1["total_flops_per_task"],
        "n_units": b1["n_units"],
        "opt_batch": opt_r["batch_size"],
        "loaded_latency_s": loaded_p50_s,
        "loaded_tput_tasks_s": loaded_tput,
        "peak_tput_tasks_s": peak_r["throughput_tasks_per_s"],
        "loaded_energy_j": loaded_energy_j,
        "tasks_per_s_per_mw": loaded_tput / (opt_r["avg_wall_power_w"] * 1e-6),
        "retry_mult": b1["retry_mult"],
        "rescan_passes": b1["rescan_passes"],
        "lifecycle": {
            "t_encode_s": b1["t_encode_s"],
            "t_step_s": b1["t_concept_or_tok_step_s"],
            "t_episodic_s": b1["t_episodic_s"],
            "t_decode_s": b1["t_decode_s"],
            "t_retry_tools_s": b1["t_retry_and_tools_s"],
        },
    }


def bisect_crossover(fn: Callable[[float], float], lo: float, hi: float, tol: float = 1e-5) -> float | None:
    """Finds x in [lo, hi] where fn(x) == 0 via bisection, or None if no sign change."""
    flo, fhi = fn(lo), fn(hi)
    if flo == 0.0:
        return lo
    if fhi == 0.0:
        return hi
    if flo * fhi > 0.0:
        return None
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        fmid = fn(mid)
        if abs(fmid) < tol or (hi - lo) < tol:
            return mid
        if flo * fmid <= 0.0:
            hi, fhi = mid, fmid
        else:
            lo, flo = mid, fmid
    return 0.5 * (lo + hi)


def run_sensitivity_sweeps(
    hws: Dict[str, HardwareSpec],
    models: Dict[str, ModelSpec],
    wls: Dict[str, WorkloadSpec],
) -> Dict[str, object]:
    """Computes parameter sweeps + exact break-even crossover thresholds."""
    h2, h3 = hws["H2"], hws["H3"]
    m4, m7, m9 = models["M4"], models["M7"], models["M9"]
    w2, w3 = wls["W2"], wls["W3"]

    # 1. Cryo COP break-even: where H3 wall-plug loaded energy on W3 (with M9) beats H2
    h2_m9_w3_e = compute_pareto_and_loaded_metrics(h2, m9, w3)["loaded_energy_j"]
    cop_star_loaded = bisect_crossover(
        lambda cop: compute_pareto_and_loaded_metrics(replace(h3, cryo_cop=cop), m9, w3)["loaded_energy_j"] - h2_m9_w3_e,
        0.02, 0.60,
    )
    h2_m9_w3_b1e = evaluate_task(h2, m9, w3, 1)["energy_wall_j"]
    cop_star_b1 = bisect_crossover(
        lambda cop: evaluate_task(replace(h3, cryo_cop=cop), m9, w3, 1)["energy_wall_j"] - h2_m9_w3_b1e,
        0.02, 0.60,
    )

    # 2. Retry probability delta break-even on W3 (H2): where M9 loses latency or energy lead over M4
    m4_h2_w3 = evaluate_task(h2, m4, w3, 1)
    # Direct stage retry delta added to M9
    def m9_with_extra_fail(dp: float, metric: str) -> float:
        w3_mod = replace(w3, base_stage_fail_p=min(0.92, w3.base_stage_fail_p + dp))
        return evaluate_task(h2, replace(m9, lossy_fail_coeff=0.0), w3_mod, 1)[metric]

    dp_star_latency = bisect_crossover(
        lambda dp: m9_with_extra_fail(dp, "latency_s") - m4_h2_w3["latency_s"],
        0.0, 0.70,
    )
    dp_star_energy = bisect_crossover(
        lambda dp: m9_with_extra_fail(dp, "energy_wall_j") - m4_h2_w3["energy_wall_j"],
        0.0, 0.70,
    )

    # 3. Concept compression ratio k sweep on W3 (H2) for Lossy M7 vs Dual-Memory M9 vs M4
    k_sweep = []
    for k_val in (1.0, 2.0, 4.0, 6.0, 8.0, 12.0, 16.0, 24.0):
        r_m7 = evaluate_task(h2, replace(m7, concept_k=k_val), w3, 1)
        r_m9 = evaluate_task(h2, replace(m9, concept_k=k_val), w3, 1)
        k_sweep.append({
            "k": k_val,
            "m7_lat_s": r_m7["latency_s"],
            "m7_energy_j": r_m7["energy_wall_j"],
            "m7_p_fail": r_m7["p_stage_fail"],
            "m9_lat_s": r_m9["latency_s"],
            "m9_energy_j": r_m9["energy_wall_j"],
            "m9_p_fail": r_m9["p_stage_fail"],
        })
    # Lossy M7 upper break-even k* where retry blowup makes M7 slower than token-level M4 on W3
    k_lossy_overturn = bisect_crossover(
        lambda kv: evaluate_task(h2, replace(m7, concept_k=kv), w3, 1)["latency_s"] - m4_h2_w3["latency_s"],
        4.0, 32.0,
    )

    # 4. H2 3D-SRAM capacity sweep (GB across 2-wafer pod) on W3 batch=1
    sram_sweep = []
    for sram_gb in (64, 256, 448, 512, 640, 768, 1024):
        r_s = evaluate_task(replace(h2, sram_cap_bytes=sram_gb * 1e9), m9, w3, 1)
        sram_sweep.append({"sram_gb": sram_gb, "lat_s": r_s["latency_s"], "dyn_energy_j": r_s["energy_dyn_wall_j"]})

    # 5. Photonic ADC ENOB sweep on H3 (W3, loaded energy vs H2)
    enob_star_vs_h2 = bisect_crossover(
        lambda enob: compute_pareto_and_loaded_metrics(replace(h3, cryo_cop=0.14, adc_enob=enob), m9, w3)["loaded_energy_j"] - h2_m9_w3_e,
        4.0, 16.0,
    )
    enob_sweep = []
    for enob in (5.0, 7.5, 9.0, 11.0, 13.0):
        hw_e = replace(h3, adc_enob=enob)
        r_e = evaluate_task(hw_e, m9, w3, 1)
        enob_sweep.append({
            "enob": enob,
            "eff_e_flop_pj": hw_e.effective_e_flop_pj(),
            "b1_dyn_wall_j": r_e["energy_dyn_wall_j"],
        })

    # 6. Optical vs Electrical interconnect pJ/bit sweep on H2 (W2 1M-context prefill+audit)
    opt_sweep = []
    for pj_bit in (0.05, 0.25, 1.0, 2.5, 5.0):
        r_o = evaluate_task(replace(h2, e_fabric_pj_per_bit=pj_bit), m9, w2, 1)
        opt_sweep.append({"pj_per_bit": pj_bit, "w2_dyn_energy_j": r_o["energy_dyn_wall_j"]})

    return {
        "cop_star_loaded_h3_vs_h2": cop_star_loaded,
        "cop_star_b1_h3_vs_h2": cop_star_b1,
        "retry_dp_star_m9_vs_m4_latency": dp_star_latency,
        "retry_dp_star_m9_vs_m4_energy": dp_star_energy,
        "k_lossy_m7_overturn_vs_m4": k_lossy_overturn,
        "enob_star_h3_cop014_vs_h2": enob_star_vs_h2,
        "k_sweep_w3_h2": k_sweep,
        "sram_sweep_w3_h2": sram_sweep,
        "enob_sweep_w3_h3": enob_sweep,
        "optical_pj_sweep_w2_h2": opt_sweep,
    }


def run_self_checks(hws: Dict[str, HardwareSpec], models: Dict[str, ModelSpec], wls: Dict[str, WorkloadSpec]) -> None:
    """Verifies physical laws, invariants, and exact-recall bounds."""
    # 1. Landauer thermal lower bound check on all platforms
    for hw in hws.values():
        r = evaluate_task(hw, models["M_REF"], wls["W1"], 1)
        e_landauer_min = r["total_flops_per_task"] * landauer_joules_per_bit(hw.temp_k)
        assert r["energy_dyn_wall_j"] > e_landauer_min * 1e3, f"Landauer violation on {hw.code}"

    # 2. Amdahl serial latency floor strictly bounds step time even at ~infinite compute & BW
    h2_inf = replace(
        hws["H2"],
        unit_flops_fp8=1e21,
        sram_bw_bps=1e21,
        dram_bw_bps=1e21,
        fabric_bw_bps=1e21,
    )
    r_inf = evaluate_task(h2_inf, models["M_REF"], wls["W1"], 1)
    min_passes = 1 + wls["W1"].l_out
    expected_floor = min_passes * serial_step_floor_s(h2_inf, models["M_REF"].n_layers, 1)
    assert r_inf["latency_s"] >= 0.999 * expected_floor and expected_floor > 1e-3, "Amdahl serial critical-path floor failed"

    # 3. Comparison A invariance: same model has identical algorithmic FLOPs across H0..H3
    flops_by_hw = [evaluate_task(hws[c], models["M_REF"], wls["W1"], 1)["total_flops_per_task"] for c in ("H0", "H1", "H2", "H3")]
    assert max(flops_by_hw) - min(flops_by_hw) < 1e-3 * flops_by_hw[0], "Comparison A changed model work"

    # 4. Information-theoretic bound: Pure SSM (M3) triggers fallback re-scan on W2 (1M exact IDs), Dual-Mem NCM (M9) does not
    assert evaluate_task(hws["H2"], models["M3"], wls["W2"], 1)["rescan_passes"] > 1.0
    assert evaluate_task(hws["H2"], models["M9"], wls["W2"], 1)["rescan_passes"] == 0.0

    # 5. Multi-wafer capacity scaling: H1 requires >= 14 wafers for 512B FP8 weights
    assert evaluate_task(hws["H1"], models["M_REF"], wls["W1"], 1)["n_units"] >= 14


def main() -> None:
    hws = build_hardware_platforms()
    wls = build_workloads()
    models = build_models()
    run_self_checks(hws, models, wls)

    comp_a = {}
    for w_code, wl in wls.items():
        comp_a[w_code] = {}
        for h_code, hw in hws.items():
            comp_a[w_code][h_code] = compute_pareto_and_loaded_metrics(hw, models["M_REF"], wl)

    comp_b_models = ["M1", "M2", "M3", "M4", "M5", "M6", "M7", "M8", "M9"]
    comp_b = {}
    for w_code, wl in wls.items():
        comp_b[w_code] = {}
        for h_code in ("H0", "H1", "H2", "H3"):
            comp_b[w_code][h_code] = {
                m_code: compute_pareto_and_loaded_metrics(hws[h_code], models[m_code], wl)
                for m_code in comp_b_models
            }

    sweeps = run_sensitivity_sweeps(hws, models, wls)

    out_payload = {
        "comparison_a": comp_a,
        "comparison_b": comp_b,
        "sensitivity_sweeps": sweeps,
    }

    if len(sys.argv) > 1:
        with open(sys.argv[1], "w", encoding="utf-8", newline="\n") as f:
            json.dump(out_payload, f, indent=2)

    # Print concise verification summary tables to stdout
    print("=== SELF-CHECKS PASSED ===")
    print("\n=== COMPARISON A: SAME MODEL (M_REF 512B/32B MoE-Hybrid) ACROSS H0..H3 ===")
    for w_code in ("W1", "W2", "W3"):
        print(f"\n--- {w_code}: {wls[w_code].name} ---")
        print(f"{'HW':<4} {'Units':>5} {'B=1 Lat(s)':>11} {'Load Lat(s)':>12} {'Load Tput(/s)':>14} {'Peak Tput(/s)':>14} {'B=1 E(J)':>11} {'Load E(J)':>11} {'FLOPs':>10}")
        for h_code in ("H0", "H1", "H2", "H3"):
            m = comp_a[w_code][h_code]
            print(
                f"{h_code:<4} {m['n_units']:>5d} {m['b1_latency_s']:>11.4f} {m['loaded_latency_s']:>12.4f} "
                f"{m['loaded_tput_tasks_s']:>14.3f} {m['peak_tput_tasks_s']:>14.3f} "
                f"{m['b1_energy_j']:>11.1f} {m['loaded_energy_j']:>11.1f} {m['b1_flops']:>10.2e}"
            )

    print("\n=== COMPARISON B: HARDWARE-MODEL CO-DESIGN (H0, H2, H3) ===")
    for w_code in ("W1", "W2", "W3"):
        print(f"\n--- {w_code}: {wls[w_code].name} ---")
        print(f"{'HW':<3} {'Mod':<4} {'B=1 Lat(s)':>11} {'Load Tput':>10} {'B=1 E(J)':>11} {'Load E(J)':>11} {'FLOPs':>10} {'RetryX':>7} {'Rescan':>7}")
        for h_code in ("H0", "H2", "H3"):
            for m_code in comp_b_models:
                m = comp_b[w_code][h_code][m_code]
                print(
                    f"{h_code:<3} {m_code:<4} {m['b1_latency_s']:>11.4f} {m['loaded_tput_tasks_s']:>10.3f} "
                    f"{m['b1_energy_j']:>11.1f} {m['loaded_energy_j']:>11.1f} {m['b1_flops']:>10.2e} "
                    f"{m['retry_mult']:>7.3f} {m['rescan_passes']:>7.2f}"
                )

    print("\n=== KEY BREAK-EVEN CROSSOVERS ===")
    for k_name, v in sweeps.items():
        if not isinstance(v, list):
            print(f"  {k_name}: {v}")


if __name__ == "__main__":
    main()
