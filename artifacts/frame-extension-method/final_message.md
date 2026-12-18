### Findings & Current Status

No deliverables have been written to `output/` yet (`scripts/explore_design.py` was created and executed for scaffold sizing; the turn budget for this phase concluded during initial engineering exploration).

#### 1. Governing Corpus & Superseded / Out-of-Scope Documents
- **Governing Procedure**: `rules/TWP-09_temporary_works_procedure.md` (Revision C) and `rules/TWP-09_parameters.csv`, adopting:
  - `29 CFR 1926.451` (Scaffolds) and `29 CFR 1926.450` (Definitions)
  - `29 CFR 1926.703` (Cast-in-place concrete)
  - `29 CFR 1926.250` (General requirements for storage)
  - `29 CFR 1926.34` (Means of egress)
  - `29 CFR 1926.1408` (Power line safety up to 350 kV)
- **Superseded / Out-of-Scope (Must NOT be applied or cited)**:
  - `rules/TWP-09_rev_B_SUPERSEDED.md` (superseded values: 310 days, 4500 sf / 160 ft yard stock, 10 gangs, 12 crane hrs/shift, 10 ft reshores, 21-day full strength, striking without reshoring)
  - `programme/SUPERSEDED_baseline_programme_revA.csv` (70 activity differences vs. `programme/activity_list.csv`)
  - `method_statements/MS-14_facade_replacement_OTHER_SCOPE.md` (different package)
- **Authoritative Project Schedules**: `programme/activity_list.csv` (294 activities across 42 zone-lifts, 308 precedence edges matching `programme/precedence_index.csv` with 0 symmetric difference, 500.55 total crane hours), `programme/zone_work_schedule.csv` (42 zone-lifts), and `model/` schedules (derived from LivingBIM Dataset, DOI `10.5281/zenodo.17934615`, CC BY 4.0).

#### 2. Key Governing Parameters (`rules/TWP-09_parameters.csv` & TWP-09 Rev C)
- **Schedule & Site Resources**:
  - Contract completion deadline: **250 days** (Clause 3.3)
  - Tower crane: **1 crane**, **10.0 crane hours/day** (Clause 8.1)
  - Workforce cap: **8 gangs** concurrent max (Clause 8.2)
  - Yard stock: **3600.0 sf** shoring soffit area and **120.0 ft** scaffold face (Clause 8.3); reshoring occupies **25%** (`0.25`) of zone area until **28 days** full-strength age (Clauses 6.3, 8.3)
  - Laydown capacity: **16 units** (from `SHOR` start to `POUR` finish, Clause 8.4)
  - Egress: At most **1** stair-core zone (`Z-A-N`, `Z-B-S`, `Z-E-S`) shored on any day (Clause 7.3)
  - One zone-lift at a time per zone (Clause 7.2)
- **Concrete Mixes & Striking (`catalogue/concrete_mix_schedule.csv`, Clauses 5.3, 6.3, 6.4)**:
  - Bands A–D (`M40-PUMP`, 4000 psi, pump): early-strike age **7 days** (with `RS-16` reshoring at **8 ft** centres until day 28), full-strength **28 days**
  - Bands E–G (`M50-HE`, 5000 psi, crane & bucket): early-strike age **4 days** (with `RS-16` reshoring at **8 ft** centres until day 28), full-strength **28 days**
- **Shoring Design Loads & Clearances (Clause 6.1, `model/storey_schedule.csv`, `site/existing_occupation.csv`)**:
  - Slab self-weight: **312.6 psf** (25.0 in slab across all 42 zone-lifts) + formwork **10.0 psf** + live load (**50.0 psf** pump for A–D, **75.0 psf** crane & bucket for E–G) + protective deck **15.0 psf** where ground floor is occupied (`L2` bands A–C: `L2-Z-A-N` through `L2-Z-C-S`):
    - `L2` Bands A–C (occupied + pump): **387.6 psf**
    - `L2` Band D, `L3`/`L4` Bands A–D (pump): **372.6 psf**
    - All levels Bands E–G (crane & bucket): **397.6 psf**
  - Required post extension = `clear_height_ft - 0.75 ft` (`13.826 ft` for L2/L4, `13.836 ft` for L3).
- **Lateral Stability (Clause 6.2)**:
  - Demand = $\max(12.0 \times \text{wind\_exposed\_sf},\; 0.02 \times w_{\text{shor}} \times \text{area\_sf})$. Computed demands across all 42 zone-lifts are governed by the 2% notional vertical load and range from **5,792.4 lb** (`L3-Z-A-S`) to **9,511.7 lb** (`L2-Z-B-N`).
  - Resisted by `XB-1` temporary cross-bracing (`4000 lb` capacity per unit) or an adjacent zone's completed slab diaphragm (at early-strike age prior to shoring erection).
- **Scaffold Requirements (Clauses 4.1–4.8, 5.1–5.4, `scripts/explore_design.py`)**:
  - Duty class: **medium** (`1000 lb/bay` max intended load) for `L2` bands A–C; **heavy** (`1750 lb/bay`) for bands E–G; **light** (`750 lb/bay`) otherwise.
  - Platform capacity $\ge 4\times$ maximum intended load (`PL-95` ultimate capacity `1500 lb`, width `9.5 in`, length `10.0 ft`); min platform width `18 in`; front edge gap $\le 14\text{ in}$; guardrail toprail `38–45 in`; allowable bearing pressure $\le 2000\text{ psf}$; rest platforms at `35 ft` max vertical intervals.
  - Height-to-base ratio $> 4:1$ tie intervals (`SF-3`: 3 ft width $\rightarrow$ 20 ft repeat; `SF-5`: 5 ft width & `SF-7`: 7 ft width $\rightarrow$ 26 ft repeat): verified in `scripts/explore_design.py` for heights `18.75 ft` (L2, 3 lifts), `35.42 ft` (L3, 6 lifts), and `52.08 ft` (L4, 9 lifts).
- **Crane & Overhead Power Line (`site/`, Clauses 9.1–9.2)**:
  - North boundary line `OHL-1` (`34.5 kV`, uninsulated) at `155.0 ft` from all three crane positions (`CP-W`, `CP-C`, `CP-E`, `max_radius_ft = 140 ft`). Under Option (3) and Table A (`up to 50 kV`), minimum clearance is **10.0 ft**, limiting `demarcated_radius_ft` to $\le 145.0\text{ ft}$ (and $\le 140.0\text{ ft}$ working radius).
  - Heaviest pick is **13,665–13,674 lb** in Band D and **8,746–8,752 lb** in all other bands.
  - Single central position `CP-C` `(98.0, 118.0)` reaches **every zone** within capacity and radius (worst margin: `Z-A-N` at `105.14 ft`, rated capacity `9,403.2 lb` vs. `8,752.0 lb` pick; `Z-D-N` at `78.55 ft`, rated capacity `16,114.4 lb` vs. `13,674.0 lb` pick), and nearer positions (`CP-W` for A–B, `CP-E` for F–G) offer even larger capacity margins.

#### 3. Immediate Next Steps for Deliverable Generation
1. Complete the temporary-works optimizer (shoring post/grid selection, scaffold system/planking/tie/mudsill sizing, lateral bracing vs. adjacent diaphragm assignment, and crane standing position assignment) to generate `output/temporary_works.json` and `output/stability_check.csv`.
2. Build and run the 4D RCPSP scheduler respecting all 308 precedence edges, early-strike/reshoring lags, 10 hr/day crane shift, 8-gang limit, 3600 sf / 120 ft yard stock, 16-unit laydown cap, 1 stair-core shored cap, and 250-day deadline to generate `output/construction_sequence.csv` and `output/occupancy_report.csv`.
3. Populate `output/constraint_register.csv` from all active TWP-09 Rev C and 29 CFR 1926 clauses, write `output/method_note.md` ($\ge 200$ words with LivingBIM CC BY 4.0 attribution), run an independent tolerance/consistency verification script, and package all 6 deliverables into `output/submission.zip`.