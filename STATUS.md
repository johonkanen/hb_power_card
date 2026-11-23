# Status: half-bridge power card rev 1

Plan: `CARD_REV1_PLAN.md`. Branch `card-rev1`, nothing pushed. Newest entry on top.

## 2026-11-23: steps 1–3 done; step 4 stopped: the side-B parts do not fit the card (Claude Fable 5.2)

**Stopped at step 4 (placement) with a question for the user.** Plan §3: stop if a decision of §4–§5 turns out to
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
| GND joins DC− through R5 (0R 0805) | The plan asks for one joining point; a part makes it visible to ERC and DRC |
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
