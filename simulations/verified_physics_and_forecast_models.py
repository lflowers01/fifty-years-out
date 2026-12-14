import math

K_B = 1.380649e-23
Q_E = 1.602176634e-19
H_PLANCK = 6.62607015e-34
C_VAC = 2.99792458e8

# 1. Boltzmann Subthreshold Slope & Minimum Vdd for 10^6 Ion/Ioff Ratio
print('=== 1. BOLTZMANN SUBTHRESHOLD SLOPE & MIN VDD (Ion/Ioff = 10^6, m_body=1.12) ===')
for t_k in (300.0, 77.0, 55.0, 4.2):
    # Below ~35-45K band-tail disorder saturates effective temperature near ~35K in Si CMOS
    t_eff = max(t_k, 38.0)
    ss_mv_dec = 1e3 * 1.12 * (K_B * t_eff / Q_E) * math.log(10.0)
    v_off_swing = 6.0 * (ss_mv_dec * 1e-3)
    v_dd_min = max(0.18, v_off_swing + 0.12)  # overdrive margin above threshold
    print(f'T_phys={t_k:5.1f}K (T_eff={t_eff:4.1f}K) | SS={ss_mv_dec:5.2f} mV/dec | 6-dec swing={v_off_swing:.3f}V | Practical Vdd={v_dd_min:.3f}V | Vdd^2 ratio={(v_dd_min/0.55)**2:.3f}x')

# 2. Rent's Rule 2D Perimeter vs 3D Hybrid-Bond Bisection Bandwidth
print('\n=== 2. RENTS RULE BISECTION BANDWIDTH: 2D RETICLE VS 2D WAFER VS 3D SoIC-ON-SoW ===')
# 2D reticle (800 mm2, perimeter=113 mm, shoreline 1.5 TB/s/mm -> 170 TB/s package escape; HBM3e limited to 8 TB/s)
# 2D 300mm wafer (46,225 mm2, bisection chord=215 mm, 10 metal layers @ 0.4 um pitch, 2 Gbps/wire)
bisect_2d_wafer_tbps = (215e-3 / 0.4e-6) * 10 * 2e9 / 8e12
# 3D Cu-Cu hybrid bond across 46,225 mm2 wafer at 3.0 um pitch (~111,111 bonds/mm2), 4 Gbps/bond
vertical_3d_wafer_pbps = (46225.0 * 111111.0 * 4e9) / 8e15
print(f'2D Wafer planar bisection BW ~ {bisect_2d_wafer_tbps:.1f} TB/s vs 3D Vertical Cu-Cu (3um pitch, 4Gbps) = {vertical_3d_wafer_pbps:.1f} PB/s ({vertical_3d_wafer_pbps*1e3/bisect_2d_wafer_tbps:.0f}x)')

# 3. Backside Power Delivery Network (BSPDN) Vertical IR Drop Check on H2 (120 kW / wafer = 2.60 W/mm2)
print('\n=== 3. VERTICAL BSPDN + IVR POWER DELIVERY CHECK (H2 Wafer @ 120 kW, Vdd=0.52V) ===')
p_wafer_w = 120e3
a_wafer_mm2 = 46225.0
j_a_per_mm2 = (p_wafer_w / 0.52) / a_wafer_mm2  # Current density at 0.52V if delivered directly
# With 48V->1.8V package IVR + 1.8V->0.52V integrated trench-cap buck & nano-TSV BSPDN (R_area ~ 0.8 mOhm*mm2):
ir_drop_mv = j_a_per_mm2 * 0.8  # mV
print(f'Power flux={p_wafer_w/a_wafer_mm2:.2f} W/mm2 | Core J={j_a_per_mm2:.2f} A/mm2 | Nano-TSV BSPDN IR drop={ir_drop_mv:.2f} mV ({100*ir_drop_mv/520:.2f}% of Vdd)')

# 4. Optical Link Quantum Shot-Noise + Thermal-Noise Floor (1550 nm, BER=10^-12, Q=7)
print('\n=== 4. OPTICAL INTERCONNECT FUNDAMENTAL VS PRACTICAL LINK ENERGY (1550 nm, 32 Gbps/lambda) ===')
e_photon_j = H_PLANCK * (C_VAC / 1.55e-6)
# Ideal homodyne/direct-detection quantum limit ~ 20-50 photons/bit; practical uncooled/CPO PIN+TIA (C_in=15 fF) needs ~ -16 dBm = 25 uW RX optical power
p_rx_w = 25e-6
e_rx_opt_fb = (p_rx_w / 32e9) * 1e15  # fJ/bit optical at receiver
# Link loss 5.5 dB (factor 3.55x) + laser WPE 0.20 -> laser electrical fJ/bit; plus TX microring mod (40 fJ/b) + RX TIA/CDR (95 fJ/b) + thermal wavelength lock (55 fJ/b)
e_laser_elec_fb = (e_rx_opt_fb * 3.55) / 0.20
e_total_cpo_fb = e_laser_elec_fb + 40.0 + 95.0 + 55.0
print(f'Photon E={e_photon_j*1e18:.3f} aJ | RX opt={e_rx_opt_fb:.2f} fJ/b ({e_rx_opt_fb*1e-15/e_photon_j:.0f} photons/b) | Laser elec={e_laser_elec_fb:.1f} fJ/b | Total CPO={e_total_cpo_fb:.1f} fJ/b ({e_total_cpo_fb/1e3:.3f} pJ/b)')

# 5. Part II: Junior-to-Senior Apprenticeship Stock Dynamics (2026-2041)
print('\n=== 5. PART II: APPRENTICESHIP PIPELINE & SENIOR EXPERT STOCK DYNAMICS ===')
# S_{t+1} = (1 - delta)*S_t + gamma * J_t; baseline steady state S0=100, delta=0.07/yr retirement/exit, J0=100, gamma=0.07
for label, j_cut_frac, gamma_mult in [
    ('Naive Junior Freeze (-55% junior hiring, no AI training redesign)', 0.45, 0.85),
    ('Deliberate Simulation/Studio Apprenticeship (-25% junior hiring, +35% learning rate)', 0.75, 1.35),
]:
    s = 100.0
    snaps = {}
    for yr in range(1, 16):
        s = (1.0 - 0.07) * s + (0.07 * gamma_mult) * (100.0 * j_cut_frac)
        if yr in (3, 5, 10, 15):
            snaps[yr] = s
    print(f"{label}: Yr3={snaps[3]:.1f}, Yr5={snaps[5]:.1f}, Yr10={snaps[10]:.1f}, Yr15={snaps[15]:.1f} (% of 2026 senior stock)")

# 6. Part II: Baumol Cost Disease Two-Sector GDP Share Shift
print('\n=== 6. PART II: BAUMOL COST DISEASE SHIFT (Cognitive vs Physical/Regulated Bottleneck Sectors) ===')
# Elasticity of substitution sigma = 0.45 (<1 complements!); cognitive sector productivity grows g_c=14%/yr, physical/care g_p=1.5%/yr
sigma = 0.45
share_cog_0 = 0.38
share_phys_0 = 0.62
for yr in (0, 5, 10, 15):
    rel_prod = ((1.14 ** yr) / (1.015 ** yr))
    # With CES sigma < 1, expenditure ratio E_phys / E_cog scales as (A_cog / A_phys)^(1 - sigma)
    ratio = (share_phys_0 / share_cog_0) * (rel_prod ** (1.0 - sigma))
    s_phys = ratio / (1.0 + ratio)
    print(f'Year +{yr:2d} | Rel Cog/Phys TFP={rel_prod:5.2f}x | Bottleneck Physical/Care/Energy Nominal Spend Share={100*s_phys:5.1f}% (Cog={100*(1-s_phys):4.1f}%)')
