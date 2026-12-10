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
