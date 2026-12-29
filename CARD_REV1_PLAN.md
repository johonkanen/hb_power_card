# Half-bridge power card rev 1: draft plan (for the Opus 5.5 worker)

Written 2026-11-22 by Claude Fable 5.2, who takes the design decisions for this draft. This is RESEARCH.md
phase 5. The matching baseboard plan is `~/dev/ac_psu_kicad-v6/V6_PLAN.md`. Do the card first: it fixes the
interface the baseboard needs.

## 1. Goal

A first draft of the card in KiCad 10.0.7: schematic, footprints, placed and routed board, ERC and DRC clean, a
BOM with stock, and renders the user can review. One PCB, three populations (AFE / inverter with current sense,
AFE / inverter plain, DAB). It is a draft: nothing is ordered and nothing is pushed.

## 2. Read first

1. `RESEARCH.md` §6 (the closed phase 4 decisions).
2. `CONCEPT.md` §2–5, §11–15, §17–18. Later sections supersede earlier ones; §6, §9 (joint part), §10
   (UCC21750) and §16 are superseded.
3. `BASEBOARD.md` §3, §4, §7d.
4. `sketch/gen.py`: the geometry constants are the source for the card outline, package centres and clamp screws.
5. `~/dev/ac_psu_gate_drive` (kicad/, lib/, tools/sheets/): today's gate card with the Si8271, IXDD609 and EE10
   supply. Reuse its circuit, symbols and footprints.
6. `~/dev/ac_psu_kicad-v6`: `tools/sheets/_common.py` (schematic builder), `tools/p2k` (KiCad AppImage wrapper:
   `tools/p2k/bin/kipy`), `tools/drc.py`, `tools/erc.sh`, and sheet 8 for the ADuM7701 circuits of U4 / U5.
7. `reference/datasheets/infineon-imlt65r020m2h-datasheet-en.pdf` for the TOLT footprint and pinout.

## 2a. Environment (facts that are not in the repo)

- KiCad 10.0.7 exists only as `~/kicad/kicad-10.0.7-x86_64.AppImage`. Do not run it directly (the GUI hangs).
  This repo has no tooling yet: use `~/dev/ac_psu_kicad-v6/tools/p2k/bin/kipy` (pcbnew Python) and copy the
  pattern of that repo's `tools/erc.sh`, `tools/drc.py` and render scripts. p2k is the submodule
  `https://github.com/johonkanen/proteus2kicad.git`; add it here the same way if that is simpler.
- pcbnew traps met so far are in `~/dev/ac_psu_kicad-v6/STATUS.md` and V6_PLAN.md §3.
- The clamp-screw heights are not a named constant in `sketch/gen.py`: read them from the press-bar drawing code
  (bars 6 mm tall starting 3 mm above each package centre line in that drawing) and record the values you use.

## 3. Working rules

- Work in this worktree (`~/dev/hb_power_card-rev1`, branch `card-rev1`). Commit each step. Do not push, do not
  order, do not change `main`.
- The KiCad files are generated: schematic by `tools/sheets/*.py`, footprints by a generator script, board by
  placement and copper scripts with fixed seeds, as in ac_psu_kicad. Add a `tools/check_all.sh` (generators up to
  date, ERC, DRC with schematic parity, clearance check of §6).
- Keep a `STATUS.md` in the style of ac_psu_kicad: newest entry on top, what was done, what was checked, what is
  open.
- A choice this plan does not cover: take the option that keeps the draft moving, and record it in STATUS.md under
  "Decisions taken by the worker" with the reason. Things you could not verify go under "To verify".
- Stop and ask only if a decision in §4–§5 turns out to be impossible, or the card cannot keep 33 × 58 mm.
- Look at a render of every layer after each placement or routing step.

## 4. Decisions: circuit

| Item | Decision |
|---|---|
| Switch | 2 × IMLT65R020M2H (TOLT, top-side cooled), both on side A, stacked: HS above LS |
| Driver | 2 × SI8271DB-IS (as on the gate cards), split outputs, R_G,on / R_G,off 0805 pairs, gate-source 10 k and an 0603 clamp footprint at each gate. Check the UVLO of the DB variant against the +18 / −3 V rail (21 V across VDD–GND of the driver) |
| Gate rails | +18 V / −3 V: rectified secondary about 21 V, split by an 18 V zener (MMSZ5248B class). Add an unfitted TL431 footprint on the positive rail of each supply |
| Gate supply | PWM_TRANS → buffer → EE10 transformer with two secondaries (HS, LS), the circuit of the gate card. Reuse the EE10 footprint; turns are a winding note in the BOM (about 8 % more secondary turns) |
| Buffer | **IXDN609SIATR (SOIC-8)** in place of the IXDD609D2 (no stock at JLC). If the gate card uses the IXDD's enable pin for anything but a tie to the supply, record it and keep the function with a resistor |
| Decoupling | 6 × 630 V X7R 1210, 100 nF, DC+ to DC−, on side B behind the stack, via arrays into both planes |
| Cap bank | 8 × 2220 footprints: 4 from DC+ to MID, 4 from MID to DC−. Part C5750X6S2W225K250KA |
| MID balance | 2 × 1 MΩ 1206 footprints, DC+–MID and MID–DC− |
| RC damper | 1 × 2512 (0.3 Ω) in series with 2 × 1812 630 V footprints, DC+ to DC−, unfitted |
| Current sense | 4-terminal shunt (the footprint and part of R48 on the baseboard, 2 mΩ) in series between the switch-node copper and the SW terminal, ADuM7701-8BRIZ with the input filter and LDO of today's U5 circuit. Side 1 is fed from the HS gate-supply secondary. Side 2 (MDAT, MCLK) is in the DC− domain |
| Terminals | 4 × M3 screw terminal on side B: DC+, DC−, SW, MID. First choice Würth REDCUBE THR M3 **74650173**; read its datasheet for the footprint, height and current. If it does not fit, pick another M3 REDCUBE and record it. Same part for all four |
| CTRL header | keyed, shrouded 2×5 at 1.27 mm, vertical, SMD or THT, on side B at the bottom edge. Pick an in-stock part and record it |
| Not on the card | DESAT, NTC, Y caps, any CTRL isolation barrier (it is on the baseboard) |

### CTRL header pinout (fixed; the baseboard uses the same, the ribbon is 1:1)

| Pin | Net | Pin | Net |
|---|---|---|---|
| 1 | PWM_HI | 2 | GND |
| 3 | PWM_LO | 4 | GND |
| 5 | PWM_TRANS | 6 | 15V |
| 7 | 5V | 8 | MCLK |
| 9 | GND | 10 | MDAT |

- GND is the card's DC− domain reference; on the card it joins DC− at one point near the LS driver.
- The OC and spare pins of BASEBOARD.md §4 are dropped: overcurrent is in the FPGA, and the three grounds separate
  the PWM, transformer drive and sigma-delta lines on the ribbon.
- Series 33 Ω on MDAT at the card; 100 nF + 10 µF on 15V and 5V at the header.

### Populations

| Variant | Cards | Fitted | Not fitted |
|---|---|---|---|
| Sense | AFE leg 1, inverter leg B | shunt, ADuM7701 and its supply, 8 × 2220 as series pairs with both 1 MΩ | MID terminal, damper |
| Plain | AFE leg 2, inverter leg A | as Sense, but a soldered copper link across the shunt pads and no ADuM7701 parts | MID terminal, damper |
| DAB | DAB primary, DAB secondary | 6 × 2220 (3 per half), MID terminal, copper link across the shunt pads | ADuM7701 parts, 4th cap per half, damper (the 1 MΩ pair is fitted since 2026-12-29) |

The schematic carries the variants as KiCad design variants or as a `variant` field per part; the BOM script writes
one BOM per variant.

## 5. Decisions: board

| Item | Decision |
|---|---|
| Outline | 33.0 × 58.0 mm (**61.0 mm since 2026-11-23, §9**), 1.6 mm. Origin at the bottom-left corner seen from side B. The card bottom edge is 4.0 mm above the baseboard |
| Packages | LS centre 23.2 mm and HS centre 40.2 mm above the card bottom edge, on the card centre line, lead rows horizontal |
| Clamp | 4 × M2.5 clearance holes (2.7 mm, unplated) at ±12.5 mm from the centre line, at the two press-bar heights of `sketch/gen.py`. Keep 2.5 mm from every copper feature to a 5.5 mm circle around each hole (screw head and spacer, PE). Press-bar strips on side B behind both package centres: 6 mm wide, no parts, no vias under the bar feet |
| Stackup | 4 layers, JLC04161H-7628, **2 oz outer, 1 oz inner**. Check on JLC's capability page that this stack is offered with 2 oz outer copper; if not, record what is and use it |
| Layers | F.Cu = side A: TOLT pads and DC+ / SW / DC− pours. In1: DC− plane. In2: DC+ plane under the caps, SW under the HS driver area. B.Cu = side B: every other part |
| Side A | only the two TOLTs. The insulating pad covers the whole face |
| Side B height | ≤ 18 mm |
| Side B bands | top: EE10, buffer, HS driver and supply, 1210 MLCCs. Between the press bars: SW terminal, shunt, cap bank. Bottom: DC+ and DC− terminals side by side (centres about 13 mm above the card bottom), MID terminal, CTRL header, LS driver and supply. If the ADuM7701 does not fit beside the shunt, it goes in the top band |
| Rules | track / space 0.2 / 0.2 mm, via 0.6 / 0.3 mm, vias in the power pours 0.8 / 0.4 mm |

## 6. Clearances (check by script)

| Between | Outer layers | Inner layers |
|---|---|---|
| DC+, SW (with the HS driver side, HS supply secondary, ADuM side 1), DC− (with CTRL) | 2.5 mm | 1.0 mm |
| Any copper and the clamp holes (PE) | 2.5 mm to the 5.5 mm circle | same |
| Any power copper and the card edge | 1.0 mm | 1.0 mm |

The Si8271 narrow body and the transformer are functional isolation only; under them the gap is the package gap.

## 7. Steps

1. Tooling: copy or reference the schematic builder and checks, generate symbols and footprints (TOLT from the
   datasheet drawing; check a render against the drawing).
2. Schematic, three sheets (power stage and caps, gate drive and supply, current sense and header). ERC clean.
3. BOM with JLC / DigiKey stock per part, per variant.
4. Placement by script. Render both sides; check heights and the clamp, bar and clearance rules.
5. Copper: pours and planes by script, gate loops and signals by script or with KRT
   (`~/dev/efinix_soc_board/AGENTIC_PCB_ROUTING.md`). Gate loops short and not crossing the power loop; Kelvin
   source returns as pairs with the gate tracks.
6. DRC 0 errors, 0 unconnected, parity 0. Commutation-loop inductance estimate from the final geometry.
7. STATUS.md with the review list for the user: renders, the "To verify" items, what the prototype must measure.

## 9. Changes made while the card was drawn (2026-11-23; STATUS.md has the reasons)

- User: low parts go on side A; bank 6 × 2220, no RC damper footprint.
- Worker: terminals Würth **7462810** (press-fit M3, 5 × 5 mm); header Samtec **SHF-105-01-L-D-TH**; transformer on the
  Würth EP7 SMD bobbin; side-B bands as in STATUS.md; no TL431 footprint on the HS rail; a 3.3 V regulator for the
  ADuM7701 logic side; MID keeps 1.5 mm to DC+ / DC−.
- Fable 2026-11-23: outline **33 × 61 mm** (3 mm added at the top edge; bottom edge, package centres and clamp
  holes unchanged); D11 on side B at T1; D13 at the gate pins; no TL431 footprint on either rail.
- §8 for the baseboard: the pinout is unchanged; the terminal part is 7462810 and the header SHF-105-01-L-D-TH.

## 8. Interface summary for the baseboard

- Per card: one 2×5 1.27 mm header with the pinout of §4, two M3 terminals (DC+, DC−).
- SW (and MID on the DAB cards) leave the card on wires.
- If any of this changes while the card is drawn, change it here first, then in V6_PLAN.md.

## 10. Current sense leaves the card; MID lead is soldered (user 2026-11-23)

The high-side driver corner did not route in three passes (29 connections open at 40eebc3). The user decided:

**Current sense moves to the baseboard.**
- Removed from the card: shunt R4, ADuM7701 U6, its input filter, the VDD1 feed (R50, D50 and their capacitors), the
  3.3 V regulator U7, R53, and the nets MCLK / MDAT. The switch-node copper goes straight to the SW terminal J3.
- CTRL header pins 8 and 10 are not connected on the card (reserved). The pinout of §4 is otherwise unchanged.
- **Two populations only:** Standard (AFE and inverter legs) and DAB. The Sense variant is gone.
- **The HS driver U1 moves into the middle band, beside Q1's gate pin**, with its rail capacitors, clamps and gate
  resistors. Side B is preferred now that the shunt and U6 are gone; side A is allowed. Its inputs (PWM_HI, 5V, GND)
  come up from the header and no longer pass the HS bar. Only the transformer secondary (HS_TA / HS_TB, or the
  rectified rails, whichever is easier) crosses the HS bar from T1.
- Aim for an HS gate loop about as short as the LS one. Report both lengths.
- Card height: 33 × 61 mm stays allowed; go back to 58 only if it costs nothing.

**MID on the DAB cards is a soldered lead.**
- J4 (M3 terminal) is removed. In its place: one plated hole for the transformer's MID fly lead, 2.6 mm finished (3.0 mm since 2026-12-23)
  hole, 5 mm pad, net MID, on the MID copper of the bank, at least 5 mm from the centres of J1 and J2 so their lugs
  stay free. Fitted (soldered) on DAB cards only.
- The split capacitors stay on the DAB card. SW keeps its M3 terminal on every card.

**Next pass:** re-place the middle and top bands for this, keep what already routes in the bottom band, then route
with the drawn-first order (gate pairs, rails, GND copper, then the router). After 0 unconnected and DRC clean:
damper footprint if it fits untouched, loop estimates, SPICE netlist (§9 of STATUS and the planning messages).

### 10a. As drawn (worker, 2026-11-23)

Card 33 x 58 mm. MID hole pad 4.6 mm. R21 / R22 0603. T1 pins: 4 LS_TA, 5 LS_TB. LS driver turned with its outputs
towards Q2's gate. HS rail capacitors and clamps on side A behind U1. Details and reasons: STATUS.md, top entry.
