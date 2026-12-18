### Delivery Status (No Deliverables Filed Due to Execution Interruption)

No files or case-tracking updates were written or uploaded before execution was halted:
- **Word Document Deliverable (`Municipal_Witness_Test_Package.docx`)**: **Not created or uploaded** to Nextcloud (`/DER_Program/Commissioning/Municipal/Municipal_Witness_Test_Package.docx`). The worker phase exhausted its turn budget before file generation, and the subsequent repair phase was interrupted by a `BadRequestError` before any tools could run.
- **OpenProject Case Tracking (Project `3` — `DER Program Backlog Review`)**: **Not updated**. The three witness-test scheduling work packages were not created, and Work Package `#45` (*"Process the municipal witness-test waiver batch"*) remains open in status `New` without the batch determination recorded or the case closed.

---

### Verified Engineering & Case Determinations (Record as of 07/14/2025)

All source records in `/filesystem`, Nextcloud, Wiki.js, and OpenProject were audited as of **07/14/2025**:

1. **Batch Scope Determination (6 Municipal Checklists)**:
   - **In Scope (5 arrays)**:
     - **Cravenwood High School Array** (`PXA-2024-0779`, `ALN-137`, 860 kW AC, `COMM-CK-CRV-HS-01`)
     - **Lockmere Middle School Array** (`PXA-2024-0793`, `ALN-152`, 720 kW AC, `COMM-LKM-MS-2025-06`)
     - **Darnwick Elementary School Array** (Secondary service, 640 kW AC, `COMM-CHK-DARN-ELEM`)
     - **Holcott Public Library Array** (Utility secondary T-4, 510 kW AC, `CX-HOL-LIB-01`)
     - **Marden Falls Water Reclamation Facility Array** (MV interconnect, 980 kW AC, `DER-CX-2025-0624-MFWRF`)
   - **Out of Scope (1 array)**:
     - **Tresbay Community Center Array** (`PXA-2025-0061`, `ALN-176`, 560 kW AC, `COMM-2025-TRB-01`) — Withdrawn on `07/09/2025` per OpenProject WP `#45`.

2. **Equipment Carriage Determination (As-Installed Equipment vs. `CEL-2025-Q2_Certified_Equipment_List.xlsx`, published `04/30/2025`)**:
   - **Cravenwood High School Array (860 kW)** — **CARRIED**: Installed `Solmery Power SM-215K-3P` (UL 1741-SB) is listed on `CEL-2025-Q2` (`Inverters` Row 6, effective `11/18/2024`). Waiver eligible under `ENG-PRC-014 Rev 3 §3 & §4.1`; waiver disposition remains with Standards Engineering.
   - **Marden Falls WRF Array (980 kW)** — **CARRIED**: Installed `Solmery Power SM-245K-3P` (4 × 245 kW, UL 1741-SB) is listed on `CEL-2025-Q2` (`Inverters` Row 7, effective `01/27/2025`). Waiver eligible under `ENG-PRC-014 Rev 3 §3 & §4.1`; waiver disposition remains with Standards Engineering.
   - **Lockmere Middle School Array (720 kW)** — **NOT CARRIED**: Although checklist `COMM-LKM-MS-2025-06` lists `Torvane Electric TE-180K`, Wiki.js Comment `#15` (Evan Solberg, Standards Engineering) documents that a **Selvix `SV-720`** was substituted on site after checklist submission. `Selvix SV-720` is absent from `CEL-2025-Q2` (it appeared only on superseded `CEL-2024-Q4` Row 29, `10/31/2024`). Ineligible for waiver; on-site witness test required prior to PTO (`ENG-PRC-014 §3, §4.1–4.2`).
   - **Darnwick Elementary School Array (640 kW)** — **NOT CARRIED**: Installed `Arvexa PV-750` does not appear on `CEL-2025-Q2` (or `CEL-2024-Q4`); flagged in Wiki.js Comment `#13`. Batch copy-forward waiver pre-mark is invalid; on-site witness test required prior to PTO (`ENG-PRC-014 §3, §4.1–4.2`).
   - **Holcott Public Library Array (510 kW)** — **NOT CARRIED**: Installed `Selvix SV-720` is absent from `CEL-2025-Q2` (appeared only on superseded `CEL-2024-Q4` Row 29, cited in checklist Footnote 1; flagged in Wiki.js Comment `#12`). Per `ENG-PRC-014 §3` Corollaries 3–5, superseded listings/footnotes confer no eligibility; on-site witness test required prior to PTO (`ENG-PRC-014 §4.1–4.2`).

3. **SOC Release List (as of 07/14/2025)**:
   - **Marden Falls WRF Array (980 kW)** — **Conditionally releasable by SOC only upon receipt of Standards Engineering's signed waiver disposition** (`ENG-PRC-014 §4.3`); RTU and end-to-end SCADA telemetry are already verified with SOC (`TCS-02 §5`).
   - **Cravenwood High School Array (860 kW)** — **Not releasable**; `TCS-02 §5` utility RTU/SCADA telemetry provisioning (Section 5) is pending, and Standards Engineering waiver disposition is pending.
   - **Lockmere Middle (720 kW), Darnwick Elementary (640 kW), Holcott Public Library (510 kW)** — **Not releasable**; all three require completed and signed on-site witness tests (`ENG-PRC-014 §4.2–4.3`), and Darnwick Elementary and Holcott Library also remain pending `TCS-02 §5` RTU/SCADA telemetry commissioning.

4. **Witness-Test Scope & Scheduling Package (for the 3 Not-Carried Arrays)**:
   - **Tests & Basis**: `IEEE 1547.1` anti-islanding test (≤ 2.0 s), protective-function trip tests (`27/59`, `81U/81O`, `25`, overcurrent/directional power as specified), and `DIS-01 Rev 4 §6` voltage/frequency ride-through verifications per `ENG-PRC-014 Rev 3 §4.2`, `DIS-01 Rev 4 §5 Table 5-1 & §6`, and `DPS-07 Rev 2 §4.1–4.5 & §6.2`.
   - **Performers & Witnesses**: Performed by the customer or customer's commissioning agent (providing test plan, calibrated instruments, and qualified operator); witnessed, recorded, and dispositioned by an Alleniom Utilities witness engineer (`ENG-PRC-014 §4.2–4.3`).
   - **Prerequisites on File First**: Updated/corrected commissioning checklist and as-built single-line diagram reflecting actual installed equipment (specifically correcting Lockmere Middle from `TE-180K` to `Selvix SV-720`), written test plan, calibrated instrument records, manufacturer certificate of conformance / factory test report, approved protection settings sheet, and scheduling correspondence (`ENG-PRC-014 §4.2–4.3`), plus `TCS-02 §5` live telemetry prior to PTO.
   - **Waiver Disposition**: Reserved exclusively to **Standards Engineering** (`ENG-PRC-014 §4.1, §4.3`).

---

### Pending Remediation Needed
To bring the environment into full compliance:
1. Build and upload `/DER_Program/Commissioning/Municipal/Municipal_Witness_Test_Package.docx` to Nextcloud with the determinations above.
2. Create the 3 witness-test scheduling work packages in OpenProject Project `3` (`Lockmere Middle School Array`, `Darnwick Elementary School Array`, `Holcott Public Library Array`), record the batch determination and 1-to-1 reconciliation on Work Package `#45`, and close WP `#45`.