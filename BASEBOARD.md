# Phase 4 – AC PSU baseboard impact (started 2026-11-22)

What the power cards (CONCEPT.md §9–14) change on the AC PSU baseboard. Source: `~/dev/ac_psu_kicad/kicad/ac_psu.kicad_pcb`
(v5 layout branch, read-only here). Nothing in the AC PSU repo has been changed.

## 1. Summary

- **The card zones are already power-stage-only.** Today's footprints in the two strips next to the heatsink walls
  (primary y 57…83, ISO y −72…−46, x 9…124) are:
  - the 12 TO-247s, the 6 gate-card headers, the switch-node terminals and the DAB split caps;
  - a few parts that feed the shunt ADuMs, which move onto the cards anyway.
  - **The six cards drop into the vacated strips without displacing anything else.**
- **The baseboard keeps:** bulk caps, Y caps, DC bus links, the isolators U13 / U16 / U19 / U20 / U21, the DAB
  secondary shunt R64 with U6, the GND–PGND / ISOGND–ISOPGND ties R96 / R97, and the 5 V / 15 V domain supplies.
- **Per card it gets:** two screw terminals (DC+, DC−) for a twisted wire pair and one keyed 2×5 box header for a
  CTRL ribbon, see §7d. No board-to-board joint.
- **Switch-node wiring (user 2026-11-22):** each card's SW leaves on a wire.
  - DAB: SW and MID go straight to the transformer; no DAB switch node on the baseboard.
  - AFE and inverter: the chokes are large toroids on their own heatsink, with 2 mm wire leads soldered to the
    baseboard. The two AFE cards and the two inverter cards each wire their SW to a landing terminal on the
    baseboard (2 AFE wires, 2 inverter wires). The inverter has **one** inductor for the full bridge, so one
    inverter leg lands next to the choke lead and the other goes to the output side directly.
  - So **four small SW islands stay** on the baseboard: a terminal plus the choke-lead or output pads, the same
    roles as today's J5, AFE_OUT1, INU_OUT2 and J7. They no longer reach the heatsink strips, so the Q5_S / Q7_S
    copper near the routing passage goes away.
- **v6, not v5.** This departs from the Proteus netlist, so the parity checks need a deviation list (as for the
  v4 fixes).

## 2. Removed from the baseboard

| Group | Parts | Why |
|---|---|---|
| Switches | Q1–Q12 (C3M0065090D, TO-247-3) | on the cards (IMLT65R020M2H) |
| Gate-card headers | J1, J2, J3, J4, J6, J8 (2×24 1.27 mm, pins 15–48) | replaced by card joints; the 26 gate / source nets per header disappear |
| DAB switch-node Fastons | DAB_PRI_1 / DAB_SEC_1 | the DAB leads go from the card straight to the transformer |
| ~~AFE / inverter SW terminals~~ | **Stay** (user 2026-11-22): J5 (AFE leg 1, REDCUBE M4), AFE_OUT1 (AFE leg 2, Ø4 terminal), INU_OUT2 (inverter leg A, REDCUBE M4), J7 (inverter leg B, REDCUBE M4) | wire landing points for the card SW wires, next to the choke leads / output. J5 and J7 lose R48 / R91 (the shunts move onto the cards), so their nets become the card SW directly. Positions are free on v6 |
| DAB midpoint | C1, C35, C45, C46 (primary), C47–C50 (secondary), Faston DAB_PRI_2 / DAB_SEC_2 | split caps + MID terminal on the DAB cards (14 × 2220 per card) |
| Switch-node current sense | R48 + U5 + D8 + R59 (AFE leg 1); R91 + U4 + D9 + R94 + C55 + C78 (inverter leg B); plus their input filters | the shunt sits in the SW path, which is now on the card; same parts move to the AFE / inverter cards |

The R55 / R50 MDAT series resistors and the ADCLK / INU_ADCLK nets stay. The card's MDAT / MCLK pins connect to
them.

## 3. Card positions and leg order

Three 33 mm cards per wall at a 34 mm pitch, over today's TO-247 span (x 15.2…117.3). Centres are x ≈ 32.2, 66.2
and 100.2. (Back from the 42 mm / PETC variant, which lasted one step; §7d.)

| Wall | x 32.2 | x 66.2 | x 100.2 |
|---|---|---|---|
| Primary (y 83, P) | AFE leg 1 (Q1 / Q2) | AFE leg 2 (Q3 / Q4) | DAB primary (Q9 / Q10) |
| ISO (y −71.7, I) | inverter leg B (Q7 / Q8) | inverter leg A (Q5 / Q6) | DAB secondary (Q11 / Q12) |

- The DAB cards stay where Q9–Q12 are today.
- AFE leg 1 and inverter leg B go on the left, the side where their sense parts (R48 / U5, R91 / U4) and the
  output terminals J5 / J7 are today. This keeps the MDAT / clock routing short. The order is otherwise free:
  the switch-node wires now leave from the cards.
- **Baseboard terminals and headers:** position free. They must sit outside the card's back-side envelope (about
  4…24 mm from the wall above 4 mm height), e.g. about 30 mm from the wall: primary row y ≈ 55, ISO row y ≈ −43.7.
  Keep the DC+ / DC− terminal pair close to the bulk caps, so the wire pair is short (5–10 cm).

## 4. Card joint pinout and net map

Connection (§7d): DC+ and DC− on M3 screw terminals with a twisted wire pair; CTRL on a keyed 2×5 1.27 mm box
header with a ribbon to the same header on the baseboard (DC− domain). Pin numbers below are functional; the
physical order should interleave GND between the fast signals (PWM, MCLK / MDAT).

| CTRL pin | Function | AFE 1 | AFE 2 | DAB pri | INV B | INV A | DAB sec |
|---|---|---|---|---|---|---|---|
| 1 | PWM_HI | PWM_G1 | PWM_G3 | DAB_PWM_PRI_HI | PWM_Q7 | PWM_Q5 | DAB_PWM_HI_SEC |
| 2 | PWM_LO | PWM_G2 | PWM_G4 | DAB_PWM_PRI_LO | PWM_Q8 | PWM_Q6 | DAB_PWM_LO_SEC |
| 3 | PWM_TRANS | PWM_TRANS1 | PWM_TRANS2 | PWM_TRANS3 | PWM_TRANS6 | PWM_TRANS5 | PWM_TRANS4 |
| 4 | 15 V | 15V | 15V | 15V | 15V_ISO | 15V_ISO | 15V_ISO |
| 5 | 5 V | 5V | 5V | 5V | 5V_ISOL | 5V_ISOL | 5V_ISOL |
| 6 | GND | GND | GND | GND | ISOGND | ISOGND | ISOGND |
| 7 | MDAT | → R55 → MDATA | n.c. | n.c. | → R50 → MDATA_INU | n.c. | n.c. |
| 8 | MCLK | ADCLK | n.c. | n.c. | INU_ADCLK | n.c. | n.c. |
| 9 | OC (option) | n.c. | n.c. | n.c. | n.c. | n.c. | n.c. |
| 10 | spare | n.c. | n.c. | n.c. | n.c. | n.c. | n.c. (U6 now fed from a 15V_ISO regulator) |

| Terminal | AFE 1 / AFE 2 / DAB pri | INV B / INV A | DAB sec |
|---|---|---|---|
| DC+ | DC+ | ISODC+ | ISODC+ |
| DC− | PGND | ISOPGND | DAB_GROUND (→ R64 → ISOPGND, as today) |

- **Isolator channels do not change.** U13 / U16 (P) and U19 / U20 (I) already carry exactly these PWM and
  PWM_TRANS nets; only their destinations move from the old headers to the card joints.
- PWM_TRANS1…6 keep one transformer drive per card. Today they are split by gate card: TRANS1 AFE lows, TRANS2 AFE
  highs, TRANS5 inverter lows, TRANS6 inverter highs. Now each card owns one.
- MDAT / MCLK on AFE 2 and INV A stay unconnected. The card footprint is there if a second leg ever gets current
  sense, which would need a new isolator channel.

## 5. Copper and clearances on the baseboard

- **DC+ / PGND:** pours from the bulk caps (C11, C12, C79) and Y cap C7 to the three primary-row DC+ / DC− slots.
  ISODC+ / ISOPGND from the ISO bulk caps (C8, C61, C72) through the BUSP / BUSN wire links to the ISO-row slots.
  - The local HF decoupling is on the cards, so the pours and wires carry the DC-link current: up to about 50 A
    peak and 20 A RMS on the inverter cards. Pours now end at the terminal pairs instead of at the wall.
- **Terminal to terminal:** keep ≥ 2.5 mm (functional, 450 V) between the DC+ and DC− terminal pads and lugs on
  the baseboard, and keep the CTRL header away from DC+. Use insulated ring lugs.
- **PE:** the heatsink wall sits 2 mm beyond the board edge. With wired cards there is no power copper near the
  edge: keep ≥ 2.5 mm creepage (basic) from any DC copper to the board edge.
- **Freed area:** the 12 TO-247 footprints, 6 × 48-pin headers, switch-node pours, DAB split caps, 2 REDCUBE M4
  terminals, 2 Ø4 terminals and 4 Fastons. Routing in both strips loses all gate / source nets. The CTRL nets need
  only 8–10 pins per card.

## 6. Items to decide

1. ~~v5 vs v6~~ **Decided 2026-11-22: abandon the TO-247 layout (v5 most likely would not route); the next
   baseboard carries the power cards.**
2. ~~Wall position~~ **Measured by the user: about 2 mm from the board edge to the heatsink face.** See §7.
3. ~~U6 supply~~ **Decided 2026-11-22: a small regulator from 15V_ISO on the baseboard** (U6 side 1 sits at
   DAB_GROUND / ISOPGND potential). The card's VSDM pin (CTRL 10) is dropped; R75's input moves to the new regulator.
4. **Wire routing, DAB (user 2026-11-22):** the DAB card SW and MID leads go **directly to the transformer**. The
   DAB has no separate AC inductor; only the transformer's leakage inductance limits current. The transformer is
   the off-board toroid standing against the heatsink wall, so the leads are short.
   - Overcurrent consequence: on a DAB fault the current rises at V / L_leak, e.g. 400 V / 20 µH = 20 A/µs. With
     the about 1 µs FPGA short-sinc latency (§12), that is roughly 20–30 A of overshoot past the trip level.
   - Only the secondary has a sensor (R64 / U6, DC− path); the primary card has none, as today.
   - **User 2026-11-22: the transformer is wound with enough leakage that no external inductor is needed.** No
     primary-side sensor is planned; the DAB primary card keeps the shunt + ADuM7701 footprint unfitted, as an
     option.
   - **AFE and inverter (user 2026-11-22):** card SW wire to a baseboard landing terminal, where the choke's 2 mm
     leads are soldered. One inductor for the whole inverter. See §1.

## 7. Joint geometry with a 2 mm edge-to-wall gap (2026-11-22)

- Card side A is 2.55 mm from the heatsink face (TIM 0.25 + TOLT 2.3), side B 4.15 mm. An in-plane soldered tab
  (card centre line at 3.35 mm, slot ±1 mm, plated ring ±1 mm) would reach 1.35–5.35 mm from the wall. The board
  edge is at 2 mm, so **in-plane tabs do not fit.**
- **New joint:** right-angle power contacts and a right-angle 2×5 header, soldered on side B at the bottom of the
  card. They bend down into the baseboard about 6–9 mm from the wall, i.e. 4–7 mm inside the board edge.
  - Creepage from DC copper to the PE wall: along the board to its edge (≥ 3 mm) plus the 2 mm gap. That clears
    2.5 mm basic.
- **Parts search:** survey/joint_parts.md. The candidates are right-angle high-current pins or headers, a
  right-angle board-to-board power connector, or a bent copper bus tab. Need ≥ 25 A RMS / 50 A peak per net.
- **Alternative if no part fits:** an aluminium spacer block (PE side, under the TIM) about 3 mm thick between the
  TOLTs and the wall. That moves the card 3 mm away, so the in-plane tabs fit again. It costs a part per card and
  a little thermal resistance, and shrinks the back-side height from 19 mm to 16 mm.

### 7a. Joint part candidates (survey/joint_parts.md, 2026-11-22)

1. **Samtec PowerStrip/40, PET-02 right-angle (card) + PES-02 vertical (baseboard):** one blade per net.
   - 6.35 mm pitch, 58.7 A per blade, 636 VDC, 3.66 mm creepage [DS]. About 2× margin on 25 A RMS / 50 A peak.
   - Pluggable again, which is useful while developing.
   - The combined power + signal version (PETC) is ≥ 39.4 mm, too wide, so add a separate right-angle 2×5:
     **Würth 61301021021** (2.54 mm THT right-angle, 3 A) [DS].
   - Width estimate: PET-02 about 16 mm + gap + header about 12.7 mm ≈ 30 mm of 33. **Confirm against the Samtec
     drawing**, and check that the PES holes land 6–9 mm from the wall.
2. **Soldered, no connector:** a formed tinned copper strip (about 6 × 0.8 mm) per net, soldered to the card's back
   and into a baseboard slot. No catalogue part was found; it is custom or DIY.
3. **Rated catalogue parts, screwed:** Würth WP-SMRA 7466300R (SMT right-angle on the card) + WP-THRBU 74650173
   (THR M3 thread in the baseboard), 50 A each [DS / MFR-web].
- **Rejected:** Mill-Max 3780 (no current rating), Würth WR-PHD (3 A), Keystone (15 A), Samtec mPOWER (2.2 mm
  creepage), PowerStrip/30 combo (353 VDC), Molex Ten60 (DC rating unclear).

### 7b. Samtec PowerStrip/40 drawing check (2026-11-22)

Drawings in `reference/datasheets/samtec_*` (PET-RA print Rev K + footprint Rev C, PES-VT print Rev J + footprint
Rev C, mated views Rev A, product spec Rev F).

| Item | Value (2 positions) | Consequence |
|---|---|---|
| PET-RA length along the card edge | **29.21** (-NL, no latch ears) / 31.21 with ears | uses almost all of the 33 mm card. **No room for a 2×5 signal header beside it** (my 16 mm estimate was wrong) |
| PET-RA height above card side B | 12.50 (mated view) | 4.15 + 12.5 = 16.7 mm from the wall: inside the 22–25 mm depth |
| PET tails on the card | 8 × Ø1.32 PTH per blade (2 × 4 at 2.54), rows 5.08…12.70 from the card edge | the PET occupies the bottom 13 mm of side B |
| Mated: card edge above the baseboard | **15.60** (max 19.35) | the card bottom moves from 4 to 15.6 mm. The card becomes about 46 mm tall (15.6 → 62). The two-TOLT stack still fits: LS centre about 32, HS about 49, bars clear of the PET rear at 27.9 |
| PES-VT on the baseboard | 29.21 × 12.00, body 12.64 tall (guide posts 17.04), 8 × Ø1.32 per blade | blade-entry centre line relative to the footprint is not on the drawing. The PES must stay ≥ 2.5 mm creepage from the board edge (the wall is 2 mm beyond) |
| Rating | 50 A per contact (spec), 450 VAC / 636 VDC (web), clearance 3.31, creepage 3.66, DWV 1350 VAC | OK for 25 A RMS / 50 A peak, 450 V DC |
| Power + signal version (PETC) | ≥ 39.37 mm long | needs a card ≥ about 40 mm wide |

**The signal header problem:** with the card edge 15.6 mm above the baseboard, a separate right-angle 2×5 would
also have to bridge 15.6 mm (an elevated socket). There is no width for it anyway.

Options:
1. **Wider cards (about 41–42 mm, pitch about 43 mm, about 129 mm per wall instead of 102):** use PETC
   (power + signals in one connector). This is the cleanest, if the heatsink walls are long enough.
2. **Keep 33 mm, power-only PET-02-NL:** signals go by a short ribbon or flex from side B to a baseboard header.
3. **Drop the Samtec:**
   - formed copper strips (soldered), or Würth WP-SMRA + WP-THRBU (screwed);
   - plus a right-angle 2×5 (Würth 61301021021);
   - the card bottom stays about 4 mm above the baseboard.

### 7c. Decision: 42 mm cards with Samtec PETC (user 2026-11-22)

Catalogue: `reference/datasheets/samtec_PETC_catalog.pdf` (F-226). Part numbers: card **PETC-01-12-01-01-L-RA**,
baseboard **PESC-01-12-01-01-L-VT**. Plating and tail options still to confirm.

| Item | Value | Note |
|---|---|---|
| Layout | power – 12 signal – power: one power blade at each end, 2 × 6 signal pins at 2.54 mm between them | DC+ and DC− are at opposite ends, so the signal block separates them |
| Length | **39.37 mm** | 1.3 mm margin each side on a 42 mm card |
| Power blade | **31 A** (1 pin powered), 650 VAC / 920 VDC | Lower than PET's 58.7 A. 25 A RMS inverter = 81 % of rating, about 20 K contact rise if the rating is the usual 30 K rise. DAB 20 A = 65 %. The 50 A recurring peak is short; RMS sets the heating |
| Signal pins | 5.7 A (4 powered), 450 VAC / 636 VDC | 10 used, 2 spare |
| Creepage / clearance | 3.66 / 3.31 mm | ≥ 2.5 mm functional |
| Mated height | card edge **15.6 mm** above the baseboard, assumed the same as PET/PES (same contact system) | **Confirm on the PETC-RA / PESC-VT prints** |
| Card | 42 × 46.4 mm (15.6 → 62), LS centre 32.0, HS centre 49.0 | PETC tail zone is the bottom 13 mm of side B (top at 28.6); LS press bar 29…35 clears it |
| Side B layout | top band: gate transformer, IXDD609, HS driver, 4 MLCC. Between the bars: SW M3 terminal, MID / shunt + ADuM7701, 6 × 2220 split caps (DAB). LS driver beside the LS bar end | rough fit in the sketch, not a placement |

**Open:**
1. **PETC-RA and PESC-VT prints.** The print download from Samtec returned 403. Needed: blade and signal tail
   positions, the PESC contact line from the wall (the sketch assumes 10.4 mm), the mated height, and whether
   `-RA` needs the `-SD` screw-down or `-LC` locking-clip option. In the power-only catalogue, right-angle requires
   `-SD`; screw ears may lengthen the part past 39.37 mm.
2. **Power blade rating** at 25 A RMS: ask Samtec for the current derating curve if the inverter target stays
   at 25 A.
3. The heatsink walls must take 129 mm of cards (x −11.7…117.3 in the sketch).

### 7d. Decision: wires and screw terminals (user 2026-11-22)

Supersedes §7c (42 mm / PETC; Samtec parts are hard to buy) and the joint options in §7–7b. The card has no
board-to-board joint; it hangs on its four heatsink clamp screws.

- **DC+ / DC−:** M3 screw terminals (REDCUBE-type, same family as the SW terminal) side by side at the bottom of
  side B, at about 17 mm height. The DC+ copper runs up to the HS drain row on an inner layer. A twisted pair of
  4 mm² wires, 5–10 cm, with insulated ring lugs, goes to a matching terminal pair on the baseboard.
  - **Reverse polarity:** a swapped pair shorts the bulk caps through both body diodes. **User 2026-11-22: same
    M3 terminals for both for now** (marking / wire colours only); different stud sizes can be added later.
  - **Wire inductance:** about 50–100 nH. The commutation loop stays on the card (630 V MLCCs under the press
    bars), so the wires carry only the low-frequency DC-link current. Local bus capacitance on the card must keep
    the wire L–C resonance well above the switching frequency: 100 nH with 2 µF ≈ 350 kHz. On AFE / inverter cards
    the 6 × 2220 pattern can hold bus caps; aim for about 3–5 µF effective at 400 V. DAB cards: 60–120 kHz (user), see
    CONCEPT.md §18: resonance about 0.5–0.7 MHz, keep the pair ≤ 5 cm and fit an RC damper footprint.
- **CTRL:** keyed 2×5 1.27 mm box header on the card (bottom edge, side B), ribbon cable to the same header on the
  baseboard. Interleave GND between PWM and the MDAT / MCLK pins.
- **Card:** back to 33 × 58 mm (4 → 62 mm), LS centre 27.2, HS centre 44.2, 34 mm pitch over today's span.
  - Side B rough fit: top band gate transformer, HS driver, MLCCs; between the bars the SW terminal and the 6 × 2220
    split / bus caps; bottom band DC+, DC−, MID (DAB) or shunt + ADuM7701 (AFE, inverter), the ribbon header, LS
    driver and IXDD609. The bottom band is tight; the ADuM7701 (SOIC-16W) may have to move to the top band.
- **Baseboard:** terminal pairs and headers about 30 mm from the wall (position free), close to the bulk caps.
- **Clamp:** the clamp alone carries the card and the wire forces; route the wires so they do not pull on the card.
