# Half-bridge power card – research

Started 2026-11-21. Goal (user): a **half-bridge daughter card** that stands vertically on the baseboard and carries
**both switches and their gate drivers**, plus local DC-link / half-bridge capacitors, so that the baseboard no
longer routes switch nodes and gate loops. Device technology open: GaN, SiC or IGBT.

Starting point: the user's GaN totem-pole switch card v3 (Proteus, 2022), CADCAM in
`reference/gan_totempole_sw_card_v3/`. First target system: the AC PSU (`~/dev/ac_psu_kicad`, v5 layout).

## 1. What the AC PSU needs (from ~/dev/ac_psu_kicad, 2026-11-21)

Today: 12 × Wolfspeed C3M0065090D (900 V, 65 mΩ, TO-247-3 without Kelvin source), standing vertically in the
baseboard and clamped to two heatsink walls (photo `reference/built_unit_iso_heatsink.jpg`: ISO-side wall,
clamp bar with screws over the packages, three gate-drive cards in front).

| Half bridge | Switches | Bus | Domain | Known operating point |
|---|---|---|---|---|
| AFE leg 1 | Q1 (hi) / Q2 (lo) | DC+ / PGND ≤ 450 V | primary | ? |
| AFE leg 2 | Q3 / Q4 | DC+ / PGND | primary | ? |
| DAB primary | Q9 / Q10 | DC+ / PGND | primary | 66 kHz, user 2026-11-22: **60–120 kHz** depending on the transformer; user 2026-11-22: **15–20 A RMS** (earlier estimate 10–12 A RMS, 20–25 A peak) |
| DAB secondary | Q11 / Q12 | ISODC+ / ISOPGND ≤ 410 V | ISO | 66 kHz, user 2026-11-22: **60–120 kHz** depending on the transformer; user 2026-11-22: **15–20 A RMS** (earlier estimate 10–12 A RMS, 20–25 A peak) |
| Inverter leg 1 | Q5 / Q6 | ISODC+ / ISOPGND | ISO | user 2026-11-22: **≈ 50 A recurring peak** (diode-rectifier load); output ≤ 290 Vrms |
| Inverter leg 2 | Q7 / Q8 | ISODC+ / ISOPGND | ISO | as leg 1 |

Six identical half bridges, so **one card design × 6** is the attraction.

Facts that shape the card:
- **Today's gate-drive cards are not half-bridge cards.** J1 drives both AFE low sides (G2, G4), J2 both AFE high
  sides (G1, G3), J8 both inverter high sides (Q5, Q7), J6 both inverter low sides (Q6, Q8); only J3 (DAB primary)
  and J4 (DAB secondary) drive one half bridge. So a half-bridge card regroups the channels: the baseboard PWM
  and isolator assignment changes with it.
- Baseboard headers J1–J4, J6, J8: 2×24 at 1.27 mm, footprint "Pins15-48". Pins 15–40 carry the switch source
  and gate nets **down** to the TO-247s, 43/44 the two PWMs, 45 5 V, 46 GND, 47 PWM_TRANS (gate-supply transformer
  drive), 48 15 V; 25 / 39 carry SDM_RAW_VOLTAGE on some headers (open item in the gate-drive repo).
- Current shunts sit in switch paths: R48 (AFE, in the G1 source path), R64 (DAB secondary, low-side return
  DAB_GROUND → ISOPGND), R91 (inverter output, Q7_S path), each read by an ADuM7701 sigma-delta modulator on the
  baseboard through 12.4 Ω / RC filters. Moving the switch to a card moves or splits these sense paths.
- Gate drive today (repo `~/dev/ac_psu_gate_drive`, board gate_drive_power_asym_fb_v3_ee10): Si8271 per switch,
  IXDD609 driving an EE10 gate-supply transformer from PWM_TRANS, rails +14.5…16 V / −3…−4.5 V.
- Card PWM inputs come from the baseboard's reinforced isolators, i.e. they are already in the power domain
  (primary or ISO). The **card is one domain**; the reinforced barrier stays on the baseboard. Only the
  per-switch gate isolation (functional) and the device-tab-to-heatsink insulation (basic, 2.5 mm class to PE)
  are on or at the card.
- Standard: IEC 61010-1, PD2, insulation targets 5.0 mm reinforced / 2.5 mm basic (see ac_psu
  CTRL_ISOLATION_PLAN.md).

## 2. Reference: GaN totem-pole switch card v3 (CADCAM read 2026-11-21)

- **Board:** 32.9 × 48.3 mm, 2 layers, 1.48 mm FR4, 35 µm copper. Tracks down to 0.152 mm.
- **Connector J9:** 2×25 at 1.27 mm, the same header family as the AC PSU baseboard but with **pins 1–14 used**:
  | Pins | Net |
  |---|---|
  | 1–12 | DC+ |
  | 15–26 | switch node (SIC_HI_SOURCE) |
  | 29–40 | DC− (SIC_LO_SOURCE) |
  | 43 / 50 | PWM_HI / PWM_LO |
  | 44 | 5 V (logic side of the drivers) |
  | 47 | PWM_TRANS (gate-supply transformer drive) |
  | 48 | 15 V (transformer driver supply) |
  | 49 | GND (logic) |
  | 45, 46 | not connected |
  So the power already went through the header: 12 pins per power net. At roughly 1 A per 1.27 mm pin this is
  ≈ 12 A per net, below the DAB's 20–25 A peak / 10–12 A RMS with margin. **The AC PSU card needs a different
  power connection** (2.54 mm pins, press-fit or solder tabs, or bus bars).
- **Switches GAN1 / GAN2:** SMD, one 5.81 × 0.84 mm drain strip, one 4.24 × 0.84 mm source strip 3.6 mm away, and
  two 0.84 mm gate / source-sense corner pads. That looks like a GaN Systems GaNPX package (e.g. GS66508T,
  top-side cooled); **to confirm with the user.** Gate to source resistors R6 / R8.
- **Gate drivers DRV1 / DRV2:** 8-pin, pinout matches **Si8271** (1 VI, 2 VDDI, 3 GNDI, 4 EN, 5 GNDA, 6 VO+,
  7 VO−, 8 VDDA): separate turn-on / turn-off resistors (R5 / R2, R7 / R4). Inferred from the netlist, not
  confirmed.
- **Gate supply:** DRV3, 9 pins with pin 9 = exposed pad on GND, pinout matches **IXDD609** (1/8 VCC, 2 IN, 4/5 GND,
  6/7 OUT), driving a transformer from PWM_TRANS. The transformer is off-card or a fly-lead part: single-pin pads
  J1–J7 with diodes D1–D4 make each driver's split rail (DRV_VCC / DRV_RET around the source, C1 / C2 and C3 / C4,
  bleed R9 / R10). Same scheme as today's AC PSU gate-drive card (yellow transformers in the photo).
- **Half-bridge capacitors:** C7, C8 (pads 1.40 × 5.26 mm, 5.2 mm apart: a large MLCC, about 2220) from DC+ to
  DC−, right beside the GaN pair. That's the commutation loop on the card, as intended for the new card.
- **Test / wire pads:** J5 switch node, J8 DC−.

## 3. Design space (to research)

1. **Devices.** For 450 V bus, 66 kHz, 25 A peak:
   - **GaN 650 V** (top-cooled SMD): best switching, but 650 V margin at 450 V plus ringing has to be checked.
     Needs very tight gate loops and a precise negative or zero turn-off.
   - **SiC 650/750/900/1200 V**: TO-247-4 (Kelvin source, same heatsink mounting as today), or top-side-cooled
     SMD (TOLT, QDPAK, D2PAK-7 bottom-cooled through the board does not suit a vertical card on a heatsink).
     Today's C3M0065090D is the baseline.
   - **IGBT**: possible for the inverter legs at low frequency, **not** for the 66 kHz DAB (tail current).
     One card design for all six bridges would rule IGBT out unless the card takes either footprint.
2. **Mechanics.** Card parallel to the heatsink wall, devices on the heatsink face of the card, pressed by the
   existing clamp bar or spring clips; or TO-247 legs bent 90° through the card. Card height limited by the
   heatsink and the lid (measurement needed). Insulating pad between tab and heatsink (heatsink = PE?).
3. **Power connection to the baseboard:** DC+ / DC− / switch node. Pin count and current per pin, or a soldered
   tab or bus bar. Switch node: to the baseboard (filters, DAB transformer leads) or **straight off the card**
   (blade tab on the card for the DAB transformer lead, as in v5 step 11).
4. **Local capacitors:** film or MLCC on the card, sized for HF ripple; bulk stays on the baseboard.
5. **Gate drive:** keep Si8271 + transformer supply (proven on the built unit), or a dual isolated driver with
   bootstrap / isolated DC/DC module per card. Miller clamp / negative bias depending on device.
6. **Current sense:** shunt and ADuM7701 on the card (only clock / data cross the connector), or Kelvin lines
   through the connector (noise; the built board's measurements were noisy).
7. **Fit to the AC PSU v5/v6 baseboard:** which headers stay, what the baseboard loses (power-stage pours,
   Q5_S / Q7_S switch-node copper near the routing passage), and what it means for the Proteus parity checks.

## 4. Questions for the user

User 2026-11-21: "The board was designed for 65mOhm sic part so anything in that range should work." Device
target for the survey: **R_DS(on) about 50–80 mΩ class** (the AC PSU's thermal and current design assumes
C3M0065090D, 65 mΩ at 25 °C).

1. GaN part on the v3 card and how the card behaved (built? switching frequency, voltage, current reached)?
2. AFE and inverter switching frequencies and currents.
3. Mechanical: free height above the TO-247 tops to the heatsink top / lid, distance from the heatsink face to
   the gate cards, heatsink potential (PE?).
   - Partial answer, 2026-11-22: two tape-measure photos of the built unit, read by eye, about ±3 mm.
     - Top view: heatsink inner face to the gate-card PCBs is about 22–25 mm. The gate-card transformers and the
       TO-247 bodies fill that gap, and the toroidal inductor sits about 5–10 mm further in from the gate cards.
       So the vertical power card has a slot about 25 mm deep, parallel to the heatsink face.
     - With the TOLT card face on the heatsink (TIM 0.2 + TOLT 2.3 + PCB 1.6 mm), the card's back face is about
       4–5 mm from the heatsink, leaving about 18–20 mm of component height on the back side.
     - Side view, tape vertical: the reference points could not be read reliably. The free height still needs a
       number.
     - Height from the baseboard to the lid: **70 mm** (user 2026-11-22).
       - The lid is at PE. Keep the top edge of the card at ≤ 64–65 mm, or the power copper ≥ 5 mm below the
         lid.
       - The card's bottom edge sits on or in its baseboard connector, a few mm up.
       - So the **card is about 55–60 mm tall**.
     - Width from the baseboard (ac_psu.kicad_pcb, 2026-11-22):
       - The TO-247s sit at a 17 mm pitch in both rows.
         - Primary row (y 79.8): Q2 28.75, Q4 45.75, Q3 62.75, Q1 79.75, Q9 97.2, Q10 114.15.
         - ISO row (y −68.1): Q7 17.8, Q5 34.8, Q6 51.8, Q8 68.8, Q11 86.8, Q12 103.8.
       - One half bridge has 2 slots, 34 mm of heatsink, so the **card is ≤ about 33 mm wide**.
       - **Card size about 33 × 55–60 mm**, close to the GaN card v3 (32.9 × 48.3 mm).
     - Leg pairs from the pad nets:
       - Adjacent today: Q3/Q4 (AFE), Q9/Q10 (DAB primary), Q5/Q6 (inverter), Q11/Q12 (DAB secondary).
       - Interleaved today: **AFE Q1/Q2** (x 79.75 / 28.75) and **inverter Q7/Q8** (x 17.8 / 68.8). Half-bridge
         cards need the rows reordered so that each leg is adjacent (phase 4 baseboard impact).
     - Heatsink potential: **PE** (user 2026-11-22). Consequences:
       - The TIM under each TOLT tab is the insulation from DC+ or the switch node to PE: at least basic
         insulation at the 450 V bus.
       - Creepage around the TIM edge, from the tab to the heatsink, must be ≥ 2.5 mm, so the TIM overhangs the
         tab by ≥ 2.5 mm on every side.
       - The gull-wing leads and drain pads sit only about 2.3 mm (the package height) from the PE heatsink face.
         That is too little clearance to rely on, so plan **one insulating sheet over the whole heatsink face of
         the card** (silicone pad or polyimide under thermal pads) rather than single pads, or keep the card's
         copper on the heatsink side away from the heatsink outline.
       - The clamps and springs are at PE: keep ≥ 2.5 mm from any power copper, or insulate them (plastic clip
         or sleeve).
       - Switch-node tab to PE is about 20 pF per low-side switch. At 50 V/ns that is a current pulse of about
         1 A into PE, which returns through the Y caps. The TO-247 tab today is larger, so this is no worse than
         now.
4. Is this card for the AC PSU only, or also for other projects (the GaN bridge, the tube PSU)?
5. Should this live in its own GitHub repo, as `ac_psu_gate_drive` does? (Local repo only for now.)

## 5. Device survey – first pass (2026-11-21)

Details, tables and sources: `survey/sic.md`, `survey/gan.md` (research agents; stock and prices are snapshots,
items marked unverified need a datasheet check before any decision).

- **Size by hot R_DS(on), not the 25 °C figure.** Today's C3M0065090D is about 85–95 mΩ hot: 11–14 W per switch at
  12 A RMS. SiC G2 parts at 40–50 mΩ give 7–10 W; GaN roughly doubles hot, so GaN needs the **25–35 mΩ class** to
  match, and 50–70 mΩ GaN only suits lighter legs.
- **Use a Kelvin-source part** (TO-247-4 or a top-side-cooled SMD): the DAB turns off at 20–25 A.
- **Voltage:** 650 V on a 450 V bus is 69 % before overshoot. Prefer 750 V SiC (or 1200 V); 650 V GaN relies on
  its 750–900 V transient ratings and a tight loop.
- **Gate drive decides as much as the device:**
  - runs on today's +15 / −4 V rails: Wolfspeed C4MS065120K (TO-247-4, 1200 V, in stock), C3M0075120K,
    C3M0060065K (650 V), E4M0045075U2 (top-side cooled U2, availability unclear);
  - Infineon CoolSiC G2 (IMZA75R050M2H / 040M2H, IMLT65R040M2H TOLT) wants +18 V / 0 V;
  - GaN cascode (Renesas TP65H030G4PRS / TP65H070G4RS, TOLT) reuses the Si8271 + split rail at +12 / 0 V;
  - e-mode GaN (GS66516T) needs a +6 V rail; integrated GaN (TI LMG3522, Navitas GaNSafe) replaces the Si8271 and
    brings fast short-circuit protection (useful for the inverter legs).
- **Mechanics fork for phase 3:** TO-247-4 through the card (screw / clamp bar as today; drain–source lead gap at
  the body about 1.3 mm, below 2.5 mm at 450 V, needs lead forming, a slot or a high-creepage variant), or a
  top-side-cooled SMD on the heatsink face of the card (pad is at drain or source potential: insulating TIM and a
  spring / clamp fixture; flatter card, shortest loops).
- Shortlist for phase 3: **C4MS065120K** (drop-in on today's rails), **IMZA75R050M2H** (best switching, +18 V),
  **E4M0045075U2 / IMLT65R040M2H** (top-side cooled SiC), **TP65H030G4PRS** (GaN, reuses the drive),
  **LMG3522R030** (GaN with protection).

## 5a. Decision: top-side-cooled TOLT, IMLT65R040M2H (user 2026-11-21)

User: "use the tolt package like this one" (Infineon IMLT65R040M2H datasheet rev 2.0, 2024-05-02, copied to
`reference/datasheets/`). This settles the mechanics fork: SMD switches on the face of the card that faces the
heatsink. No TO-247 leads, so the drain–source lead-gap problem is gone.

Data from the datasheet:

- **Package:** PG-HDSOP-16 (TOLT). Body 9.7–10.1 × 10.0–10.3 mm, 15.0 mm over the leads, 2.25–2.35 mm high,
  gull-wing leads at 1.2 mm pitch.
  - **Pins 1–6:** power source. **Pin 7:** driver (Kelvin) source. **Pin 8:** gate.
  - **Pins 9–16 and the top tab:** drain. The source and driver-source pins must not be swapped.
- **Footprint:** pads 0.8 × 2.7 mm, 16 of them, pitch 1.2 mm; the two pad rows are 13.7 mm apart (centre to
  centre).
  - Drain is on one row and source / gate on the other, which leaves about 11 mm between drain and source copper
    on the PCB.
  - Gate and Kelvin source sit at the end of the source row, away from drain.
- **Top tab is at drain potential and has no insulation rating** (V_ISO "n.a.").
  - High-side tab = DC+; low-side tab = switch node.
  - Needs an insulating TIM rated for the working voltage, and a spring or clamp fixture (no screw hole).
  - The switch-node tab couples to the earthed heatsink, roughly 20 pF for a 10 × 10 mm pad through 0.2 mm TIM
    (estimate). That is a common-mode path: keep the tab area small and the switch-node copper minimal.
- **Ratings:**
  - V_DSS 650 V. Infineon recommends ≤ 80 % of ratings, i.e. 520 V, so a 450 V bus leaves about 70 V for
    overshoot. Keep the commutation loop tight and the local decoupling right at the pins.
  - dv/dt 200 V/ns; I_D 57 A (T_c 25 °C), 40 A (T_c 100 °C); I_DM 143 A.
  - Avalanche only 4.9 A / 132 mJ single pulse, so do not count on avalanche.
- **R_DS(on):** 40 typ / 49 max mΩ at 18 V and 25 °C; 52 mΩ typ at 15 V and 25 °C; 65 mΩ typ at 18 V and 175 °C.
  R_th(j-c) 0.56 K/W max.
- **Gate:** recommended +18 V / 0 V; static −7 / +23 V, transient −10 / +25 V; V_GS(th) 4.5 V typ (3.5–5.6).
  Q_G 28 nC; R_G,int 3.4 Ω. The datasheet states it resists parasitic turn-on with 0 V off.
- **Switching:** E_on / E_off 30 / 16 µJ at 400 V, 22.9 A, R_G 1.8 Ω (TO-263-7 4-pin measurement).
  Q_oss 53 nC, E_oss 7.2 µJ at 400 V.

Consequences for phase 3:

1. **Losses at 12 A RMS (DAB):** I²R with 55–65 mΩ hot at +18 V gives 8–9.5 W per switch. On today's +15 V rail
   it is about 80–85 mΩ hot (scaled from the 25 °C ratio), 11.5–12 W. That is no better than the C3M0065090D.
   **So the card needs a +18 V gate rail** (either +18 / 0 V or +18 / −3 V).
2. **Thermal:** R_th(j-c) 0.56 K/W plus TIM about 0.5–1 K/W (10 × 10 mm, 0.2 mm, 3 W/m·K gives 0.67 K/W) is
   about 1.1–1.6 K/W junction to heatsink: 10–15 K above the heatsink at 9 W.
3. **Geometry:** the card stands vertically with its switch face pressed against the heatsink wall.
   - Everything else on that face must be lower than the switch height (2.3 mm minus TIM compression), or the
     heatsink needs a relief.
   - Gate drivers, decoupling caps and the connector therefore go on the other face, or on the heatsink face below
     the heatsink edge.
4. **Clamping:** one spring clip or bar per switch, or a bar across both switches of the leg, pressing through
   the card (holes beside the package) or over the card's back. Check the TOLT clip application note.
5. **Voltage margin:** stays at 650 V. If 70 V of overshoot room proves too little, look for a 750 V TOLT or
   Q-DPAK (IMDQ75R060M2H at 750 V; stock was 0 at DigiKey and 52 at JLC on 2026-11-21).
6. **Stock (2026-11-21, `survey/stock.md`):** IMLT65R040M2H DigiKey 3061 at $9.23 (qty 10 $6.30), JLC 52 at
   $9.17. Same footprint and package: IMLT65R060M2H (JLC 88) and IMLT65R026M2H (JLC 10).

## 6. Plan

- Phase 1 – requirements and reference (this file, sections 1–2): done for what the repo shows; the questions above
  fill the gaps.
- Phase 2 – device survey (first pass done 2026-11-21, section 5): candidates in each technology with price and stock (JLC / Mouser / DigiKey), losses at
  the DAB operating point, package and mounting.
- Phase 3 – card concept (device chosen: IMLT65R040M2H TOLT, section 5a): mechanics drawing, connector, gate drive, capacitors, sense; two or three variants with
  a recommendation.
- Phase 4 – baseboard impact on the AC PSU (v5 vs a v6), then the decision. Started 2026-11-22: BASEBOARD.md.
  **Closed 2026-11-22.** Decisions (user): IMLT65R020M2H TOLT on all six cards; 33 × 58 mm vertical cards at a
  34 mm pitch, clamped to the PE heatsink through one insulating sheet; Si8271 narrow-body drivers (functional
  isolation, CTRL isolated on the baseboard); DC+ / DC− on M3 screw terminals with a twisted pair and CTRL on a keyed
  2×5 ribbon (no board-to-board joint); SW on a wire (DAB to the transformer, AFE / inverter to baseboard landing
  terminals at the choke leads); overcurrent through a short sinc filter in the FPGA; v5 TO-247 layout abandoned,
  the next baseboard (v6) carries the cards.
- Phase 5 – card BOM and stock check, then the card schematic and layout in KiCad (one PCB, AFE / inverter / DAB
  population variants).
- Phase 6 – prototype cards tested alone on a heatsink (double-pulse, thermal, DC wire ringing).
- Phase 7 – baseboard v6 in ~/dev/ac_psu_kicad (only with the user's go-ahead).
