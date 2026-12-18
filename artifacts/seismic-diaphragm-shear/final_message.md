### Repair Phase 1 Findings & Stage A Protocol Verification

1. **Library Code Provisions Extracted (`UFC 3-301-01` & `FEMA P-2192-V1`)**:
   - **SFRS Selection (`UFC 3-301-01 Table 3-1` / ASCE 7-22 Table 12.2-1)**:
     - **Ordinary precast shear walls (A.7)**: `NP` (Not Permitted) in SDC D.
     - **Intermediate precast shear walls (A.6)**: Permitted in SDC D up to $h_n = 40\text{ ft}$ ($28\text{ ft} \le 40\text{ ft}$), with **$R = 4$**, **$C_d = 4$**, **$\Omega_0 = 2.5$** (reduced by $0.5$ to **$\Omega_0 = 2.0$** per Footnote b and `SDC-02` Sec. 4 for flexible diaphragms).
     - **Special reinforced concrete shear walls (A.1)**: Permitted up to $160\text{ ft}$ ($R = 5, \Omega_0 = 2.5, C_d = 5$), but carries a higher detailing premium ($\$4,120$/panel vs. $\$1,850$/panel) and requires `JC3` (`RPC-60D`, $\$1,240$/each).
   - **Base Shear & Seismic Period (`FEMA P-2192-V1` Sec. 7.6.1, ASCE 7-22 Eq. 12.8-7 & 12.8-2)**:
     - $T_a = 0.020 (28)^{0.75} = 0.2436\text{ s}$.
     - $C_s = S_{DS} / (R / I_e) = 0.44 / (4 / 1.25) = 0.1375$ (bounded by $C_{s,\max} = 0.3079$ and $C_{s,\min} = 0.0242$).
   - **Parapet Cantilever & Tributary Wall Height (`FEMA P-2192-V1` Sec. 7.6.1 Step 1)**:
     - Using $H_{\text{deck}} = 28\text{ ft}$ and $H_{\text{tot}} = 31\text{ ft}$ (3 ft parapet):
       $$h_{\text{trib}} = \frac{31^2}{2 \times 28} = 17.1607\text{ ft} \implies w_{\text{trib}} = 100 \times 17.1607 = 1,716.07\text{ plf}$$
       Parapet inertia transfer above deck $= 1,716.07 - 1,400.00 = 316.07\text{ plf}$.
   - **Wall Anchorage Span (`UFC 3-301-01 Figure 3-1`)** and **Collector Provisions (`UFC 3-301-01` Sec. 3-6.3)** confirmed.

2. **DAP-2 Stage A Verification (`VP-1`, Appendix A)**:
   Implemented Stage A in `/tmp/verify_dap2.py` and verified exact agreement against all published benchmark values:
   - `k_seg` (3× RPC-40): **`1,279.40 kip/in`** (benchmark: `1,279.4`)
   - Joint 1 / Joint 2 shear per kip: **`0.2630`** / **`0.2527 kip/kip`** (benchmark: `0.2630` / `0.2527`)
   - Panel 1 base moment per kip: **`88.91 kip-in/kip`** (benchmark: `88.91`)
   - Panel 1 axial force per kip: **`0.2630 kip/kip`** (benchmark: `0.2630`)
   - Isolated panel piers (`0` connectors): **`769.20 kip/in`** (benchmark: `769.2`)

3. **Remaining Action**:
   `output/submission.zip` and the five deliverable files are ready to be generated in the next step by extending `/tmp/verify_dap2.py` with the full Stage B 10 ft FEM solver, load cases `S01`–`S12`, wall-anchorage/subdiaphragm checks, minimum-cost optimizer under `PROC-114`, and automated export of all five files into `output/submission.zip`.