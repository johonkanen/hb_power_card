# DAB transformer with built-in series inductance: design report

Branch `dab-4kw`, 2026-11-29. Plan: `DAB_4KW_PLAN.md`. Working log with all tables and derivations:
`DAB_4KW_NOTES.md`. Tools: `dab/tools/`. MAS file: `dab/mas/dab_4kw_microlite_26t_6s6.json`.

Labels: **[DS]** datasheet, **[FD]** own 3-D field model (`toroid_fd3d.py`, validated against the closed-form air
toroid −0.01 %, the datasheet A_L exactly, and de León 2014 −1.5 %), **[dL]** de León et al. 2014, **[MKF]**
OpenMagnetics, **[SPICE]** ngspice with the Infineon IMLT65R020M2H_L1 model, **[est]** estimate, **[user]** user
statement. **Nothing here is measured yet**: the built unit is assembled in the device (§7).

## 1. Result in one table

Target (user): **2 kW continuous, ≥ 4 kW for 1 s**, on the existing half-bridge DAB cards, at the present
**140 kHz**, on the **2 × Metglas MICROLITE MP7109MDGC** pair in hand (user's choice after step 5).

| | Built unit (as understood) | **Recommended rewind** |
|---|---|---|
| Turns P : S | about 20 : 20 [user] | **26 : 26** |
| Sectors | 4 P + 4 S alternating [user] | **6 P + 6 S alternating, 30° pitch** |
| Wire | litz 300 × 0.1 mm [user] | **litz 1875 × 0.04 mm** (2.36 mm² Cu), reinforced-insulated jacket (§3) |
| Lm (25 °C / 100 °C) | 174 / 195 µH [DS A_L] | **294 / 330 µH** [DS A_L; MKF 299 µH at 25 °C] |
| Leakage Lsc, transformer only | 5.8 µH tight sectors … 9.2 µH with 20° gaps [FD]; "about 10 µH" believed [user] | **5.3 µH** (range 4.8–6.2) [FD] |
| Series L incl. leads | — | **5.8 µH** (leads 0.5 µH [est]) |
| Phase at 4 kW, 400/400 V and 400/360 V | not reachable if 10 µH is real | **32° / 37°** |
| Winding current 2 kW / 4 kW (rms) | 10.6 / 25 A | 10.6 / 25 A (31 A peak) |
| B_pk at ±200 V | 0.087 T | **0.067 T** (B_sat 1.56 T [DS]) |
| Loss at 2 kW: core + copper | 17.4 + 15.3 = **33 W** | 9.1 + 9.1 = **18 W** (range 14–23 W) |
| Core over heatsink (gap pad, nominal) | 56 K | **28 K** (range 19–55 K) |
| Light-load ZVS from Lm (400/400 V) | edge −1.8 A | edge −1.46 A (meets 2 Q_oss in 150 ns) |

Why this design: the field model shows the leakage is set only by the sector layout and the winding build, not by
the core (< 1 % for µ 20…260). More turns cut the core loss (B ∝ 1/N, loss ∝ B^2.6) but raise leakage ∝ N², so
more sectors are needed to stay at about 6 µH. Light-load ZVS from the magnetising current caps the turns at 26 at
140 kHz (step 3). The fine strands remove most of the proximity loss (0.1 mm strands: 13 W; 0.04 mm: 2 W at 26 T).

## 2. Winding instructions

### 2.1 Materials
- **Core**: 2 × MP7109MDGC stacked, glued or taped as now (the stack is the core: 30.6 mm high, 57.2 mm OD,
  37.4 mm ID cased [DS]).
- **Wire**: litz 1875 × 0.04 mm (or the nearest stock: 1500–2000 × 0.04 changes copper loss by ±10 %), with an
  **extruded jacket rated as reinforced insulation** (triple-insulated litz of the TIW kind; check the maker's
  IEC 61558 / 62368-1 or UL certificate and voltage). Jacketed OD **≤ 3.4 mm** is what the layout assumes. If the
  litz only has basic insulation, read §3 before winding.
- **Length per winding**: 26 turns × 91 mm + 5 crossovers × about 25 mm + 2 leads (length to the card terminals) ≈
  **2.5 m + leads**. Copper about 66 g per winding.
- Polyimide or glass-cloth tape (12 mm), a fine marker, a short heavy shorting strap for the measurements.

### 2.2 Layout
Mark 12 sector centres every 30° on the outside cylinder and on the face that will **not** touch the gap pad:

| Sector centre | 0° | 30° | 60° | 90° | 120° | 150° | 180° | 210° | 240° | 270° | 300° | 330° |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Winding | P1 | S1 | P2 | S2 | P3 | S3 | P4 | S4 | P5 | S5 | P6 | S6 |
| Turns | **5** | 4 | 4 | **5** | 4 | 4 | **5** | 4 | 4 | **5** | 4 | 4 |

Each winding: 5 + 4 + 4 + 5 + 4 + 4 = 26. The 5-turn sectors sit opposite each other (P at 0° / 180°, S at
90° / 270°) to keep the field symmetric.

Each sector may use its 30° pitch minus the gap to the neighbours. **Keep the gaps as small as the wire allows
(target ≈ 2°, i.e. neighbouring sectors nearly touching)**: this is the layout the leakage prediction is for.
- **Inside diameter**: the 28° arc at the ID holds 2 turns side by side. Lay turns 1–2 on the core, 3–4 nested on top,
  and in the 5-turn sectors turn 5 on a third layer in the middle. Do not let a sector creep sideways at the ID.
- **Outside diameter**: one layer, turns spread evenly over the sector (4 turns fill about 14 mm of the 15 mm
  available; 5 turns touch the neighbouring sectors).
- **Faces**: radial, turns fanned evenly between the ID and OD positions.

### 2.3 Order and direction
1. **Primary first.** Start at P1 (0°), leaving the lead length free. Wind 5 turns in one sense, for example passing
   through the hole from the front and returning over the OD, moving clockwise seen from the front.
2. **Crossover** to P2 along the outside cylinder, close to the core, over the empty S1 position. Wind P2 in the
   **same sense**, and continue the same way to P6. The finish lead leaves at the end of P6 (about 314°), next to the
   start lead (about −14°). Tape each sector at the OD with one turn of tape.
3. **Secondary.** Start at S1 (30°) and wind S1…S6 the same way and in the same sense. The S turns pass over the P
   crossovers at the OD. With reinforced-jacketed litz this contact is allowed. With anything less it is not (§3).
4. Mark the dots: the start of P1 and the start of S1 are like ends (same sense). Each start goes to its card's
   **SW** terminal and each finish to **MID**, or both the other way round. The polarity only sets the phase sign in
   firmware.
5. **Leads**: twist each winding's two leads tightly (about 1 twist per cm) and keep them as short as the cards allow.
   The 0.5 µH budget [est] is for about 0.35 m per twisted pair. Keep P and S pairs ≥ 5 mm apart (P ↔ I clearance) or
   use sleeving.
6. **Pad face**: leave the face against the gap pad free of tape and crossovers, so the turns press evenly into the
   pad. That face carries most of the heat (§5).

Measure after step 1 and after step 3 (§6) before fitting the transformer.

## 3. Insulation (the transformer is the P ↔ ISO barrier)

The project rule is IEC 61010-1: 5.0 mm between P and I, and 2.5 mm to PE. The 2°-gap layout has **12 P/S sector
boundaries plus the crossovers where the windings touch**. That is only acceptable with **reinforced insulation on
the wire itself** (triple-insulated jacket, certified, on at least one winding, better both).

If only basic-insulated litz can be had, a barrier is needed between the sectors. That raises the leakage [FD,
26 T, 6+6, 3.4 mm wire]:

| Unwound gap between sectors | 2° | 5° | 10° | 20° |
|---|---|---|---|---|
| Ls total (incl. 0.5 µH leads) | 5.8 µH | 6.7 µH | 8.3 µH | 11.8 µH |
| Phase at 4 kW, 400/360 V | 37° | 46° | 71° (fails the 60° limit) | not reachable |
| 2 kW loss | 18.2 W | 18.5 W | 18.8 W | 21.1 W |

A barrier must therefore fit in about **5° (1.5 mm at the ID)**. A 5 mm creepage path around a thin fin at the ID is
hard to get, so reinforced-jacketed litz is the practical route. Otherwise the leakage has to be bought back with
more sectors (8 + 8 at 10° gives 6.0 µH plus leads [FD, 26 T]).

To PE, the gap pad plus the wire jacket form the solid insulation to the heatsink. Check the pad's breakdown rating,
and that 2.5 mm to PE holds around the pad edges and the leads.

## 4. Predicted values and uncertainties

| Quantity | Prediction | Range / basis |
|---|---|---|
| Lm, 25 °C | 294 µH | [DS A_L 434.8 nH/N²]; MKF 299 µH. Tolerance ±8 % [est, A_L tolerance not in the bulletin] |
| Lm, 100 °C | 330 µH | +12 % at 100 °C per the bulletin's temperature curve (p. 4) |
| Lsc, transformer terminals | **5.3 µH** | [FD]: 5.34 µH single-layer model, 5.21–5.27 µH with the 2-layer ID build. Gap 0–5° and wire OD 3.0–3.4 mm: **4.8–6.2 µH** |
| Leads (four, twisted pairs) | 0.5 µH | 0.3–0.8 µH [est] |
| Ls total | 5.8 µH | 5.1–7.0 µH |
| R_DC per winding, 20 °C, without leads | 18.5 mΩ | [est: 2.47 m, 2.36 mm², +3 % lay] |
| Core loss, 2 kW (any load, ±200 V) | 9.1 W | bulletin formula with the datasheet A_c, 25 °C data. MKF gives 6.4 W (larger geometric A_e). No hot loss data: **6–12 W** |
| Copper loss, 2 kW, 100 °C | 9.1 W (DC 7.1 incl. leads 0.7 m, proximity 2.1) | ±20 % [est]. At 4 kW about 50 W, but only for 1 s (copper heats < 1 K) |
| Total at 2 kW | **18 W** | 14–23 W |
| Core temperature over heatsink, 2 kW | **28 K** | 19–55 K (pad, contact and core-to-wire resistances are estimates) |
| Winding temperature over heatsink | ≈ 20 K | the core runs 5–20 K above the windings |
| B_pk at ±225 V (450 V bus) | 0.075 T | far below saturation; no DC bias in a DAB with split caps |

**Three independent leakage checks.** The FD model matches de León's formula within 1.5 % for a 2-sector winding,
the only case de León covers. MKF does not model sector windings on toroids correctly: its leakage for this MAS is
10.2 µH, but it gives 11.7 µH for a fully overlapped winding, which physically has several times less leakage. So
MKF's toroid leakage is not used. The real check is the measurement in §6.

**The open calibration.** The user's "about 10 µH" for the built unit is not measured. The FD model gives 5.8 µH for
that winding with touching sectors, and 10 µH would need about 20° gaps or about 4 µH in the leads. Until one
measurement exists, the absolute leakage carries this uncertainty. §6 gives two ways to get it: an LCR measurement,
or the phase at a known power in the running device.

## 5. Operating envelope and what changes on the cards

Ratings below are per switch, for R_off 3R3, from SPICE (step 6) and the TDK data (step 4):

| Point | Phase | Loss per switch | Notes |
|---|---|---|---|
| 2 kW 400/400 V | 14.6° | 1.6–1.7 W | all ZVS at 100 ns dead time |
| 2 kW 450/400 V | — | 3.3 / 1.8 W | all ZVS at 120 ns (100 ns: secondary hard) |
| 4 kW 400/360 V (1 s) | 37° | 11.5 (P) / 8.7 (S) W | turn-off 30 A / 20 A, V_DS max 426 V |
| < 0.5–0.7 kW | — | ≤ 2.3 W | power barely follows phase, one bridge hard (dead-time effect) |

Card and firmware changes:
1. **R_off 10 Ω → 3.3 Ω on the DAB population**, R_on stays 10 Ω. This halves the switch loss (4 kW primary
   20.2 → 11.5 W, 2 kW 2.5 → 1.6 W), raises V_DS max only 417 → 426 V, and cuts the turn-off delay 48 → 15 ns.
   2.2 Ω gains only another 1 W. The resistor dissipation stays below about 0.05 W per 0603. This is a gate-drive
   part, not a power part, but it is the user's call.
2. **Dead time must cover the turn-off delay plus the node swing.** Use t_dead ≈ t_delay + (2 Q_oss + Q_wind) / |i_edge|
   + margin, scheduled with load from the current reference, and set separately for primary and secondary.
   - With 3R3: about 150 ns at light load, 60–100 ns at 2 kW, 50–100 ns at 4 kW.
   - SPICE verified 100 ns at 2 kW and 4 kW, and 120 ns at 450/400 V.
   - At 10R, 50 ns commanded gave no ZVS (the incoming switch turned on at 134–163 V).
3. **Light load (< about 0.5 kW) is a firmware item.** The transformer cannot fix it. Needed: dead-time compensation
   of the phase, separate dead times per bridge, and burst mode or extended phase shift below about 0.5 kW. For a
   450/400 V mismatch at light load, match the bus voltages or use extended/triple phase shift.
4. **Split capacitors: 3 per half are enough.** Rise is 4 K at 2 kW and 20 K steady state at the 4 kW corner (TDK
   data; a 1 s peak stays far below that). The 4th footprint is not needed.
5. **Gate supply**: 0.184 W per switch at 140 kHz (57 nC × 1.1 × 21 V × f), plus the Si8271 quiescent current. The
   isolated gate supply's capacity is undocumented (the STATUS note "≤ 0.14 W per switch" matches 117 kHz). Check it
   on the bench, or measure the supply rail droop at 140 kHz.
6. **Phase resolution**: fine with the 600 MHz+ phase generator (0.084° per count, about 9 W per count at 2 kW).
7. No other card change. The switches run at 1.6–1.7 W each at 2 kW. At 4 kW the junction rises about 15 K over the
   heatsink in steady state, less in 1 s.

## 6. Bench procedure for the first sample (and tuning the leakage)

Instruments: LCR meter at 100 kHz (and 140 kHz if available), 0.5–1 V; milliohm meter; thermocouples.

1. **Core check before winding.** Put a 10-turn test winding on the stacked pair: L = 43.5 µH expected
   (A_L 434.8 nH/N² [DS], ±8 %).
2. **After the primary.** L_P = 294 µH (±8 %); R_DC ≈ 18.5 mΩ plus leads at 20 °C.
3. **After the secondary.**
   - L_S equals L_P within 1–2 % (equal turns).
   - **Lsc**: measure at the primary terminals with the secondary shorted by a ≤ 3 cm heavy strap at its terminals.
     Expect **5.3 µH**, 4.8–6.2 µH. Then the reverse (S measured, P shorted): equal within a few %.
   - Coupling check: k = √(1 − Lsc / L_P) ≈ 0.991.
4. **Tuning window**: transformer Lsc **4.5–6.0 µH**, so that the total with leads is 5.0–6.5 µH. Above 6.5 µH, 4 kW
   at 400/360 V needs more than 60°. Below about 4.5 µH nothing breaks, but the phase gain rises.
   - **Too high**: close the gaps. Spread each sector's OD turns to fill its 30° pitch, and press the ID layers tight.
     Then shorten and twist the leads tighter.
   - **Too low**: open the gaps at the OD by bunching each sector's OD turns towards its centre. The ID stays packed.
   - **Sensitivity** [FD]: about 0.3 µH per degree of unwound gap through the whole cross-section (0.27 µH/° from 2° to
     5°, 0.32 µH/° from 5° to 10°). Opening the gap at the OD only gives roughly half of that [est]. Re-measure after
     each change.
   - **Coarse steps** if needed: going from 6+6 to 5+5 sectors at 26 T raises the leakage by about 25 % [FD]
     (5+5 at 24 T is the step-3 alternative: 6.2 µH, 19.6 W).
5. **In the device**: the total series inductance with the real leads, from a running point. Run at ≥ 1.5 kW with
   ZVS on both bridges, note output power, commanded phase and both bus voltages, then:
   ```
   python3 dab/tools/ls_from_phase.py P_W phi_deg V1 V2 [f_kHz] [N]
   ```
   For example, 2000 W at 14.55° and 400/400 V gives 5.83 µH. The plain textbook formula reads about 9 % low here
   because of the split-capacitor ripple. **This works on the present built unit too (N = 20) without taking it
   out.** It is the quickest way to settle the "about 10 µH" question. At 2 kW, 400/400 V, 10 µH shows as about
   29° and the FD's 5.8 µH as about 14.5°.
6. **Temperatures**: run 2 kW for 30 min or until settled. Log the heatsink and the core (thermocouple on the OD
   between two sectors, under tape), and one winding at the OD. Predicted core about 28 K over the heatsink. The ratio
   of measured to predicted calibrates the thermal network (`tools/thermal.py`).

## 7. Still needed from the user

- **Wire**: the litz available in 0.04 mm (strand count, jacketed OD, insulation grade and certificate). This decides
  whether the 2° layout is legal (§3).
- **Built-unit calibration**: an LCR Lsc / Lm measurement when it is out, or a phase / power / bus-voltage reading at
  ≥ 1.5 kW for `ls_from_phase.py` now. The latter would also show whether 4 kW has actually been reached at 140 kHz.
- **Firmware**: the dead time used now (per bridge?), and whether the dead time can be scheduled with load.
- **Gate supply** capacity at 140 kHz (≥ 0.19 W per switch needed).
- **Thermal**: gap pad type and thickness, which face touches the pad, the heatsink temperature at 2 kW, and one
  transformer temperature after a 2 kW run.

## 8. Files

| File | What |
|---|---|
| `dab/mas/dab_4kw_microlite_26t_6s6.json` | MAS of the design: MKF custom core (`mkf_mp7109.py`), hand-placed sector coil (52 turns with ID / OD coordinates), custom litz, design requirements, operating points 2 kW 400/400 V and 4 kW 400/360 V (winding currents into the dots: i1 + i2 = magnetising current). Built by `tools/mas_design.py` |
| `tools/ls_from_phase.py` | series inductance from an in-circuit power / phase reading |
| `tools/toroid_fd3d.py`, `winding_loss.py` | 3-D leakage model, litz loss |
| `tools/sweep.py`, `out/sweep.jsonl.gz` | design sweep (step 3) |
| `tools/thermal.py` | gap-pad thermal network |
| `tools/tdk_cap.py`, `card_check.py` | split caps, analytic card check (step 4) |
| `tools/materials.py`, `mat_sweep.py` | powder-material comparison (step 5) |
| `tools/dab_spice.py`, `spice_lightload.py`, `out/spice_*.jsonl` | Infineon-model SPICE (step 6) |
| `DAB_4KW_NOTES.md` | full working log |

Option kept open (step 5): a size-109 Kool Mµ Ultra 60 or Edge 60 pair, 22–26 T on 8 + 8 sectors, would save another
5–6 W (about 12–13 W at 2 kW). Availability in that size is not confirmed. The rewind on the core in hand already
halves the transformer loss, so this is optional.
