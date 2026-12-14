# Hardware Physics, Packaging, Interconnects, Cooling, and Candidate Substrates for Late-2026 Physical-Limit AI Machines

> [!NOTE]
> **Subagent Technical Dossier (Track 1):** Primary-source device physics, packaging, interconnect, thermal, and substrate reference compiled for Part I of [`physics-limit-ai-machine-and-human-futures.md`](physics-limit-ai-machine-and-human-futures.md). Executable bounds checks: [`../simulations/first_principles_bounds_audit.py`](../simulations/first_principles_bounds_audit.py), [`../simulations/verified_physics_and_forecast_models.py`](../simulations/verified_physics_and_forecast_models.py), and [`../simulations/rubin_and_cost_audit.py`](../simulations/rubin_and_cost_audit.py).

## Key Question 1: 2024-2026 Reference AI Accelerator & Advanced Packaging Specifications

### Takeaway
From March 2024 to December 2026, commercial frontier AI hardware scaled from 4nm dual-reticle CoWoS-L HBM3e packages (NVIDIA B200: 208B transistors, 8 TB/s HBM3e, 1.0-1.2 kW) to 3nm-class HBM4 rack-scale systems (NVIDIA Vera Rubin NVL72: 336B transistors/GPU, 19.2-22 TB/s HBM4/GPU, 3.0-3.6 TB/s NVLink 6/GPU, 1,800-2,300 W/GPU, 180-220 kW/rack; Google TPU7x Ironwood: dual-chiplet, 4.614 PFLOPS FP8, 192 GiB HBM at 7.38 TB/s, 9,216 chips/pod), while Cerebras WSE-3 reached 44 GB wafer-scale SRAM at 21 PB/s in 23 kW. Packaging concurrently advanced to 5.5x-reticle CoWoS-L interposers (2026 HVM), 6 um to 3 um Cu-Cu hybrid bonding (TSMC SoIC-X), 2048-bit HBM4 with logic base dies, System-on-Wafer (CoW-SoW), and co-packaged optics (TSMC COUPE).

### Cited Findings

#### 1.1 Fundamental Physical Bounds vs. Late-2026 Manufacturing Limits
- **Fundamental bounds:** Relativistic causality bounds signal flight to $v_g = c_0 / n_g$ (3.336 ps/mm in vacuum; 6.588 ps/mm in $\text{SiO}_2$, $\varepsilon_r \approx 3.9$), while silicon lattice spacing ($a_{\text{Si}} = 0.543$ nm) and direct gate-oxide tunneling (~0.7-1.0 nm EOT) bound planar device scaling -- [Meindl et al., Science (Sept 2001)](https://doi.org/10.1126/science.293.5537.2044).
- **Manufacturing bounds (late 2026):** EUV scanner reticle area is $26 \times 33\text{ mm} = 858\text{ mm}^2$ (1x reticle), requiring reticle stitching across a 300 mm wafer (~46,225 mm^2 inscribed square) or multi-die bridging on 5.5x-reticle CoWoS-L interposers (~4,719 mm^2, certified 2025 for 2026 HVM) -- [NVIDIA Blackwell Brief (Mar 2024)](https://cdn.prod.website-files.com/61dda201f29b7efc52c5fbaf/6602ea9d0ce8cb73fb6de87f_nvidia-blackwell-architecture-technical-brief.pdf); [TSMC 3DFabric HPC (2025/2026)](https://www.tsmc.com/english/dedicatedFoundry/technology/platform_HPC_tech_WLSI).

#### 1.2 2024-2026 Reference AI Systems Specification Matrix

| System / Chip | Pub. Date | Process & Package | Transistors / Size | Peak Compute (Sparse vs. Dense) | On-Chip SRAM & BW | HBM / External Memory & BW | Scale-Up / D2D Interconnect | TDP / Rack Power | Primary Citation |
|---|---|---|---|---|---|---|---|---|---|
| **NVIDIA B200 GPU** | Mar 2024 | TSMC 4NP, CoWoS-L (2 reticle dies) | 208B ($2\times 104$B) | 20 PFLOPS FP4 (sparse); 10 PFLOPS FP8 (sparse) | ~64 MB L2/shared | 192 GB HBM3e @ 8.0 TB/s | 10 TB/s NV-HBI D2D; 1.8 TB/s NVLink 5 bidi | 1,000-1,200 W (GB200: 2,700 W) | [Blackwell Brief (Mar 2024)](https://cdn.prod.website-files.com/61dda201f29b7efc52c5fbaf/6602ea9d0ce8cb73fb6de87f_nvidia-blackwell-architecture-technical-brief.pdf) |
| **NVIDIA GB200 NVL72** | Mar 2024 | 72x B200 + 36x Grace, liquid rack | ~11.5T total | 1.44 EFLOPS FP4 (sparse); 720 PFLOPS FP8 (sparse) | Distributed GPU/CPU SRAM | 13.5 TB HBM3e @ 576 TB/s agg. | 130 TB/s NVLink 5 spine | ~120 kW/rack (~2 L/s liquid) | [Blackwell Overview](https://resources.nvidia.com/en-us-blackwell-architecture/blackwell-architecture-technical-brief) |
| **NVIDIA Rubin GPU** | Jan 5, 2026 | TSMC 3nm class, 8x HBM4 | 336B (224 SMs) | 50 PFLOPS NVFP4 inf (sparse); 35 PFLOPS NVFP4 train (dense); 17.5 PFLOPS FP8/FP6 (dense); 4 PFLOPS BF16; 33 TFLOPS FP64 | Vera CPU: 88 Olympus cores, 2 MB L2/core | 288 GB HBM4 @ 19.2 TB/s (spec page) to 22 TB/s (blog) | 3.0 TB/s (spec) to 3.6 TB/s (blog) NVLink 6; 1.8 TB/s NVLink-C2C | 1,800 W (Max-Q) to 2,300 W (Max-P) | [Aubrey, NVIDIA Blog (Jan 2026)](https://developer.nvidia.com/blog/inside-the-nvidia-rubin-platform-six-new-chips-one-ai-supercomputer/); [SemiAnalysis (2026)](https://semianalysis.com/vr-nvl72-model/) |
| **NVIDIA Vera Rubin NVL72** | Jan 2026 | 72x Rubin + 36x Vera (1,296 chips) | 24.2T GPU transistors | 3,600 PFLOPS NVFP4 inf (sparse); 2,520 PFLOPS NVFP4 (dense); 1,260 PFLOPS FP8/FP6 (dense) | 3,168 CPU cores + GPU SRAM | 20.7 TB HBM4 @ 1,400 TB/s + up to 54 TB LPDDR5X | 216 TB/s NVLink 6; 65 TB/s C2C; 32.4 TB/s NIC | 180-220 kW/rack (45 C inlet); 40k GPUs/100 MW | [VR NVL72 Specs (2026)](https://www.nvidia.com/en-us/data-center/vera-rubin-nvl72/) |
| **Google TPU v5p** | Dec 2023 / Dec 2026 | 2 TensorCores, 4 SparseCores | Undisclosed | 459 TFLOPS BF16; 459 TFLOPS FP8 (dense) | Tunable VMEM + CMEM | 95 GiB alloc. (96 GiB phys.) HBM3 @ 2,765 GB/s | 1,200 GB/s bidi ICI (8,960 chips/pod) | Undisclosed | [Google Cloud TPU7x Doc (Dec 2026)](https://docs.cloud.google.com/tpu/docs/tpu7x) |
| **Google TPU v6e (Trillium)** | 2024 / Dec 2026 | 1 TensorCore, 2 SparseCores | Undisclosed | 918 TFLOPS BF16; 918 TFLOPS FP8 (dense) | Tunable VMEM | 32 GiB HBM @ 1,638 GB/s | 800 GB/s bidi ICI (256 chips/pod) | +67% energy eff. vs v5e | [Google Cloud TPU7x Doc (Dec 2026)](https://docs.cloud.google.com/tpu/docs/tpu7x) |
| **Google TPU7x (Ironwood / v7)** | Dec 3, 2026 | Dual-chiplet (2 TC, 4 SC) | 2 chiplets/pkg | 2,307 TFLOPS BF16; 4,614 TFLOPS FP8 (dense) | Per-chiplet VMEM SRAM | 192 GiB HBM (2x 96 GiB) @ 7,380 GB/s | D2D = 6x 1D ICI; 1,200 GB/s bidi ICI + OCS (9,216/pod) | Undisclosed | [Google Cloud TPU7x Doc (Dec 2026)](https://docs.cloud.google.com/tpu/docs/tpu7x) |
| **Cerebras WSE-3 (CS-3)** | Mar 13, 2024 | TSMC N5 monolithic wafer | 4.0T; 900k cores | 125 PFLOPS peak AI (FP8/FP16) | 44 GB SRAM @ 21,000 TB/s (21 PB/s) | Zero HBM; MemoryX 1.5 TB-1.2 PB | On-wafer SwarmX mesh (up to 2,048 CS-3) | 23,000 W (23 kW) | [Cerebras Press Release (Mar 2024)](https://www.cerebras.ai/press-release/cerebras-announces-third-generation-wafer-scale-engine) |
| **Groq LPU (GroqChip 1)** | May 2020 / Aug 2021 | GF 14nm planar | ~725 mm^2 | 1,024 TOPS INT8 @ 1.25 GHz | 220 MiB (230.7 MB) SRAM @ 80 TB/s (900 MHz) | Zero HBM; PCIe Gen4 x16 (32 GB/s) | 480 GB/s bidi C2C (3.84 Tbps) | Unpublished | [Abts et al., ISCA (May 2020)](https://doi.org/10.1109/ISCA45697.2020.00023) |
| **SambaNova SN40L** | Aug / Nov 2024 | TSMC 5FF, 2.5D CoWoS (2 dies) | 1,040 PCU/PMU | 638 TFLOPS BF16 / socket | 520 MiB PMU SRAM (100s TB/s) | 64 GiB HBM3 @ ~2 TB/s + 1.5 TiB DDR5 (>200 GB/s) | Direct D2D + PCIe | Unpublished | [Prabhakar et al., Hot Chips 36 (Aug 2024)](https://doi.org/10.1109/hcs61935.2024.10664717); [arXiv (Nov 2024)](https://arxiv.org/html/2405.07518) |
| **Etched Sohu** | Ramping 2026 | TSMC N4P Transformer ASIC | Reticle-class | Unpublished | On-chip scratchpad | 144 GB HBM3E | Scale-up SerDes | Unpublished | [AI Chip Database (2026)](https://aiinfrastructuredatabase.com/chips) |
| **IBM NorthPole** | Oct 20, 2023 | 12nm digital spatial CIM | Spatial array | INT8/4/2 (25x FPS/W vs 12nm GPU) | All weights in on-chip SRAM | Zero off-chip DRAM/HBM | Dense spatial NoC | 22x lower latency vs 12nm GPU | [Modha et al., Science (Oct 2023)](https://doi.org/10.1126/science.adh1174) |

#### 1.3 Packaging & HBM3e/HBM4 Foundry Specifications
- **Source conflict on Rubin bandwidths:** NVIDIA's VR NVL72 spec sheet lists 19.2 TB/s HBM4 and 3.0 TB/s NVLink 6 per Rubin GPU -- [VR NVL72 Specs (2026)](https://www.nvidia.com/en-us/data-center/vera-rubin-nvl72/); NVIDIA's Jan 5, 2026 engineering blog charts up to 22 TB/s HBM4 and 3.6 TB/s bidirectional NVLink 6 per GPU -- [Aubrey, NVIDIA Blog (Jan 2026)](https://developer.nvidia.com/blog/inside-the-nvidia-rubin-platform-six-new-chips-one-ai-supercomputer/).
- **TSMC 3DFabric (CoWoS-L, SoIC, COUPE, CoW-SoW) & HBM4:** TSMC certified 5.5x-reticle CoWoS interposers in 2025 for 2026 HVM; ramped 3nm SoIC CoW in 2025 with SoIC-P microbumps at 16 um pitch and SoIC-X bumpless Cu-Cu hybrid bonding at 6 um to 3 um pitch (~111,000 bonds/mm^2 at 3 um, 0.02-0.05 pJ/bit); slated COUPE photonic-electronic CoW stacking for 2026 HVM; and deployed wafer-level TSMC-SoW (CoW-SoW) -- [TSMC 2025 Annual Report Ch. 5](https://investor.tsmc.com/static/annualReports/2025/english/pdf/2025_tsmc_ar_e_ch5.pdf); [SemiWiki (Apr 2025)](https://semiwiki.com/events/355074-tsmc-brings-packaging-center-stage-with-silicon/). HBM4 doubles bus width from 1024-bit to 2048-bit (1.5-2.4+ TB/s/stack, 24/36/48 GB) on 3nm/5nm/12nm logic base dies.

## Key Question 2: Fundamental Device Physics & Logic Switching Energy-Delay Bounds

### Cited Findings & Closed-Form Equations
With exact SI constants ($k_B = 1.380649 \times 10^{-23}$ J/K, $q = 1.602176634 \times 10^{-19}$ C, $h = 6.62607015 \times 10^{-34}$ J*s):

1. **Landauer Limit & Thermal Noise BER Floor (Fundamental Physics Bounds):**
   $$E_{\text{Landauer}}(T) = k_B T \ln 2, \qquad E_{\text{BER}}(T) = \gamma k_B T \quad (\gamma \in [40, 100],\; P_{\text{err}} \sim e^{-\gamma})$$
   - **300 K:** $E_{\text{Landauer}} = 2.8710 \times 10^{-21}\text{ J} = 2.8710\text{ zJ}$ (17.919 meV); $40\text{--}100\,k_B T = 165.68\text{--}414.19\text{ zJ}$.
   - **77 K:** $E_{\text{Landauer}} = 0.7369\text{ zJ}$ (4.599 meV); $40\text{--}100\,k_B T = 42.52\text{--}106.31\text{ zJ}$.
   - **40 K:** $E_{\text{Landauer}} = 0.3828\text{ zJ}$ (2.389 meV); $40\text{--}100\,k_B T = 22.09\text{--}55.23\text{ zJ}$.
   - **4.2 K:** $E_{\text{Landauer}} = 0.0402\text{ zJ}$ (0.251 meV); $40\text{--}100\,k_B T = 2.32\text{--}5.80\text{ zJ}$ -- [Landauer, IBM J. Res. Dev. (July 1961)](https://doi.org/10.1147/rd.53.0183); [Meindl et al., Science (Sept 2001)](https://doi.org/10.1126/science.293.5537.2044).

2. **Irreversible CMOS Energy & Boltzmann Subthreshold Swing Floor:**
   $$E_{\text{CMOS}} = \alpha C_{\text{eff}} V_{dd}^2 + V_{dd} I_0 10^{-V_{\text{th}} / SS(T)} \tau_{\text{clk}}, \qquad SS(T) = m \frac{k_B T}{q} \ln(10) \ge \frac{k_B T}{q} \ln(10)$$
   - Ideal $m=1$ Boltzmann limit: **59.53 mV/dec** (300 K), **15.28 mV/dec** (77 K), **7.94 mV/dec** (40 K). Below ~30-40 K, $\text{Si/SiO}_2$ band-tail disorder saturates empirical $SS$ near 10-22 mV/dec -- [Beckers et al., IEEE ESSDERC (Sept 2017)](https://doi.org/10.1109/essderc.2017.8066592). At 300 K, $I_{\text{on}}/I_{\text{off}} \ge 10^5\text{--}10^6$ forces $V_{\text{th}} \ge 0.30\text{--}0.36$ V and $V_{dd} \ge 0.52\text{--}0.75$ V -- [Horowitz, IEEE ISSCC (Feb 2014)](https://doi.org/10.1109/ISSCC.2014.6757323).

3. **Adiabatic / Reversible CMOS Energy-Delay & Area-Throughput Penalty:**
   $$E_{\text{adiab}}(\tau) = \frac{2 R_{\text{on}} C_L}{\tau} C_L V_{dd}^2 + V_{dd} I_{\text{leak}} \tau + \frac{\pi}{2 Q} C_{\text{clk}} V_{dd}^2, \qquad \tau_{\text{opt}} = C_L \sqrt{\frac{2 R_{\text{on}} V_{dd}}{I_{\text{leak}}}}$$
   On-chip inductor $Q \approx 10\text{--}30$ imposes an irreducible $\frac{\pi}{2Q} \approx 5\%\text{--}16\%$ clock-tank loss per cycle, while Bennett reversible state-buffering ($2\times\text{--}4\times$ area $A_{\text{rev}}$) and ramp stretching ($\tau = K R_{\text{on}} C_L, K \gg 1$) degrade areal compute density as $\mathcal{T}/A \propto 1/(A_{\text{rev}} \tau) \propto 1/K$ -- [Athas et al., IEEE TVLSI (Dec 1994)](https://doi.org/10.1109/92.335009).

4. **CMOS Operation Energy (45 nm Horowitz Baseline vs. 2 nm GAA / Sub-48 nm CFET):**
   - **45 nm ($V_{dd}=0.9$ V) vs. 2 nm IRDS GAA ($V_{dd} \approx 0.55\text{--}0.7$ V):** INT8 MAC: ~200 fJ $\to$ **1-2 fJ** (FP8/FP4 systolic ~0.16-0.8 fJ/MAC); FP16 MAC: ~1,500 fJ $\to$ **8-12 fJ**; FP32 MAC: ~4,600 fJ $\to$ **25-40 fJ**; 64-bit 8 KB SRAM read: ~10-14 pJ $\to$ **80-150 fJ** (1.25-2.3 fJ/bit); 64-bit off-chip DRAM: 1.3-2.6 nJ $\to$ **0.22-0.5 nJ** -- [Horowitz, IEEE ISSCC (Feb 2014)](https://doi.org/10.1109/ISSCC.2014.6757323).
   - **IEDM 2024-2025 GAA & CFET:** TSMC demonstrated a 48 nm gate-pitch monolithic CFET inverter (IEDM 2024) and a 101-stage CFET ring oscillator + HD/HC SRAM bit-cells at sub-48 nm gate pitch (IEDM 2025); IMEC showed 46% DTCO area reduction at iso-performance -- [TSMC IEDM 2024](https://research.tsmc.com/english/collaborations/events/IEDM2024.html); [IEDM 2025 Program](https://ieee-iedm.org/wp-content/uploads/2026/11/IEDM-2025-Final-Program-v5.pdf).

## Key Question 3: Interconnect Hierarchy, Packaging Scaling, and Co-Packaged Optical Link Physics

### Closed-Form Equations & 2025-2026 Measurements
1. **2D Distributed RC Delay vs. Optical/Waveguide Time-of-Flight:**
   $$\tau_{RC}(L) = \frac{1}{2}\ln(2)\, r c L^2 \approx 0.38\, r c L^2, \qquad \tau_{\text{tof}}(L) = \frac{n_g}{c_0} L$$
   - **EM / Optical Flight ($c_0 = 2.99792458 \times 10^8$ m/s):** Vacuum ($n_g=1$): **3.336 ps/mm**; Hollow-core air fiber ($n_g \approx 1.0003$): **3.337 ps/mm**; SMF-28 silica fiber ($n_g \approx 1.468$): **4.897 ps/mm**; $\text{SiO}_2$ BEOL LC wave ($\varepsilon_r \approx 3.9$): **6.588 ps/mm**; $\text{Si}_3\text{N}_4$ waveguide ($n_g \approx 2.1$): **7.005 ps/mm**; Si strip waveguide ($n_g \approx 3.8$): **12.675 ps/mm** -- [Miller, J. Lightwave Technol. (Feb 2017)](https://doi.org/10.1109/JLT.2017.2647779).
   - **Cu RC Delay:** Semi-global Cu ($r=120\text{ }\Omega/\text{mm}, c=0.20\text{ pF/mm}$): **9.12 ps** (1 mm), **228 ps** (5 mm), **912 ps** (10 mm), **5,700 ps** (25 mm). Repeatered 2D Cu achieves ~25-50 ps/mm at **37-150 fJ/bit/mm**.
2. **Rent's Rule 2D Perimeter vs. 3D Area Bisection Scaling:**
   $$B_{\text{req}}(N) = \alpha_{\text{comm}} f_{\text{clk}} k N^p, \quad B_{\text{2D,max}}(N) \propto N^{1/2}, \quad B_{\text{3D,max}}(N) \propto N^{2/3}$$
   For tensor/switch fabrics ($p \approx 0.60\text{--}0.75$), 2D shoreline creates an $N^{p - 1/2}$ deficit; 3D hybrid bonding restores $N^{2/3}$ scaling -- [Landman & Russo, IEEE Trans. Comput. (Dec 1971)](https://doi.org/10.1109/t-c.1971.223159).
3. **Optical Link Energy Budget & Receiver Noise Bound:**
   $$E_{\text{opt,bit}} = \frac{P_{\text{rx,OMA}} 10^{\text{IL}_{\text{dB}}/10}}{\eta_{\text{WPE}} R_b} + \frac{1}{4} C_{\text{mod}} V_{\text{pp}}^2 + \frac{P_{\text{tune}}}{R_b} + E_{\text{TIA+Rx}} + E_{\text{SerDes+CDR+FEC}}$$
   $$Q_{\min} = \max\left(Q_{\text{BER}} \sqrt{k_B T C_{\text{tot}} F_n},\; q \bar{n}_{\text{shot}}\right), \qquad E_{\text{TIA,min}} \ge V_{dd} Q_{\min}$$
   - **Commercial CPO (2025-2026):** Celestial AI Photonic Fabric: **3.1 pJ/bit** (0.7 laser + 2.4 EIC, 1.8 Tbps / 1.9 mm^2) -- [Hot Chips 2025 (Aug 2025)](https://www.hc2025.hotchips.org/assets/program/conference/day2/76-Hotchips_25_Celestial_AI_v4.pdf); Lightmatter Passage/L200: **4.6 pJ/bit** (2.6 optics + 2.0 SerDes, 32-64 Tbps); Ayar Labs TeraPHY: **<5 pJ/bit** (targeting <1-2 pJ/bit, <10 ns no-FEC); wide-parallel SerDes-less 3D-bonded micro-ring/micro-LED CPO reaches **0.20-0.50 pJ/bit** -- [Miller, JLT (Feb 2017)](https://doi.org/10.1109/JLT.2017.2647779).

## Key Question 4: Thermal Flux Limits, 3D Stack Heat Transport, and Backside Power Delivery Bounds

- **Embedded silicon manifold microchannels:** Monolithic co-designed microchannels in Si extracted **>1,700 W/cm^2** using **0.57 W/cm^2** water pumping power ($\text{COP} > 10,000$ above 1 kW/cm^2, $\text{Nu} = 16$) -- [van Erp et al., Nature (Sept 9, 2020)](https://doi.org/10.1038/s41586-020-2666-1), vs. forced air (30-80 W/cm^2), two-phase immersion (50-150 W/cm^2), and cold-plate liquid (100-300 W/cm^2).
- **Multi-Tier 3D Stack Thermal Resistance:**
  $$R_{\text{eff}}''(N) = \frac{N+1}{2}\left(\frac{t_{\text{Si}}}{k_{\text{Si}}} + R_{\text{hb}}''\right) + R_{\text{conv+cal}}''$$
  Placing high-flux compute dies directly against the backside microchannel manifold ($i=N$) with lower-power 3D SRAM/DRAM tiers below avoids paying the $(N+1)/2$ conductive stack penalty on compute heat while keeping DRAM $<85$ C.
- **Vertical BSPDN / IVR IR-Drop & Electromigration:**
  $$J_{\text{areal}} = \frac{Q_{\text{tot}}''}{V_{dd}}, \qquad \Delta V_{\text{IR}} = \frac{2 \rho_{\text{Cu}} H_{\text{stack}}}{f_{\text{Cu,TSV}}} J_{\text{areal}} \le \epsilon_{\text{IR}} V_{dd}$$
  With 48V-to-1.8V package conversion + integrated IVR + nano-TSV BSPDN + deep-trench decap (eDTC), 260-500 W/cm^2 stays below 1-3% IR drop.

## Key Question 5: Exotic Compute Bottlenecks & Systematic Evaluation of All 11 Candidate Physical Substrates

1. **Analog & Photonic DAC/ADC Scaling (Walden vs. Thermal/Murmann FoM):**
   $$E_{\text{conv}}(\text{ENOB}) \ge \max\left(\text{FoM}_W \cdot 2^{\text{ENOB}},\; \gamma_{\text{ckt}} \frac{12 k_B T}{V_{\text{FS}}^2 / C_{\min}} \cdot 4^{\text{ENOB}}\right)$$
   ADCs consume 80%-90% of Analog IMC power -- [Walden, IEEE JSAC (Apr 1999)](https://doi.org/10.1109/49.761034); [Murmann ISSCC (Feb 2022)](https://raw.githubusercontent.com/bmurmann/ADC-survey/main/pdf/ISSCC2022-Short%20Course-Murmann.pdf); [Le Gallo et al., Nature Electron. (Aug 2023)](https://doi.org/10.1038/s41928-023-01010-1), while photonic MZI/ring cells span $10^2\text{--}10^4\text{ um}^2$/weight with zero dense static optical SRAM -- [Shen et al., Nature Photon. (June 2017)](https://doi.org/10.1038/nphoton.2017.93); [Hamerly et al., PRX (May 2019)](https://doi.org/10.1103/PhysRevX.9.021032).
2. **Cryogenic Carnot + Real Cryoplant Multiplier ($T_H = 300$ K):**
   $$M_{\text{wall}} = 1 + \frac{T_H - T_C}{\eta_{\text{Carnot}} T_C}$$
   - **77 K / 55 K:** Pure 77 K FinFETs (~0.27x chip power, [Chiang et al., VLSI-TSA 2024](https://ieeexplore.ieee.org/document/10546444/)) lose ~2.8x on wall-plug energy under 8.3-11.3 W/W cooling unless paired with ultra-low-$V_{dd}$ (~0.20 V) 3D SRAM + external 300 K laser-pumped optical tensor cores at $\text{COP} > 0.088$.
   - **4.2 K Superconducting ($\Phi_0 = h/(2q) = 2.0678 \times 10^{-15}$ Wb):** Real He cryoplant costs **300-1,000 $\text{W}_{\text{wall}}/\text{W}_{\text{cold}}$** -- [Holmes, IEEE E3S (Oct 2015)](https://doi.org/10.1109/e3s.2015.7336778); AQFP reaches **1.4 zJ/JJ** -- [Takeuchi et al., ISS 2021](https://snf.ieeecsc.org/files/ieeecsc/slides/Takeuchi_presentation_ISS2021_51P.pdf), but geometric inductance restricts JJ memory to $<1\text{--}4$ Mb/cm^2 ($10^4\times$ sparser than CMOS, requiring >560 wafers for 512 GB).
3. **Quantum Holevo Bound & State-Preparation Wall:**
   $$I(X; Y) \le S\left(\sum_x p_x \rho_x\right) - \sum_x p_x S(\rho_x) \le n\text{ classical bits}$$
   $n$ logical qubits yield $\le n$ classical bits per shot, loading $W$ classical weights takes $\Omega(W)$ operations without unphysical $O(1)$-power QRAM, and ~1 us surface-code cycles cap logical clocks at $10^4\text{--}10^6$ Hz -- [Aaronson, Nature Phys. (Apr 2015)](https://doi.org/10.1038/nphys3272); [Hoefler et al., CACM (Apr 2023)](https://doi.org/10.1145/3571725).
4. **11-Substrate Disposition Summary:**
   - **Selected for Practical Next Build (`H2`):** (1) 2nm/A16 GAA CMOS compute tiles + (2) 3D SoIC-X Cu-Cu hybrid-bonded SRAM-on-logic & vertical 3D-DRAM/HBM4 on CoW-SoW + (7-interconnect) Co-Packaged Silicon Photonics / OCS + etched silicon manifold microchannels & BSPDN; with (3) Monolithic 3D CFET as the 2027+ transistor-tier upgrade and (4/5) SOT-MRAM / FeFET optional only for read-mostly static weight tiers.
   - **Eliminated as Primary Practical Architecture:** (6) Analog RRAM/PCM CIM (80-90% ADC wall + conductance drift + static weights), (7-compute) All-optical core MAC+memory (zero dense optical RAM; viable only in hybrid 55 K cryo-photonic long shot `H3` with $\le 8$-bit amortized readout), (8) Standalone 77 K cryo-CMOS without optical/adiabatic co-design, (9) 4.2 K RSFQ/AQFP superconductors ($10^4\times$ memory density deficit + ~400-600 W/W cooling), (10) Spiking neuromorphic Loihi-style AER fabrics ([Davies et al., VLSI 2021](https://doi.org/10.23919/vlsicircuits52068.2021.9492385), beats systolic FP4/FP8 only above >98% activation sparsity), and (11) Fault-tolerant QPUs (Holevo + $\Omega(W)$ I/O wall).
