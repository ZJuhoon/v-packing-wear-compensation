# Wear Life and Disc-Spring Compensation Analysis of a Triple V-Ring Packing Set

Axisymmetric finite-element study of a three-ring V-packing seal on a **Ø22 mm** reciprocating
shaft, used in a liquid-silicone-rubber (LSR) dosing unit operating at **20 MPa** medium
pressure and **40 °C**.

The project answers three questions:

1. **When does the packing first leak?** — wear-driven loss of radial contact pressure per ring.
2. **How much axial preload must be added to re-seal it?** — disc-spring force chain.
3. **How many cycles until the spring can no longer seal?** — recursive wear/relaxation model.

> Status note: the geometry and contact model are calibrated against the real assembly, but the
> wear coefficient and the critical leak depth are *conditional inputs*. Every number below is an
> **engineering estimate with a stated evidence level**, not a validated service life.

---

## 1. Physical model

| Item | Value | Source |
|---|---|---|
| Shaft diameter | Ø22 mm | STEP audit of the assembly |
| Radial interference | 20 µm per side | given operating condition |
| Medium pressure | 20 MPa gauge (inlet), 0 MPa (outlet) | process sheet |
| Temperature | 40 °C isothermal | reference |
| Rings | R1 (rear) / R2 (middle) / R3 (front) | geometry |
| Springs | 4 disc springs in series | force chain |
| Initial preload | 175.4 N @ 0.15 mm, 230.24 N @ 0.20 mm | disc-spring curve, µ = 0.1 |

**Cycle definition** — one cycle = one rotate-down (metering retraction) + one rotate-up
(injection advance). Slip distance is integrated from the three motion segments; a constant
65 s takt time is **not** used (the earlier record was withdrawn).

**Wear law** — Archard, in differential form:

```
dV_i / dN = k_s · F_N,i · s_c      →      h_i(N) = k_s · F_N,i · s_c · N / A_i
```

with `k_s` the specific wear rate (mm³/(N·m)) and `s_c` the slip per cycle (m/cycle).

---

## 2. Finite-element setup

- 2D axisymmetric submodel of the packing stack and gland, ANSYS MAPDL.
- 20 contact pairs on the lip/gland/housing interfaces; FPP (fluid penetration pressure) used
  to test whether the medium pressure front has actually broken through a ring.
- Support variants: rigid rear seat vs. STEP-derived elastic support, used to check whether the
  reported reaction force is an artefact of the boundary condition.
- Mesh convergence run on the contact band and on the lip fillet; reported reaction forces
  balance the applied gland load to < 1 %.

---

## 3. Key results

### 3.1 Initial ring loads and first-leak estimate

Baseline: `k_s = 3.0×10⁻⁶ mm³/(N·m)`, `h_crit = 80 µm`, `s_c = 0.3562 m/cycle`.

| Ring | Normal force F_N | Contact pressure | Wear per cycle | First-leak cycles |
|---|---:|---:|---:|---:|
| R1 (rear) | 261.0 N | 1.78 MPa | 1.90×10⁻⁶ mm | 42 142 |
| R2 (middle) | 375.1 N | 2.55 MPa | 2.73×10⁻⁶ mm | 29 323 |
| R3 (front) | 584.3 N | 3.98 MPa | 4.25×10⁻⁶ mm | **18 824** |

Sensitivity over `k_s = 1.2–5.0×10⁻⁶` and `h_crit = 50–100 µm`:

| Ring | First-leak range |
|---|---:|
| R1 | 15 803 – 131 694 |
| R2 | 10 996 – 91 635 |
| R3 | 7 059 – 58 826 |

> **Order caveat.** R1/R2 have limited contact coverage (4/20 and 12/20 pairs) in the
> axisymmetric model, so their pressure is under-predicted. *Which* ring leaks first is **not**
> settled by this model — it needs a fluid-path (FPP) check, which is included in the data set.

### 3.2 Disc-spring compensation

The disc springs are the only compliant element left once the packing wears: the gland sinks,
the springs relax, and the residual force drops. Adding gland displacement `δ_comp` re-compresses
the stack. For a required residual force, the available spring travel is:

| Required residual force | 50 N | 100 N | 150 N | 200 N | 230 N |
|---|---:|---:|---:|---:|---:|
| Max spring travel | 0.158 mm | 0.116 mm | 0.072 mm | 0.028 mm | 0.001 mm |

Hard stop at 0.20676 mm is **washer first yield** (9.20 kN on a single stack), **not** usable
spring travel — it must not be reported as compensation capacity.

### 3.3 What is still blocked

| Missing input | Why it matters |
|---|---|
| Measured `k_s` for this PTFE/steel pair | wear rate is an industry-range placeholder |
| Critical leak depth `h_crit` | first-leak criterion is 50–100 µm placeholder |
| Minimum sealing force `F_seal` | decides when compensation must stop |
| Wear-depth → axial-relaxation map | decides `δ_comp` magnitude |

Until these are calibrated, **total cycles to end-of-life is reported only as a conditional
range**, not as a service-life claim.

---

## 4. Repository layout

```
figures/   extracted result plots: lip pressure curves, contact pressure vs. radial
           displacement, disc-spring load/return curves, support variants, estimates
data/      CSV/JSON result tables and the Python post-processing used to build them:
             contact_12MPa_20261207/   contact solution at 12 MPa, with the
                                       missing-input checklist
             life_recursion_20261207/  Archard recursion, sensitivity and spring curves
             seal_support_12MPa_20261208/
             R3填料过载卸载失封复核_20261209/
input/     disc-spring sizing, material/wear-property notes, reference load curves
```

## 5. Reproducing the numbers

The recursion and sensitivity tables are pure Python (NumPy); no solver run is required.

```bash
cd data/life_recursion_20261207
python wear_life_v2fea_r4.py
```

CSV outputs (`v2fea_sensitivity_r4.csv`, `v2fea_spring_r4.csv`,
`v2fea_spring_examples_r4.csv`) are committed next to the script.

## 6. Notes on data provenance

Result files are grouped by analysis revision, with the revision date in the folder name. The
Markdown notes inside `data/` document the diagnosis behind each revision, including the runs
that failed and why. The CAD geometry and the commercial solver databases are **not** included:
they are large binary assets and belong to the machine builder.

---

## Gallery

**Disc-spring load / return curve** — 0.20 mm preload reads 232.6 N on the report curve
(230.24 N is the value used in the v2 force-chain model); once the residual force requirement
rises to 200 N the remaining elastic travel is only 0.028 mm.

![Disc-spring load and return curve](figures/gallery/disc_spring_curve.png)

**Lip pressure at 20 µm interference** — assembly state vs. working state.

![Lip pressure at 20 µm](figures/gallery/lip_pressure.png)

**Wear-rate sensitivity** — first-leak cycles against the assumed specific wear rate and
critical wear depth.

![Wear-rate sensitivity](figures/gallery/wear_sensitivity.png)

**Contact pressure distribution on the section** (illustrative post-processing of the
axisymmetric result).

![Contact pressure on the section](figures/gallery/section_contact_demo.png)

*Method: ANSYS MAPDL, axisymmetric contact + FPP; post-processing in Python.*

---

## Update 2026-12-18 — radial-pressure optimisation, 3D solid check, cycle-time wear

Three new studies were added on 2026-12-18, each in its own folder under `data/`.

### A. Radial-pressure optimisation — `data/径向压力优化_20261218/`

*Can a higher preload raise the radial contact pressure enough to extend the adjustment interval?*

- **Within the given disc-spring theoretical curve, no scheme reaches 25–40 MPa full-band average
  on all three lips.** The 25–40 MPa targets would need 24.85–41.84 kN total force — beyond the
  curve and outside the linear-elastic material range.
- Scored by the **R3 continuous axial contact band** (≥ 0.50 mm window, the minimum element
  pressure inside the window, then the best window): about **26 MPa** is the local-pressure
  candidate. At **10.2 kN** total force the band-guaranteed pressure is 26.26 MPa, the estimated
  initial R3 wear is 14.78 µm/day, the first adjustment is due after ≈ **24.5 h**, and after
  re-tightening to the curve end (+0.83 kN, ≈ 0.19 mm) the next trigger is at ≈ 31.8 h cumulative.
- **These intervals are not guaranteed**: a 0.75 mm band window or a local-wear estimate from the
  window pressure shortens them to ≈ 18.5 h; spring hysteresis is ignored.
- Mesh check group at the same force levels reads 24.66 / 29.59 / 34.55 / 39.52 MPa against the
  target 25–40 MPa (deviation 0.34–0.48 MPa).
- Contents: `分析说明.md` (full table of every load step: force, gland stroke, R1–R3 pressure,
  ≥22 MPa band width, force-balance residual), `四档压力对比.png`, `R3接触带.png`, the 10 200 N
  direct-recalculation set (`10200N_直接复算/`: MAPDL deck `trial.inp`, `charts.py`, contact
  CSVs, result atlas PDF, 3D view PDF) and the 26 MPa selection check (`26MPa_预紧力核对/`:
  `replay.py`, `筛选复算.csv`, selection PDF).

### B. 3D solid contact check at 10,200 N / 20 MPa — `data/三维实体复算_10200N_20261218/`

*Does the 2D axisymmetric 26.3 MPa represent the whole R3 ring?*

| Variant | What it is | Sector range (MPa) | Sector mean (MPa) | Sectors reaching 26.3 MPa | Full-band mean (MPa) |
|---|---|---:|---:|---:|---:|
| `split32` | 20 µm interference, 32 sectors, split | 9.45–29.18 | **23.97** | 8/32 | 20.53 |
| `nominal32` | nominal Ø22 bore | 7.65–22.06 | 18.59 | 0/32 | 17.04 |
| `solid32` | no split, contrast | — | — | — | 23.51 (same band) |
| `full36` | finer mesh, different seating path | — | — | — | 25.32 |

- **The local 2D value is an upper-bound view, not a ring average.** The weakest continuous
  ≥ 0.5 mm band is 9.57 MPa (split32) and 8.28 MPa (nominal32); the pressure varies strongly
  around the circumference.
- Element peak 44.64 MPa (split32) / 24.41 MPa (nominal32); contact penetration ≤ ~1.5 µm;
  axial reaction matches the applied load within ≈ 0.04 N.
- Model: solid 185 + CONTA174 / TARGE170, rebuilt from the seal-core STEP (143 BREPs, 27272
  nodes / 32704 elements), E = 700 MPa, ν = 0.42, µ = 0.18, 20 MPa inlet face pressure.
- **Static only** — no fluid coupling, creep or dynamic friction/wear, so it cannot judge
  through-leakage or life.
- Contents: `复核说明.md`, `三维实体结果.pdf`, `三维压力对照.csv`, `原带位置逐扇区.csv`, and per
  variant: stress / displacement / contact plots, `内唇单元数据.csv`, unfolded (展开) maps.

### C. Cycle-time wear recalculation — `data/工作循环6至8秒_磨损复算_20261218/`

- Takt 6 / 7 / 8 s per shot → 14 400 / 12 343 / 10 800 shots per day; slip **0.581534 m per shot**
  (200 rpm feed 1 s + 100 mm injection + 100 mm retracting at 200 rpm).
- Per-shot wear ≈ 0.0703656 × radial contact pressure (MPa) nm; at fixed 20 MPa that is
  15.2 / 17.4 / 20.3 µm per day for 8 / 7 / 6 s takt.
- The table covers 4.3–85 MPa; 35 MPa and above are linear extrapolations. `k_s = 1.21×10⁻⁷
  mm³/(N·m)` is still an assumed coefficient — **the coefficient and the counter-surface of this
  machine are not calibrated**.

### New inputs — `input/来源/碟簧联算资料_20261218/`

Disc-spring / structure coupled-calculation package of 2026-12-13: `01_碟簧与补紧换算.xlsx`,
`02_结构与行程联算说明.docx`, `03_碟簧理论曲线.csv` (force–travel curve used above),
`04_典型力值查数.csv`, `05_联算数据接口.csv`, `06_碟簧力与压缩量.png` and the JSON basis files.

> All three studies are **engineering estimates with stated assumptions** — no bench validation.
> The solver databases, CAD models and ZIP packages are not committed.

---

## Update 2026-12-19 — 3D first-leak estimate at 10,200 N (`data/20261219_三维首漏复算_Leak10/`)

*How many cycles until the **3D** seal leaks?* The alarm is the first time the cumulative outlet
mass over the most recent **1 000 complete cycles** reaches **10 mg**.

**Main case: ≈ 31 400 cycles, at an equivalent single-side radial wear of ≈ 29 µm on all three
rings.** At fixed thousand-cycle weighing the first over-limit batch is 31 001–32 000.

| Wear (µm) | Cumulative cycles | Fixed-state rate (mg / 1000 cycles) |
|---:|---:|---:|
| 0 | 0 | 0.410 |
| 14 | 13 792 | 0.0160 |
| 20 | 20 528 | 0.00251 |
| 28 | 30 201 | 6.610 |
| 30 | 32 790 | 19.145 |
| 40 | 47 301 | 204.29 |

- **Model** — the 360° seal sub-assembly is rebuilt from the STEP section: three cuts of 0.12 mm
  in the same direction, 20 µm initial interference, `SOLID185` + `CONTA174`, 32 circumferential
  sectors, linear elastic E = 700 MPa, ν = 0.42, µ = 0.18. Seating by displacement, then the gland
  force is held at **10 200 N** and the inlet is loaded with 20 MPa.
- **Leak path** — `ray.py` computes the gap between the deformed shaft surface and the lip surface
  in narrow angular strips; `paths.py` chains the three rings in series and counts only
  continuous paths; 1 024 strips are a post-processing refinement of the 32-sector structural
  mesh. Rheology of LSR 4370 at 40 °C from `phase_flow.py` / `leak_physics.py`; cycle transport
  from `cycle_leak.py`; the cut is integrated separately (`flow.py`, 8 s static).
- **Cycle** — rotation, injection and rotation-retraction 1 s each (100 mm axial, 200 rpm), then
  5 s at rest. Near the threshold the leakage is dominated by the retraction carrying silicone.
- **What moves the number** — 256 / 512 / 1 024 strips give ≈ 31 240 / 31 171 / 31 401 cycles;
  excluding strips whose narrowest gap is ≤ 0.1 µm or ≤ 0.5 µm gives ≈ 31 691 or 34 337 cycles
  (sensitivity, not a confidence interval). Whole-element STAT screening and GAP screening
  disagree at 40 µm (≈ 0 vs 248 mg / 1000 cycles), so local mixed contact matters.
  Doubling the wear coefficient halves the cycles to reach the same wear.

> Static/kinematic decoupling — no pressure penetration, gap change during axial motion, mixed
> bypass or roughness; measured wear coefficient and retraction carry-over are still missing.
> The analysis scripts are in the companion repository under `builders/leak_3d/`.

Contents: `首漏复算.md`, `summary.csv`, `leak_check.csv`, `gap_only.csv`, `rolling.csv`, `check.log`;
sub-study notes and their figures (`Comp/`, `Extended/`, `ForceTest/`, `Restore/`, `Reset957/`,
`R326/`, `Direct3/`); and `GF30/` — three selection PDFs, 21 sheets and `FabDigit.xlsx`
(30 % glass-filled variant check).

---

## Update 2026-12-19 (evening) — R08 initial-preload check and LCP-GF30 condition check

> **Correction first.** The latest check **withdraws the earlier 9,550 N leak-tight recommendation**
> and the 6.99 mm seat-height adjustment. The 20 MPa inlet boundary in the trial work above came
> from the **LSR 4370, 40 °C silicone** case; for the current **LCP-GF30 plastic machine** the
> pressure at the tail-seal inlet has **not** been established (the 245 MPa maximum injection
> pressure is not a seal-cavity pressure). Those results are therefore isolated from the plastic
> machine. Two new folders record the current state:

### A. `data/20261219_R08初始预紧力复核/` — what is the cold assembly preload?

Report: `04_结果与说明/A22_R08_初始预紧力.html` (self-contained). Main model: `02_.../refine.inp`.

- **Geometry**: four disc springs in series per group, four groups in parallel; free stack height
  8.80 mm. If the installed seat height is **7.40 mm**, each group is compressed 1.40 mm →
  **≈ 7,595 N total** by the 180006 force–stroke curve (≈ 1,899 N per group). This is a nominal
  cold spring force — not a measured value and not a leak-tight criterion.
- **FE check**: axisymmetric `PLANE182` + `TARGE169/CONTA172` + `COMBIN39` spring, filler
  E = 700 MPa, ν = 0.42, BISO 10.683 / 235.12 MPa, 13Cr shaft 215 GPa, µ = 0.18, no injection
  pressure. If the **total tightening** is only 1.40 mm, part of it is consumed by packing
  compression and the refined model reaches **6,539 N**; the seat-near-target case (1.63153 mm)
  gives **7,598 N**.
- Mesh: `joint` 993 elements → `refine` 3,385 elements; total reaction changes only ~0.05 %
  (6,535.6 → 6,538.9 N at step 2; 7,594.9 → 7,598.2 N at step 3), local contact pressure is more
  sensitive (R1 minimum 2.21 → 0.50 MPa; R3 peak 20.39 → 23.71 MPa). Peak equivalent plastic
  strain ≈ 2.48 %.
- Still open: bolt stretch, gland compliance, assembly tolerance, open-slit load path, thermal
  strain, wear and PTFE creep. No leak-tightness or life is claimed.

### B. `data/20261219_LCP-GF30工况核对/` — which boundary is valid for this machine?

Report: `A22_LCP-GF30_工况核对.html` (plus `A22_几何复核.html`,
`01_结构问题定位/A22_R08_结构问题详解.html` and its supporting scripts).

- **Confirmed data only**: 100 T / Φ22 / 500 mm/s, maximum injection pressure 245 MPa, screw
  0–300 rpm (equipment limits); production LCP-GF30 at 6–8 s per shot, 24 h → ≈ 3.37 million
  shots per year. These are **not** the tail-seal pressure history.
- **Isolated**: the 20 MPa boundary, the 40 °C viscosity data, the leak criterion and the wear
  coefficient of the LSR 4370 work cannot be transferred directly.
- **Next measurements needed**: the flow path from barrel feed / screw to R1 (melt, solid
  particles, gas or lubricant), simultaneous pressures at the R1 front and at the discharge,
  temperature near the packing, and shaft position/speed across plasticising, injection, holding
  and retraction.
- **Geometry findings from the STEP check**: shaft shoulder vs gland cone ≈ 12.70 mm apart; the
  three ring cuts all face +X with nominal width 0.12 mm (bypass path worth checking); follower
  vs ring axial gap 0.05 mm; spring flattening 1.40 mm vs guide-sleeve end faces 1.70 mm — a
  0.30 mm margin, not usable compensation travel. A reference shaft in the old STEP conflicts
  radially with the barrel (reference geometry, not proof of the real shaft).
- The withdrawn FPP (9,550 N) and opening-slit data are **not** included here.

Both folders were sanitised: machine-model tags and the vendor name were replaced by generic
words (see the pattern used for the rest of this repository).

---

## Update 2026-12-23 — M11 machine feasibility, clamping / injection-speed check, XV 100 T review

Three studies produced on 2026-12-20/21 are added under `data/`.

### A. `data/20261220_M11整机可行性/` — M11 R57S6 injection-unit & preload feasibility

Report: `M11_R57S6_射出与预紧可行性.html` (also `03_.../M11_3D.html`,
`M11_干涉定位与修改说明.html`, `04_.../M11_位置.html`, `07_.../M11_纵剖定位.html`).

- **Geometry conflicts of the reference shaft.** Screw flight radius 11.50 mm vs barrel bore
  11.00 mm → local radial overlap **0.50 mm** (solid intersection 1 213 mm³). The shaft shoulder
  starts entering the gland small bore at about **12.7 mm** forward travel (12.8 mm gives
  17.8 mm³ overlap). The saved assembly position may already be near the injection end, so
  12.7 mm cannot be read as the total stroke. A working shaft has to be re-checked against
  thermal expansion, eccentricity, tolerance and back-flow.
- **Disc-spring preload cannot be fixed from the drawing alone.** Four groups, each four discs,
  OD 18 / ID 10 / thickness 0.60 mm, stack height 4.00 mm. With an assumed free height of
  1.05 / 1.10 / 1.15 / 1.20 mm the four groups give 250.0 / 506.5 / 769.1 / 1 037.7 N.
  Only a measured load–deflection curve can pin the initial force.
- Also: the 38 cm³ theoretical shot volume ≈ 100 mm displacement (stroke-evidence check); the
  full-assembly STEP was reviewed (1 149 parts, 1 919 instances) — a 3D annotation report
  marks the interference locations and a proposed change.
- Contents: 73 files (12.6 MB) — HTML reports, section / interference PNGs, ANSYS input decks
  and result images, SolidWorks-related scripts. CAD, solver databases and the 245 MB zip are
  not included.

### B. `data/20261221_M11锁模与射速校核/` — 980 kN clamping & 500 mm/s electric injection

Report: `M11_980kN与500射速校核.html`.

| Part / loading window | Peak equivalent stress (MPa) | Note |
|---|---:|---|
| Upper plate, 455 mm | 110.9 | centred square load |
| Upper plate, 250 mm | 130.9 | assumed smaller contact |
| Lower plate, 100×75 pad | 69.5 | 4 support pads |
| Turntable, 455 mm | 134.8 | centred load |
| Turntable, 250 mm | **441.9** (tet: 434.2) | **highest risk** — small contact patch |

- **980 kN** rated clamping force; the smaller (250 mm) loading window concentrates load between
  the four pads — assumed case, not evidence the part has yielded.
- **500 mm/s electric injection**: the 150 / 245 MPa figures are assumed load and spec maximum,
  not a mould-flow prediction; servo torque at speed, screw speed limit and acceleration must be
  verified before a full-load / full-speed acceptance.
- Contents: report, 37 result images, small result CSVs, 22 geometry / check scripts.
  Solver databases (`.db/.rst`), STEP parts and the withdrawn earlier version are not included.

### C. `data/20261220_XV射台与模板校核/` — 100 T platen & injection-unit preliminary check

Report: `XV_100T_ANSYS.html`; tables `velocity.csv`, `plate.csv`.

- **980 kN centred**: hole-edge max principal tension 97.8 MPa, compression magnitude 122.9 MPa,
  Mises 114.1 MPa. **1176 kN (1.2× assumed load)**: 117.4 / 147.5 / 137.0 MPa.
  Offset + eccentric load cases are also tabulated.
- **500 mm/s** dynamic response calculated under stated assumptions; mesh convergence at
  980 kN centred: max |Uz| = 0.2875 / 0.2879 / 0.2883 mm for 26 / 17 / 12 mm meshes,
  Mises peak 114.1 / 112.7 / 114.1 MPa.
- Still open: real material grade / strength, mould support footprint, servo capability, melt
  load, boundary conditions — no strength or speed sign-off is claimed.
- Contents: HTML report, 3 figures (`compression.png`, `tension.png`, `preview.png`), CSVs,
  scripts and the small `.inp` decks for m1 / m2 / m3 / speed.

> The three studies are **engineering reviews with stated assumptions** — no bench validation.
> Local absolute paths were replaced by `<study-dir>` / `<input-dir>` / `<study-root>`, and the
> full assembly file name by `M11_seal_assembly.SLDASM`; machine / part codes (M11, R57S6, XV)
> are kept because the reports refer to them throughout.
