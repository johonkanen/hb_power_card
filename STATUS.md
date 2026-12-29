# Status: half-bridge power card rev 1

Plan: `CARD_REV1_PLAN.md`. Branch `main` (the version to order; work branches `card-rev1`, `dab-4kw`). Newest entry on top.


## 2026-12-29: balance resistors on the DAB cards too, one assembly order (Claude Opus 5.6)

User: the DAB cards need R1 / R2 as well, so that the split capacitors are balanced when the DAB is first started. They are now fitted on every
card. No copper or placement change. JLC's files are the same for all six cards, so `make_fab.sh` writes one set; only J4 (DAB lead) differs.

- Nothing else sets MID while the DAB is off: the baseboard has no load on the DAB cards' SW or MID.
- The resistors carry 225 uA at 450 V, 50 mW each. Q1 / Q2 leakage is 1 uA typical, 75 uA at most (25 C, 650 V): at most about 37 V of offset.
- Time constant: 500 kOhm x 13.2 uF = 6.6 s nominal, shorter with the capacitors' loss of capacitance under bias.

## 2026-12-28: T1 through-hole again (Claude Opus 5.6)

The user tried the bent pins: the bobbin breaks or the pins come loose. T1 is now a lying EE10 bobbin through the card, its pins trimmed
to at most 0.7 mm on side A, with an oversized insulating pad towards the heatsink (user's decision). `fab/ORDER.md`, Winding T1.

- New footprint: 7 holes of 1.0 mm (pitch 2.5, rows 10.4) and wire hole 9 (0.6 mm). T1 moved 0.2 mm; no other part moved (`tools/t1_tht.py`).
- **New pin assignment.** The lower row is the high side alone (7 HS_TA, 6 HS_TB, 5 HS_KS), the upper row 1 TR_P2, 2 LS_TA, 3 LS_KS, 4 LS_TB;
  the primary's end TR_P1 goes as a wire into hole 9. Pin 8 is cut off (it would stand 1.6 mm from the DC+ pour of side A). The low side next to
  the high side at 1.85 mm (pads 5 and 6 of the bent version) is gone.
- High side to every other group: 4.1 mm on side A, 2.73 mm on side B, 1.0 mm inside. Pins to the clamp screw circle at least 2.5 mm.
- The LS lanes end on In1 in the pins (three vias fewer); 15V and PWM_TRANS turn off earlier on In2 beside pin 1.
- Turns, sense and simulation unchanged. All checks pass, 0 unconnected; 3D assembly with a 11 x 13 x 12 mm body: no new contact.
- To verify: the kit's real sizes (nothing measured yet).

## 2026-12-28: T1 bobbin chosen: lying EE10, rows 10.4 mm apart (Claude Opus 5.6)

Text only (`fab/ORDER.md`, Winding T1); board and footprint unchanged. AliExpress kit, 4 + 4 pins, 2.5 mm pitch, pins bent inwards.
Calculated: about 1 mm of pin flat on the pad (a little more than with rows of 10.16 mm), 0.5 mm of pad outside the pin. A body
of 13 mm across the rows x 11 mm x 12 mm high keeps at least 1 mm to everything outside its card in the 3D assembly and does not reach
the press bar. Not measured, bent or wound yet.

## 2026-12-26: T1 on an EE10 with its pins bent flat (merged to `main`, Claude Opus 5.6)

Replaces the ER 11/5 (entry below): the core of the built unit, wound on a through-hole bobbin that is soldered flat like an SMD part.

- New footprint (4 + 4 pads of 2.6 mm, 12.0 over the pads) and redrawn T1 tracks (`tools/t1_ee10.py`); no other part moved. DRC clean, 0 unconnected.
- One set of pads for two bobbins: rows 10.16 mm apart (the old gate board's holes) with the pins bent inwards, about 1 mm of pin flat on
  the pad and 0.6 mm of pad outside it; or rows 8.0 mm apart (TDK BE10-118CPSFR) with the pins bent outwards. Calculated for
  0.5 to 0.6 mm pins. **The bobbins to be used are not measured** (4 + 4 pins, body at most 11 x 11 mm).
- 2.64 mm from the pads to the clamp screw H3. All tracks keep 2.5 mm between the high side and the rest. Pads 5 (LS_TA) and 6
  (HS_TA) are 1.85 mm apart: eight winding ends on eight pins leave no free pin between them. No DRC rule covers this (pads of one part).
- Turns 10 : 20 + 4 instead of 8 : 16 + 3: the EE10's AL is lower (850 nH), and with 8 turns the 18 V zeners took 64 mW at
  16.5 V in (172 mW with a core at -25 %, rated 200 mW). Now 19 mW (56 mW). Rails +15.2 / 16.2 / 18.0 V, -3.1 / -3.5 / -3.7 V.
- About 12 mm high instead of 6 (18 mm allowed on side B).
- Not tried: bending the pins, winding one and soldering it.

## 2026-12-26: T1 on an ER 11/5 bobbin (merged to `main`, Claude Opus 5.6)

The Wuerth EP7 bobbin 070-7148 has no distributor stock. T1 is now a TDK ER 11/5 (bobbin B65526B1010T001, core
B65525J0000R087, yoke B65526A2000X000; all at DigiKey). Circuit and turns (8, 16 + 3) unchanged.

- New footprint, its tracks redrawn (`tools/t1_er11.py`), no other part moved. 0 unconnected, DRC clean.
- The HS secondary has the lower pad row to itself; LS secondary and primary are on the upper row. The 1.3 mm exception
  between HS_TA and LS_TB (DRC rule "T1 pin row") is gone.
- Pads 0.9 x 1.25 mm instead of TDK's 1.2 x 1.5, for 2.5 mm to the clamp screw H3 (2.56) and 0.35 mm to the card edge. Pins 6
  and 7 have no pads and are cut off. 1.1 mm between the pads of the primary and the LS secondary (1.33 before; control ground
  against DC-, joined on the baseboard).
- `sim/gate_supply.py` with 1200 nH: +15.1 / 16.1 / 17.9 V, zeners at most 4 mW (27 mW at the low end of the core's tolerance).
- Not tried: winding one and soldering it.

## 2026-12-26: fixes after the second review (Claude Opus 5.6)

No copper change.

- **T1: the primary is wound the other way round** (start on pad 2) and the turns stay 16 + 3. The turns of 2026-12-23 were
  worked out for 50 % duty; the FPGA runs 44 %, which put 0.4-1.7 W into the 200 mW zeners D13 / D23. Now +15.2 to +17.9 V and
  -2.9 to -3.6 V without zener current (`sim/gate_supply.py`). The winding table in `fab/ORDER.md` named the wrong pin as
  the tap, and the note on sheet 2 still had 19 turns and a wrong low-side winding: one table now, sheet and order notes agree.
- **`fab/make_cpl.py`: SOD-323 diodes need no correction** (was 180 degrees: all eight would have been placed backwards).
  JLC's preview still decides.

## 2026-12-23: J4 hole 3.0 mm (Claude Opus 5.6)

J4 (MID lead, DAB cards) has a 3.0 mm hole instead of 2.6 mm in the same 4.6 mm pad, so a thicker lead fits; ring 0.8 mm.
Nothing else on the board moved. A separate commit, so it can be dropped alone.


## 2026-12-23: parts list after the design review (Claude Opus 5.6)

Parts list only, no copper change (branch `review-fixes`; `tools/update_board.py` carries values, DNP marks and fields
from `tools/parts.py` to the board).

- **R5 is not fitted any more.** GND joins DC- on the baseboard (R96: PGND, R97: ISOPGND). With R5 fitted as well, the DAB
  secondary card bypassed the current shunt R64, and any card would have carried bus current through R5 and its header
  if its DC- lead came loose. A loose card on the bench needs a GND to DC- link: 0R at R5, taken out afterwards.
- **R1 / R2: 500 V type** Yageo RV1206FR-071ML (C706459); the 200 V part saw 225 V at a 450 V bus.
- **T1: 16 + 3 turns as the start value** (19 + 3 gave about 20.3 V, above the 18 V zeners). Pin table card / Wuerth in
  `fab/ORDER.md`.
- `fab/make_cpl.py`: bottom-side rotation is 180 - angle + correction (as in kicad-jlcpcb-tools). JLC places 47 parts
  (standard) / 45 (DAB). Diode directions for JLC's preview are in `fab/ORDER.md`.


## 2026-12-23: order files refreshed with today's JLC stock (Claude Opus 5.6)

`fab/stock_2026-12-23.csv`: every JLC figure re-read by code. The bank capacitors C7-C9 / C11-C13 are in stock again (500)
and go to JLC; Q1 / Q2 are at 0 and are hand-soldered (user decision, `HAND` in `fab/make_jlc.py`). JLC places 48 parts
(standard) / 46 (DAB). `tools/check_all.sh` passed; Gerbers, drills and positions are the same as in the set of
2026-12-03. The zener's second source C20602093 is no longer found by code. `fab/ORDER.md`: PCB remark for the press-fit
holes (JLC lists +-0.05 mm), two questions to JLC (prepreg with 2 oz outer copper, via in pad on 4 layers).


## 2026-12-23: 3D models for the project footprints (Claude Opus 5.6)

`tools/gen_models.py` (CadQuery) writes `lib/hb_card.3dshapes/*.step` for Q1 / Q2 (TOLT), T1 (EP7), J5 (SHF) and J1-J3
(7462810); `tools/gen_footprints.py` links them and checks that the files exist. Outside sizes from the datasheets, inner
detail simplified. J1-J3 have their pins cut to 0.5 mm above side A. D10 / D20 are not fitted and have no model. On the
board only the model links were added; `tools/check_all.sh` passed.

The README shows renders and copper layers, plotted by `.github/workflows/board-plots.yml` on every board change.


## 2026-12-02: fab outputs for JLCPCB, merged with the fab script below (Claude Opus 5.5)

Two sessions wrote a fab script the same day; this entry merges them. `fab/make_fab.sh` (one script) writes
`fab/out/` and copies it to `C:\dev\ac_psu_revb\half_bridge` (`DEST=` to change or skip):
- Gerbers + drills, `hb_card_gerber.zip` (4 layers, 33 x 58 mm), `pos.csv`;
- `via_in_pad.txt` from `fab/via_in_pad.py` (entry below);
- per population (`standard/`, `dab/`): `jlc_bom.csv`, `jlc_cpl.csv`, `hand_fit.csv` (`fab/make_jlc.py`,
  `fab/make_cpl.py`). A line goes to JLC when it is SMD, has a JLC code and stock above 0; everything else is on
  the hand-fit list, and the script stops if a fitted part is in neither or both lists. `fab/cpl.py` is replaced
  by these two;
- `README.md` (from `fab/ORDER.md`, the order settings) and `SOURCE.txt` (commit).

`tools/check_all.sh` passed on the board before plotting.

Stock snapshot `fab/stock_2026-12-02.csv` (closes two items of the entry below): R21 / R22 10R 0603 now C22859
(basic), D13 / D23 C22395566 (MMSZ5248BS, another maker; the -7-F has 4 in stock). C7-C13 TDK 2220 still 0 at JLC:
hand-fitted. Q1 / Q2 7 in stock: 3 boards. JLC places 44 parts (standard) / 42 (DAB).

Later the same day (Claude Fable 5.2): every JLC stock figure re-read by code. Bank capacitor alternatives in stock
at JLC noted in the snapshot, neither verified against the datasheet: TDK C5750X6S2W225KT000N (C445674, 498) and
PSA FS55S225K451EGG (C6807774, 271). Second source for D13 / D23: Yangjie MMSZ5248BS (C20602093, 3227).

To verify at order time:
- **7 vias in SMD pads** (entry below): order "via in pad, filled and capped", or move them.
- 2 oz outer / 1 oz inner with JLC04161H-7628 (or the stack JLC offers), ENIG, press-fit holes 1.475 +-0.05 mm.
- Every rotation in JLC's placement preview (TOLT, SOIC, SOD-323, bottom side).

## 2026-12-02: fab script for the Gerbers and CPL (Claude Fable 5.2)

`fab/make_fab.sh` writes `fab/out/` (not committed): `hb_card_gerber.zip` (4 copper layers, mask, paste, silk,
outline, PTH / NPTH drills), `cpl_<variant>.csv` and `jlc_bom_<variant>.csv` for the standard and DAB populations
(`fab/cpl.py`: the SMD parts with a JLC code in the newest `fab/stock_*.csv`) and `via_in_pad.txt`
(`fab/via_in_pad.py`). Run on ddc4ce4: 14 Gerber / drill files; standard 46 parts (24 top, 22 bottom), DAB 44.

To verify:
- Not in the CPL for lack of a JLC code: R21 / R22 (10R 0603, no stock entry), D13 / D23 (MMSZ5248BS).
- C7-C9, C11-C13 had JLC stock 0 in the 2026-11-23 snapshot; the snapshot needs a refresh before ordering.
- Q1 / Q2 (TOLT) rotation is not corrected: check JLC's placement preview. SOIC-8 and SOD-323 use the usual offsets.
- 7 of 95 vias are in SMD pads (C40, C42, R10, R5, T1, U1, U5): order "via in pad, filled and capped" or move them.
- Samtec print SHF-1XX-01-X-D rev Z read: pin 0.41 mm square (0.58 mm diagonal), no PCB hole size given; the
  0.74 mm hole stays a derived value. The plain -TH part has no locating pegs.

## 2026-12-02: R_off stays 10R (user decision)

R12 / R22 stay **10R on both populations** (both BOMs already say so); a lower value is tried on the bench if the
double-pulse measurement or the DAB losses call for it. `dab/DAB_4KW.md` §5 item 1 updated; its 3R3 table and dead
times are kept as the bench reference (10R needs the longer dead time: 50 ns gave no ZVS in step 6).

## 2026-12-02: loop study rerun for the 0a89a16 via rows; In1 slot under Q2 added to the estimate (Claude Opus 5.5)

`card-rev1` merged into `dab-4kw` (0a89a16 was missing there). Only the LS-source DC- rows are in the commutation
path; the SW rows carry output current to J3. Two segments of the layout estimate in `sim/loop.py` changed:

- **g, Q2 source leads to the via rows**: the rows (x 17.5 ... 22.5) now overlap only the two east source pins; the
  four west pins run 1.6 ... 5.2 mm east in "A DC-" over In1. 0.04 / 0.08 / 0.13 -> **0.08 / 0.15 / 0.30 nH**.
- **i, new: In1 slot of the SW vias under Q2's body** (h 24.7 ... 28.5, from the In1 fill), where the return image of
  Q2's drain-to-source current runs north. Before 0a89a16 it spanned x 12 ... 21.7, the whole package width (west
  strip and a 0.4 mm sliver left, about 0.3 ... 0.9 nH, never counted); now x 12 ... 17.5 with a 4.5 mm passage at
  x 17.6 ... 22.1: **0.08 / 0.15 / 0.25 nH** (two-strip estimate, high end).

Board share 1.0 / 1.4 / 2.2 -> **1.1 / 1.6 / 2.7 nH** (low / likely / high), whole loop with the packages about 9.5 nH.

| Case (450 V, R_off 10R) | V_DS max before -> now | Margin to 520 V |
|---|---|---|
| 50 A, board low / likely / high | 492 / 494 / 498 -> 493 / 495 / 500 V | 27 / 25 / 20 V |
| 25 A, board low / likely / high | 476 / 477 / 479 -> 476 / 478 / 481 V | 44 / 42 / 39 V |
| 20 A / 400 V, likely | 422 -> 423 V | |

R_off sweep at 50 A, likely loop: 3.3R 518 / 516 V (LS / HS), 6.8R 503 / 501 V, 10R 495 / 492 V, 15R 487 / 484 V,
22R 480 / 476 V; E_off within 1 uJ of before. Gate pins unchanged (-5.9 ... +17.8 V). Bus resonances unchanged.

Reading: the via move is close to neutral for the loop (+0.2 nH board share, +1 ... 2 V), and the old slot means the
earlier tables were if anything optimistic for the pre-0a89a16 board. 10R keeps 20 V or more at 50 A / 450 V even
with the high board loop. **3.3R (the DAB report's recommendation, `dab/DAB_4KW.md` §5) leaves 2 V at 50 A / 450 V
with the likely loop**: fine for the DAB's own envelope (4 kW turn-off about 30 A at 400 V, 426 V in step 6), not as a
hard-switching rating of the standard population.

To verify:
- Segments g and i are hand estimates (no field solver installed); the double-pulse measurement settles the loop.

## 2026-12-01: DC+ plane passage widened after the 20 A copper-loss check (Claude Fable 5.2)

The 20 A DC check of the power copper (`~/dev/ac_psu_kicad`: `REVIEW_CHECKLIST.md` section 1.2, tool
`tools/review/copper_loss.py`) found that DC+ runs only on In2 between J1 and Q1 and that the clearance slots of two
via rows cut that plane: one passage was a strip about 0.4 mm wide at the plane's edge; 13.8 mOhm and 5.5 W at 20 A.

`tools/copper_data.py`: the LS-source DC- rows (h 18.7 / 19.7) are now x 17.5 ... 22.5 (12 vias, were 14 at
x 14.5 ... 20.5); the SW rows (h 26.1 / 27.1) are x 16.9 ... 19.9 (8 vias, were 16 from x 12.9). Board rebuilt
(build_board, copper, route: 154 connections, 0 failed; fill); `tools/check_all.sh` ALL CHECKS PASSED.
Result: DC+ J1 -> Q1 5.0 mOhm / 2.0 W at 20 A, no dominant neck; SW 0.5 -> 0.6 mOhm.

To verify:
- The loop study (`sim/loop.py`) was not rerun: fewer SW and DC- vias change the board's share of the loop.
- DC+ is still limited by the plane (about 45 mm of 1 oz inner copper, roughly 5 mm effective width): 2 oz inner
  copper or DC+ copper on a second layer would halve it; the same passages carry the bank's ripple current.

## 2026-11-26: loop study rerun with Infineon's IMLT65R020M2H model (Claude Opus 5.5)

The user downloaded Infineon's CoolSiC G2 650 V SPICE library (v1380, `reference/infineon_spice/`). ngspice 47
rejects it even in PSpice mode; `sim/pspice2ngspice.py` converts it to plain ngspice (syntax only, numbers unchanged,
node-dependent power bases clamped at 1e-30 against a NaN derivative) and `sim/check_model.py` checks the result:
R_DS(on) 19.1 mOhm at 18 V / 25 C and 31.3 mOhm at 175 C, V_GS(th) 4.58 V, body diode 3.50 V at 20 A, C_iss 2037 pF,
C_oss 151 pF, C_rss 11.5 pF at 400 V. Transients need abstol 1e-8, vntol 1e-4 and 50 ps steps (20 ps retry).

`sim/loop.py` now uses this model by default (`LOOP_DEVICE=vdmos` gives the earlier generic VDMOS): the TOLT package
inductances are inside the model (Ld 1.21 + Ls 2.71 = 3.92 nH per switch in the commutation loop, Lg 6.80 nH,
Lssk 3.66 nH), so L_LOOP_HS / L_LOOP_LS carry only the board's share (1.0 / 1.4 / 2.2 nH low / likely / high);
the drivers return to the Kelvin-source pins; V_DS at the die. Default R_off 10R (the BOM). Tables in
`sim/results.txt`.

| Case (450 V unless noted) | V_DS max | Margin to 520 V |
|---|---|---|
| 20 A / 400 V, R_off 10R, likely loop | 422 V | |
| 50 A, R_off 10R, board loop low / likely / high | 492 / 494 / 498 V | 28 / 26 / 22 V |
| 25 A, R_off 10R, board loop low / likely / high | 476 / 477 / 479 V | 44 / 43 / 41 V |

R_off sweep, 50 A, likely loop (LS / HS turning off):

| R_off | V_DS max | E_off | Held-off gate lift (from -3 V) |
|---|---|---|---|
| 3.3R | 517 / 515 V | 108 / 103 uJ | to -1.0 V |
| 6.8R | 502 / 499 V | 178 / 173 uJ | to -0.6 V |
| 10R | 494 / 491 V | 243 / 238 uJ | to -0.3 V |
| 15R | 486 / 483 V | 344 / 338 uJ | to +0.1 V |
| 22R | 479 / 476 V | 484 / 477 uJ | to +0.4 V |

Reading: the real device switches more softly than the generic VDMOS (its non-linear C_oss and internal gate
resistance), so the overshoot is lower although the package inductance is at the high end of the earlier estimate
(the loop is about 9.3 nH in all). Every R_off from 3.3R up keeps V_DS under 520 V at 50 A / 450 V; 10R costs
about 2.3 times the turn-off energy of 3.3R. Gate pins stay within -5.9 ... +17.8 V (limits -7 / +23 V). Bus
resonances unchanged (Q 2.8 ... 4.4). Still estimates: the board loop, the wire pair, the bank under bias.

To verify:
- R_off: 10R in the BOM is safe on these numbers; 4.7R ... 6.8R would halve E_off with 18 ... 25 V less margin.
  A decision for the planning session / user after the double-pulse measurement (already on the list).


## 2026-11-23 (late night, 3): gate turn-off resistors 10R (Claude Opus 5.5)

Decision "Fable 2026-11-23" (planning session) from the loop simulation (entry below): **R12 and R22 (R_off) 10R**,
were 3R3; R_on (R11, R21) stays 10R. Reason: at 50 A / 450 V with the likely 6.4 nH commutation loop V_DS peaks at
about 560 V with 3R3 and about 522 V with 10R; 5 of the 6.4 nH are the two TOLT packages, so the layout cannot buy
more. 15R is the next step if the prototype measures the high loop value (10 nH). The RC damper is not needed on
these numbers (bus resonance Q 3-4, a few volts). BOM value change only, no layout change; board rebuilt, ERC 0,
`tools/check_all.sh` ALL CHECKS PASSED.

To verify:
- Double-pulse measurement of V_DS at 25 A and 50 A before the inverter runs at full peak current.

## 2026-11-23 (late night, 3): SPICE study extended: worst case, loop from the layout, R_off sweep, bus resonance (Claude Opus 5.5, helper)

Only `sim/` and this file changed. `python3 sim/loop.py` runs everything (about 40 ngspice runs, one at a time) and writes one table
per study to `sim/results.txt`. **All figures are simulation of estimates, nothing is measured. The transistor is
still the generic VDMOS scaled from the 40 mOhm part, not Infineon's model; 100 Ohm resistors still sit across every
power-loop inductance; in the LS case the load still hangs on its own source.** V_DS is at the die (all loop
inductance, package included, lies outside the model transistor); V_GS at the package gate / Kelvin pins.

**Found wrong in the model and fixed (the base table changes)**
- Start-up transient counted as overshoot: the run starts with `uic` (unset nodes at 0 V) and the measurements began at
  90 ns, while the start-up ringing was still about 80 V high there. It was the V_DS maximum in several cases (as drawn
  LS 440 V is really 422 V; at 50 A / 450 V / R_off 15R it gave 533 V instead of 510 V). The gate pulse now comes at
  600 ns, measurements start at 590 ns, and the script stops if the 500 ... 599 ns window is not quiet.
- Kilovolt spikes on the bus nodes in the LS case (and, with some parameters, -250 V on the held-off gate): ngspice
  collapsed its time step to 1e-17 s around zero current in the driver's steering diodes (N = 0.02, a 0.5 mV thermal
  voltage). Fixed with N = 0.2 (about 0.1 V less gate drive) and 100 pF from card DC+ / DC- to the baseboard
  reference (stand-in for the card's capacitance to the heatsink), with consistent initial conditions (that capacitor,
  and in the LS case the DC+ wire and bulk inductors start with the freewheeling current). All 26 transient variants
  now run without glitches and the bus nodes stay sane in both cases; the script stops on any bus node outside
  0.7 ... 1.3 x V_bus, V_GS beyond -12 / +25 V, negative E_off or a "time step too small" message. Bus figures in the
  tables are still quoted from the HS case.

**1. Worst case, 450 V, R_off 3R3** (V_DS max of both switches, worst first; gate ranges at the pins)

| Point | Loop | Switching | V_DS max | to 650 V | to 520 V | V_GS active | V_GS held off |
|---|---|---|---|---|---|---|---|
| 50 A | 2 x 2 nH | LS / HS | 530 / 528 V | +120 V | -10 V | -3.0 ... +17.9 V | -5.4 ... -1.0 V |
| 50 A | 2 x 5 nH | LS / HS | 599 / 605 V | +45 V | -85 V | -3.1 ... +17.9 V | -5.5 ... -0.1 V |
| 25 A | 2 x 2 nH | LS / HS | 486 / 485 V | +164 V | +34 V | -2.9 ... +17.9 V | -5.3 ... -1.1 V |
| 25 A | 2 x 5 nH | LS / HS | 550 / 556 V | +94 V | -36 V | -3.0 ... +17.9 V | -5.3 ... -0.4 V |
| 50 A | likely 6.4 nH | LS / HS | 561 / 556 V | +89 V | -41 V | -3.0 ... +17.9 V | -5.4 ... -0.6 V |
| 25 A | likely 6.4 nH | LS / HS | 480 / 479 V | +170 V | +40 V | -2.9 ... +17.9 V | -5.3 ... -0.8 V |

In the LS-switching runs the worst V_DS at 2 x 5 nH is the HS switch at the LS turn-on (599 V), not the LS turn-off.
The gate pins stay inside -7 / +23 V everywhere (worst -5.5 V); the held-off gate lifts from -3 V to -0.1 V at most.

**2. Commutation loop from the layout** (arithmetic in the comment block of `sim/loop.py`; L = mu0 d l / w)

Stackup taken as F.Cu - 0.2 mm 7628 prepreg - In1 - 1.07 mm core - In2 - 0.2 mm - B.Cu (JLC04161H-7628, thicknesses
assumed, not looked up for 2 oz outer copper).

| Segment | low | likely | high (nH) |
|---|---|---|---|
| MLCC ESL, 6 x 1210 in parallel (0.8 / 1.0 / 1.5 nH each) | 0.13 | 0.17 | 0.25 |
| MLCC row on side B over In1, d 1.3 mm, 5.6 mm, width 17 / 14 / 9.5 mm | 0.54 | 0.65 | 0.96 |
| "A DC+" from the DC+ vias to the drain leads, d 0.2, w 3.3, l 2 / 4 / 7 mm | 0.15 | 0.30 | 0.53 |
| Q1 TOLT package | 1.5 | 2.5 | 4.0 |
| "A SW" Q1 source row to Q2 drain row, d 0.2, l 3.4 mm | 0.09 | 0.10 | 0.12 |
| Q2 TOLT package | 1.5 | 2.5 | 4.0 |
| Q2 source leads to the via rows | 0.04 | 0.08 | 0.13 |
| via arrays (partial, coupled) | 0.05 | 0.10 | 0.25 |
| **total** | **4.0** | **6.4** | **10.2** |

Package source: Infineon application note on the TOLT package (infineon-power-mosfet-to-leaded-top-side-cooling-tolt-
package-applicationnotes-en.pdf), Table 2 TOLL vs TOLT: L_s 1.5 nH (TOLL), 4 nH (TOLT) "depending on layout". Used as
low = TOLL figure, high = TOLT figure. Likely 2.5 nH per package from geometry (current about 2 mm above In1, 12 mm
lead to lead, 9 mm wide, fringing allowed: 2.3 nH). System-level cross-checks from Infineon papers (not this layout):
about 7 nH for a whole top-side-cooled Q-DPAK half-bridge loop; 30.7 nH measured with D2PAK and about a third of that
for the top-side-cooled packages including TOLT. So the old assumption 2 x 2 nH is at the low end; the packages are
three quarters of the loop. The MLCCs on side B cost about 0.65 nH because the return runs on In1, 1.3 mm away.

**3. R_off sweep, 50 A / 450 V, likely loop 2 x 3.2 nH** (LS turning off / HS turning off)

| R_off | V_DS max | held-off gate, max | E_off |
|---|---|---|---|
| 3R3 | 561 / 556 V | -0.6 / -0.9 V | 41 / 38 uJ |
| 6R8 | 540 / 537 V | -0.4 / -0.5 V | 69 / 68 uJ |
| 10R | 524 / 521 V | -0.3 / -0.4 V | 96 / 95 uJ |
| 15R | 510 / 506 V | -0.2 / -0.2 V | 140 / 138 uJ |

E_off = integral of v_DS (die) x i_D (terminal drain current, C_oss current included) of the switching device from the
gate command to the first instant after V_DS has passed the bus voltage at which i_D < 2 % of the load current (22 ns
at 3R3, 56 ns at 15R). Integrating on to 245 ns after the command (ringing included) gives 6 uJ less at 3R3 and the
same at 15R. Reading: in this model 15R is the first value of the four that keeps 50 A / 450 V under 520 V with the
likely loop (10R misses by 1 ... 4 V); at 25 A even 3R3 stays at 480 V. The generic model's switching speed is not
measured: E_off and the R_off at which V_DS crosses 520 V will move with the Infineon model. Held-off gate lowest
value -5.4 V at 3R3 (Miller pull during the edge), within -7 V.

**4. DC-node impedance (AC analysis at the MLCC row, switches removed)**

| Wire pair | Parallel resonance | Peak | Q | Harmonics within 10 % |
|---|---|---|---|---|
| 2 x 18 nH | 484 kHz (wire + bulk ESL with bank + MLCC) | 0.43 Ohm | 2.8 | 8th of 60 kHz, 4th of 120 kHz (both even) |
| 2 x 18 nH | 5.6 MHz (bank + plane with MLCC row) | 0.35 Ohm | 7.8 | 60 kHz n = 85 ... 102, 120 kHz n = 43 ... 51 (under 2.5 % amplitude) |
| 2 x 50 nH | 321 kHz | 1.02 Ohm | 4.4 | 5th of 60 kHz (300 kHz, odd); none of 120 kHz |
| 2 x 50 nH | 5.6 MHz | 0.36 Ohm | 7.9 | as above |

Series resonances: 14 ... 21 kHz (bulk), 2.5 MHz, 13 MHz. The 100 Ohm solver resistors are left out of the AC netlist
and the other five cards on the baseboard are not modelled. Conclusion: on these estimates an RC damper does not look
needed (the wire resonance is damped to Q 3 ... 4 by the bulk ESR), but that damping rests on the estimated 50 mOhm
bulk ESR and on the wire figures, and with 2 x 50 nH the 5th harmonic of 60 kHz sits 7 % below a 1 Ohm peak. Measure
the bus ripple at the card on the prototype before deciding.

**Still estimates** (none measured): the transistor model (generic VDMOS: C_iss 2 nF, R_G,int 1.8 Ohm, C_oss about
130 pF at 400 V, no reverse recovery, transfer characteristic guessed); the loop segments above, the TOLT package
share especially; the stackup thicknesses; the 1210 ESL; bank and MLCC capacitance under bias; the wire pair
(18 / 50 nH); bulk capacitance, ESR 50 mOhm and ESL 15 nH; the gate-loop inductances (11 / 4 nH); the driver output
resistances; the 100 pF card-to-reference capacitance and the 100 Ohm damping resistors (solver aids).

**To verify (added)**
- The Infineon SPICE model of the IMLT65R020M2H must be downloaded by hand by the user (infineon.com blocks automated
  requests). It would replace the scaled generic VDMOS in `sim/loop.py`; rerun all tables with it before choosing
  R_off, in particular the R_off sweep (task 3), which depends most on the transfer characteristic.
- The 520 V target at 50 A / 450 V needs R_off of about 15R with the likely 6.4 nH loop in this model (E_off about
  140 uJ, 3.5 x the 3R3 value). Measure the commutation loop on the first card (ring frequency at turn-off with the
  known C_oss) to replace the 4.0 / 6.4 / 10.2 nH estimate.

## 2026-11-23 (late night, 2): clean-ups, damper check, SPICE model of the loops (Claude Fable 5.2)

State: `tools/check_all.sh` ALL CHECKS PASSED; DRC 0 errors, 0 unconnected, parity 0; the 89 warnings are
silkscreen only (no dangling track or via, no hole-to-hole left). 154 connections, 278 segments, 31 signal vias.

**Clean-ups asked by the planning session**
- The 3 dangling ends were one-cell router stubs on the drawn T1 tracks (drawn off the grid) and the HS_VP via
  without its side-A link; the 2 hole-to-hole warnings were the last via of a DC- row 1.0 mm from a J2 pin. The
  tracks are redrawn on the grid, the via has its link, the row is one via shorter.
- HS gate and Kelvin-source links on side A are drawn now (the router had taken 40 mm for HS_KS): gate pad straight
  west to R13 and D10; KS pad through the 0.6 mm between Q1's gate row and Q2's drain row (0.2 mm track) to D10 and
  the KS row of C21 / C22. D10 is turned for this.
- HS gate loop now: about 20 mm, 2 vias (was 21 mm, 3 vias); LS 8 mm, no via.

**100 nF on side B across U1's output supply: not placed.** There is room for one 0402 north of U1 pin 8
(about (6.9, 34.1)), but U1 has no KS pin and the Kelvin source exists only on side A near U1, so the capacitor's
KS pad would need a via of its own from side A; the fast current would still cross the board twice and the loop
would not get shorter. Nothing was moved.

**Damper footprint (RC from DC+ to DC-): does not fit without moving parts.**
- Side B (the 630 V 1812 is a 2 mm part): the only free strip is h 15.6 ... 20.0, x 8 ... 25, between the bank and
  the LS bar. It is DC- copper. The damper needs DC+ there: a DC+ via from In2 wants a 5.6 mm hole (2.5 mm rule) in
  a 4.4 mm strip that carries the bank's DC- current.
- At the MLCC row all six 1210 positions are taken and the row fills the card width.
- Side A under the bank takes no via of the DC- group at all (bank pads on side B), and DC+ is not on side A there.
- If a damper is wanted later: give up one of the six 100 nF positions for the damper capacitor and put the
  resistor in series on side A behind it; that changes the MLCC row and is not done.

**SPICE model** (`sim/loop.py` writes `sim/loop_ls.cir`, `sim/loop_hs.cir`, runs ngspice 47, table in
`sim/results.txt`). Baseboard bulk, DC wire pair (2 x 18 nH), bank (1.8 uF, 1.5 nH), plane pair, MLCC row
(0.36 uF), commutation loop 2 x 2 nH, both gate loops (HS 11 nH, LS 4 nH, R_on 10R, R_off 3R3, driver 2.7 / 1.0
Ohm, 10 k), 20 A at 400 V, one switch hard-switching and the other held at -3 V. **Every value is an estimate
and the transistor is a generic VDMOS scaled from the 40 mOhm part (C_iss 2 nF, R_G,int 1.8 Ohm, C_oss about
130 pF at 400 V), not Infineon's model.**

| Case | V_GS at the pins, active switch | V_GS at the pins, held-off switch | V_DS max | Bus at the MLCC row |
|---|---|---|---|---|
| as drawn, LS or HS switching | -3.2 ... +18.0 V | -5.1 ... -1.3 V | 440 V | 395 ... 404 V |
| HS gate loop 4 nH instead of 11 nH | same | -5.0 ... -1.5 V | 440 V | same |
| commutation loop 2 x 5 nH | -3.3 ... +18.0 V | -5.1 ... -0.5 V | 535 V | 395 ... 405 V |
| wire pair 2 x 50 nH | same as drawn | same | 440 V | 394 ... 404 V |

Reading: against the static limits -7 / +23 V the gate pins keep about 1.9 V on the negative side and 5 V on the
positive side in this model. The 11 nH of the HS gate loop makes no visible difference with 10R / 3R3 in series.
What moves the numbers is the commutation loop: 10 nH instead of 4 nH brings V_DS to 535 V and the held-off gate
to -0.5 V (Miller lift from -3 V). The wire pair only shows at the bank (a few volts). In the LS case the load
hangs on a source of its own (ngspice gave kilovolt spikes on the bus nodes with the load on the card's DC+ node),
so the bus figures come from the HS case.

**To verify (added)**
- T1 pins 5 / 8: 1.3 mm between the LS winding end (DC- potential) and the HS winding end (SW potential). Working
  voltage across it is the bus voltage plus the secondary swing: about 400 V + 25 V, at the switching edges. The
  pad gap is set by the EP7 bobbin (2.5 mm pin pitch). Option if a later bobbin has more pins: leave one pin free
  between the two secondaries.
- DAB assembly: the MID hole centre is 6.8 mm from the J1 centre (DC+) and 6.4 mm from the J2 centre (DC-), the
  plan asked for 5 mm or more. The DC+ and DC- lugs lie about 7 mm above the board and overlap the lead in plan
  view: the MID lead needs sleeving from about 2 mm above the board upwards.
- SPICE: replace the estimates (wire length in the unit, bank and MLCC capacitance under bias, the Infineon model
  of the IMLT65R020M2H) before any conclusion on overshoot; the generic model has no measured switching speed.

## 2026-11-23 (late night): card routed: 0 unconnected, 0 DRC errors, all checks pass (Claude Fable 5.2)

Plan section 10 applied (sense off the card, MID lead soldered, HS driver in the middle band). The entries below
describe the card before that change.

**State:** 62 parts, 33 x 58 mm (back from 61). ERC 0 errors. `tools/check_all.sh`: ALL CHECKS PASSED: placement
and insulation OK, DRC 0 errors, 0 unconnected, parity 0 (88 warnings: silkscreen, 3 dangling track ends,
2 hole-to-hole). 154 connections routed by `tools/route.py`, 312 track segments, 34 signal vias. Renders:
`reports/render/card_sideA.png`, `card_sideB.png`, `card_In1.png`, `card_In2.png`.

**What changed**
- Schematic: R4, U6, U7, R50-R53, D50, C50-C57 and nets MCLK / MDAT / 3V3 removed; SW copper goes straight to J3;
  header pins 8 and 10 not connected. Two populations: Standard and DAB (`fab/bom_standard.csv`, `fab/bom_dab.csv`).
- J4 is a plated hole for the MID lead (2.6 mm finished, DAB only) on the bank's MID copper at (26.85, 9.45).
- HS driver U1 on side B beside Q1's gate pin (5.0, 30.9), R11 / R12, D11 / D12 beside it; C21, C22, D13, D14,
  R13, D10 behind it on side A. Only the three wires of T1's HS secondary cross the HS bar (side B, drawn).
- LS driver U2 turned: outputs face Q2's gate, inputs face the header. VN parts (C32, D22, D24) west of it, VP
  parts (C31, D21, D23) east of it, R21 / R22 between the output pins and the gate pad.
- Signal channel past the press bars is drawn as a bus with planned exits (`tools/copper_data.py`): In1 GND,
  LS_TB, LS_KS, LS_TA; In2 5V, PWM_HI, 15V, PWM_TRANS, GND. U1's input vias stand west of its input pins (x 0.8).
- T1 winding pins: LS_TA on pin 4, LS_TB on pin 5 (swapped), lower pad row numbered 5, 8, 7, 6.

**Gate loops (track length, from the board)**

| Loop | Path | Length | Vias in the path |
|---|---|---|---|
| LS on | U2 pin 7 - R21 - gate pad; KS pad - C31 - VP pin | about 8 mm | 0 |
| HS on | U1 pin 7 - R11 - via - gate pin; KS pin - via - C21 (side A) - via - VP pin | about 21 mm | 3 |

The HS loop is about 2.5 times the LS loop: its rail capacitors are on the other side of the board, because side B
between U1 and the gate has no room for them inside the 2.5 mm rule. Rough inductance (0.5 nH per mm of loop
path, 0.5 nH per via; not simulated): LS about 4 nH, HS about 12 nH.

**Options tried in this pass**

| Option | Result | Kept |
|---|---|---|
| Section 10 placement, lanes as before (4 + 4, all ends at one height) | 15 failed | no |
| HS cluster drawn (gate pair, rails, three T1 wires) | 10 failed | yes |
| Lane bus redrawn with planned exits, U1 vias at x 0.8 | 6 failed | yes |
| Router: drawn pieces and pour fragments counted honestly; track must end inside the pad | found 4 hidden opens | yes |
| D22 / D24 moved apart, LS nets before the header nets | 4 failed | superseded |
| U2 turned (outputs to the gate), VN group west, VP group east, lane feet to match, T1 pins 4 / 5 swapped | 1 failed | yes |
| GND - DC- tie R5 west of the bank; header capacitors C60-C63 away from the west edge; EN - VDDI link under U2 | 0 failed | yes |
| Routing order PWM_HI, PWM_TRANS, 5V, PWM_LO, GND, 15V (PWM_HI had taken a 100 mm detour) | 0 failed, PWM_HI 46 mm | yes |

**Decisions taken by the worker**
- MID hole pad 4.6 mm, not 5.0: between J1 and J2 a 5.0 mm pad leaves 1.4 mm to J2 (1.5 wanted). Accepted by the
  planning session.
- R21 / R22 in 0603 (were 0805): two side by side fit under the gate pad. Accepted by the planning session.
- T1: clearance rule 1.3 mm between HS_TA and LS_TB (DRC rule "T1 pin row"): pins 5 and 8 are neighbours on the
  bobbin, the pads are 1.3 mm apart, so a track leaving pad 8 cannot keep 2.5 mm to pad 5.
- No signal via under the bank (x 7.4 ... 27, h below 15.85): the bank pads on side B leave no place with 2.5 mm to
  DC+ and 1.5 mm to MID. Everything at the foot that needs a via has it west of x 5.6.
- In2 GND pour gives way to the DC- group's tracks; the router uses only the part of the pour that stays in one
  piece with a GND pad.

**To verify**
- HS gate loop length (table above): is 21 mm with three vias acceptable, or should C21 / C22 move to side B at
  the cost of card height?
- T1 winding spec with the pin order of this board (primary 1-2; LS: 4 TA, 5 TB, 3 centre; HS: 8 TA, 7 TB,
  6 centre) and 1.3 mm between the LS and HS winding ends at the pads.
- U1 input vias 0.5 mm from the card edge (x 0.8, copper to 0.5).
- A DC- group via stands in the bus region east of the lanes; the three dangling track ends of the DRC report.
- Gate resistor dissipation in 0603 at the switching frequency.

## 2026-11-23 (night): second round of decisions, partly applied; HS nets not drawn (Claude Fable 5.2)

Applied from "Fable 2026-11-23, round 2": R14 / R24 (bleeders) deleted; D13 back in the corner beside C21; C22 west
of the column; GND pour on In2 west of the DC+ plane below the LS bar with the GND lane tied into it by a via;
routing order GND, 3V3 / 5V / 15V, LS gate nets, transformer nets, rest. Result: 153 of 179 connections,
**29 unconnected**, parity 0 (`reports/route.log`). GND and 5V now close completely.

**Not done: drawing HS_G / HS_KS / HS_VP / HS_VN by script.** Working the geometry out on paper gave a topological
block, not a DRC detail:

- The gate pair has to run on side B past the H3 clamp circle (side A has 0.15 mm there) and return to side A at
  the gate pins: two crossings (approved).
- **HS_VP must cross the gate pair, and no place allows it.** HS_VP is needed in the corner (U1 pin 8, C21, D13),
  at D11 on side B and at R50 east of the stack. Its three ends lie on both sides of the pair's side-B run. A
  crossing needs HS_VP on another layer than the pair at that point:
  - on side A below h 45.45: closed (clamp circle against the 2.5 mm from the HS drain pads);
  - by a via in x 8.1 ... 12.1: excluded, the lane bus of the DC- group lies there on In1 and In2 (1.0 mm);
  - by a via east of x 12.1 above the HS bar: within 2.8 mm of the MLCC DC- pads and pour on side B (x 13.95 on);
  - on side A above h 51.1 and then down the east side: no side-B site east of the pair, same reason.
- U1's output pins: with the inputs west (as placed) only the east side is open and only above h 51.1; HS_VN then
  cannot reach C22 / D12 / D14 west of the R11 / R12 column. With the inputs east the outputs get four lanes on the
  west side, which is better, but HS_VP's crossing problem stays.

Ways out, all outside what was allowed so far: feed R50 (ADuM7701 supply) from somewhere else than HS_VP in the
corner, e.g. a second small rectifier at the gate end or R50 at D11 on side B with SD_VDD1 going east under the HS
bar (it starts east of the pair, so nothing crosses); or move the lane bus so that a via site opens beside the
pair; or shorten the MLCC row by one part at its west end.

## 2026-11-23 (evening): decisions of the planning session applied; HS corner still open (Claude Fable 5.2)

Decisions "Fable 2026-11-23" (planning session `ac-psu-kicad-eb`, design authority by the plan header):

| Decision | Done |
|---|---|
| 1. Rectify on side B: D11 / D12 at T1's HS pads | D11 is on side B below T1 pad 8. **D12 did not fit there** (0.75 mm between T1's pad row and the clamp circle west of x 9.25; east of D11 it comes within 2.5 mm of the MLCC DC+ pads); it stays on side A |
| 2. Clamp and bleed parts out of the corner | D13 is at the gate pins beside R13 / D10. D14 and R14 stay in the corner: moving them needs HS_VN at the gate, one more via and bundle track |
| 3. Card + 3 mm at the top edge | Done: **33 x 61 mm** (`tools/placement.py` H). U1 moved up 3 mm with C20; R11 / R12 / C21 stand in a column under U1's output pins; the lane bus ends at h 57.6; U5 and its parts moved up |
| LS TL431 option may go | Dropped (U4, R25, R26 removed from the schematic) |
| 7462810 pins cut to 0.5 mm above side A after fitting | Assembly note in `lib/parts.csv` (J1) and here |
| Pin tables without the web | ADuM7701: as the built baseboard (`lib/ac_psu.kicad_sym`). XC6206: 1 GND, 2 VOUT, 3 VIN (tube_psu_kicad and the KiCad library). TL431 SOT-23: 1 K, 2 REF, 3 A (KiCad TL431DBZ) |

Result after decisions 1-3 (`reports/route.log`): 151 of 183 connections, **32 unconnected**, parity 0. HS corner nets
still open: HS_G (driver side to Q1.G), HS_KS (Q1.KS and T1 pad 6), HS_VP at U1 pin 8, HS_VN (D12, D14, R14 against
U1 pin 5). As told, no fourth idea tried; list and renders sent to the planning session. Renders:
`reports/render/card_sideA.png`, `card_In1.png`, `card_In2.png`, `card_sideB.png`.

Open outside the HS corner: SD_VDD1 at U6 / C51, LS_VP at U2, LS_KS at C32 / D23, LS_TA / LS_TB between T1 and the
rectifiers, PWM_LO at U2, MDAT_U / MDAT, TR_P1 / TR_P2, 5V at U1 / C20, 15V, 3V3, GND (6 pieces), DC- at R5.

## 2026-11-23 (later): placed on both sides, power copper done, signal routing open (Claude Fable 5.2)

**Not finished.** Steps 1–4 are done; step 5 (copper) is partly done: the board is placed and checked, planes, pours
and power vias are in, the signal router has closed 153 of 189 connections. Steps 6–7 are not started.

### State of the board (`kicad/hb_card.kicad_pcb`, rebuilt by `tools/build_board.py` → `copper.py` → `route.sh` → `fill.sh`)

| Check | Result |
|---|---|
| ERC | 0 errors, 0 warnings |
| `tools/check_place.py` (insulation groups pad to pad, clamp circles, edges, bar strips, overlaps, side-A parts) | OK, 83 parts placed |
| KiCad DRC after refill (`tools/fill.sh`) | 2–4 clearance errors (router grid against pad corners), **37 unconnected**, parity 0; 163 silk warnings (not looked at) |
| Courtyard overlaps | switched off in the project (dense placement; `check_place.py` checks bodies and pads instead) |

Last run: 153 of 189 connections routed, 37 unconnected after refill (`reports/route.log`). What stops the rest:

1. **The HS driver corner of side A does not route as placed.** U1, D11–D14, C21, C22, R11, R12 and R14 stand in three
   rows 0.25 mm apart in an 8.7 × 4.7 mm corner; the rows are walls for a 0.2 mm track, and the 2.5 mm keep-out of
   U1's input pins covers the rest. The transformer pads on side B need five vias into that corner (HS_TA, HS_TB,
   HS_KS, and HS_G, HS_VP going down); between the LS_TA pad on side B, U1's input pins on side A and the signal
   channel there is room for about four. Open here: HS_KS, HS_VP, HS_VN, HS_ON, HS_OFF, HS_TA, HS_TB, HS_G to Q1.
2. **One way past the press bars.** The DC− group passes the bars only in a 1.6 mm channel west of the TOLT stack
   (clamp circle on one side, gate vias and the power loop on the other). It is drawn as an eight-lane bus on In1
   and In2 (`tools/copper_data.py` LANES: PWM_HI, 5V, GND, 15V / PWM_TRANS, LS_TA, LS_TB, LS_KS). The lanes work;
   their top ends meet the same crowded corner.
3. **LS driver corner and header:** GND (several pieces), 3V3, 5V at C56 / C63 / U7, LS_VP at U2, LS_KS at C32,
   MDAT at R53: single pads shut in by neighbours 0.2–0.3 mm away. Placement work, not a structural problem.
4. The ADuM7701 logic side (MDAT_U, 3V3, GND at U6 / C55) is reached only around the east clamp circle on In1.

What would unblock item 1 (not decided): move D13, D14 and R14 to the gate pins (beside R13 / D10), or drop the
clamp zeners of the HS rail, or relax the 2.5 mm rule inside the HS corner between U1's input pins and the HS
parts (it is the driver's own 4 mm package gap that insulates there), or move U1 to side B over the HS bar.

### Decisions since the fit question

| Decision | By | Reason |
|---|---|---|
| Low parts on side A, under the insulating pad | **user 2026-11-23** | side B alone needed 128 % of its free area |
| Bank 6 × 2220 (3 + 3), no RC damper footprint | **user 2026-11-23** | area |
| Terminals **Würth 7462810** (WP-BUFU press-fit, M3 blind, 5 × 5 mm body, 4 pins on 2.54 mm, 70 A, 7.0 mm high) instead of 74650173 | worker (plan §4 allows another M3 REDCUBE) | 74650173 is 9.1 mm over its pads: three do not fit the card width. Pad 2.0 mm on a 1.475 mm finished hole |
| Transformer on the **Würth EP7 SMD bobbin 070-7148** (8 terminals, 9.8 × 9.5 mm, 10.5 mm high) instead of an EE10 | worker | No EE10 footprint exists to reuse (the gate card has a toroid on wire pads). Through-hole pins of another group cannot stand within 2.5 mm of the HS drain row on side A; an SMD bobbin has no pins on side A |
| Header **Samtec SHF-105-01-L-D-TH** (keyed, shrouded, through-hole) | worker | The SMD version cannot fan out between the terminals; through-hole pins reach In1 and side A directly |
| Bottom band: header at the west edge, bank in the middle, terminal column DC+ / MID / DC− at the east edge | worker | With the terminals between header and card the nine CTRL nets had no way out on any layer |
| Middle band: SW terminal J3 west, shunt behind the switch-node rows, ADuM7701 east; MID terminal J4 is in the bottom band | worker | Only one terminal fits beside the shunt and U6 between the bars. MID is 20 mm from SW, not 10 |
| HS driver U1 in the top-left corner of side A with its rail parts; gate resistors at the driver; R13 / D10 at the gate pins | worker | No other place for the SW-group parts; gate pair runs about 15 mm |
| **No TL431 footprint on the HS rail** (LS has U4 / R25 / R26) | worker | No room in the HS corner. If the option is needed, both rails need it |
| 18 V zeners in SOD-323 (MMSZ5248BS, 200 mW) | worker | Area in the HS corner; they only clamp |
| MID to DC+ / DC−: 1.5 mm outside (2.5 mm to SW) | worker | MID is at half the bus voltage; the plan's table does not list it |
| 1 MΩ balance resistors R1 / R2 on side A | worker | No room on side B beside the bank |
| Insulation rules as KiCad rules per net class (DCP, SW, MID, Default) in `kicad/hb_card.kicad_dru`; pad to pad left to `check_place.py` | worker | The gap under a part is the package gap (plan §6) |
| Zones are filled by `kicad-cli pcb drc --refill-zones --save-board` | worker | The pcbnew Python fill ignores the custom rules |
| Own grid router `tools/route.py` (0.1 mm grid, group clearances) instead of KRT | worker | KRT has one clearance for all nets |
| In2 is the DC+ plane east of x 12.9 only; no SW island under the HS driver | worker | West of it In2 is the second layer of the signal channel |

### To verify (added)

- **Ring lugs on DAB cards:** J1 / J4 / J2 are 6.1 mm and 6.2 mm apart centre to centre; an 8 mm lug does not fit
  on J4 between the other two. Sense and Plain cards do not fit J4 (J1–J2 12.3 mm: fits). Needs a narrow lug, a
  different MID position, or the wires leaving east.
- **Side A carries about 60 low parts and the pins of five through-hole parts** 2.55 mm from the PE heatsink face.
  7462810 pins are 3.5 mm long: about 1.9 mm stand out of a 1.6 mm board, next to 2.3 mm TOLTs. The pad has to cover
  them or the pins are cut. Part heights on side A are checked by footprint name only, not by datasheet.
- **Press-fit holes:** 1.475 ± 0.05 mm finished (1.60 drill, 25–60 µm copper). Not checked whether JLC holds that;
  if not, the terminals are soldered.
- Datasheet facts now read (agent, manufacturer PDFs): Si8271DB = 12 V UVLO (UVLO+ 11 / 12.2 / 13.5 V), driver supply
  4.2–30 V, pins as drawn. IXDN609SI pins 1 VCC, 2 IN, 3 NC, 4 / 5 GND, 6 / 7 OUT, 8 VCC (read for the SI package with
  exposed pad; the SIA package of the BOM part was not found: verify). **Not read:** ADuM7701 pin table (analog.com
  timed out; search excerpts give I_DD1 8.2 typ / 10 mA max, VDD1 4.5–5.5 V), XC6206 and TL431 pinouts.
- JLC: JLC04161H-7628 as published is 1 oz outer / 0.5 oz inner. 2 oz outer and 1 oz inner are orderable options
  but the layer build is not published; 2 oz minimum track / space 0.16–0.2 mm (pages differ).
- SHF-105-01-L-D-TH hole 0.74 mm was read from the right-angle sheet only. Stock at DigiKey / Mouser not checked.
- EP7 bobbin: core set, turns and the functional insulation between the windings.
- Step 6 (loop inductance estimate) and the plan's review list are not done.

## 2026-11-23: steps 1–3 done; step 4 stopped: the side-B parts do not fit the card (Claude Fable 5.2)

**Stopped at step 4 (placement) with a question for the user (answered the same day, see above).** Plan §3: stop if a decision of §4–§5 turns out to
be impossible. The side-B content of §4 does not fit the side-B area that §5 leaves.

### The fit problem

`tools/area_budget.py` (pad boxes and courtyards of the real footprints):

| | mm² |
|---|---|
| Card face | 1914 (33 × 58) |
| Free for parts on side B (minus the two 6 mm press-bar strips and the four clamp circles, r = 2.75 + 2.5) | 1410 |
| Side-B parts, pad boxes only | 1258 (89 %) |
| Side-B parts, courtyards | 1799 (128 %) |

The four largest groups alone take 82 % of the free area by courtyard: 4 × M3 terminal (414), 8 × 2220 (359),
EE10 (about 130, provisional), shunt + ADuM7701 (151), header (about 70).

Single findings, all measured on the footprints:

- **REDCUBE 74650173 is 9.08 mm over its pads** (4 pins at ±2.935, 3.2 mm pads), not the 8 mm of the sketch.
  Three in a row with 2.5 mm gaps and 1.0 mm to the edges need 34.2 mm; the card is 33.
- **Between the press bars** (11 mm high, and only 6.5 mm high within 9.25 mm of either edge because of the clamp
  circles) the SW terminal fits only with its centre at x 12…21. Beside it there is room for the shunt or for two
  2220 capacitors, not for the shunt and eight.
- **Top band** (14.8 mm): EE10, buffer, HS driver and six 1210 fit as bodies; the HS supply parts and the 2.5 mm
  gaps between the DC+, SW and DC− groups do not.
- Fit study: `tools/placement_fit_study.py`, render `reports/render/fit_study_sideB.png` (large parts where the plan
  puts them; 69 parts not placed).

Options are listed in the question to the user (see the session report); nothing was decided by the worker.

### Done

- **Tooling:** `tools/p2k` submodule (proteus2kicad at c7d6bf4); `tools/parts.py` is the one table for values,
  footprints, variants and MPNs (→ `lib/parts.csv`, `lib/footprint_map.csv`); `tools/gen_symbols.py`;
  `tools/gen_footprints.py`; `tools/sheets/sheet01–03.py`; `tools/build_board.py` + `tools/placement.py`;
  `tools/render.py`; `fab/bom.py`.
- **Schematic, 3 sheets, 91 parts, ERC 0 errors** (10 warnings: project footprint library not in the global table of
  kicad-cli). Netlist read back and checked net by net.
- **Footprints:** TOLT from the datasheet (figure 2: 16 pads 0.8 × 2.7, pitch 1.2, rows ±6.85; pads named S, KS, G,
  D); clamp hole 2.7 mm NPTH with the 5.5 mm PE circle; shunt and ADuM7701 copied from the baseboard library.
  EE10 and the box header are **provisional** (see To verify).
- **BOM per variant** with a JLC stock snapshot: `fab/bom_sense.csv`, `fab/bom_plain.csv`, `fab/bom_dab.csv`,
  `fab/stock_2026-11-23.csv`.

### Decisions taken by the worker

| Decision | Reason |
|---|---|
| Gate supply keeps the gate card's tapped secondaries (start – tap – Kelvin source, two Schottkys, two clamp zeners per switch), not one 21 V winding split by the zener | The ADuM7701 draws about 16 mA from +18 V and returns it into the Kelvin-source node. A zener split has no low-impedance return there; the tap has. The 18 V zener (MMSZ5248B) clamps the + rail, MMSZ5228BS the − rail |
| Winding note 8t : 2 × (19t + 3t) | 22t is the "8 % more" of CONCEPT §13; the tap 3t from the source end gives about +18 / −3 V at 15 V in. Start value |
| Rectifiers PMEG6010CEJ (60 V) instead of ZLLS400 (40 V) | The + rectifier sees about 41 V reverse at 17 V in |
| One 0805 R_on and one 0805 R_off per switch (10R / 3R3 start values) | "0805 pairs" read as an on / off pair. Gate power is ≤ 0.14 W per switch |
| TL431 option as SOT-23 + 62k / 10k divider, all unfitted | 18.0 V shunt regulator across the + rail |
| ADuM7701 VDD1: 820R 1206 + MM3Z5V1 from HS +18 V | Today's U5 circuit (R59 470R + D8) scaled from 15 V to 18 V; 470R would dissipate 0.35 W |
| **XC6206P332MR 3.3 V regulator for the ADuM7701 logic side** (not in the plan) | On the baseboard MCLK / MDAT are 3.3 V signals (U5 / U4 side 2 is on VCC / 3V3_ISO), and the header carries only 5 V and 15 V. The pinout stays as planned |
| GND joins DC− through R5 (0R 0805) | The plan asks for one joining point; a part makes it visible to ERC and DRC. Since 2026-12-23 R5 is not fitted: the baseboard joins them |
| IXDN609 pin 3 left open | It is n.c. on the IXDN; the gate card ties the IXDD's EN to the supply only |
| Clamp holes at h 23.2 and 40.2 (the package centres), x 4.0 and 29.0 | `sketch/gen.py` draws each bar 6 mm tall, centred on the package centre, screws on the bar centre line |
| Schematic drawn netlist-style (a net name on every pin) | Fast to generate and to check against the netlist |

### To verify

- **Datasheet facts taken from memory, not yet read:** Si8271DB = 12 V UVLO variant, VDDA ≤ 30 V (21 V rail is
  inside); IXDN609SI pinout; ADuM7701 I_DD1 (R50 is sized for ≤ 13 mA plus zener current); XC6206 pinout
  (1 GND, 2 VOUT, 3 VIN); TL431 SOT-23 pinout (1 K, 2 REF, 3 A).
- **EE10 footprint is provisional** (pitch 2.5, rows 7.5): the plan says to reuse the gate card's EE10 footprint, but
  the gate card has none (a hand-wound toroid on eight wire pads). Needs a chosen bobbin.
- **Box header footprint is provisional** (KiCad 2×5 1.27 mm SMD pads, 12.7 × 5.1 shroud). Candidates at JLC:
  C41376037, C27985146, C59983 (not checked for a keyed shroud).
- JLC 4-layer stack with 2 oz outer copper: not checked yet.
- REDCUBE pins come through to side A next to the LS source row: pin protrusion against the 2.3 mm TOLT height.
- Stock: IMLT65R020M2H 7 at JLC (DigiKey 1381 on 2026-11-22); ADuM7701, FKK5R0020FE, C5750X6S2W225K250KA and the
  REDCUBE are not at JLC.
- + rail spread over the 15–17 V input: the zener only clamps, the turns set the voltage.

### Open

Steps 4–7 (placement, copper, DRC, review list) wait for the user's answer on the fit.
