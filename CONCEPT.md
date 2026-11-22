# Half-bridge power card – concept (phase 3, draft 1, 2026-11-22)

Inputs: RESEARCH.md §4 (envelope, PE heatsink), §5a (IMLT65R040M2H TOLT). Precedent: the user's GaN card v3,
which was tested in `wbg_single_phase_inverter_v1` (see below). The eval-kit and example survey is in
`survey/examples.md`.

## 0. Precedent: wbg_single_phase_inverter_v1 + GaN card v3

The inverter baseboard (schematic PDF, 5 sheets, in `reference/wbg_single_phase_inverter_v1/`) carries the bulk
and power path. Two half-bridge cards plug in through J26 / J27 "HB POWER CONNECTOR", 2×25 at 1.27 mm. The
baseboard pins mirror the card's J9 pin numbers, odd and even swapped by the face-to-face mating:

| Baseboard pin | Net | GaN card v3 J9 pin |
|---|---|---|
| 1–12 | DC+ | 1–12 |
| 15–26 | switch node (G1_SOURCE_HI / G3_SOURCE_HI) | 15–26 |
| 29–40 | PGND (DC−) | 29–40 |
| 43 / 44 | 5 V / PWM_HI | 44 / 43 |
| 47 / 48 | 15 V / pwm_trans | 48 / 47 |
| 49 / 50 | PWM_LO / GND | 50 / 49 |

The other baseboard functions:
- DC link: 2 snap-ins, 5 × 2.2 µF film, 2 × 2n2 Y to PE.
- LEM current sensor on one leg's output, then 200 µH chokes, two CM chokes, X/Y caps.
- 430 k divider sensing through OPA2353, and a window comparator for overcurrent trip on GPIO.
- 50-pin MCU header; 15 V in, 5 V from an OKI-78SR.

What carries over:
- The card interface concept (power + PWM_HI / PWM_LO + PWM_TRANS + 15 V / 5 V / GND) worked and stays.
- The card supplies its own gate power from the PWM_TRANS transformer drive (IXDD609 → transformer → Si8271
  supply).

What changes:
- 12 pins per net at 1.27 mm is about 12 A. That is enough for the inverter test, but not for the DAB's
  10–12 A RMS with margin.
- 2 skipped positions (about 3.2 mm) between the power and CTRL pins are below the 5 mm reinforced distance.

## 1. Envelope

Card about **33 mm wide × 55–60 mm tall**, standing on the baseboard. Its switch face (side A) is pressed against
the PE heatsink wall. The back (side B) has 18–20 mm of height for components; the top edge stays ≥ 5 mm below the
PE lid. Three cards per row, at a 34 mm pitch.

## 2. Switch placement: stacked vertically

Side by side does not fit. One TOLT footprint is 16.4 mm across its pad rows (13.7 mm row pitch + 2.7 mm pads), so
two side by side take ≥ 33.4 mm.

**Stacked:** the lead rows run horizontally and the packages sit one above the other. Each footprint is about
9.2 mm wide (pads) / 10.1 mm (body); the stack is about 33 mm tall.

```
        side A (heatsink face), viewed from the heatsink        side B (back)
   y(mm)  ┌─────────────────────────────────┐            ┌─────────────────────────────────┐
    58    │   lid clearance / top screw     │            │  HS gate supply (transformer)   │
          │   ▓▓▓▓▓▓▓▓▓  HS drain row = DC+ │            │  HS driver (Si8271), Rg, clamp  │
          │   ┌───────┐                     │            │  MLCC 630 V ×6–8 (DC+ ↔ DC−,    │
          │   │ HS    │  top tab = DC+      │            │  through the planes, behind the │
          │   └───────┘                     │            │  stack)                         │
          │   ▓▓▓▓▓▓▓g  HS source row = SW  │            │  [press-bar strip, 6–8 mm wide, │
          │   ▓▓▓▓▓▓▓▓▓  LS drain row = SW  │            │   behind the package centres]   │
          │   ┌───────┐                     │            │  film cap 1–2.2 µF (option)     │
          │   │ LS    │  top tab = SW       │            │  LS driver (Si8271), Rg         │
          │   └───────┘                     │            │  LS gate supply                 │
          │   ▓▓▓▓▓▓▓g  LS source row = DC− │            │                                 │
    ~8    │   bottom screw / keep-out       │            │                                 │
     0    └───┬──┬──┬───────────┬──┬──┬─────┘            └─────────────────────────────────┘
              connector (DC+, SW, DC−, CTRL)      g = gate + Kelvin source pins (end of the source row)
```

- **Commutation loop:** DC+ (top) → HS → SW → LS → DC− (bottom) on L1, returning through a DC− plane on In1
  directly underneath (vertical loop, about 0.2 mm L1–In1 dielectric). Estimate: about 1 nH for the plane part
  (33 mm long, 10 mm wide, 0.2 mm high), plus 1–2 nH for the MLCCs and vias.
  - Budget: 70 V overshoot at about 5 A/ns (t_f 4.6 ns at 23 A) allows ≤ 14 nH. Aim for ≤ 5 nH; R_G sets the
    rest.
- **Gate and Kelvin pins:** they sit at the end of each source row.
  - HS gate loop: in the switch-node zone, HS driver directly behind on side B.
  - LS gate loop: in the DC− zone near the connector, LS driver directly behind.
  - The gate loops do not cross the power loop.
- **Stackup:** 4 layers, 2 oz outer copper, 1 oz inner.
  - L1: switch pads, DC+ / SW / DC− pours.
  - In1: DC− plane (power return).
  - In2: DC+ plane under the cap area.
  - L4: drivers and caps.
  - 12 A RMS at 66 kHz in ≥ 8 mm-wide 2 oz pours is not a problem.

## 3. Heatsink interface and insulation (heatsink at PE)

- **One insulating sheet over the whole of side A,** extending ≥ 2.5 mm past all power copper.
  - Use a silicone gap pad or a polyimide-backed thermal pad, about 0.2–0.3 mm, rated ≥ 4 kV breakdown and
    ≥ 3 W/m·K.
  - It does two jobs: solid insulation from the tab to PE, and it covers the gull-wing leads, which are only
    about 2.3 mm from the heatsink.
- **Side-A component rule:** only the switches, plus optional low parts (≤ 1.6 mm, e.g. 1206) under the sheet.
- **Clamp:** press through the card, since the packages face the heatsink.
  - Baseline: one insulated press bar on side B, behind both package centres (glass-fibre or aluminium with an
    insulating layer).
  - Two M3 (or M2.5) screws into the heatsink, one above HS and one below LS. Each screw passes through a card
    hole with ≥ 2.5 mm creepage from all power copper (PE to primary = basic) plus margin.
  - The card stiffens the bar, and spring washers set the force.
  - The clip force and pressure come from the Infineon TOLT mounting app note (survey/examples.md).
- **Alternative:** separate spring clips per package (as in Infineon eval boards), if the survey shows a suitable
  part.

- **Survey update (survey/examples.md, 2026-11-22):**
  - **Clamp:** Infineon's TOLT note passed temperature cycling at 20 N; Q-DPAK uses about 100 N per package.
    Wolfspeed uses pressure bars, plus standoffs that set the compressed TIM thickness.
  - **So: one press point per package** (a bar with two feet, or a clip each), sized for 20–100 N, with spacers
    to the wall so the TIM is not over-compressed and the PCB does not bend.
  - **Thermal correction:** a TIM of 3–4 W/m·K at 300–500 µm measures 1.5–2.4 K/W in Infineon's note, and TI
    measured 1.8–3.7 K/W across pad and gel TIMs. That is worse than my 0.67 K/W estimate.
  - With R_th(j-c) 0.56 K/W, junction to heatsink is about 2–3 K/W: **18–27 K above the heatsink at 9 W**. Still
    acceptable, but a thin (0.2–0.25 mm) high-conductivity pad is worth paying for.
  - **Insulation test:** Wolfspeed hi-pots the TIM stack at 4.5 kV DC for 10 s. No source gives a breakdown
    figure for the 450 V to PE case. Pick a TIM with a datasheet dielectric rating, and hi-pot the assembled
    card.

## 4. Gate drive (+18 / −3 V)

- **Survey update:**
  - Infineon's closest board (EVAL_5K5W_3PH_LLC_SIC2, three TOLT half bridges on a daughter card with
    IMLT65R050M2H) runs **+18 / 0 V** with a bootstrap high side (2EDR9259X).
  - The IMLT65R040M2H datasheet gives −7 / +23 V static, so +18 / −3 V is within ratings.
  - Compact isolated-supply patterns for each switch:
    - **KIT_1EDB_AUX_SiC:** 1EDB9275F + 2EDN7533B + XT04 transformer + TL432; regulated +18 V with −1…−5 V set
      by a resistor; 2.8 mm tall.
    - **SN6505B + small transformer:** as in TI's LMG3522EVM-042, with 750315371.
    - Wolfspeed uses 2 W DC/DC modules giving +15 / −3 V.
  - Any of these can replace the IXDD609 / PWM_TRANS scheme if it saves height or improves regulation. With a
    local SN6505B, the PWM_TRANS pin is no longer needed.

- **Why +18 V:** at +15 V the hot R_DS(on) is about 80–85 mΩ, which cancels the gain over today's part (§5a).
- **Rails:** +18 V on, −3 V off. 0 V off is allowed by the datasheet; −3 V adds margin against Miller and
  common-source bounce at 66 kHz hard turn-off. Absolute limits −7 / +23 V.
- **Driver:** Si8271, as in the GaN card v3 and the AC PSU gate cards.
  - VDD up to 30 V and 4 A peak. CMTI 200 kV/µs covers the 200 V/ns device limit, but leaves no margin at the
    fastest edges; slow with R_G.
  - Pick the UVLO variant for the 21 V split rail (8 V or 12 V UVLO).
  - Split outputs give separate R_G,on / R_G,off; Miller clamp is optional with −3 V.
- **Gate supply:** keep the user's scheme. PWM_TRANS drives an IXDD609 on the card, feeding a small transformer
  with two reinforced secondaries (HS and LS). Each secondary is rectified to about 21 V and split by a zener /
  regulator into +18 / −3.
  - The transformer needs reinforced insulation (CTRL ↔ P/I) and ≤ 18 mm height.
  - A ready-made module (+18 / −3 or −4 V, reinforced, SiC-rated) is the alternative; candidates in
    survey/examples.md.
- **Protection:** the Si8271 has no DESAT, and the datasheet gives no short-circuit withstand time for the
  IMLT65R040M2H.
  - Baseline: the system overcurrent comparators on the baseboard shunts, as in the inverter v1 window comparator.
  - Option for the inverter / AFE legs: a DESAT driver (e.g. UCC21750 class, SOIC-16W) with soft turn-off.
    Decide after the survey.

## 5. Capacitors on the card

- **Decoupling (commutation loop):** 6–8 × 630 V X7R MLCC, 1210 / 1812, 100–220 nF each, about 1 µF in total.
  They sit on side B directly behind the stack and connect to the In1 / In2 planes through via arrays.
- **Local DC link (option):** a 1–2.2 µF / 630 V film or stacked MLCC on side B. The bulk stays on the baseboard.
- **Y caps:** stay on the baseboard. Nothing to PE on the card except the clamp screws.

## 6. Card-to-baseboard connector

| Item | Requirement |
|---|---|
| Power nets | DC+, SW, DC−, each ≥ 15 A RMS (DAB 12 A + margin) |
| Spacing between power nets | ≥ 2.5 mm (functional, 450 V) |
| CTRL pins | 15 V, 5 V, GND, PWM_HI, PWM_LO, PWM_TRANS, optional FAULT and NTC |
| CTRL to power | ≥ 5 mm reinforced (on the card, the connector and the baseboard) |
| Width available | about 33 mm |

Width budget, variant A (CTRL barrier on the card, as today):
- 2 high-current pins per net (Ø 1.0–1.3 mm pins in Mill-Max-type receptacles, or one press-fit / Radsok-type
  socket per net; ratings to verify): 3 × about 4.5 mm.
- 2 net gaps of 3 mm: 6 mm.
- Reinforced gap: 5.5 mm.
- CTRL 2×4 at 1.27 mm: about 5 mm.
- **About 30 mm. Fits, with about 1.5 mm margin each side.**
- A 2.54 mm header with 3 columns per net (6 pins per net) needs about 38 mm and does not fit.

Variant B (CTRL→P reinforced barrier moved to the baseboard; the card receives DC−-referenced PWM and supply):
- The connector needs only functional spacing; the signal pins sit next to DC−.
- 2.54 mm, 2 rows: 3 + 1 + 3 + 1 + 3 columns for power, plus a 2×3 at 1.27 mm for signals. About 32.7 mm.
- The HS isolator and supply on the card only need functional insulation, 450 V.
- The baseboard needs reinforced isolators and an aux rail per domain (P and I).

**Recommendation: variant A.**
- Cards stay self-contained and domain-agnostic: the same card fits the P and I rows.
- It keeps the interface the user already runs (15 V / 5 V / PWM / PWM_TRANS).
- The baseboard change is limited to the power stage.

**Decision for the user: A or B.**

## 7. Sensing and thermal

- Current shunts (R48, R64, R91 and their ADuM7701s) stay on the baseboard, in the DC− path after the card.
- Optional NTC on side B behind the LS package, read on the CTRL side. It would need an isolated channel, so it
  is left out of draft 1.

## 8. Open items

1. User decision: connector variant A or B (§6).
2. Clamp hardware and TIM part, from the survey and the Infineon TOLT mounting note.
3. Gate supply: rewound transformer for 21 V (+18 / −3) vs a module; reinforced rating and height.
4. DESAT or not, per leg type.
5. Connector part selection (pins, receptacles) with current rating and baseboard footprint.
6. Phase 4: baseboard reorder so that Q1/Q2 and Q7/Q8 sit next to each other, power pours removed, connector
   footprints.

## 9. Decisions and sketch (2026-11-22)

- User chose **connector variant A**: the CTRL barrier stays on the card.
- Fit sketch, to scale: `sketch/card_fit.html`, generated by `sketch/gen.py`, published at
  https://claude.ai/artifact/CKkDGaqKjnTjHmvh7nfJTC.
  - Shows 3 cards per heatsink wall at a 34 mm pitch (x 15.2–117.3), card side A 2.55 mm from the heatsink face.
  - Clamp: 2 press bars and 4 × M2.5 at ±12.5 mm.
- New open item: a narrow-body SOIC-8 Si8271 has about 4 mm creepage, which is below the 5.5 mm reinforced
  barrier. Use a wide-body isolated driver, or move the barrier.
- **Switch node on the card** (user 2026-11-22): the baseboard carries only DC+ and DC− (plus CTRL). On the
  baseboard the switch node is already an island that has to be wired to the DAB transformer or inverter choke,
  so the wire now starts at the card.
  - Terminal: an M3 screw terminal (REDCUBE-type THR or a press-fit nut) on side B, between the two press bars,
    at the switch-node pad rows. Ring lug, wire leaving parallel to the card. Protrudes about 10 mm, inside the
    19 mm envelope.
  - Alternative: a 6.3 mm Faston PCB tab with a flag receptacle.
  - The card is screwed to the heatsink, so the force from the wire and from push-on goes into the clamp, not
    into the connector.
  - Connector: DC+ ×3 pins, DC− ×3 pins, 2.5 mm between them, 5.5 mm to the CTRL 2×4: about 27 mm wide.
  - Press bars must be insulating (G10) because the switch-node lug sits next to them; metal bars would be PE
    through the screws.
  - Baseboard gain: the switch-node copper islands go, e.g. Q5_S / Q7_S near the routing passage. The shunts
    (R48, R64, R91) stay in the DC− path on the baseboard.
- **DAB split capacitors on the DAB cards** (user 2026-11-22): the DAB is a half bridge on both sides. One
  transformer end goes to the switch node, the other to the capacitor midpoint. The transformer has fly leads, so
  the split capacitors can sit anywhere.
  - Today on v5 they are 2.2 µF 2220 parts:
    - primary: C1 / C35 (DC+ to DAB_CAP_PRI), C45 / C46 (DAB_CAP_PRI to PGND);
    - secondary: C47 / C48 (ISODC+ to DAB_CAP_SEC), C49 / C50 (DAB_CAP_SEC to DAB_GROUND, the low-side source
      before the shunt R64).
  - On the DAB cards: 4 × 2220 in the side-B film-cap position, plus a second M3 terminal (MID) about 10 mm from
    SW. Both fly leads land on the card side by side, so the HF transformer current never enters the baseboard.
    The series pair also serves as local DC-link decoupling.
  - One PCB for all six cards: AFE and inverter cards leave out the split caps and MID terminal, and fit the
    1–2 µF film cap instead.
  - The secondary card's DC− is DAB_GROUND, so the R64 shunt stays between the card's DC− pins and ISOPGND on
    the baseboard, as today.

## 10. Current rating update (user 2026-11-22)

User: the cards must handle **about 50 A recurring peak** when the inverter feeds a diode-rectifier
(capacitor-input) load. The DAB does not see that peak, but runs **15–20 A RMS** (transformer current), up from
the 10–12 A RMS assumed so far.

### Switch

- **IMLT65R040M2H vs 50 A:**
  - I_DM is 143 A pulsed. Continuous rating is 57 A at T_c 25 °C and 40 A at T_c 100 °C.
  - A 50 A peak lasting a few ms per half cycle is a pulse load. Conduction at the peak: 50² × 65 mΩ (hot) ≈ 160 W.
    With Z_th(j-c) of roughly 0.1–0.2 K/W at 2–3 ms, that is a 15–30 K junction swing on each pulse.
  - The Z_th figure is an estimate from the usual TOLT curve shape; read datasheet Diagram 4 before relying on it.
  - The device survives this. Hard turn-off at 50 A costs more E_off (the datasheet only gives 23 A), and each
    peak adds thermal cycling.
- **DAB at 15–20 A RMS transformer current:** each switch carries I/√2 = 10.6–14.1 A RMS.
  - Conduction at 65 mΩ hot: **7.3–13 W per switch**, before switching loss (mostly ZVS).
  - With 2–3 K/W junction to heatsink: 15–40 K above the heatsink.
- **Option: same footprint, lower resistance.** IMLT65R026M2H, 26 mΩ typ, about 42 mΩ hot (scaled), cuts
  conduction loss by about 35 %: 4.7–8.4 W on the DAB.
  - Fit the 026 on the DAB and inverter cards, and the 040 on the AFE, without changing the PCB.
  - Stock (2026-11-21): JLC 10. DigiKey not checked.
- **Inverter switching frequency and RMS current are still unknown** (RESEARCH.md §4 question 2). They decide the
  inverter card's switching loss at 50 A peaks.

### Protection

- With 50 A as a normal peak, the overcurrent trip has to sit at about 70–80 A, and the datasheet gives no
  short-circuit withstand time. A fault then has to be caught by the driver, fast. **Inverter cards need DESAT.**
- Proposal: one driver for every card. **UCC21750-class** isolated driver (verify):
  - SOIC-16 wide body, about 8 mm creepage, reinforced isolation. This also fixes the narrow-body Si8271
    creepage problem.
  - DESAT with soft turn-off, active Miller clamp, split rails (+18 / −3 V), 10 A peak, FAULT and RDY outputs.
  - The FAULT output goes onto the spare CTRL pin.

### Card copper and terminals

- DC+ / DC− planes 12 mm wide in 2 oz: about 1 mΩ over 50 mm, 0.4 W at 20 A RMS. Use both inner planes as well;
  no problem.
- The M3 switch-node terminal (REDCUBE class) and a 2.5 mm² wire cover 20 A RMS / 50 A peak.
- **DAB split caps at 20 A RMS:** each half carries about 10 A RMS at 66 kHz, so about 5 A RMS per 2220 MLCC.
  That is at or above typical 2220 ripple ratings, and X7R loses much of its capacitance at 225 V bias.
  - Check the parts fitted today. Plan 3 per position (12 in total), or a 630 V MKP film pair.

### Baseboard connector

- DC+ / DC− now carry the pulsed inverter current: up to about 50 A peak, about 20 A RMS. Three 1 mm pins per net
  (CONCEPT §6) is not enough.
- **Proposal: solder the card in, like today's TO-247s.**
  - DC+ and DC− as wide plated tabs on the card's bottom edge: about 7 mm wide, copper on both faces. They go
    through slots in the baseboard and are soldered. 50 A peak / 20 A RMS is easy.
  - The CTRL 2×4 is a soldered header.
  - Width: 3 + 7 + 3 + 7 + 5.5 + 4.6 + 3 ≈ 33 mm.
  - Service: remove the 4 clamp screws, desolder 2 tabs and 8 pins. That is about the same effort as replacing a
    TO-247 today.
- Pluggable alternative: one high-current pin/socket per net (Radsok-type or a power-blade connector, ≥ 30 A).
  Ratings and footprints need research.

### Update 2026-11-22: soldering accepted, inverter at 20 kHz, 16 A minimum / 25 A target

User:
- Soldering the cards in is fine.
- The inverter runs at 20 kHz.
- The PSU is fed from a 16 A / 230 V socket, so 16 A is the minimum output rating; target about 25 A.
  - Read here as inverter output RMS current.
  - 25 A × 230 V = 5.75 kW, more than the 3.7 kW input. So 25 A applies at lower output voltage, to reactive or
    crest-factor loads, or for short periods. The inverter cards carry it; the DAB stays at 15–20 A RMS.

Inverter switch losses (full bridge, synchronous; each leg carries I_rms the whole time, so I²R/2 per switch):

| Part (same TOLT footprint) | R_DS(on) hot, est. | 16 A RMS | 25 A RMS | DigiKey 2026-11-22 |
|---|---|---|---|---|
| IMLT65R040M2H | 65 mΩ (datasheet, 175 °C) | 8.3 W | 20.3 W | 3061, $6.30 @10 |
| IMLT65R026M2H | ≈ 42 mΩ (scaled ×1.6) | 5.4 W | 13.2 W | 1244, $9.69 @10 |
| IMLT65R020M2H | ≈ 33 mΩ (scaled ×1.6) | 4.2 W | 10.2 W | 1381, $10.57 @10 |

- **Switching at 20 kHz:** E_tot is 46 µJ at 400 V / 23 A. The average |i| over a sine at 25 A RMS is 22.5 A, so
  the leg loses about 1 W at R_G 1.8 Ω, and about 3 W per leg if R_G is raised for EMI. That is 0.5–1.5 W per
  switch. **Conduction dominates.**
- **Junction to heatsink (2–3 K/W, TIM-limited):** with the 040 at 25 A, 40–60 K above the heatsink; with the
  020, 20–30 K.
- **50 A peaks:** 020 ≈ 80 W, 026 ≈ 105 W, 040 ≈ 160 W, each only for the length of the pulse.
- **Recommendation:** fit **IMLT65R020M2H on the inverter and DAB cards.** The DAB at 20 A RMS then gives about
  6.6 W per switch.
  - Keep the 040 for the AFE (16 A input, about 8 W) if the AFE switches fast: less Q_oss. Otherwise use the 020
    everywhere, for a single BOM line.
  - DigiKey shows 52-week lead times on both, so buy the 12–18 pieces early.
- **Heat into the walls at 25 A (estimate):**
  - ISO wall: 4 inverter switches × about 11.5 W + 2 DAB switches × about 7 W ≈ 60 W.
  - Primary wall: AFE 4 × about 8 W + DAB 2 × about 7 W ≈ 45 W, plus switching loss.
- **To verify:** read R_DS(on)(T) and R_th(j-c) from the 020 and 026 datasheets (the hot figures above are
  scaled from the 040); the AFE switching frequency.
- **Wiring at 25 A RMS:** the M3 terminal is fine; use 4 mm² wire on the switch node. The 7 mm DC tabs and the
  planes are fine (about 0.6 W of copper loss).

### Decision 2026-11-22: IMLT65R020M2H on all six cards

User: "use the 020 everywhere". One BOM line: 12 switches plus spares.
- DigiKey on 2026-11-22: 1381 in stock, $10.57 at qty 10, 52-week factory lead time.
- The Infineon datasheet PDF could not be downloaded (the site answers automated requests with a 202 challenge).
  The 020 figures above (≈ 33 mΩ hot, R_th(j-c)) are still scaled from the 040 until the datasheet is in
  `reference/datasheets/`.

## 11. Correction: the CTRL barrier is already on the baseboard (2026-11-22)

User: "if the control board is in its own domain and all signals are isolated, then the gate drivers only need
functional isolation and narrow body drivers can be used."

Checked against ac_psu.kicad_pcb, and correct:
- The gate-card headers J1–J4, J6 and J8 (pins 43–48) already carry power-domain signals.
  - PWMs come from the baseboard isolators U16 (Si8660BD, CTRL → P) and U20 (ISO7760F, CTRL → I).
  - Supplies are 5 V / 15 V / GND (P) and 5V_ISOL / 15V_ISO / ISOGND (I).
  - GND is tied to PGND (R96), and ISOGND to ISOPGND (R97).
- So the card interface sits at DC− potential. **No reinforced barrier on the card.** This is in effect
  "variant B" from §6, and it costs nothing on the baseboard because those isolators and domain supplies already
  exist. The §6 assumption that the card's CTRL pins were in the control domain was wrong.

Consequences:
- **Drivers:** functional isolation only.
  - HS: 450 V DC plus dv/dt between DC− and the switch node.
  - LS: needs no isolation; an isolated driver is kept for symmetry and ground-bounce immunity.
  - **The narrow-body Si8271 stays** (proven on the gate cards and the GaN card), with the 8 V or 12 V UVLO
    variant for the +18 / −3 V split rail.
- **Gate-supply transformer:** functional insulation only (switch node to DC−), so it can be smaller. The
  existing PWM_TRANS + IXDD609 scheme stays, wound for about 21 V.
- **Card layout:** no 5.5 mm CTRL strip.
  - Two domains with 2.5 mm functional spacing: switch node (HS driver output side, HS supply secondary, SW pads)
    and DC− (everything else, including the CTRL pins).
- **Joint:** DC+ tab, 3 mm, DC− tab, then the CTRL 2×4 header right next to DC−: about 26 mm of the 33 mm.
- **Protection** (replaces the UCC21750 proposal in §10): the reason for a wide-body DESAT driver was partly the
  creepage, and that is gone. Options:
  1. A fast comparator on each baseboard shunt (R91 inverter, R48 AFE, R64 DAB secondary). All leg current returns
     through the shunt, so it sees shoot-through and output shorts. The comparator pulls a card ENABLE /
     PWM-gate pin directly in the power domain, without a round trip through the MCU. The spare CTRL pin becomes
     ENABLE.
  2. DESAT drivers on the inverter cards only, if option 1 proves too slow. DESAT drivers are mostly wide-body
     (functional use is then fine, just bigger).
  - Proposal: option 1, with the footprint decision for option 2 left open until the inverter fault-current
    timing is checked.

## 12. Overcurrent route and current sensing (2026-11-22)

User: go with the comparator route. The PSU runs on an FPGA, so the reaction is tens of ns even through the
control card's logic.

**Correction to §11.** Only the DAB secondary shunt R64 sits in a DC− path (DAB_GROUND → ISOPGND). The other two
are in switch-node paths:
- **R91** (inverter) is in series between Q7_S and the output terminal J7, read by U4.
- **R48** (AFE) is in series in G1_SOURCE_HI, read by U5.
- Their ADuM7701s float at the switch node. Their side-1 supply comes from the HS gate supply of the gate card,
  through header pin 39: J2.39 SDM_RAW_VOLTAGE → U5, J8.39 ISO_AFE_SDM_RAW_VOLTAGE → U4.
- U6 (R64, DAB) is fed from J4.25.
- With the switch node now on the card, the SW wire would bypass R91 and R48. **So these shunts move onto the
  card.**

### Card current sense (footprint on every card, fitted where needed)

- **Parts and placement:** the same parts as today (FKK5R0020FE-class 4-terminal shunt + ADuM7701-8BRIZ), in
  series between the switch-node copper and the SW terminal, on side B next to the terminal.
  - Side 1 (VDD1, GND1 at the switch node) is fed from the HS gate-supply secondary through an LDO, exactly as the
    gate cards feed it today through pin 39. The HS supply is already referenced to the switch node.
  - Side 2 (MDAT, MCLK) is in the DC− domain and goes out on the CTRL header to the existing baseboard isolators.
- **Which cards fit it:**
  - AFE leg 1 (today R48 / U5) and inverter leg B (today R91 / U4).
  - Optionally the other AFE / inverter leg.
  - DAB cards: no. R64 / U6 stay on the baseboard in the DC− path. U6 can be fed from 15V_ISO on the baseboard,
    or from an LS-supply pin on the card.
- **Shunt power:** the 2 mΩ shunt at 25 A RMS dissipates 1.25 W, and at 50 A peak 5 W during the pulse. It needs
  a 3 W-class part and copper area, or 1 mΩ. Check the ADuM7701's ±320 mV full scale against 50 A peak plus
  margin: 2 mΩ × 80 A = 160 mV, OK.

### Overcurrent ("comparator route")

- **Recommended: the comparator lives in the FPGA.**
  - A short sinc filter (e.g. sinc2 / sinc3, OSR 8–16) on the existing ADuM7701 bit stream, in parallel with the
    precise control filter, compared against the trip level.
  - Detection latency is about 0.5–1.5 µs at about 20 MHz modulator clock. The FPGA then blanks the PWMs within
    tens of ns, plus about 2 × 15–40 ns of isolators and about 60 ns of the Si8271.
  - This is enough because every leg has an inductor in series with its switch node: the AFE boost choke, the
    inverter output choke, the DAB transformer leakage. A short anywhere downstream rises at V/L, which is
    A-per-µs, not A-per-ns.
- **Option, if an analog comparator is wanted:** an isolated comparator (TI AMC23C1x class; part and propagation
  delay to verify) across the same shunt. Its open-drain output is in the DC− domain, on a spare CTRL pin to the
  FPGA.
- **What no series shunt can see:** a shoot-through inside one card. It is fed by the card's own MLCCs and never
  reaches the switch-node shunt or the DC− path in time. That case is prevented by the FPGA dead time and the
  Si8271's own non-overlap, as today. A device failure is not protectable by any of these.

### CTRL header (DC− domain) grows to 2×5 at 1.27 mm

PWM_HI, PWM_LO, PWM_TRANS, 15 V, 5 V, GND, MDAT, MCLK, OC (option), spare / VSDM. Width about 6 mm: the joint
stays at about 27 mm of the 33 mm.

## 13. Gate supply (+18 / −3 V)

- **Today** (ac_psu_gate_drive, gate_drive_power_asym_fb_v3_ee10): PWM_TRANS → IXDD609 → EE10 transformer, one
  secondary per switch.
  - The rectified secondary is split by a 16 V zener (D6 / D7 MMSZ5246BS) into +14.5…16 V / −3…−4.5 V.
  - The baseboard "15V" input is 15–17 V.
- **For +18 / −3:**
  - The secondary DC must reach about 21–21.5 V at full gate load. That is about 8 % more secondary turns than
    today's 19–20 V.
  - Zener 18 V (MMSZ5248B class) for the positive rail; the negative is what remains, about −3…−3.5 V.
  - Check the zener-split regulation across the 15–17 V input. If −V drifts past −5 V at 17 V in, or the +V falls
    below about 17 V at 15 V in, add a TL431 / LDO on the positive rail (the KIT_1EDB_AUX_SiC pattern).
- **Gate power:** Q_G of the 020 is about 2 × the 040's 28 nC, estimated about 55–60 nC (verify).
  - At 66 kHz: 60 nC × 21 V × 66 kHz ≈ 83 mW per switch, plus Si8271 quiescent. Trivial for an EE10.
  - The inverter at 20 kHz needs less.
- **Insulation:** functional only (switch node ↔ DC−, 450 V plus dv/dt). Keep inter-winding capacitance low
  (≤ 5–10 pF): it carries the switch-node dv/dt current into the DC− domain.

## 14. Thermal pad, clamp hardware, DAB split caps (survey/parts_mech_caps.md, 2026-11-22)

**Pressure:** 20–100 N on a TOLT top of about 1 cm² is about 29–145 psi. Aim for 35–70 N per package, i.e. the
50–100 psi points in the TIM datasheets.

### Thermal pad: one sheet over side A

| Pad | Thickness | k | Breakdown | Note |
|---|---|---|---|---|
| **Kerafol Keratherm 86/60** (1st) | 0.25 mm | 4.5 W/m·K | 5 kV | soft (Shore A 45–60), conforms; no glass carrier, so handle with care |
| Bergquist Sil-Pad TSP 3500 (2nd) | 0.38 mm | 3.5 W/m·K | about 4 kV AC typ (0.254 mm) | hard (Shore A 90); 0.25 at 100 psi; sheets at DigiKey |
| Fujipoly Sarcon 30GAR (3rd) | 0.3 mm | 3.0 W/m·K | 11 kV | hard; thermal data only at 1.5 MPa |

Hi-pot the assembled card at 2.5–3 kV DC. 0.254 mm TSP 3500 covers only about 2.5 kV, so take 0.38 mm.

### Clamp

- **Infineon** recommends no clip; the package was tested at 20 N and takes > 1500 N.
- **Torque can't set the force:** at M2.5, 20–100 N is only 0.01–0.05 Nm, and a DIN 6796 washer is far too stiff
  (about 950 N flat).
- **So: the screw goes down to a hard stop and a spring sets the force.**
  - A spacer between the press bar and the heatsink (through the card) sets the stop. The spacer length also sets
    the TIM compression.
  - One or two disc springs (e.g. Lesjöfors DSS 8 × 3.2 × 0.3: 42 / 73 / 96 N at 0.06 / 0.125 / 0.19 mm), or a
    small coil spring, under each screw head on the bar.
- **Bar:** G10, about 6 × 4 mm, with one foot behind each package centre.
- **No ready-made through-PCB TOLT clip was found.**

### DAB split caps

- **Recommendation: 7 × TDK C5750X6S2W225K250KA (2.2 µF, 450 V, X6S, 2220) per half, 14 per DAB card.**
  - About 0.70 µF each at 225 V bias (TDK characteristic, via a mirror), so about 4.9 µF per half.
  - About 1.4 A RMS each at 10 A per half; estimated < 10 K rise.
- **Area:** about 500 mm² on side B, about 25 % of the face. The DAB cards leave out the film cap and the
  shunt / ADuM7701, which frees about 200 mm². It is tight but probably feasible; check in layout.
  - Keep the MLCCs away from the clamp screws: the board bends there and MLCCs crack.
  - The Murata KC355WD7LP225MV01L (metal-frame, flex-tolerant) is an option; its data is unverified.
- **Fallback:** the fly leads let the split caps go anywhere. Put them on the baseboard (or a small cap board) and
  run the MID lead there; the card keeps only the SW terminal.
- **Rejected:**
  - No 630 V 2.2 µF single chip exists.
  - CeraLink LP 500 V: about 0.37 µF at bias, 12 per half.
  - KC-LINK: about 0.2 µF in 2220.
  - Film caps are 24.5 mm tall, more than the 18 mm available, or about 800 mm² per half when laid flat.
- **Check on today's unit:** v5 has only 2 × 2.2 µF 2220 per half (C1 / C35 / C45 / C46, C47–C50), about
  1.4 µF per half at bias. At 15–20 A RMS that is about 4–5 A RMS per part. What part is fitted, and how hot does
  it run?

## 15. IMLT65R020M2H datasheet and DAB split caps, 6 pieces (user 2026-11-22)

### IMLT65R020M2H (datasheet rev in `reference/datasheets/`)

| Parameter | Value | vs my estimate |
|---|---|---|
| R_DS(on) at 18 V, 25 °C | 20 typ / 24 max mΩ (26 mΩ at 15 V) | — |
| R_DS(on) at 18 V, 175 °C | **33 mΩ** typ | estimate ≈ 33 ✓ |
| R_th(j-c) | **0.33 K/W** max | assumed 0.56, better |
| Q_G | 57 nC | estimate 55–60 ✓ |
| Q_oss / E_oss at 400 V | 108 nC / 14.7 µJ | — |
| E_on / E_off / E_tot at 400 V, 46.9 A, R_G 1.8 Ω | 59 / 64 / 123 µJ | — |
| I_D at T_c 25 / 100 °C, I_DM | 107 / 75 A, 293 A | 50 A peaks well inside |
| V_GS static / transient | −7 / +23 V, −10 / +25 V | +18 / −3 OK |
| Avalanche | 10.2 A, 272 mJ single pulse | do not rely on it |

**Inverter at 25 A RMS, 20 kHz:**
- Conduction: 625 × 0.033 / 2 = 10.3 W per switch. That uses the 175 °C value; at about 110 °C it is lower.
- Switching: E_tot scaled to 22.5 A average is about 59 µJ, × 20 kHz ≈ 1.2 W per leg, 0.6 W per switch.
- About 11 W per switch. With 0.33 K/W plus the TIM's 1.5–2.4 K/W: **about 20–30 K above the heatsink.**

**DAB at 20 A RMS:** 14.1² × 0.033 = 6.6 W per switch, about 12–18 K above the heatsink.

**Gate power:** 57 nC × 21 V × 66 kHz = 79 mW per switch.

### DAB split caps: 6 × 2.2 µF, 3 per half

- User: today's fitted part is a 2.2 µF MLCC; use 6, 3 per half.
- Part in the TDK mid-voltage catalog: **C5750X6S2W225K250KA**, 2.2 µF, 450 V, X6S, 2220, 2.5 mm thick.
  - The same catalog lists a 250 V X7T 2.2 µF (C5750X7T2E225K250KA). That part is too low for the DC+ to
    midpoint position at 225 V plus ripple.
- The catalog has no DC-bias or ripple curves. They come from TDK's online characterisation, and the figures below
  are from the survey agent's reading of it (unverified).
- **Effective capacitance:** about 0.70 µF each at 225 V, so 2.1 µF per half. Both halves are in parallel for AC:
  about 4.2 µF in series with the transformer.
- **Midpoint ripple at 20 A RMS** (fundamental about 28 A peak at 66 kHz): 28 / (2π · 66 kHz · 4.2 µF) ≈ 16 V peak.
- **Series reactance:** about 0.57 Ω. Small against the leakage inductance (e.g. 20 µH is 8.3 Ω), but the DAB
  model should include it.
- **Current per part:** 10 A / 3 = 3.3 A RMS at 20 A, 2.5 A at 15 A.
  - TDK's curve gives about 3 K at 1.5 A for a single part. Scaled with I²: about 8 K at 2.5 A and about 15 K at
    3.3 A, plus mutual heating in a cluster.
  - **OK at 15 A; close to TDK's usual 20 K self-heating limit at 20 A.**
- **Layout:** footprints for 4 per half (8), fit 3 per half as the user wants. Measure the cap temperature at
  20 A, and fit the 4th if needed. Area for 6: about 220 mm². That is the old film / shunt position on side B.
- Keep them away from the clamp screws to avoid flex cracking.

## 16. Card size and joint: 42 mm, Samtec PETC (user 2026-11-22)

Supersedes the 33 × 58 mm card and the tab / header joint in §9 and §11–12.

- **Card 42 × 46.4 mm**, standing 15.6 → 62 mm above the baseboard. Three cards per wall at a 43 mm pitch
  (129 mm per wall).
- **Joint:** one Samtec PETC-01-12-01-RA per card (39.37 mm long) into a PESC-01-12-01-VT on the baseboard. DC+ blade
  at one end, DC− blade at the other, 12 signal pins (2 × 6 at 2.54 mm) between them. It carries the 10 CTRL
  functions of §12 plus 2 n.c. pins next to DC+. Power blades 31 A each (catalogue); see BASEBOARD.md §7c.
- **TOLTs:** LS centre 32.0 mm, HS centre 49.0 mm. The PETC takes the bottom 13 mm of side B.
- **DAB:** the transformer's leakage is the series inductance (no external inductor, user); no primary-side current
  sensor is planned, and the DAB primary card keeps the shunt footprint unfitted.
- Sketch v10: https://claude.ai/artifact/CKkDGaqKjnTjHmvh7nfJTC

## 17. Wired connection: screw terminals and ribbon (user 2026-11-22)

Supersedes §16 (Samtec parts are hard to buy). Details in BASEBOARD.md §7d.

- **Card back to 33 × 58 mm** (4 → 62 mm above the baseboard), LS centre 27.2, HS centre 44.2, 34 mm pitch.
- **DC+ / DC−:** M3 screw terminals side by side at the bottom of side B, twisted 4 mm² pair to a baseboard terminal
  pair. Same M3 terminals for both (user); mark polarity, different stud sizes can come later.
- **CTRL:** keyed 2×5 1.27 mm box header, ribbon to the baseboard. Same 10 functions as §12.
- **Card bus caps:** enough local capacitance that the 50–100 nH wire inductance resonates well above the
  switching frequency (about 3–5 µF effective on the inverter cards). DAB switching frequency needed.
- Sketch v11: https://claude.ai/artifact/CKkDGaqKjnTjHmvh7nfJTC

## 18. DAB at 60–120 kHz (user 2026-11-22: depends on the transformer)

Earlier figures assumed 66 kHz.

- **Switch loss:** conduction 6.6 W per switch at 20 A RMS (§15) does not depend on frequency. Turn-on is ZVS.
  Turn-off from the datasheet scaled to about 25 A: 64 µJ × 25 / 46.9 ≈ 34 µJ, an upper bound because the
  datasheet number is hard-switched. That is ≤ 2 W at 60 kHz and ≤ 4 W at 120 kHz, so **8.6–10.6 W per DAB
  switch**, still below an inverter switch (about 11 W at 25 A).
- **Gate drive:** 57 nC × 21 V × 120 kHz ≈ 0.14 W per switch; the gate supply is fine.
- **Split caps:** the RMS current is set by the transformer current (about 3.3 A per 2220 at 20 A), not by the
  frequency. The midpoint ripple voltage is smaller at higher frequency.
- **Wire pair and card capacitance (§17):**
  - Card bus capacitance on a DAB card: the two split halves in series, about 3 × 0.7 / 2 ≈ 1.05 µF at 225 V per
    half (unverified bias derating), plus the 630 V MLCCs.
  - With 50–100 nH of wire, the L–C resonance is about 0.5–0.7 MHz, 4–6 × the switching frequency. The
    half-bridge bus current has harmonics there (the 5th of 120 kHz is 600 kHz), and the loop is barely damped
    (Z0 = √(L/C) ≈ 0.3 Ω against a few mΩ of wire and MLCC ESR).
  - **Actions:** keep the pair ≤ 5 cm and tightly twisted; give the card an RC damper footprint (R ≈ 0.3 Ω 2512
    in series with 2–3 µF effective, 630 V MLCCs); measure the bus ringing on the prototype and fit the damper only
    if it is needed.
  - Below resonance most of the switching-frequency ripple goes through the wires to the baseboard bulk caps, as it
    does through the pours today: about 12 A RMS AC at 20 A transformer current and about 3 kW. Check the bulk
    caps' ripple rating at 60–120 kHz on the next baseboard.
