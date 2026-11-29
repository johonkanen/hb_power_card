# DAB 4 kW: working notes (branch `dab-4kw`)

Running log of the work on `DAB_4KW_PLAN.md`. Labels: **[DS]** datasheet, **[user]** user statement,
**[MKF]** OpenMagnetics, **[FD]** own 3-D field model, **[dL]** de León et al. 2014, **[est]** estimate.

## 2026-11-27: started (steps 1, 2 done in first form; step 3 begun)

### Built unit, user information (step 0 partial)
- Runs at **140 kHz** [user]. Leakage believed **about 10 µH** [user, not measured: transformer is assembled].
- Winding: **4 P + 4 S sectors alternating**, wound symmetrically around the core [user]. About 20 turns per winding
  (plan §2), so 5 turns per sector [est].
- Not known yet: wire OD and type, unwound gap between sectors, how the 10 µH was obtained, firmware phase shift at a
  known power, dead time.

### Step 1: core model (`tools/mp7109.py`, `tools/mkf_mp7109.py`)
- Pair: AL 434.8 nH/N² [DS] → Lm = 174 µH at 20 T, 250 µH at 24 T (25 °C; +12 % at 100 °C, bulletin p. 4; an earlier "+16 %" here was a typo, the code always used +12 %).
- MKF custom shape (bare core 56.4 / 38.2 / 14.5 mm, 0.4 mm epoxy coat assumed [est]) + custom material
  "MICROLITE 245" (µ 192.6 on the bare rectangle, fitted to AL; Steinmetz fits per band from the bulletin formula):
  **MKF Lm 173.9 µH at 20 T = AL 434.8 nH/N²** (exact match by construction of µ; checks shape and stacking).
- MKF's geometric Ae is 2.64 cm² against Ac 2.06 cm² [DS]: the datasheet Ac includes the ribbon stacking factor.
  B is computed with the datasheet Ac (conservative).
- Core loss: bulletin formula, square-wave form: hysteresis term unchanged (f¹: energy per cycle), eddy term × 8/π².
  Mass 217 g (Vol × 7.18, upper bound [est]). 20 T, ±200 V: **140 kHz 0.087 T 17.4 W**, 200 kHz 11.1 W, 250 kHz 8.7 W;
  24 T 140 kHz 11.1 W. MKF's own core-loss call needs a full MAS; not used.

### Step 2: sector-winding leakage (`tools/toroid_fd3d.py`, `tools/built_unit.py`)
MKF cannot sector a toroid winding (plan §5). Own 3-D model: T-Ω finite volume on an (r, θ, z) grid, θ periodic over
one P+S pair, midplane mirror, windings as current sheets at the wire centre line (single layer), core µ 192.6.
- Validation: air toroid vs closed form **−0.01 %**; cored pair, uniform winding: **AL 434.8 nH/N²** (datasheet).
- Grid convergence: 60 k / 113 k / 294 k cells → 5.77 / 5.78 / 5.79 µH.
- **Independent check, 2 sectors (1 P + 1 S, 20:20, 164° each, 196° unwound):** FD Ls 39.4 µH, de León eq. (9)
  40.0 µH [dL] (−1.5 %). dL's fit is for 2-sector windings, N = 400, cores of 4–13 in OD; ours is extrapolated in
  size but agrees. dL has no formula for interleaved (4 P + 4 S) sectors: there only the FD applies.
  Paper saved in `reference/papers/deleon_2014_sector_winding_leakage.pdf`.

Built unit geometry, 20:20, 4 P + 4 S, Lsc [FD] (primary referred, secondary shorted; Ls = series L of the T model):

| Wire OD | Gap between sectors | Lsc µH | Lm (L11) µH | k |
|---|---|---|---|---|
| 2.5 mm | 4° (touching turns at ID) | **5.79** | 175.9 | 0.983 |
| 2.0 mm | 12.7° (touching at ID) | 7.76 | 176.5 | 0.978 |
| 3.0 mm | 0° | 4.84 | 175.7 | 0.986 |
| 3.5 mm | 0° | 4.74 | 175.8 | 0.986 |
| 2.5 mm | 10° | 7.02 | 176.3 | 0.980 |
| 2.5 mm | 20° | 9.21 | 177.1 | 0.974 |

Sensitivity: core µ_r 20 (radial) or µ_r = µ_z = 20 (anisotropic ribbon core): −0.7 / −1.0 %; µ 260 instead of 193:
+0.3 %. **Leakage is set by geometry (sector count, unwound gap, winding build), not by the core material.**
Sector count at 2.5 mm wire, 20:20: 1 pair 37.3 µH, 2 pairs 14.5 µH, 4 pairs 5.8 µH.

So the user's 10 µH fits a 4 + 4 winding with about 20° of unwound gap between sectors, or about 6 µH of
transformer plus about 4 µH of leads and terminals (to be checked).

### Step 3 begun: operating points at 140 kHz (`tools/dab_point.py`, dab_wave copied from the tube PSU)
Lm 174 µH, split caps 4.2 µF per side for AC (3 + 3 × 0.7 µF at bias [est]), dead time ignored:

| Ls total | Pmax (90°) 400/400 V | φ at 4 kW 400/400 | I_rms at 4 kW | φ at 4 kW 400/360 | I_rms |
|---|---|---|---|---|---|
| 5.0 µH | 7.1 kW | 26° | 22.3 A | 30° | 24.5 A |
| 5.8 µH | 6.2 kW | 32° | 23.0 A | 37° | 25.1 A |
| 7.0 µH | 5.1 kW | 43° | 24.2 A | 50° | 26.8 A |
| 8.0 µH | 4.5 kW | 54° | 25.7 A | 66° | 29.3 A |
| 10 µH | **3.6 kW** | not reachable | | not reachable | |

- **At 140 kHz, 4 kW needs Ls ≤ about 6.5 µH including leads**; 10 µH cannot reach 4 kW at any phase shift.
- Light load 400/400 V: the magnetising current (2.05 A peak at 20 T, 140 kHz) gives −2.9 A at both edges (ZVS).
  With 450/400 V the secondary edge turns positive (+5…+7 A, hard switching) below about 1 kW: the usual
  voltage-mismatch light-load problem, independent of the transformer.
- Transformer current at 4 kW **22–25 A RMS**, above the card's 15–20 A: step 4 must check the cards.

## Next
- Lead / terminal inductance estimate; copper loss (litz vs the present wire) and window fill at 22–25 A.
- Sweep f × N × sectors × gap × wire (step 3), card check (step 4), material comparison (step 5).

## 2026-11-27 (later): power target, litz, sweep (step 3)

User: **2 kW continuous, ≥ 4 kW peaks for 1 s**; built-unit wire **litz 300 × 0.1**; 0.07 and 0.04 mm strand litz
available. The 1 s peak is short against the magnetics' thermal time constant (minutes), so losses are sized at 2 kW
and the 4 kW peak only sets the inductance (control range) and the card current.

Tools: `tools/winding_loss.py` (FD field at the conductors per ampere-turn for P and S alone, litz loss: DC +
strand proximity from external and bundle self-field, per current harmonic), `tools/sweep.py` (f × N × sector pairs ×
gap × litz). Results: `out/sweep.jsonl.gz` (4347 points), FD cache `out/fd_cache.json`.

Sweep assumptions [est]: jacketed litz OD 3.4 mm for all three litz (turn length 91 mm), leads 0.7 m per winding and
0.5 µH total, copper at 100 °C, Lm at 100 °C (+12 %), core loss bulletin formula at 25 °C (no hot data), dead time
150 ns (ZVS needs |i_edge| > 2 Qoss / t_dead = 1.44 A, winding capacitance not included), temperature rise McLyman
over 162 cm² (free air; inside the box with the insulating sheet it will be worse). Feasible = 4 kW at ≤ 60° in the
400 V / 360 V corner, ZVS at 200 W 400 / 400 V, ≤ 3 layers at the ID.

Leakage per N² [FD, 3.4 mm wire] (nH/N²), gap = unwound angle between neighbouring sectors:

| pairs | gap 2° | 5° | 10° | 20° |
|---|---|---|---|---|
| 2 | 32.3 | 34.3 | 37.6 | 44.1 |
| 3 | 18.9 | 20.6 | 23.4 | 29.1 |
| 4 | 13.0 | 14.5 | 17.1 | 22.5 |
| 5 | 9.9 | 11.2 | 13.6 | 18.8 |
| 6 | 7.9 | 9.1 | 11.5 | 16.7 |
| 8 | 5.6 | 6.7 | 8.9 | — |

Selected points (Ls incl. 0.5 µH leads; φ at 4 kW for 400/400 and 400/360 V; losses at 2 kW 400/400 V):

| f kHz | N | sectors | gap ° | litz | Ls µH | Lm µH hot | φ 4 kW | I 4 kW A | I 2 kW A | core W | Cu DC W | Cu prox W | total W | ΔT K | ll edge A |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 140 | 20 | 4+4 | 2 | 300x0.1 | 5.7 | 195 | 32 / 36 | 25.0 | 10.6 | 17.4 | 5.8 | 9.4 | 32.7 | 83 | -1.83 |
| 140 | 20 | 4+4 | 2 | 1875x0.04 | 5.7 | 195 | 32 / 36 | 25.0 | 10.6 | 17.4 | 5.8 | 1.5 | 24.8 | 66 | -1.83 |
| 140 | 20 | 4+4 | 20 | 300x0.1 | 9.5 | 195 | no 4 kW | | 11.3 | 17.4 | 6.5 | 9.9 | 33.8 | 86 | -1.86 |
| 140 | 24 | 5+5 | 2 | 600x0.071 | 6.2 | 281 | 35 / 41 | 25.4 | 10.7 | 11.1 | 6.7 | 5.9 | 23.6 | 63 | -1.56 |
| 140 | 24 | 5+5 | 2 | 1875x0.04 | 6.2 | 281 | 35 / 41 | 25.4 | 10.7 | 11.1 | 6.7 | 1.8 | 19.6 | 54 | -1.56 |
| 140 | 26 | 6+6 | 2 | 300x0.1 | 5.8 | 330 | 32 / 37 | 25.0 | 10.6 | 9.1 | 7.1 | 12.9 | 29.0 | 75 | -1.46 |
| 140 | 26 | 6+6 | 2 | 600x0.071 | 5.8 | 330 | 32 / 37 | 25.0 | 10.6 | 9.1 | 7.0 | 6.5 | 22.6 | 61 | -1.46 |
| 140 | 26 | 6+6 | 2 | 1875x0.04 | 5.8 | 330 | 32 / 37 | 25.0 | 10.6 | 9.1 | 7.1 | 2.1 | 18.2 | 51 | -1.46 |
| 120 | 28 | 6+6 | 2 | 1875x0.04 | 6.7 | 382 | 31 / 35 | 24.8 | 10.6 | 9.2 | 7.4 | 1.8 | 18.5 | 52 | -1.45 |
| 200 | 22 | 6+6 | 2 | 1875x0.04 | 4.3 | 236 | 37 / 42 | 25.6 | 10.7 | 8.8 | 6.3 | 2.7 | 17.8 | 50 | -1.48 |

Readings:
- **Light-load ZVS (magnetising current) caps the turns** at each frequency (the best points sit at the 1.44 A edge
  limit): N ≈ 28 at 100–120 kHz, 26 at 140, 24 at 160, 22 at 200, 20 at 250 kHz. More turns would cut core loss
  further but lose ZVS at light load. The dead time and the winding capacitance decide where this limit really is.
- **More turns need more sectors** to keep Ls ≈ 5–7 µH (leakage ∝ N²): 26 T → 6 + 6 sectors.
- **The litz strand matters as much as the turns**: 0.1 mm strands lose 9–17 W in proximity at 2 kW, 0.04 mm 1.5–3 W.
- With 0.04 mm litz the optimum is flat at about **18 W from 120 to 250 kHz**; with 0.1 mm litz it rises with f
  (28 W at 100–140 kHz, 35 W at 250 kHz).
- **Keeping 140 kHz** (no firmware change): 26 T, 6 P + 6 S sectors, tight gaps, 0.04 mm litz: 18 W at 2 kW against
  25–33 W for the built-unit layout (20 T, 4 + 4, 0.1 mm litz), and 4 kW at 37° in the low corner.
- **450 / 400 V light load is hard-switched on the secondary for every design**: a voltage-mismatch issue of single
  phase shift; fix by control (bus-voltage matching, extended / triple phase shift), not by the transformer.
- Gap 2° means P and S sectors nearly touch: only legal with reinforced-insulated (e.g. TIW-jacketed) litz; with
  basic insulation a barrier / gap is needed, which raises Ls (see the table) and must be bought back with more sectors.

## 2026-11-27: cooling through a gap pad (`tools/thermal.py`)

User: **the transformer is pressed against the heatsink with a thermal gap pad.** The McLyman free-air ΔT of the
sweep tables is replaced by a conduction network (core → wire line contacts → copper → along the strands to the
pad-side face → jacket + pad → heatsink, free convection in parallel). All resistances [est]; three bounds. Rise
above the **heatsink**, 2 kW:

| Design | Loss core + Cu | good pad / contact | nominal (2 mm, 3 W/mK, 15 cm² contact) | thick soft pad, poor contact |
|---|---|---|---|---|
| built: 20 T 4+4, 0.1 litz | 17.4 + 15.3 W | core 39 K | core 56 K, winding 46 K | core 105 K |
| built, 0.04 litz | 17.4 + 7.4 W | 31 K | 45 K | 84 K |
| 140 kHz 26 T 6+6, 0.04 litz | 9.1 + 9.2 W | 19 K | 28 K | 55 K |
| 140 kHz 24 T 5+5, 0.04 litz | 11.1 + 8.5 W | 22 K | 32 K | 61 K |

- The pad path (jacket + pad over the turns' contact area on one face) dominates; convection carries < 15 %.
- Core loss must reach the pad through the wires' line contacts with the epoxy case: the core runs 5–20 K above
  the windings. Limits: MICROLITE continuous 150 °C [DS], epoxy case class B/F, the jacket's own rating.
- The pad + jacket are also the solid insulation from the primary winding to the PE heatsink: check pad breakdown
  voltage and that the 2.5 mm clearance to PE holds at the pad edges.
- Needed to firm this up: pad type / thickness / k, which face touches (windings vs core), the heatsink temperature
  at 2 kW, and one temperature reading of the transformer after a 2 kW run (calibrates the whole network).

## 2026-11-28: split capacitors with TDK data (`tools/tdk_cap.py`)

User downloaded TDK's characteristic data for C5750X6S2W225K250KA (CSV, `reference/datasheets/tdk_C5750X6S2W225K250KA/`:
impedance, ESR, C vs f, DC bias, temperature, ripple temperature rise at 100 kHz / 500 kHz / 1 MHz).
- ESR [DS, small signal, 0 V bias]: 5.5 mΩ at 100 kHz, 4.9 at 140 kHz, 4.4 at 200 kHz, 3.5 at 500 kHz.
- DC bias [DS]: 0.77 µF at 200 V, **0.70 µF at 225 V** (the plan's estimate holds), 0.64 µF at 250 V.
- Ripple curves: TDK's test-board thermal resistance 240 K/W at every frequency (their curves are ESR × I² × Rth);
  20 K rise at 3.9 A (100 kHz) / 4.9 A (500 kHz).

Per part, 140 kHz, winding current FFT (60 harmonics), half per side, Ls 5.7–5.8 µH (built with tight gaps, or the
26 T 6+6 design; the same currents):

| Load | Winding A | Midpoint ripple | 3 parts per half: A / mW / rise | 4 parts per half |
|---|---|---|---|---|
| 2 kW 400/400 V | 10.6 | 8.9 Vpp | 1.77 A / 15 mW / 4 K | 1.33 A / 8 mW / 2 K |
| 4 kW 400/400 V | 22.9 | 18.8 Vpp | 3.81 A / 70 mW / 17 K | 2.86 A / 39 mW / 9 K |
| 4 kW 400/360 V | 25.0 | 20.3 Vpp | 4.17 A / 84 mW / 20 K | 3.13 A / 47 mW / 11 K |

- **3 parts per half are enough**: 4 K at 2 kW continuous; 20 K at the worst 4 kW corner, and that is steady state
  (a 1 s peak stays below it). The 4th part is not needed for heating.
- Rise is on TDK's test board; the card's copper pours probably sink better. ESR at 200 V bias is not published
  (assumed = 0 V value). The X6S part is rated to 105 °C.

## 2026-11-28: card check (step 4, `tools/card_check.py`)

140 kHz, Ls 5.8 µH, 26 T 6+6 (the built unit with tight gaps, 20 T Ls 5.7 µH, gives the same within 2 %). Per
switch, both bridges alike at 400/400 V. Assumptions in the file header ([est]: t_f 8 ns at R_off 10R from the card's
generic-model sim, V_SD 4.5 V, node C 2 Co(tr) + 50 pF winding, R_DS(on) at Tj 100 °C 26 mΩ, R_TIM 1 K/W).

| Load | I wind | edge currents | dead time | cond | ZVS off | diode | incomplete ZVS | sum / switch | ΔTj over heatsink |
|---|---|---|---|---|---|---|---|---|---|
| 200 W | 1.1 A | −1.5 A | 50 ns | 0.01 | 0 | 0 | **2.22** (node swings 31 %) | 2.2 W | 3 K |
| 200 W | | | 150 ns | 0.01 | 0 | 0.00 | 0.02 (93 %) | 0.04 W | 0 |
| 500 W | 2.6 A | −2.9 A | 100 ns | 0.09 | 0.01 | 0.03 | 0 | 0.12 W | 0 |
| 2 kW | 10.6 A | −10.6 A | 50 ns | 1.49 | 0.07 | 0.19 | 0 | **1.75 W** | 2 K |
| 2 kW | | | 150 ns | 1.49 | 0.07 | 0.85 | 0 | 2.41 W | 3 K |
| 4 kW 400/360 | 25.0 A | −31 / −20 A | 50 ns | 8.28 | 0.61 | 0.83 | 0 | **9.7 W** | 13 K |
| 4 kW 400/360 | | | 150 ns | 8.28 | 0.61 | 2.78 | 0 | 11.7 W | 16 K |

- **Switches are not the limit**: 1.8–2.4 W per switch at 2 kW continuous, 10–12 W for the 1 s peak (ΔTj 13–16 K
  over the heatsink even in steady state). Four switches on the two cards: about 8 W at 2 kW.
- **Dead time is the main knob.** Light load needs about 150 ns (node swing 160 ns at 1.5 A; at 50 ns the switch
  turns on into 70 % of the bus: 2.2 W per switch at 200 W); at 2–4 kW the node swings in 8–22 ns and every extra ns
  is body-diode conduction at 4.5 V (+0.7 W per switch at 2 kW, +2 W at 4 kW for 150 ns instead of 50 ns).
  **Recommend a load-dependent dead time**: about 150 ns below 500 W, 50 ns from 2 kW (or t_dead ≈ Q / |i_edge|
  + margin, from the current reference). The winding capacitance (50 pF assumed) moves the light-load number.
- **450/400 V at 2 kW**: secondary edge −2.1 A, node swing 115 ns: still soft at ≥ 100 ns dead time.
- **Peak current** 31 A (4 kW, 400/360 V) on a soft turn-off: below the card sim's 25 A / 450 V *hard* turn-off
  case (480 V V_DS max with the likely loop), so V_DS stays well under 520 V.
- **Gate drive at 140 kHz: 0.184 W per switch** (57 nC × 1.1 × 21 V × f). In R_on / R_off (10R each against 2.5R
  internal + driver) about 0.07 W per 0603 resistor (0.1 W parts: 68 %; at 200 kHz 97 %). The gate supply's capacity
  (EP7 transformer, rectifiers, zeners) is not documented: check it delivers ≥ 0.19 W per switch plus the Si8271
  quiescent at 140 kHz; the STATUS note "≤ 0.14 W per switch" corresponds to 117 kHz.
- **Split caps**: see the 2026-11-28 section above, 3 per half are enough.
- **Terminals and leads**: 10.6 A continuous, 25 A for 1 s through M3 terminals and the MID plated hole: well within
  M3 press-fit ratings (not re-read for 7462810) and the litz (2.36 mm², 4.5 A/mm² at 2 kW).
- **FPGA phase resolution (Ls 5.8 µH is a high-gain plant)**, power step per count at 140 kHz:

  | clock | counts / period | step | 200 W | 2 kW | 4 kW |
  |---|---|---|---|---|---|
  | 100 MHz | 714 | 0.50° | 68 W | 56 W | 41 W |
  | 200 MHz | 1429 | 0.25° | 34 W | 28 W | 20 W |
  | 400 MHz (DDR / delay line) | 2857 | 0.13° | 17 W | 14 W | 10 W |

  At 100 MHz one count is 3 % of 2 kW and a third of the 200 W load: the control loop needs phase dithering or a
  finer phase generator for smooth light-load regulation. The FPGA clock is not in the repo docs (question).

## 2026-11-28: FPGA phase resolution settled

User: the phase generator can run at **600 MHz+**, or finer with PLL phase shifting. 600 MHz at 140 kHz: 4286
counts, 0.084° per count, about 9 W per count at 2 kW. No longer a limit.

## 2026-11-28: material comparison in the same size (step 5, `tools/materials.py`, `tools/mat_sweep.py`)

Candidates: MKF powder materials on MKF shape T 57/35/14, 2 stacked (Magnetics' nearest real size is "109":
58.0 mm OD × 14.9 mm high per core, e.g. Kool Mµ 0077109A7 at DigiKey; 0.8 mm more OD than the MP7109, height
inside the envelope). Lm from MKF (25 °C), core loss from MKF iGSE with the square voltage, leakage from the FD table
(µ independent). Same sweep and feasibility rules as step 3 (4 kW at ≤ 60° at 400/360 V, ZVS at 200 W, ≤ 3 layers at
the ID), 1875 × 0.04 litz. Results `out/mat_sweep.jsonl.gz` (5832 points).

Cross-check: MKF with the custom MICROLITE material gives 6.4 W at 26 T / 140 kHz against 9.1 W from the bulletin
formula, because MKF's geometric Ae is 28 % larger than the datasheet Ac. The MICROLITE rows below use the bulletin
formula with the datasheet Ac (conservative); by MKF's area they would be about 3 W lower.

Best design per material, **2 kW continuous loss** (core + copper) at 100 / 140 / 200 kHz:

| Material (µ) | 100 kHz | 140 kHz: N, sectors, Ls, Lm, core + Cu = total | 200 kHz |
|---|---|---|---|
| **Kool Mµ Ultra 60** | 11.5 W | 22 T, 8+8, 3.2 µH, 76 µH, 3.9 + 7.8 = **11.8 W** | 12.6 W |
| Edge 60 | 13.5 W | 26 T, 8+8, 4.3 µH, 107 µH, 4.3 + 9.1 = 13.4 W | 13.4 W |
| Kool Mµ Hƒ 125 | 14.0 W | 26 T, 8+8, 4.3 µH, 223 µH, 5.2 + 9.0 = 14.2 W | 14.6 W |
| Edge 125 | 14.7 W | 28 T, 8+8, 4.9 µH, 258 µH, 4.6 + 9.6 = 14.2 W | 14.0 W |
| MPP 60 | 14.8 W | 28 T, 8+8, 4.9 µH, 124 µH, 5.2 + 9.8 = 14.9 W | 15.4 W |
| Kool Mµ Hƒ 60 | 14.6 W | 26 T, 8+8, 4.3 µH, 107 µH, 5.9 + 9.1 = 15.0 W | 15.6 W |
| Kool Mµ 125 | 16.0 W | 30 T, 8+8, 5.5 µH, 296 µH, 6.1 + 10.4 = 16.4 W | 17.3 W |
| MPP 125 | 16.6 W | 32 T, 8+8, 6.2 µH, 335 µH, 5.9 + 11.1 = 17.0 W | 17.7 W |
| **MICROLITE 245 (in hand)** | 19.3 W | 26 T, 6+6, 5.8 µH, 330 µH, 9.1 + 9.1 = **18.2 W** | 17.7 W |
| present build (20 T 4+4, 0.1 litz) | | 17.4 + 15.3 = 32.7 W | |

Readings:
- **The big gain is the rewind** (turns, sectors, finer litz): 33 → 18 W on the core in hand. A material change adds
  another 4–6 W (18 → 12–14 W), less if the MICROLITE's real loss is nearer MKF's number.
- **Low-µ powders win by running more magnetising current**: Lm 76–110 µH gives ZVS with margin (light-load edge
  −2.5…−3.2 A instead of −1.46 A), costs a little idle conduction (Im 4.7 A peak at 76 µH) but frees the turns count
  from the ZVS limit. Their losses are nearly flat 100–200 kHz.
- All powder optima use 8 + 8 sectors (the sweep's maximum): 16 P/S boundaries, each needing the P↔S insulation.
- With the gap pad (nominal network) the core runs about 28 K over the heatsink on the rewound MICROLITE and about
  19 K with Kool Mµ Ultra 60: both comfortable, so the material change is optional.
- **Availability not confirmed**: Kool Mµ is listed at DigiKey in size 109 (0077109A7); Kool Mµ Ultra and Edge were
  found only in smaller sizes in a quick search. Check Magnetics' size-109 part numbers (Ultra, Edge, Hƒ) before
  choosing. MKF's powder loss data are Magnetics' catalog fits (sine, 25 °C).

**Step 5 recommendation (user decides):** keep the MP7109 pair, rewind 26 T 6 + 6 with 0.04 mm litz (≈ 18 W).
If a size-109 Kool Mµ Ultra 60 or Edge 60 pair is obtainable, 22–26 T 8 + 8 on it saves another 5–6 W.

## 2026-11-28/29: SPICE check of the MICROLITE rewind (step 6, `tools/dab_spice.py`, `tools/spice_lightload.py`)

Target confirmed by the user: **MICROLITE rewind, 26 T, 6 + 6 sectors, 0.04 mm litz, 140 kHz.** `card-rev1` merged
into `dab-4kw` for the Infineon model (2193edc).

Netlist: two card stages with IMLT65R020M2H_L1 (Infineon v1380, TOLT package and Kelvin pin inside, temp 100 °C),
card gate drive (+18 / −3 V, R_on 10R + 2.7 driver, R_off variable + 1.0, gate loops 11 / 4 nH), board loop
2 × 0.71 nH, MLCC row 0.36 µF, split caps 3 + 3 × 0.70 µF / 4.9 mΩ (TDK), DC wires 2 × 18 nH to 940 µF; transformer
Lm 330 µH, Ls 5.8 µH (50/50), 41 mΩ per winding, 50 pF per winding. Initial state from dab_wave at the run's phase:
inductor currents set by parallel current sources that switch off at t = 1 ns (the model's charge networks are
behavioural, so `uic` does not work), split-cap midpoints held by a series source during the operating point. Losses
per switch = ∫ v_DS i_D over the 4th period (conduction + switching + diode). Results: `out/spice_*.jsonl`.

**Dead time and turn-off delay.** From gate command to V_GS < 4 V the outgoing switch takes **48 ns at R_off 10R**
(15 ns at 3R3, 10 ns at 2R2). With 50 ns commanded dead time at 2 kW the incoming switch turns on at 134–163 V
(no ZVS); 100 ns gives full ZVS. The commanded dead time must include this delay.

**R_off (the main finding)**, per switch, dead time 100 ns:

| Case | R_off 10R (card BOM) | 3R3 | 2R2 | V_DS max (10R / 3R3) |
|---|---|---|---|---|
| 4 kW 400/360 V primary | 20.2 W | **11.5 W** | 10.4 W | 417 / 426 V |
| 4 kW 400/360 V secondary | 12.9 W | 8.7 W | 8.4 W | 375 / 377 V |
| 2 kW 400/400 V primary | 2.5 W | **1.6 W** | | 405 V |
| 2 kW 400/400 V secondary | 2.8 W | 1.7 W | | 406 V |
| 2 kW 450/400 V (td 120 ns) primary / secondary | (sec. hard at td 100) | 3.3 / 1.8 W, all ZVS | | 462 V |

- At 10R the channel current falls so slowly that the "ZVS" turn-off at 30 A costs about 85 µJ (the analytic step-4
  estimate of t_f = 8 ns was optimistic). **Recommend R_off 3R3 on the DAB population** (R_on stays 10R): halves
  the switch loss, V_DS max rises only 9 V (turn-off is snubbed by C_oss), the turn-off delay drops to 15 ns.
- With 3R3: 2 kW continuous ≈ 1.6–1.7 W per switch (6.6 W for the four), 4 kW peak 8.7–11.5 W per switch.
- Turn-off currents: 30 A primary / 19–20 A secondary at 4 kW 400/360 V; 10 A at 2 kW. Split-cap current per half
  15.4 A rms at 4 kW, 5.6 A at 2 kW (≈ 5.1 / 1.9 A per part: matches the TDK check).

**Light load (single phase shift, fixed dead time), R_off 3R3:**

| Dead time | φ | P out | primary V at turn-on | secondary V at turn-on | loss per switch P / S |
|---|---|---|---|---|---|
| 100 ns | 2° | 691 W | 10–17 V (ZVS) | 251 V (hard) | 0.2 / 0.7 W |
| 150 ns | 1–3° | 491–500 W | about 200 V (node rings back) | −2 V (ZVS) at 2–3° | 2.2 / 0.1 W |
| 100 ns | 4° (2 kW init) | 714 W | 6–9 V | −2 V | 0.2 / 0.2 W |

- **Below about 500–700 W the power hardly follows φ**: the dead time sets the effective phase (dead-time effect),
  so the loop cannot regulate small powers with positive φ alone, and no single dead time gives ZVS on both bridges.
  Losses stay small (≤ 2.3 W per switch); the cost is hard edges (EMI) and controllability.
- Needed in the firmware, not the transformer: separate primary / secondary dead times scheduled with load,
  dead-time compensation of the phase (or negative φ), and burst mode or extended phase shift below about 0.5 kW.
- A lower Lm (fewer turns, or a µ 60 powder core) gives more light-load ZVS current at the cost of core loss; the
  rewind's 330 µH is at the low-current end.
- Several low-power runs stopped early in ngspice at reltol 1e-4; reltol 1e-3 converges.

## 2026-11-29: report (step 7, `DAB_4KW.md`, `tools/mas_design.py`, `tools/ls_from_phase.py`)

- **Report `DAB_4KW.md`**: winding instructions for 26 : 26, 6 P + 6 S, 30° pitch, turns 5-4-4-5-4-4; insulation
  rules (reinforced-jacketed litz, or a barrier ≤ 5°); predictions with ranges; card / firmware changes; bench and
  tuning procedure; open items.
- **Two-layer ID build [FD]**: the single-layer current sheet of the sweep gives 5.34 µH (26 T, 2°). With the sheet at
  the mean of a 2-layer ID build it is 5.21 µH, and at the inner layer 5.27 µH. The build effect is < 3 %.
- **MAS** `mas/dab_4kw_microlite_26t_6s6.json`: hand-placed sector coil on the MKF custom core.
  - MKF L11 = 299.2 µH (DS 293.9).
  - MKF leakage for this coil is 10.2 µH (L12 294.1 µH), while MKF's own overlapped-layer wind of the same turns gives
    11.7 µH. The order is wrong (overlapped must be several times lower), so MKF's toroid leakage is not used; the
    FD stands.
- **`ls_from_phase.py`**: total series L from a running point (P, φ, V1, V2) with dab_wave. 2000 W at 14.55°
  400/400 V gives 5.83 µH. The plain formula reads about 9 % low (split-cap ripple). For the built unit (N = 20),
  "10 µH" would show as about 29° at 2 kW 400/400 V, the FD estimate of 5.8 µH as about 14.5°.

## 2026-11-29 (later): user's construction and wire stock

User: the litz has **no reinforced jacket** (silk served). Construction:
1. Secondary sectors directly on the core.
2. **3 layers of tape**.
3. Primary in the free sectors on top of the tape.
4. Leads out in sleeves, one final tape layer.
5. Possibly vacuum varnish.

Stock: **952 × 0.07, 1500 × 0.05, 1500 × 0.04, 3000 × 0.04** (silk served); ODs "4 mm" (3000 × 0.04, confirmed by the user) and "about 3.4 mm" (the others). The
frequency can go up if needed.

- **ID fill** (nested layers, cased ID 37.44 mm): 3.4 mm wire, 26 T: 2 layers, 43 %. 4.0 mm wire, 26 T: 3 layers,
  59 % (does not fit); 24 T: 2 layers plus 2 turns, 55 %; 22 T: 2 layers, 50 %.
- **FD at d = 4.0 mm**, 6 pairs: 7.73 / 8.46 / 9.44 nH/N² at 2 / 4 / 6°; 5 pairs: 9.66 / 10.46 / 11.48. At
  d = 3.4 mm, 6 pairs, 4°: 6.34 µH incl. leads at 26 T (`out/sweep_4mm.jsonl`, `out/sweep_stock.jsonl`).
- **Stock wires, 140 kHz, 6+6, 4° gap, 2 kW**:
  - 1500 × 0.05, 26 T: **18.9 W**
  - 1500 × 0.04, 26 T: 19.8 W
  - 952 × 0.07, 26 T: 23.4 W
  - 3000 × 0.04 (4 mm), 24 T: **18.1 W**; 22 T: 20.2 W
- **Frequency**: 3000 × 0.04 at 22 T gives 18.5 W at 160 kHz and 17.5 W at 180 kHz. 1500 × 0.05 gains < 0.5 W.
  Not worth the extra switching and gate loss or the worse light-load dead-time share. 140 kHz stays.
- **Thermal** with the tape build (silk 0.1 mm, 3 tape layers under P, 1 over the pad face) [est]: core 27 K over the
  heatsink nominal (18–55 K), about 23 K varnished. The pad still dominates.
- **Recommendation**: 1500 × 0.05, 26 T, 6+6, 140 kHz. Ls 6.3 µH incl. leads, 42° at 4 kW 400/360 V. The report and
  the MAS (`mas_design.py`, 1500 × 0.05, Ls 6.34 µH) are updated.
- **Insulation**: the tape is the only P ↔ S barrier; the silk counts for nothing. Lead exits need sleeves buried
  under the 3 layers, and P and S exits on opposite sides. Hipot before varnishing. Expect P–S capacitance of
  50–300 pF [est], more after varnish.

### Tape (user 2026-11-29)

3 layers of Kapton 0.05 mm, or Mylar, whichever fits. Working voltage 450 V DC, OVC II, > 300–600 V band:
reinforced test 3510 V rms 5 s, impulse 6400 V (IEC 61010-1 Table K.5 via TI SLLA563 §5.5). Thin-sheet rule: any 2 of
3 layers pass the reinforced test voltage; no minimum DTI. 0.05 mm polyimide tape 4–6 kV per layer typ [est] →
2.3–3.4× on paper. Kapton chosen for class H (worst-case tape on core 125–135 °C with a 70–80 °C heatsink [est]);
PET class B has no temperature margin. Hipot 3.51 kV rms 5 s / 5.0 kV DC before and after varnish.
User: regular Kapton tape; sleeving reinforced HV ≥ 5 kV. Qualify the tape roll by 2 flat layers at 3.51 kV rms 5 s;
sleeve wall is the P ↔ S insulation at the S lead crossing, 5 mm past the last P turn kept for creepage at the end.
