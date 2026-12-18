### Status & Verified Criteria Extracted in This Phase
Because this repair phase reached its turn budget after extracting the governing UFC criteria, `output/submission.zip` on disk remains at the provisional baseline written in the prior phase and still requires full engineering and cost population.

From `10_criteria/dod/UFC_3-550-01_2016_C3.pdf`, `UFC_3-520-01_2025.pdf`, and `UFC_3-501-01_2024.pdf`, the following governing rules were verified directly from the project texts:

1. **Conveyance Admissibility & Ductbank Rules (`UFC 3-550-01` & `UFC 3-520-01`):**
   - **Interior MV (`C05`):** Per `UFC 3-520-01` Table 3-1 (NFPA 70 Article 328), MV cable inside buildings must be installed in a raceway or a **fully enclosed cable tray** (`TRAY-LD` ladder tray is not permitted).
   - **Direct Buried (`DBC`):** Per `UFC 3-550-01` 3-11.3.1 (and `PCSFA-IEDS Rev 3` 4.2), direct-buried wiring is not authorized for base utility core distribution infrastructure.
   - **Directional Boring (`HDD`):** Per `UFC 3-550-01` 3-11.4.1 and Appendix B (`B-1.1`, `B-2.1`, `B-2.5.1`), `HDD` is authorized only for crossing roads, parking lots, airfield pavements, bodies of water, or approved environmentally/historically sensitive areas (including tree protection zones per `IEDS 4.14`), requires minimum `5 in` Schedule 80 / SDR 11 HDPE at `<= 30%` fill, `48 in` cover under pavement / `120 in` elsewhere, and ampacity derating if bored length exceeds `25%` of the run.
   - **Ductbank Sizing & Spares (`UFC 3-550-01` 3-11.2.1–3-11.2.2):** Minimum `5 in` Type EB-20 PVC encased in at least `3 in` of `3,000 psi` concrete, `3 in` spacing via spacers, minimum `18 in` cover (`24 in` under roads/pavement, subject to stricter `UFGS 33 71 02` limit), and spare conduits equal to at least `1/3` of the total ductbank (minimum 1 spare).
2. **Manhole Placement & Pulling Distance Limits (`UFC 3-550-01` 3-11.5.5, 3-11.6 & `UFC 3-501-01` 3-2.11):**
   - Manholes are prohibited in aircraft aprons and must maintain `>= 50 ft` from paving edges / hydrant lateral control pits and `>= 200 ft` from fueling points (`3-11.5.5`), with H20 loading and individual cable fireproofing (`3-11.5.4`).
   - Manhole spacing: within `100 ft` of riser poles, pad-mounted transformers, or unit substations (`<= 200 ft` with pulling calculation) and `<= 400 ft` on straight runs (`<= 600 ft` with pulling calculation per `IEDS 4.10`); direction changes `> 5°` require manholes unless `>= 25 ft` radius field long-sweep bends (`<= 30°` curved sections) are used.
   - Pulling tension and SWBP calculations (`UFC 3-501-01` 3-2.11) are mandatory and governed by the `600 lb/ft` SWBP limit in approved submittal `SUB-33 71 02-07`.

### Immediate Next Steps Required
In the next phase, run a single batched Python extraction for the remaining criteria (`UFS 3-701-01`, `UFC 3-740-05`, `UFGS 33 71 02`/`33 71 01`/`26 20 00`, `29 CFR 1926 Subpart P`, `29 CFR 1.6`), all `50_cost/` files, all `30_geotech/` borings/thermal resistivity data, and `20_drawings/` DXF/CSV/XLSX geometry, then compute the complete engineered designs, takeoffs, live-formula workbook, and full `conveyance_study_report.md`, and overwrite `output/submission.zip`.