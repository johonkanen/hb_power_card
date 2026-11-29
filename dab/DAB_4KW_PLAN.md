# DAB ≥ 4 kW with the series inductance built into the toroid: plan for a fresh agent

Written 2026-11-26 by the planning session for the AC PSU. You start with no context: everything you need is here
or in the files this plan names. Work in this repo (`~/dev/hb_power_card`, private, `johonkanen/hb_power_card`) on a
new branch `dab-4kw` cut from `main`. Results go into `dab/`.

## 1. Goal

Design the DAB transformer and its operating point for **at least 4 kW** continuous, with the DAB's series
inductance coming from the transformer's own leakage (sector-wound toroid, no separate inductor), switching
frequency anywhere in **60–250 kHz**. Use OpenMagnetics (PyOpenMagnetics) for the magnetics. Deliver a design the
user can wind by hand, with predicted Lm, leakage, losses, temperature, ZVS range and the consequences for the
existing DAB power cards.

**Power target corrected (user 2026-11-27): about 2 kW continuous, peaks of at least 4 kW for 1 s.** Thermal sizing
(losses, temperatures) is done at 2 kW; the series inductance must still reach 4 kW with control margin at the
low-voltage corner, and the cards must carry the 4 kW current for 1 s. Wire of the built unit: litz 300 × 0.1 mm;
0.07 mm or 0.04 mm strand litz is also available (user).

## 2. The system (fixed unless §7 says otherwise)

- **Converter:** half bridge on each side, each with split capacitors; one transformer end on the switch node (SW),
  the other on the capacitor midpoint (MID). So each winding sees a square wave of ±V_bus/2.
  - Primary bus DC+: 400 V nominal, **450 V maximum** (user rule).
  - Secondary bus ISODC+: up to about **410 V** (feeds a 230 V AC inverter).
  - So about ±200 V on each winding, turns ratio near 1:1. Check the exact nominal values before choosing a ratio.
- **Power stage = the DAB population of the half-bridge card** (this repo: `CARD_REV1_PLAN.md` §10, `STATUS.md`,
  `kicad/hb_card.kicad_pcb`, BOM `fab/bom_dab.csv`):
  - 2 × Infineon IMLT65R020M2H (TOLT, 20 mΩ typ, 33 mΩ at 175 °C; Q_G 57 nC; Q_oss 108 nC and E_oss 14.7 µJ at
    400 V), datasheet in `reference/datasheets/`.
  - Gate drive Si8271 at +18 / −3 V, R_on 10 Ω, R_off 10 Ω (from the loop simulation, `sim/results.txt`).
  - Split capacitors: footprints for 4 + 4, fitted **3 + 3 × TDK C5750X6S2W225K250KA** (2.2 µF, 450 V, X6S, 2220;
    about 0.7 µF each left at 225 V bias, unverified). Plus 6 × 100 nF 630 V 1210 at the half bridge.
  - The card was sized for **15–20 A RMS** transformer current. 4 kW needs more (§4), so the card's limits are part
    of the answer, not an afterthought.
- **The transformer of the built unit** (user 2026-11-26): **two stacked Metglas MICROLITE MP7109MDGC** toroids,
  about **20 turns**, wound so that the leakage is the DAB's series inductance. It stands upright against the ISO
  heatsink wall behind an insulating sheet, leads running over the board to the cards' SW / MID terminals.
  Photos: `reference/photos/built_unit_top_view_2026-11-26.jpg` (right wall, white insulated wire) and
  `reference/photos/built_unit_inductor_iso_wall_2026-11-24.jpg`.
- **Insulation:** the transformer is the primary ↔ ISO barrier. Project rule: IEC 61010-1, 5.0 mm between P and I,
  2.5 mm to PE (the heatsink and lid are PE). The built unit uses insulated wire on the windings. Keep at least that.
- **Space:** it must fit where it stands now (lid 70 mm above the baseboard, beside the ISO heatsink wall).

## 3. The core we have: 2 × MP7109MDGC

**Core size is fixed, the material is not (user 2026-11-26, replaces "MP7109 pair only" of the same day).**
- The stacked MP7109 pair is about as big as fits beside the ISO wall: keep its envelope (two stacked toroids of
  about 57 mm OD, 35–37 mm ID, 14–15.5 mm high each; nothing bigger). The MP7109 pair in hand is the baseline and
  the first choice.
- Another material in the same size is allowed, **on one condition: the permeability must stay low enough that the
  magnetising current alone soft-switches the bridges at light load.** That is why a distributed-gap powder core is
  used at all (a toroid cannot be gapped, so ferrite and nanocrystalline toroids at µ 2000+ are out unless the
  user agrees otherwise).
- Candidates: the MICROLITE µ 245 in hand; same-size distributed-gap powder toroids in MKF's database (Kool Mµ /
  Kool Mµ Hƒ, MPP, High Flux, XFlux, Edge and similar, µ 26–125 or up to about 300).

**The permeability limit from light-load ZVS** (planning-session estimate; refine it in step 3). At light load the
phase shift is near zero, so the switching current is about the peak magnetising current V/(4·f·Lm). It must move
the charge of both switches of a node, 2 × Q_oss = 216 nC at 400 V (IMLT65R020M2H), within the dead time, plus the
winding and lead capacitance (not included here):

| Dead time | Current needed | Lm max at 60 kHz | 100 kHz | 150 kHz | 250 kHz |
|---|---|---|---|---|---|
| 100 ns | 2.2 A | 386 µH | 231 µH | 154 µH | 93 µH |
| 150 ns | 1.4 A | 579 µH | 347 µH | 231 µH | 139 µH |
| 200 ns | 1.1 A | 772 µH | 463 µH | 309 µH | 185 µH |

On this core size, Lm = µ · µ0 · N² · A_c / l_m, so at 150 ns the permeability limit is about µ ≤ 327 at 20 turns and
150 kHz, µ ≤ 196 at 20 turns and 250 kHz, µ ≤ 227 at 24 turns and 150 kHz. **µ 245 sits right at the limit at the
high end of the frequency range;** lower-µ powders give more ZVS margin and cost conduction loss. Check both bridges
with the full inductance matrix (T model): the magnetising current helps the two bridges unequally when the leakage
is split between the windings.

From `reference/datasheets/metglas_microlite_toroids_bulletin.pdf` (page 5 table, page 2 bias curves, page 3 loss):

| | One core | Two stacked |
|---|---|---|
| OD max / ID min / height max | 57.21 / 37.44 / 15.32 mm | height about 31 mm |
| Path length l_m | 14.64 cm | same |
| A_c | 1.03 cm² | 2.06 cm² |
| Volume | 15.13 cm³ | 30.3 cm³ |
| Window W_a | 11.01 cm² (inner circumference about 118 mm) | same |
| A_L | 217.4 nH/N² (µ 245, distributed gap) | about 435 nH/N² |
| Material | Metglas 2605SA1 powder, B_sat 1.56 T, continuous service 150 °C, Curie 399 °C | |
| Loss (bulletin, µ 245) | P [W/kg] = 275 · f_kHz · B^2.6 + 0.114 · f_kHz² · B² (B in T) | |
| Inductance vs temperature | about +24 % at 140 °C vs 25 °C (page 4) | |

Mass is not in the bulletin; 7.18 g/cm³ is the ribbon density, so 217 g for the pair is an upper bound.

**Planning-session arithmetic** (±200 V square on the primary, both cores, 7.18 g/cm³; estimates):

| N | Lm | B_pk / core loss at 60 kHz | 100 kHz | 150 kHz | 250 kHz |
|---|---|---|---|---|---|
| 12 | 63 µH | 0.34 T / 222 W | 0.20 T / 104 W | 0.14 T / 59 W | 0.08 T / 32 W |
| 16 | 111 µH | 0.25 T / 106 W | 0.15 T / 50 W | 0.10 T / 29 W | 0.06 T / 16 W |
| 20 | 174 µH | 0.20 T / 60 W | 0.12 T / 29 W | 0.08 T / 17 W | 0.05 T / 9 W |
| 24 | 250 µH | 0.17 T / 38 W | 0.10 T / 18 W | 0.07 T / 11 W | 0.04 T / 6 W |
| 28 | 341 µH | 0.14 T / 25 W | 0.09 T / 12 W | 0.06 T / 7 W | 0.04 T / 4 W |

Readings to verify, not to trust:
- **This core wants high frequency.** Loss falls with f at fixed N because B ∝ 1/f and the loss goes as f·B^2.6.
- **The built unit does not fit the 60 kHz row.** 20 turns at 60 kHz would dissipate about 60 W in the core. Either
  the unit runs at a higher frequency, at fewer volts per turn, or with more turns than "about 20". Settle this
  first (§6, step 0) — it is also the only real calibration you will have.
- µ 245 gives a low Lm (100–350 µH): large magnetising current. That helps ZVS at light load and costs conduction
  loss. Model it.

## 4. Electrical targets

For two square waves V1, V2′ with phase shift φ (single phase shift), P = V1·V2′·φ(π−φ) / (2π²·f·L), and
P_max = V1·V2′ / (8·f·L) at φ = 90°. With V1 = V2′ = 200 V and P = 4 kW:

| φ at 4 kW | 60 kHz | 100 kHz | 150 kHz | 250 kHz |
|---|---|---|---|---|
| 25° | 10.0 µH | 6.0 µH | 4.0 µH | 2.4 µH |
| 35° | 13.1 µH | 7.8 µH | 5.2 µH | 3.1 µH |
| 45° | 15.6 µH | 9.4 µH | 6.2 µH | 3.8 µH |

Leave margin: rated power at φ ≤ 35–40° so that low bus voltage and load steps still have control range.

- **Transformer current at 4 kW is about 20–25 A RMS** with 200 V windings, above the card's 15–20 A. Compute it
  exactly from the piecewise-linear waveform including Lm and the split-capacitor ripple, then check per card:
  switch conduction (I/√2 per switch, 33 mΩ hot), turn-off loss at the real turn-off current (if not ZVS), the
  split capacitors (RMS per part against TDK's heating data; the 4th footprint per half is available), the M3
  terminals and wire.
- **Leakage is small at high f** (2–4 µH at 250 kHz). Wire and terminal inductance of the leads to the cards
  (estimate 0.5–1 µH for the four leads) is part of the series L and becomes a large share at 250 kHz.

## 5. Tools and what is already known about them

- **PyOpenMagnetics 1.7.41** is installed (`python3 -c "import PyOpenMagnetics"`).
- **A working DAB flow on an EC core** exists in another project: `~/dev/tube_psu_kicad/simulation/dab/`
  (`DAB_TRANSFORMER.md`, `DAB_SIMULATION.md`, `om_dab.py`, `run_dab.py`, `dab_wave.py`, `dab_spice.py`,
  `fd_leakage.py`). Reuse its pieces: hand-placed turns, inductance matrix → Lsc, exact piecewise-linear DAB
  waveform with split caps, iGSE core loss, Dowell / Ferreira litz loss, an independent finite-difference leakage
  check, the ZVS / dead-time check. Read `DAB_TRANSFORMER.md` §1–4 first. Do not edit that project.
- **Toroids in MKF** (`dab/tools/mkf_toroid_probe.py`, planning session 2026-11-26):
  - Winding a toroid works with a bobbin from `P.create_basic_bobbin(core, False)`, not with `"Dummy"`.
  - `sectionsOrientation` "contiguous" and "overlapping" gave identical results: both windings spread over 360°,
    Lsc ≈ 1.3 µH for 20:20. **MKF did not produce sector windings this way, so its leakage for a sector-wound
    toroid is unproven.**
  - MKF has no MP7109 shape (nearest T 57/35/14, T 58/35/15) and no MICROLITE material ("Amorphous" there is
    Magnetics' µ 4000 cut-core alloy). Define a custom toroid shape (57.21 / 37.44 / 15.32, two stacks) and a
    custom material (µ 245 with the bulletin's DC-bias curve, the loss formula above as Steinmetz + eddy terms).
- **Sector-winding leakage, independent of MKF:** de León, Purushothaman, Qaseer, "Leakage Inductance Design of
  Toroidal Transformers by Sector Winding", IEEE TPEL 2014 (analytic formula for target leakage from the unwound
  sector angle) — [PDF](https://research.engineering.nyu.edu/power/sites/engineering.nyu.edu.power/files/uploads/Leakage%20Inductance%20Design%20of%20Toroidal%20Transformers%20by%20Sector%20Winding.pdf).
  Related: a sector-wound toroidal HFT tested in a 3 kW 600/300 V DAB (Engineering Proceedings 2023,
  [MDPI](https://www.mdpi.com/2673-4591/45/1/11/html)) and leakage integration by coil arrangement for DAB
  ([Sci. Rep. 2025](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12518606/)).
- **Capacitor models:** TDK publishes DC-bias SPICE models (LTspice / PSpice / HSPICE) per series, the C5750 series
  included, at `https://product.tdk.com/en/technicalsupport/tvcl/general/mlcc.html`, and an equivalent-circuit PDF
  `.../tvcl/pdf/capacitor_mlcc_com_midvoltage_c5750_ecm.pdf`. **TDK answers automated requests with HTTP 403**, as
  Infineon does for the IMLT65R020M2H SPICE model: ask the user to download both by hand into
  `reference/models/`. Until then, model the split capacitors with the datasheet DC-bias curve (C at 225 V) plus
  ESR / ESL estimates, and say so.

## 6. Steps

0. **Calibrate on the built transformer (user measurements; ask for them at the start, work on 1–3 meanwhile).**
   Turns of each winding and the angle each occupies; Lm (one winding, other open) and Lsc (other shorted) at
   100 kHz with an LCR meter; DC resistance; the switching frequency and bus voltages the firmware uses; the
   transformer temperature after a run at a known power. Then compute the same quantities with your model of it.
   The ratio is your correction factor for leakage and core loss.
1. **Model the core** in MKF as custom shape + material; check A_L and Lm against the bulletin (435 nH/N²) and the
   loss formula against the bulletin chart.
2. **Make sector-wound leakage work** and prove it two ways:
   - get MKF to place each winding on its own arc (custom section / turn placement with angles, as the EC flow
     places turns by hand), or, if MKF cannot, compute leakage outside MKF;
   - an independent method: the de León formula plus a 2-D field estimate of your own (a finite-difference or
     FEM solve of the toroid's plane, like `fd_leakage.py`);
   - agree within about 20 % with each other and with step 0, or explain the gap.
3. **Design sweep** over f (60, 80, 100, 125, 150, 200, 250 kHz) × turns × sector split (primary / secondary arc
   angles, unwound gap) × wire (litz strand size for the frequency; insulated wire for the barrier) on the MP7109
   pair. Per point: Lsc incl. lead inductance, Lm, φ and currents at 4 kW (and at 1 kW and 0.4 kW), B_pk, core loss,
   copper loss (AC, litz), temperature rise, window fill, ZVS at light load with the cards' Q_oss and a realistic
   dead time.
4. **Card check** for the chosen points: switch conduction and turn-off loss, split-capacitor RMS and temperature
   (3 vs 4 per half), midpoint ripple, gate-drive power at the chosen f (57 nC × 21 V × f per switch; the card's
   gate supply was sized for about 0.14 W per switch), FPGA phase resolution at that f.
5. **Material comparison in the same size (§3):** the MP7109 pair first. Then up to four same-size powder toroids
   from MKF's database that meet the ZVS permeability limit, same method and same sector layout rules. For each:
   the best frequency and turns, losses and temperature at 4 kW, ZVS down to which load, availability. If none reaches
   4 kW within about 80 °C rise, report the highest continuous power and what limits it. Recommend one; the user
   decides.
6. **SPICE check of the recommended point** with the card stage (switches, the measured / estimated loop
   inductances from `sim/`, the split caps with the TDK model if available, the transformer as coupled inductors
   with Lm, leakage and winding resistance): steady-state waveforms at 4 kW, turn-off currents, ZVS margin, cap
   ripple.
7. **Report** `dab/DAB_4KW.md`: recommended f, turns and sector layout as winding instructions (angles, layers,
   wire, insulation, tape), predicted Lm / Lsc / losses / temperatures with uncertainties, what changes on the cards
   (4th capacitor, dead time, gate supply), the user's measurements still needed, and a bench procedure to tune the
   leakage (unwound sector angle) on the first sample. MAS JSON of the design in `dab/mas/`.

## 7. Rules

- Ask the user before: changing the topology (e.g. full bridges), changing the card's power parts, going outside
  60–250 kHz, a core bigger than the MP7109 pair, or a material whose permeability fails the ZVS limit of §3.

## 8. Where to continue (state at the end of 2026-11-26; progress since then: `dab/DAB_4KW_NOTES.md`; result: `dab/DAB_4KW.md`)

- This plan is written; **nothing of it has been started.** Branch `dab-4kw` does not exist yet.
- Needed from the user before step 0 can finish: the measurements of the built transformer (§6 step 0), and the
  hand download of the TDK C5750 DC-bias model into `reference/models/`.
- **The Infineon model is already here** (user download, branch `card-rev1`): `reference/infineon_spice/` (CoolSiC G2
  650 V library v1380 with IMLT65R020M2H_L1 / _L3), converted for ngspice by `sim/pspice2ngspice.py` and checked by
  `sim/check_model.py`. Merge `card-rev1` into `dab-4kw` to use it.
- Steps 1–3 can start without them.
- Every number is labelled as datasheet, measured, MKF, independent model or estimate.
- The machine is short of memory: one heavy job at a time (`free -g` ≥ 6 GB before a large sweep; share the lock
  `flock ~/.cache/ac_psu_heavy.lock` with the AC PSU routing work). Helpers, if any, run on Opus.
- Commit per step on `dab-4kw` and push it (plain push, never force, never to `main`); the user merges.
- Do not edit `~/dev/tube_psu_kicad` or `~/dev/ac_psu_kicad*`; copy what you reuse and say where it came from.
