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
| Wire | litz 300 × 0.1 mm [user] | **litz 1500 × 0.05 mm** (2.95 mm² Cu, silk served, about 3.4 mm, user stock); P ↔ S barrier: 3 layers of tape (§3) |
| Lm (25 °C / 100 °C) | 174 / 195 µH [DS A_L] | **294 / 330 µH** [DS A_L; MKF 299 µH at 25 °C] |
| Leakage Lsc, transformer only | 5.8 µH tight sectors … 9.2 µH with 20° gaps [FD]; "about 10 µH" believed [user] | **5.8 µH** at the expected 4° gap (5.3–6.5 µH for 2–6°) [FD] |
| Series L incl. leads | — | **6.3 µH** (leads 0.5 µH [est]) |
| Phase at 4 kW, 400/400 V and 400/360 V | not reachable if 10 µH is real | **37° / 42°** (60° limit reached at about 7.5 µH) |
| Winding current 2 kW / 4 kW (rms) | 10.6 / 25 A | 10.7 / 25.6 A (31.5 A peak) |
| B_pk at ±200 V | 0.087 T | **0.067 T** (B_sat 1.56 T [DS]) |
| Loss at 2 kW: core + copper | 17.4 + 15.3 = **33 W** | 9.1 + 9.8 = **19 W** (range 15–24 W) |
| Core over heatsink (gap pad, nominal) | 56 K | **27 K** (18–55 K); about 23 K varnished |
| Light-load ZVS from Lm (400/400 V) | edge −1.8 A | edge −1.46 A (meets 2 Q_oss in 150 ns) |

Why this design: the field model shows the leakage is set only by the sector layout and the winding build, not by
the core (< 1 % for µ 20…260). More turns cut the core loss (B ∝ 1/N, loss ∝ B^2.6) but raise leakage ∝ N², so
more sectors are needed to stay at about 6 µH. Light-load ZVS from the magnetising current caps the turns at 26 at
140 kHz (step 3). Fine strands remove most of the proximity loss: at 26 T it is 13 W with 0.1 mm strands, 9.7 W with 0.07 mm, 4.1 W
with 0.05 mm and 1.8 W with 0.04 mm.

## 2. Winding instructions

**Construction (user 2026-11-29).** The litz is silk served with no insulating jacket, so the P ↔ S barrier is
tape:
1. Wind the **secondary sectors directly on the core**.
2. Wrap **3 layers of tape** over the whole core and the secondary.
3. Wind the **primary into the free sectors**, on top of the tape.
4. Bring the leads out in **sleeves** and finish with **one layer of tape**.
5. Optionally, vacuum-impregnate with varnish.

The core counts as secondary side: the secondary touches it, and the primary is separated from it by the 3 tape
layers.

### 2.0 Wire choice (user stock 2026-11-29: 952 × 0.07, 1500 × 0.05, 1500 × 0.04, 3000 × 0.04, all silk served)

Conditions: 140 kHz, 6 P + 6 S sectors, 4° gap (expected with the tape between P and S at every boundary; the
3 layers add about 1° at the ID). Ls includes 0.5 µH of leads. Loss is at 2 kW and 400/400 V, copper at 100 °C.
ODs: 3000 × 0.04 is the 4 mm wire [user]; the other three are taken as "about 3.4 mm" [user]. Data:
`out/sweep_stock.jsonl`.

| Wire | Cu | Turns | Layers at the ID / wire fill of the hole | Ls (gap 2° / 4° / 6°) | Phase at 4 kW 400/360 V | Core + DC + proximity = loss at 2 kW |
|---|---|---|---|---|---|---|
| **1500 × 0.05** | 2.95 mm² | **26** | 2 / 43 % | 5.8 / **6.3** / 7.0 µH | 42° | 9.1 + 5.7 + 4.1 = **18.9 W** |
| 1500 × 0.04 | 1.88 mm² | 26 | 2 / 43 % | 5.8 / 6.3 / 7.0 µH | 42° | 9.1 + 8.9 + 1.8 = 19.8 W |
| 952 × 0.07 | 3.66 mm² | 26 | 2 / 43 % | 5.8 / 6.3 / 7.0 µH | 42° | 9.1 + 4.6 + 9.7 = 23.4 W |
| **3000 × 0.04** (4 mm) | 3.77 mm² | **24** | 2 plus 2 turns on a third / 55 %: tight, litz squashes | 5.0 / **5.4** / 5.9 µH | 33° | 11.1 + 4.2 + 2.8 = **18.1 W** |
| 3000 × 0.04 (4 mm) | 3.77 mm² | 22 | 2 / 50 % | 4.2 / 4.6 / 5.1 µH | 26° | 13.8 + 3.8 + 2.6 = 20.2 W |
| 3000 × 0.04 (4 mm) | 3.77 mm² | 26 | 3 / 59 %: **does not fit** (about 15 mm of hole left before tape) | | | 16.8 W |

- **Recommended: 1500 × 0.05, 26 turns.** It goes in two easy layers at the ID, and every number below is for it.
- **Equal alternative: 3000 × 0.04, 24 turns**, 4 turns in every sector: 0.8 W lower, but tight in the hole. If it
  won't go in, use 22 turns (4-4-3-4-4-3 per winding, 20.2 W).
- 1500 × 0.04 is 1 W worse (less copper). **Do not use 952 × 0.07**: its proximity loss is 9.7 W.
- **Higher frequency is not needed.** For 3000 × 0.04, 22 T goes 20.2 → 18.5 → 17.5 W at 140 → 160 → 180 kHz,
  only as good as 24 T at 140 kHz. It costs about 30 % more switching and gate loss (gate 0.24 W per switch at
  180 kHz), and dead time takes a larger share of each period, which makes the light-load problem worse. With
  1500 × 0.05, higher f gains under 0.5 W.
- Fewer turns help light-load ZVS slightly: the edge current is −1.54 A at 24 T against −1.47 A at 26 T.

### 2.1 Materials
- **Core**: 2 × MP7109MDGC stacked, glued or taped as now (the stack is the core: 30.6 mm high, 57.2 mm OD,
  37.4 mm ID cased [DS]).
- **Wire**: litz 1500 × 0.05 mm, silk served, about 3.4 mm (§2.0). The silk is not insulation; the tape is the
  barrier (§3).
- **Length per winding**: 26 turns × 91 mm + 5 crossovers × about 25 mm + 2 leads (length to the card terminals) ≈
  **2.5 m + leads**. Primary turns are slightly longer because they sit on the tape.
- **Tape**: **polyimide (Kapton) 0.05 mm**, 3 layers [user], silicone adhesive, 12–19 mm wide; with a datasheet
  breakdown of ≥ 4 kV per layer (§3). Mylar (PET) 0.05 mm passes the voltage too but is the second choice (130 °C
  class, §3).
- **Sleeving** for all four leads: reinforced HV sleeving rated ≥ 5 kV [user] (§3).
- A fine marker, and a short heavy shorting strap for the measurements.

### 2.2 Layout
Mark 12 sector centres every 30° on the outside cylinder and on the face that will **not** touch the gap pad:

| Sector centre | 0° | 30° | 60° | 90° | 120° | 150° | 180° | 210° | 240° | 270° | 300° | 330° |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Winding | P1 | S1 | P2 | S2 | P3 | S3 | P4 | S4 | P5 | S5 | P6 | S6 |
| Turns | **5** | 4 | 4 | **5** | 4 | 4 | **5** | 4 | 4 | **5** | 4 | 4 |

Each winding: 5 + 4 + 4 + 5 + 4 + 4 = 26. The 5-turn sectors sit opposite each other (P at 0° / 180°, S at
90° / 270°) to keep the field symmetric.

Each sector may use its 30° pitch minus the gap to the neighbours. **Keep the gaps as small as the wire and the
tape allow**: the secondary sectors exactly on their marks and compact, and the primary turns pressed against the
tape on both sides of their gap. The prediction is for 2–6° (Ls 5.8–7.0 µH including leads).
- **Inside diameter**: the 28° arc at the ID holds 2 turns side by side. Lay turns 1–2 on the core, 3–4 nested on top,
  and in the 5-turn sectors turn 5 on a third layer in the middle. Do not let a sector creep sideways at the ID.
- **Outside diameter**: one layer, turns spread evenly over the sector (4 turns fill about 14 mm of the 15 mm
  available; 5 turns touch the neighbouring sectors).
- **Faces**: radial, turns fanned evenly between the ID and OD positions.

### 2.3 Order and direction
1. **Secondary first, directly on the core.**
   - Slide the start-lead sleeve onto the wire and let the sleeve end sit on the core at the start of S1. It will end
     up under the 3 tape layers.
   - Start at S1 (30°). Wind 5 turns in one sense: for example, pass through the hole from the front and return over
     the OD, moving clockwise seen from the front.
2. **Crossovers** to S2 along the outside cylinder, close to the core, over the empty P position. Wind S2 in the
   **same sense**, and continue the same way to S6.
   - The finish lead leaves at the end of S6, next to the start lead. Sleeve it the same way.
   - Tape each sector at the OD with one turn of tape to hold it.
   - Measure L_S now (§6 step 2).
3. **3 layers of tape over everything.**
   - At least 3 tape thicknesses everywhere. Check this at the **OD and over the crossovers**: a tape wrap on a toroid
     overlaps a lot at the ID and little at the OD.
   - Run the tape over the S lead sleeves so the sleeve ends are buried under all 3 layers.
   - No bare core or secondary may show in the free P sectors.
4. **Primary into the free sectors, on the tape.**
   - Start at P1 (0°) and wind P1…P6 in the **same sense** as the secondary, with crossovers along the OD on top of the
     tape. The P crossovers pass over the S sectors, and the tape separates them.
   - Press each P sector against the tape at both of its sector edges, keeping it on its marks.
   - Sleeve both P leads from where they leave the winding.
5. **Measure and tune now** (§6 steps 3–4), while turns can still be moved.
6. **Final layer of tape**, then varnish if used. Varnish locks the turns, so tune before it.
7. Mark the dots: the start of P1 and the start of S1 are like ends (same sense). Each start goes to its card's
   **SW** terminal and each finish to **MID**, or both the other way round. The polarity only sets the phase sign in
   firmware.
8. **Leads**: twist each winding's two leads tightly (about 1 twist per cm) and keep them as short as the cards allow.
   The 0.5 µH budget [est] is for about 0.35 m per twisted pair. Route the P and S pairs apart (§3).
9. **Pad face**: one face goes against the gap pad. Keep that face flat: no crossovers and no lead exits there.

## 3. Insulation (the transformer is the P ↔ ISO barrier)

The project rule is IEC 61010-1: 5.0 mm between P and I, and 2.5 mm to PE. In the user's construction the barrier is
**3 layers of tape** between the secondary (and the core, which counts as secondary side) and the primary. That is
the usual thin-sheet way to build reinforced insulation. It does not depend on the sector gap, so the leakage target
is not traded against insulation.

What has to hold:
- **The tape: 3 layers of 0.05 mm Kapton [user]. It passes the voltage on datasheet values.**
  - Working voltage 450 V DC (mains-derived bus, OVC II) falls in the > 300–600 V band. The reinforced test voltage
    is **3510 V rms for 5 s** (≈ 5.0 kV DC), impulse 6400 V peak (IEC 61010-1 Table K.5, as reproduced in TI SLLA563
    §5.5; values to be checked against the standard itself).
  - Thin-sheet rule (IEC 61010-1 6.7.2.2.2 [from memory, check the clause]): with 3 or more layers, any 2 together must
    pass the reinforced test voltage, and the minimum distance through insulation (0.6 mm at 600 V) does not apply.
    3 × 0.05 mm = 0.15 mm is therefore fine only as separate sheets, not as one solid layer.
  - The user uses regular (general-purpose) Kapton tape. 0.05 mm polyimide tape has a datasheet breakdown of about 4–6 kV per layer (typ, flat, new) [est, typical
    catalogue values]; 2 layers then give about 8–12 kV against 3.51 kV needed: 2.3–3.4× on paper. Stretching over the
    toroid edges, wrinkles and pinholes eat into that. Generic Kapton tape often has no reliable breakdown figure, so
    **the flat 2-layer test below (a) is what qualifies the roll**: if 2 layers hold 3.51 kV rms for 5 s at several
    spots, the tape is fine. Keep
    the overlap at ≥ 50 % so every point has 3 layers.
  - **Kapton, not Mylar**, is the pick for temperature: polyimide is class H (180 °C), PET is class B (130 °C). The core
    runs 18–55 K over the heatsink [est]; with a 70–80 °C heatsink the worst case reaches 125–135 °C at the tape on
    the core. PET would also pass the voltage (0.05 mm PET tape is typically 4–5 kV per layer [est]) but has no margin
    on temperature. Check that the tape's adhesive is compatible with the varnish if you varnish (silicone adhesive is
    the safe choice; acrylic can soften in solvent varnish).
  - Proof: (a) on flat samples, 2 layers of the tape between two electrodes at 3.51 kV rms 5 s (type check of the
    tape); (b) the finished winding P ↔ S + core at 3.51 kV rms 5 s or 5.0 kV DC (§6). Partial discharge is not an
    issue at 450 V DC working.
- **3 layers everywhere**, including the OD, over the S crossovers and over the edges of the S sectors. The P turns
  press hardest at the sector edges.
- **Lead exits** are where creepage applies, because the tape is continuous everywhere else:
  - The **S leads** pass out through the P region in sleeves. Each sleeve starts under the 3 tape layers and runs at
    least 5 mm past the last primary turn and the final tape.
  - The **P leads** are sleeved from where they leave the winding.
  - Keep the P lead exit away from the S lead exit, at least 5 mm along all surfaces. The simplest way is opposite
    sides of the winding: for example, S leads out at about 30° and P leads out at about 180°, which means starting
    the primary at P4.
  - The sleeving is reinforced HV sleeving rated ≥ 5 kV [user]: above the 3.51 kV rms test, so the sleeve wall itself
    is the P ↔ S insulation where an S lead passes the primary. The 5 mm past the last P turn is still needed, for the
    creepage from the sleeve's open end back along its surface to the primary. Check that the 5 kV rating is rms (or
    ≥ 5 kV DC with the DC hipot) and that the sleeve is rated for ≥ 130 °C.
- **To PE (heatsink, 2.5 mm)**: the final tape layer plus the gap pad over the turns on the pad face. The primary and
  the secondary both touch that face. Check the pad's breakdown voltage and the 2.5 mm clearance around the pad edges
  and leads.
- **Silk serving counts for nothing** in the insulation: the strands' enamel is functional insulation only. Every
  P ↔ S and winding ↔ PE separation comes from the tape, the sleeves, the pad and distance. The upside is that silk
  soaks up varnish well.
- **Varnish** fills the voids at the sector edges and between the tape and the turns, which helps against partial
  discharge. It does not replace the tape in the insulation count.

**Interwinding capacitance rises in this construction.** The primary lies on 3 tape layers over the core, which is
coupled to the secondary, and against the tape over the S sector sides. Estimate 50–300 pF from P to S [est], more
after varnish (εr about 3–4 instead of air). This does not affect power transfer, but it carries common-mode current
at every switching edge. Measure it (§6) and keep it in mind for the EMI filter.

## 4. Predicted values and uncertainties

| Quantity | Prediction | Range / basis |
|---|---|---|
| Lm, 25 °C | 294 µH | [DS A_L 434.8 nH/N²]; MKF 299 µH. Tolerance ±8 % [est, A_L tolerance not in the bulletin] |
| Lm, 100 °C | 330 µH | +12 % at 100 °C per the bulletin's temperature curve (p. 4) |
| Lsc, transformer terminals | **5.8 µH** | [FD]: 5.34 µH at a 2° gap (5.21–5.27 µH with the 2-layer ID build), 5.84 µH at 4°, 6.52 µH at 6°. With the tape between the windings expect 3–5° |
| Leads (four, twisted pairs) | 0.5 µH | 0.3–0.8 µH [est] |
| Ls total | 6.3 µH (4° gap) | 5.6–7.3 µH; 4 kW at 400/360 V stays within 60° up to about 7.5 µH |
| R_DC per winding, 20 °C, without leads | 14.8 mΩ | [est: 2.47 m, 2.95 mm², +3 % lay] |
| Core loss, 2 kW (any load, ±200 V) | 9.1 W | bulletin formula with the datasheet A_c, 25 °C data. MKF gives 6.4 W (larger geometric A_e). No hot loss data: **6–12 W** |
| Copper loss, 2 kW, 100 °C | 9.8 W (DC 5.7 incl. leads 0.7 m, proximity 4.1) | ±20 % [est]. At 4 kW about 50 W, but only for 1 s (copper heats < 1 K) |
| Total at 2 kW | **19 W** | 15–24 W |
| Core temperature over heatsink, 2 kW | **27 K** | 18–55 K; about 4 K less varnished (the pad dominates; the 3 tape layers under the primary add little) |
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

Ratings below are per switch, for R_off 3R3, from SPICE (step 6) and the TDK data (step 4). **The cards keep 10R
(user 2026-12-02, item 1)**; with 10R the switch loss is higher (2 kW 400/400 V about 2.5 W, 4 kW primary about 20 W)
and the dead time must be longer (item 2):

| Point | Phase | Loss per switch | Notes |
|---|---|---|---|
| 2 kW 400/400 V | 14.6° (16.1° at Ls 6.3 µH) | 1.6–1.7 W | all ZVS at 100 ns dead time |
| 2 kW 450/400 V | — | 3.3 / 1.8 W | all ZVS at 120 ns (100 ns: secondary hard) |
| 4 kW 400/360 V (1 s) | 37° | 11.5 (P) / 8.7 (S) W | turn-off 30 A / 20 A, V_DS max 426 V |
| < 0.5–0.7 kW | — | ≤ 2.3 W | power barely follows phase, one bridge hard (dead-time effect) |

Card and firmware changes:
1. **Decided (user 2026-12-02): R_off stays 10 Ω on both populations; changed on the bench if needed.** The loop
   study rerun for the present layout leaves 3.3 Ω only 2 V under 520 V at 50 A / 450 V (STATUS.md 2026-12-02).
   What 3.3 Ω would give, for the bench decision: R_off 10 Ω → 3.3 Ω on the DAB population, R_on stays 10 Ω. This halves the switch loss (4 kW primary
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
2. **After the secondary (before the tape).** L_S = 294 µH (±8 %); R_DC ≈ 14.8 mΩ plus leads at 20 °C.
3. **After the primary, before the final tape and the varnish.**
   - L_P equals L_S within 1–2 % (equal turns).
   - **Lsc**: measure at the primary terminals with the secondary shorted by a ≤ 3 cm heavy strap at its terminals.
     Expect **about 5.8 µH** (5.3–6.5 µH for a 2–6° gap). Then the reverse (S measured, P shorted): equal within a
     few %.
   - Coupling check: k = √(1 − Lsc / L_P) ≈ 0.990.
   - **P–S capacitance**: LCR between the two shorted windings, 50–300 pF expected [est]. Measure again after
     varnishing.
   - **Hipot** the tape barrier (P shorted to S shorted + core) at **3.51 kV rms for 5 s or 5.0 kV DC** (§3), before
     varnishing, so a bad wrap can still be redone. Ramp up over a few seconds; a DC tester avoids the capacitive
     current of the 50–300 pF. Repeat after varnishing.
4. **Tuning window**: transformer Lsc **4.5–7.0 µH**, so that the total with leads is 5.0–7.5 µH. Above about 7.5 µH,
   4 kW at 400/360 V needs more than 60°. Below about 4.5 µH nothing breaks, but the phase gain rises.
   - Under the tape the secondary is fixed, so **tune with the primary turns only**.
   - **Too high**: close the gaps. Spread each P sector's OD turns to fill its pitch up to the tape on both sides, and
     press the ID layers tight. Then shorten the leads and twist them tighter.
   - **Too low**: open the gaps by bunching each P sector's OD turns towards its centre. The ID stays packed.
   - **Sensitivity** [FD]: about 0.3 µH per degree of unwound gap through the whole cross-section (0.27 µH/° from 2° to
     5°, 0.32 µH/° from 5° to 10°). Moving only the OD turns gives roughly half of that [est]. Re-measure after each
     change.
   - **Coarse step** if needed: going from 6+6 to 5+5 sectors at 26 T raises the leakage by about 25 % [FD]. That
     means rewinding.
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

- **Tape**: regular Kapton 0.05 mm, 3 layers [user]. Qualify the roll with the flat 2-layer test at 3.51 kV rms
  (§3); sleeving reinforced ≥ 5 kV [user], settled.
- **Built-unit calibration**: an LCR Lsc / Lm measurement when it is out, or a phase / power / bus-voltage reading at
  ≥ 1.5 kW for `ls_from_phase.py` now. The latter would also show whether 4 kW has actually been reached at 140 kHz.
- **Firmware**: the dead time used now (per bridge?), and whether the dead time can be scheduled with load.
- **Gate supply** capacity at 140 kHz (≥ 0.19 W per switch needed).
- **Thermal**: gap pad type and thickness, which face touches the pad, the heatsink temperature at 2 kW, and one
  transformer temperature after a 2 kW run.

## 8. Files

| File | What |
|---|---|
| `dab/mas/dab_4kw_microlite_26t_6s6.json` | MAS of the design: MKF custom core (`mkf_mp7109.py`), hand-placed sector coil (52 turns with ID / OD coordinates), litz 1500 × 0.05 (3.4 mm), design requirements, operating points 2 kW 400/400 V and 4 kW 400/360 V (winding currents into the dots: i1 + i2 = magnetising current). Built by `tools/mas_design.py` |
| `out/sweep_4mm.jsonl`, `out/sweep_stock.jsonl` | 4 mm wire and the user's stock litz at 140–200 kHz (§2.0) |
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
