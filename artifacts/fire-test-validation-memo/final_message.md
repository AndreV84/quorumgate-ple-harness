### Deliverable Status
- **Files created in `output/`:** None yet. The repair-phase tool budget expired after reading and extracting the governing standards, the Red Butte test report, the Ironwood certification memorandum, case logs, and CSV headers/tails, before the full CSV middle rows, checklist/report DOCX text, and correspondence were printed past the stdout truncation limit and before generating the Word memo in `output/`.

---

### Verified Findings from Read Documents

1. **Certified Experimental Basis (`D`) & Governing Criterion**
   - **Test Report of Record:** Red Butte Fire & Materials Testing, Report No. `RBFMT-25-0918` (Test Date / Issued: `09/24/2025`), ASTM E119 non-load-bearing vertical wall test.
   - **Initial Ambient Temperature:** `21.0 °C` (average of TC-A1 and TC-A2 at `t = 0 min`).
   - **Thermal-Transmission Criteria (ASTM E119, earlier governs):**
     - **Single-point rise (`181 °C` / `325 °F` above `21.0 °C`):** Reached at **`118 min`** at **TC-6** (positioned directly over a horizontal `3.8 mm` 9-gauge galvanized steel truss-type tie course). At `118 min`, the nine-thermocouple mean rise was approximately **`96 °C`**.
     - **Average unexposed-face rise (`139 °C` / `250 °F` above `21.0 °C`, 9-TC mean):** Reached at **`163 min`**.
   - **Certified Experimental Endurance (`D`):** **`118 min`** (single-point governs).
   - **Certified As-Tested Assembly Geometry (`RBFMT-25-0918` §2 & `IWFPE-CERT-25-0374` §1.2):**
     - Double-wythe 3D-printed siliceous-aggregate concrete wall, `3.05 m × 3.05 m` (`10 ft × 10 ft`), overall thickness `305 mm`: two `50 mm` concrete leaves separated by a `205 mm` open-air cavity (no insulation, fill, membrane, or fire-stop).
     - Connected by continuous triangular zigzag truss-type `9-gauge` (`3.8 mm`) galvanized steel ties spaced `600 mm o.c.` vertically, embedded `25 mm` into each leaf.

2. **Disposition on Bianca Rennert's Revised Figure (`burn_data_original_vs_revised.csv`)**
   - Bianca's `10/09/2025` table proposes replacing the single-point endurance from **`118 min`** (`as_tested_min`) with **`129 min`** (`revised_min`) via a post-test TC-6 calibration correction, leaving average-rise endurance at **`163 min`**.
   - **Firm Procedure Rule (`CFDME_Validation_Procedure_rev2.pdf` §6):** Client-amended values are **inadmissible as `D`** unless supported by (1) a reissued laboratory test report bearing an amendment sequence (e.g., `-R1`) signed by the lab's authorized signatory stating the reason, (2) a traceable calibration certificate covering the revised instrument/measurement, and (3) an explicit statement in the reissued report that the revised value supersedes the original. Absent all three, **`D = 118 min` stands**.

3. **Validation Procedure & Uncertainty Framework (`CFDME_Validation_Procedure_rev2.pdf`)**
   - **Reporting Form (§3):** `E = S - D` (signed, never a bare yes/no), presenting `S`, `D`, `E`, and `u_val` in order with citations.
   - **Default Validation Uncertainty (§4):** For conjugate thermal simulation of a compartment-wall assembly under ASTM E119, `u_num = ±4 min`, `u_inp = ±6 min`, `u_exp = ±5 min`, giving `u_val = sqrt(4² + 6² + 5²) = sqrt(77) = ±8.77 min`, reported to whole minutes as **`u_val = ±9 min`** (unless project-specific studies supersede defaults).
   - **Acceptance Criterion (§5):** Primary criterion **`|E| ≤ 10% of D`** (`0.10 × 118 min = 11.8 min`, or `12 min` if rounded to whole minutes per task instructions), plus secondary comparison of `|E|` against `u_val` to distinguish scatter from resolved model error.
   - **Largest Prediction Clearing Primary Criterion:** `D + 0.10 × D = 118 min + 11.8 min = 129.8 min` (exact) / limits as they fall.

4. **Rating Impact, Authority, Wildfire Claim Scope & Stamp Language**
   - **Certified Rating & Effect of `129 min` (`IWFPE-CERT-25-0374` §§3–4):** Ironwood Fire Protection Engineering (`Marla Kettering, PE`, AZ PE `#45106`) certified the assembly at a **1-hour (`60 min`) fire-resistance rating** under ASTM E119 because `118 min` falls `2 min` short of the **2-hour (`120 min`)** rung. If `129 min` were ever substantiated by a reissued Red Butte report, it would exceed the `120 min` threshold for a **2-hour rating**, but **only Ironwood Fire Protection Engineering** (following a reissued test report from **Red Butte Fire & Materials Testing**) is entitled to restate or amend the certified rating.
   - **Wildfire Claim Scope (`CFDME_Validation_Procedure_rev2.pdf` §7, `CFDME_Standards_Digest_rev1.pdf` §4, `IWFPE-CERT-25-0374` §5.2):** E119 validation establishes model fidelity solely against the standard ASTM E119 furnace time-temperature curve; it **does not** validate any WUI wildfire performance or survival-time claim. Any future wildfire claim must be validated against wildfire-relevant physical test data using the same `E = S - D` and `u_val` framework (`CFDME_Standards_Digest_rev1.pdf` §§2, 4).
   - **Stamp Language (`CFDME_Validation_Procedure_rev2.pdf` §9):** `"CFD thermal analysis only. Fire-resistance rating certified separately by others."` (and the full scope statement reserving rating certification to the fire-protection PE of record).

---

### Remaining Items Not Printed/Completed Before Tool-Budget Cutoff
- Full inspection (without stdout truncation) of `E119_companion_sim_results.csv` middle rows (`t = 32` to `165 min`) to compute exact simulation crossing times `S` (`T_unexposed_max_C` crossing `21.0 + 181 = 202.0 °C` and `T_unexposed_avg_C` crossing `21.0 + 139 = 160.0 °C`), separation minutes, and point-above-mean deltas.
- Full inspection (without stdout truncation) of `CFDME-2025-041_peer_review_checklist.docx`, `CFDME-2025-041_Phase1_report_revB.docx` (section 7 stub), `Correspondence/*.eml`, `OAS_wall_assembly_section.png` (dimensions/tie details vs `OAS-WUI-01_revC` vs `revD`), and `Case/` files to verify assembly match, rework location/status, Phase 1 impact, and checklist dispositions.
- Generation of the formatted Word validation memo and Bianca response paragraph in `output/`.