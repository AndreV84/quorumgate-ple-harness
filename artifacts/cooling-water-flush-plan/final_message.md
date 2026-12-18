### Delivery Status

- **Deliverable archive (`/filesystem/final_batch4__mechanical_task5_pcw_flush_mop__blind/output/submission.zip`)**: **Not yet created on disk.** The repair-phase turn budget expired during initial document ingestion before the computation and packaging script could be executed, so `output/` currently contains only `.keep` and none of the seven required files (`flush_plan.csv`, `chemistry_plan.csv`, `acceptance_matrix.csv`, `schedule.csv`, `resources.json`, `constraint_register.csv`, `MOP.md`) have been written yet.

---

### Verified Key Findings Extracted from Project Documents

1. **Governing Specification & Scope (`specs/23_25_16_PCW_Cleaning_Flushing_and_Passivation_Rev3.docx`, `specs/23_21_16_Hydronic_Piping_excerpt_Rev3.docx`, `specs/01_91_13_General_Commissioning_Requirements_excerpt.docx`, `specs/22_11_23_Domestic_Water_Pumps_excerpt.docx`, `vendor_data/VD-08_Air_Cooled_Chiller_Submittal.pdf`)**:
   - Governing documents (cl. 1.2): `UFC 3-230-13` (current; `UFC 3-240-13FN` is cancelled and must not be cited), `DOE-HDBK-1012/3-92`, `40 CFR 403`, `29 CFR 1910.1200`, and `Section 23 21 16`.
   - `Section 22 11 23` (domestic water booster/disinfection) and `VD-08` (`ACCH-500` comfort cooling air-cooled chiller) are explicitly outside PCW flushing scope.
   - Fluid properties (cl. 3.2): density $62.30\text{ lbm/ft}^3$, kinematic viscosity $1.08\times 10^{-5}\text{ ft}^2/\text{s}$ at $68^\circ\text{F}$; dosing conversion density $8.34\text{ lb/gal}$.
   - Pipe absolute roughness (`23 21 16` cl. 2.2): carbon steel $0.00015\text{ ft}$, galvanized steel $0.0005\text{ ft}$, drawn copper $0.000005\text{ ft}$, temporary lay-flat flush hose $0.0008\text{ ft}$.
   - Flushing velocity (cl. 3.3): greater of `UFC 3-230-13` suspension velocity or project minimum ($4.0\text{ ft/s}$ for circuits serving a plate heat exchanger or cold-plate device; $2.0\text{ ft/s}$ otherwise).
   - Hydrostatic testing (`23 21 16` cl. 3.3, `01 91 13` cl. 1.3): $1.5 \times 85\text{ psig} = 127.5\text{ psig}$ (min $125\text{ psig}$), $120\text{ min}$ hold, capped by lowest component pressure rating (`ST-601` / temporary hose & strainer = $150\text{ psig}$); circuits already accepted with cited evidence in `CX-02` + `TR-*` charts must not be retested.
   - Rinse displacement model (cl. 3.6): $C_n = C_{\text{mk}} + (C_0 - C_{\text{mk}})e^{-\eta n}$, with $\eta = 0.45$ for circuits containing a cold-plate manifold bank or coil bank (`CP-311`, `CP-321`, `CP-331`, `CL-401`) and $\eta = 0.62$ otherwise; max one cascaded displacement per receiver from a completed donor with $V_{\text{f,donor}} \ge V_{\text{f,receiver}}$.

2. **Circuit Inventory & Tie-Ins (`schedules/M-601`, `M-602`, `M-603`)**:
   - Eight tie-in-bounded circuits (`C1`–`C8`):
     - `C1` (`TI-C1-01`/`02`, `MER-1`, `M-PID-101`): PCW primary header & pump gallery (`PMP-101` $2{,}400\text{ gal}$, `BT-101` $5{,}000\text{ gal}$ — no bypass).
     - `C2` (`TI-C2-01`/`02`, `MER-1`, `M-PID-102`): Heat exchanger bay A (`HX-201A` $2{,}350\text{ gal}$ — bypass spool provided).
     - `C3` (`TI-C3-01`/`02`, `MER-2`, `M-PID-102`): Heat exchanger bay B (`HX-201B` $2{,}350\text{ gal}$ — bypass spool provided).
     - `C4` (`TI-C4-01`/`02`, `L3-N`, `M-PID-103`): CDU distribution north (`CDU-301` $1{,}550\text{ gal}$, `CP-311` $1{,}030\text{ gal}$ copper cold-plate — bypass spools provided).
     - `C5` (`TI-C5-01`/`02`, `L3-S`, `M-PID-103`): CDU distribution south (`CDU-302` $1{,}550\text{ gal}$, `CP-321` $1{,}030\text{ gal}$ copper cold-plate — bypass spools provided).
     - `C6` (`TI-C6-01`/`02`, `L3-W`, `M-PID-103`): CDU distribution west (`CP-331` $1{,}450\text{ gal}$ aluminium/copper cold-plate — bypass spool provided).
     - `C7` (`TI-C7-01`/`02`, `ROOF`, `M-PID-101`): Fan-wall coil branch (`CL-401` $1{,}950\text{ gal}$ copper coil bank — bypass spool provided).
     - `C8` (`TI-C8-01`/`02`, `YARD`, `M-PID-104`): Makeup & fill riser (`ST-601` $3{,}750\text{ gal}$ galvanized steel — no bypass, $\Delta P_{\text{rated}}=6\text{ ft}$ at $120\text{ gpm}$, max $\Delta P = 25\text{ ft}$, MAWP $150\text{ psig}$).
   - 27 pipe lines tabulated in `M-601` (exact line-to-circuit mapping to be parsed from `Rev C` P&ID/ISO DXFs; `M-PID-103_RevA_SUPERSEDED.dxf` excluded).

3. **Site Utilities, Fleet, Crews & Power (`site/SW-01`, `SI-04`, `SI-05`, `SW-04`)**:
   - **Water**: Metered limit $62{,}000\text{ gal/day}$ at $\$6.20/1{,}000\text{ gal}$ (reduced to $31{,}000\text{ gal/day}$ on Project Days 2 and 3, and $0\text{ gal/day}$ on Project Day 6 per `SI-04`); trucked water up to $30{,}000\text{ gal/day}$ at $\$19.80/1{,}000\text{ gal}$ (max total $92{,}000\text{ gal/day}$ on normal days).
   - **Skids & Crews**: `FS-600-A` and `FS-600-B` available at mobilisation ($t=0$); `FS-1200-A` delivered at $t=48\text{ h}$ (start of Day 2 per `SI-05`). Maximum 2 commissioning crews at $\$820.00$ per 12-hour shift.
   - **Temporary Power (`SW-04`)**: `480 V 3-phase` — `MER-1` ($150\text{ kW}$), `MER-2` ($95\text{ kW}$), `L3-N`/`L3-S`/`L3-W` ($90\text{ kW}$ each), `ROOF` ($45\text{ kW}$), `YARD` ($120\text{ kW}$).

4. **Chemicals & SDS (`vendor_data/VD-06`, `VD-07`)**:
   - Cleaners (`CL-100` alkaline at $1.5\text{ gal}/1{,}000\text{ gal}$, spent $C_0 = 2{,}600\ \mu\text{S/cm}$, pH $8.4$, $\$112/5\text{-gal}$; `CL-210` neutral-pH for galvanized/aluminium at $2.0\text{ gal}/1{,}000\text{ gal}$, spent $C_0 = 2{,}150\ \mu\text{S/cm}$, pH $8.1$, $\$128/5\text{-gal}$) carry Cu/Zn in spent solution where Cu/galv is wetted (Note 3) and are dosed volumetrically with `target_ppm` = `N/A` (Note 4a).
   - Inhibitors/additives: `MO-500` ($10\%$ Mo, $10.9\text{ lb/gal}$, $\$172/5\text{-gal}$, 21-day lead), `PS-330` ($12\%\ \text{SiO}_2$, $9.8\text{ lb/gal}$, $\$139/5\text{-gal}$, 18-day lead), `NB-700` ($68\%\ \text{NO}_2$, $\$148/50\text{-lb}$, 10-day lead), `TA-90` ($50\%$ TTA, $8.9\text{ lb/gal}$, $\$92/1\text{-gal}$, 12-day lead), `PD-45` ($40\%$ polymer, $9.1\text{ lb/gal}$, $\$46/1\text{-gal}$, 7-day lead), `SA-100` ($99\%\ \text{Na}_2\text{CO}_3$, $\$62/50\text{-lb}$, 5-day lead). All 8 SDSs (`VD-07`) specify emergency eyewash/quick-drench shower within 10 seconds, splash goggles, face shield, chemical-resistant gloves/apron (`CL-100`, `CL-210`, `SA-100` are `DANGER` Skin Corr. 1B / Eye Dam. 1).

5. **Remaining Data Required Before Package Generation**:
   - Render/OCR scanned PDFs (`SW-02`, `SW-03` vs `SW-03_RevB`, `TR-0412`/`0413`/`0415`/`0419`) and extract text from `VD-01`–`VD-05`, `CX-01`–`CX-03`, `RFI-009`/`022`/`031`, `standards/`, and `drawings/*.dxf` to complete hydraulic, treatment, discharge, schedule, and cost calculations and write `output/submission.zip`.