# Half-bridge power card examples: survey

Survey date: 2026-11-22. Sources were read on the web only (WebSearch, WebFetch, and PDFs converted with pdftotext).
Our target is a vertical plug-in half-bridge card, about 33 × 55–60 mm, with 2× IMLT65R040M2H (TOLT, top tab = drain).
The switch face is pressed against a PE heatsink wall through an insulating TIM. Bus up to 450 V, DAB at 66 kHz, 10–12 A RMS, 20–25 A peak.

Marking:
- **[P]**: read in the primary document (vendor user guide, app note or datasheet).
- **[U]**: unverified. It comes from a search-engine summary, a distributor listing or a sibling part, or it is my inference. Confirm before relying on it.

## Summary table

| # | Design | Switches / package | Driver + isolated supply | Gate V | Card size / orientation | Connector | Heatsink press | TIM | Notes |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Infineon EVAL_5K5W_3PH_LLC_SIC2 (AN191821), "TOLT power card" | 6× IMLT65R050M2H, TOLT, 650 V 50 mΩ [P] | 2EDR9259X dual reinforced isolated driver, high side on a bootstrap (ES1JL diode). The primary 18 V comes from the ICE5QR2280BG-1 flyback [P] | +18 / 0 V unipolar, 5.1 Ω gate resistor, BAT165 turn-off diode [P] | One daughter card carrying 3 half-bridges plus drivers, plugged into the main board. Whole PSU is 180 × 73.5 × 40 mm [P] | Card pins carry VB, 0Vpri, 18Vpri, SWR/SWW/SWB (9-pin header seen on the main-board drawing) [P] | **"Heatsink is attached to the board using clips"** [P]; clip part not named | Not named | Closest Infineon example to ours: same device family, a vertical TOLT card, and drivers plus 220 nF bypass on the card. Main board is 4-layer 3 oz [P]. Main-board clearance table: 7.0 mm primary to secondary, 1.5 mm between primary nets, 3.2 mm to earth "E" [P] |
| 2 | TI LMG3522EVM-042 / LMG352XEVM-04X (SNOU178A) | 2× LMG3522R030 GaN with integrated driver, top-side-cooled ts-QFN 12×12 [P] | ISO7741 + ISO7762 digital isolators. Each side has an SN6505B transformer driver + Würth 750315371 transformer (105 µH), followed by an LDO for the GaN VDD [P] | Driver is integrated in the GaN die; 12 V / 5 V aux input [P] | Daughter card. The right-angle 2×6 header implies it stands perpendicular to the LMG342X-BB-EVM [U, from the R/A header] | Logic: 2×6 100 mil R/A header, Samtec TSW-106-08-G-D-RA (PWM_H/L, FAULT, OC, TEMP, 12 V, 5 V, AGND). Power: 3 Mill-Max 3621 pins for HV, SW, PGND [P] | Heatsink 35 × 50 × 20 mm "with push pin and spring" (S05MZZ14), plus a 12 V fan [P] | "Electrically isolated TIM with sufficient dielectric strength"; product not named [P] | HF decoupling 4× 22 nF 1 kV 1206 + 4× 100 nF 1 kV 1812, both X7R [P]. Cycle-by-cycle OCP and latched SC are in the GaN [P]. Footprint for custom motherboards is in §5 [P] |
| 3 | TI PMP23249 / TIDT304 compact LMG3522R030 daughter card | Same as #2 | Same family | – | 37 × 40 mm, tested on the PMP23069 1.4 kW PFC motherboard [P] | Not stated in the test report | Not stated | Not stated | Shows that a complete GaN half-bridge with isolated bias fits in 37 × 40 mm [P] |
| 4 | Wolfspeed SpeedVal TOLL power daughter card MOD-PWR-MM-…L (PRD-06834) | 2× C3M00xx065L, TOLL, bottom-cooled [P] | No driver on the card. A separate gate-driver daughter card plugs into the motherboard [P] | Set by the driver card | 110 × 64.1 mm plug-in card [P] | **164-pin card-edge connector, 82 pins per side.** DC+ and DC− use opposite faces for a low-inductance overlapped bus [P] | Heatsink on the back of the PCB with **spring-loaded push pins** [P] | 32 × 32 × 1 mm AlN plate with about 100 µm grease on each face (thermal vias through the PCB) [P] | Shunt of 8× 0603 resistors in parallel (40 mΩ each, 5 mΩ total), MMCX for Vgs/Id, BNC for Vds, local Miller-clamp option, asymmetric Rg with a diode, 1 nF Cgs option [P] |
| 5 | Wolfspeed CRD-22DD12N-U2, 22 kW CLLC | E3M0032120U2 / C3M0032120U2, U2 TSC, 1200 V 32 mΩ [P, web page] | TI UCC5350 (5 A, Miller clamp). Two 2 W isolated DC/DC converters, 15 V in, +15/−3 V out (part number not on the page) [P, web page] | +15 / −3 V [P] | Main board + control board + aux board; not a daughter card | – | "Tooled heatsink to simulate cooling plate"; method not stated on the page | – | Design files ZIP: https://assets.wolfspeed.com/uploads/2025/09/Wolfspeed_CRD-22DD12N-U2_Design_Files.zip (not opened) |
| 6 | Wolfspeed PRD-08182 TSC test board (app note, not a kit) | 6× U2 as 3 half-bridge legs, switches on the bottom face only [P] | Gate bias +15 V from DC/DC (static test) [P] | – | – | Screw terminals for DC+/DC− | Screws through 9 holes into a threaded heatsink, plus **pressure bars** for AlN and pad [P] | Tested: 1 mm AlN + grease; Bergquist TSP 1800ST 0.203 mm pad; Bergquist TGF 4500CVO gap filler about 1.5 mm; hybrid [P] | 4.5 kV DC hi-pot for 10 s, heatsink to bus [P]. U2 clamp test: 1 Nm = about 660 N and 1.5 Nm = about 1000 N with M3 screws on Al bars, no damage [P] |
| 7 | Infineon REF-SMD5KIMSQM2INV servo inverter (UG 2026-03-02) | 3× IMSQ120R012M2H, Q-DPAK dual half-bridge, TSC [P] | 1ED3322MC12N (1ED-F3, DESAT, Miller clamp, DSO-16 WB, 8 mm creepage); isolated 18 V from a flyback (Würth 750345702) [P] | +18 V (0 V off) [P] | Round PCB, Ø110 mm, 4-layer FR4, parts on both faces [P] | 34-pin control interface | Heat sink against the Q-DPAK tops [P] | **HALA TGF-WP1000-SI**, 1.0 mm, 6 W/mK, compressed to 0.42 mm at 60 psi, giving 0.10 °C·in²/W. With a 43.9 mm² pad that is Rth = 1.47 K/W [P] | DESAT 33 pF, about 700 ns blanking; 4 mΩ shunts + ACPL-C87A isolation amplifier [P] |
| 8 | Infineon EVAL_QDPAK_FB_V2_1 (UG110515) | 4× AIMDQ75R016M2H, Q-DPAK TSC, 750 V [U] | 2EDB9259Y dual isolated driver, 150 mil DSO [U] | [U] | Full bridge; intended for single-pulse and switching tests [U] | – | – | – | PDF (mouser.lt/pdfDocs/Q-DPAKFullBridgeV21EvaluationBoarduserguide.pdf) timed out, so nothing was read |
| 9 | Infineon KIT_1EDB_AUX_SiC (AN_2209_PL21_2209_125749) | Driver module only | **1EDB9275F + 2EDN7533B push-pull at 2.1 MHz + ICE XT04 1:1 transformer (3 pF), TL432-regulated positive rail** [P] | Default +18 / −1 V; options +18/−5, +15/−4, +20/−3, set by R5/R6/R7 [P] | 2.8 mm thick module soldered onto a DSO-8 150 mil footprint (GNDO pin becomes the supply midpoint) [P] | 1.27 mm pitch option [P] | – | – | Pattern for a tiny per-switch bipolar supply on our card. Note: the 2022 text says CoolSiC (G1) must not see static VGS below −2 V [P] |
| 10 | Nexperia NX-HB-GAN039-TSCUL (UM90008) | GAN039-650NTB, CCPAK1212i TSC GaN, 33 mΩ [U] | [U] | – | 3.5 kW, 400 V half-bridge buck/boost board [U] | – | – | – | Nexperia, Mouser and manuals.online all returned 403 or timed out, so nothing was read |
| 11 | GaN Systems GS66508T/GS66516T-EVBDB2 + GS665MB motherboard | GaNPX T-type, top-side cooled [U] | Isolated drivers + isolated DC/DC on the daughter board [U] | – | Daughter board on a universal motherboard [U] | – | 35 × 35 mm finned heatsink with an M3 tapped hole [U] | – | Discontinued [U]. The manual PDF timed out |
| 12 | ST STDES-SICGPHU3 (UM3314) | 2× SiC in HU3PAK, TSC [U] | STGAP2HS isolated driver; L6596I isolated fly-buck supply [U] | – | Double-pulse platform [U] | – | – | – | PDF timed out |

Not found: no Infineon EVAL board that uses IMLT65R040M2H itself. No Wolfspeed U2 SpeedVal daughter card (only a third-party listing [U]). No onsemi T2PAK half-bridge EVB. No ROHM top-side-cooled half-bridge EVB. No open-source (KiCad/OSHW) top-side-cooled SiC power card. The closest open hardware is the Ennoid/EVGE dual gate driver on GitHub [U].

## Notes per design

### 1. Infineon EVAL_5K5W_3PH_LLC_SIC2: TOLT power card [P]
- Source: AN191821 V1.0 (2025-07-03), https://www.infineon.com/assets/row/public/documents/24/42/infineon-evaluation-board-eval-5k5w-3ph-llc-sic2-applicationnotes-en.pdf
- The card carries three TOLT half-bridges with one 2EDR9259X per bridge. Each gate has 5R1 in series, a BAT165 diode for turn-off, and a 100 Ω pull-down. VDDB is bootstrapped from 18Vpri through 1 Ω + ES1JL, with 1 µF bootstrap capacitors and 100 nF on VDDI. The DC bus has 220 nF bypass capacitors placed on the card (schematic Fig. 12).
- The text says top-side cooling lets "bypass capacitor or gate drivers ... be placed on either side of the PCB". The heatsink is clipped onto the board. The note gives no clip part number, TIM or TIM thickness.
- At 400 V it drives CoolSiC G2 unipolar, +18/0 V. This is Infineon's own choice for this device family in a resonant converter.
- The main board is 4-layer, 3 oz. The clearance matrix (Fig. 11) uses 7.0 mm primary to secondary, 1.5 mm between primary HV nets and 3.2 mm from any primary net to "E" (earth). That 3.2 mm is a useful datum for HV net to PE clearance at 400 V.

### 2–3. TI LMG352x half-bridge daughter cards [P]
- Sources: SNOU178A, https://www.ti.com/lit/pdf/snou178 ; SNOAA70, https://www.ti.com/lit/an/snoaa70/snoaa70.pdf ; TIDT304, https://www.ti.com/lit/pdf/tidt304
- The card brings out a 12-pin logic interface on a 100 mil R/A header and three power pins (HV, SW, PGND). AGND and PGND are functionally isolated on the card. Each side has its own SN6505B and transformer bias, so each FET has a floating supply.
- The heatsink is pressed with push-pins and springs. TI warns that the two exposed pads sit at different HV potentials, so the TIM must be insulating. A coldplate variant also exists.
- SNOAA70 gives measured RθJC-to-plate for a 64 mm² pad at 0.9 mm compressed TIM:
  - Fujipoly GR80A (8 W/mK): 2.27 K/W
  - Sekisui XLIM-HL: 2.65 K/W
  - LiPoly T-Work9000 (20 W/mK): 1.83 K/W
  - LORD SC1500 gel: 3.72 K/W at 0.9 mm, 2.95 K/W at 0.6 mm
  - Momentive TIA282GF gel: 2.41 K/W at 0.9 mm, 2.0 K/W at 0.6 mm

  SNOAA70 also says to check creepage and clearance from exposed copper, the coldplate and the screws to HV parts.

### 4. Wolfspeed SpeedVal TOLL power card [P]
- Source: PRD-06834 Rev 2, https://assets.wolfspeed.com/uploads/2022/12/Wolfspeed_SpeedVal_Kit_TOLL_Power_Daughter_Card_User_Guide.pdf ; design files: https://assets.wolfspeed.com/uploads/2022/12/Wolfspeed_MOD-PWR-MM-L-L_All_Design_Files.zip
- The card plugs in through a 164-pin card edge. DC link pins sit on opposite faces of the edge so the bus loop overlaps through the board. The card carries a 6× 20 kΩ bleeder, an HV LED and an RC snubber across the DC bus.
- The heatsink uses spring push-pins, with an AlN plate (32×32×1 mm) greased about 100 µm on each side. For us the useful parts are the edge-connector concept and the push-pin spring. The thermal path differs because these switches are bottom-cooled TOLL.

### 6. Wolfspeed PRD-08182 "Designing with TSC packages" [P]
- Source: https://assets.wolfspeed.com/uploads/2025/08/Wolfspeed_PRD-08182_Designing_with_Wolfspeed_Top_Side_Cooled_Packages_Application_Note.pdf
- Wolfspeed TOLT is 2.35 mm tall with a negative standoff. U2 is 3.6 mm tall with a positive standoff.
- For a pad TIM, cut the pad so it overhangs every device edge. This prevents a short from the drain tab to the heatsink. Check that the pad's dielectric breakdown suits the working voltage.
- For a gap filler, use PCB-to-heatsink spacers so every device gets at least the minimum thickness the insulation needs.
- Uneven drain-side solder can tilt a package (watch the thermal reliefs and stencil). PCB warp also opens gaps. Use as many screws or springs as practical, or a thicker or stiffer PCB.
- Clamp torque should conservatively be 1–1.5 Nm with M3 screws (about 660–1000 N tested on U2). Apply the force centrally, not at the package edges.
- Measured TIM RθCH: about 1.1–2 K/W for thick gap filler.

## Mounting and insulation guidance for top-side-cooled packages on an earthed heatsink

### Infineon AN_2205_PL51_2206_134808, "TOLT package" V1.1 [P]
Source: https://www.infineon.com/assets/row/public/documents/24/42/infineon-power-mosfet-to-leaded-top-side-cooling-tolt-package-applicationnotes-en.pdf

- **Package:** TOLT is JEDEC HDSOP-16 with a flipped leadframe. One row of 8 leads is drain, tied to the top pad. The other row is gate plus 7 source leads. It has a negative standoff, and the lead tolerance is 0.1–0.16 mm. Body height is ±0.05 mm. The exposed pad is not tin-plated, so it stays flat.
- **TIM:** typical TIMs are 3–6 W/mK. With 3–4 W/mK at a realistic 300–500 µm, Rth j–heatsink is 1.5–2.4 K/W. At 2.4 K/W and ΔT = 90 K that allows about 40 W per device. Examples given: Bergquist Gap Pad HC5.0, Gap Pad 3500ULM, Gap Filler 4000, Liqui-Form 3500; Laird Slim TIM 10000 and T-flex UT20000; Shin-Etsu G-777; Loctite TCP 4000 D (phase change).
- **Force:**
  - Board-level reliability was tested with **20 N on top** during temperature cycling on board: 3000 cycles passed.
  - The package withstands **>1500 N**.
  - Typical bolting torque is 0.5–1.0 Nm.
  - PCB bending changes the TIM gap. Fix it with standoffs under the PCB or extra heatsink-to-PCB mounts.
- **Layout:** parts can go on the opposite PCB side, and source–drain creepage is increased. Rpackage is 0.25 mΩ and Ls about 4 nH, depending on layout.

### Infineon Q-DPAK top-side-cooled 1200 V automotive app note (documentation.infineon.com, v1.0.0, 2024-10-16) [P via web page; summarised by the fetch tool]
Source: https://documentation.infineon.com/atv-high-power/docs/mhd1762749828600

- **Preferred TIM:** gap filler plus an isolation foil, or a ceramic plate, for guaranteed isolation. Grease or an ultrasoft pad must fill the mold groove completely so the creepage path holds.
- **Force:** about 100 N per package presses the body almost onto the PCB, because the leads act as springs.
- **Creepage:**
  - The groove gives >4.75 mm creepage. With CTI >600 mold compound that is good for >950 Vrms (IEC 60664, PD2).
  - Check creepage from the exposed-pad tie bars to top-layer copper at other potentials: route only drain under the tie bars or cut the copper there.
- **Stiffening:** rather than adding screws through the planes, press the PCB from the back with spacers or connectors placed opposite each package, one per package. Use a stiff enclosure.

### Not readable
- Infineon "Top side cooled package for high voltage application" app note: the EN URL returns 404 and the JA PDF needs a login.
- The Infineon community thread with a TOLT force attachment needs a login.

## What we can reuse

1. **Clip / press method.**
   - Our card already stands against the wall, so the wall is the heatsink. Press the card toward the wall with a **spring element at the back of the card, directly behind each TOLT**: one per package, as Infineon's Q-DPAK note recommends. Options are a spring clip over the card edge (like the "heatsink attached using clips" of EVAL_5K5W) or a stiff bar on the back component side, screwed to the wall with M3 at 0.5–1.0 Nm.
   - Target 20–100 N per package. Infineon proved 20 N in temperature cycling on board, the package survives >1500 N, and Q-DPAK uses about 100 N. Spring force is better than rigid screws because it absorbs PCB warp.
   - On the back face, keep a free footprint and a no-component zone behind each TOLT for the spring or bar contact. That area must also clear our 18–20 mm back-component envelope.
   - Make the card lean on 2–4 spacers to the wall. Size them so the TIM ends up at its target compressed thickness (Wolfspeed and TI both use standoffs to set the TIM thickness).
2. **TIM at 450 V to PE.**
   - Use a fiberglass-reinforced silicone pad with a stated breakdown (for example a Bergquist TSP/Sil-Pad class, about 0.2–0.25 mm, the type Wolfspeed tested at 0.203 mm), or a 1 mm, 6 W/mK gap pad compressed to about 0.4–0.5 mm (HALA TGF-WP1000-SI as used on the Q-DPAK servo board, 1.47 K/W on a 44 mm² pad).
   - If basic insulation to PE has to be guaranteed, add an isolation foil (polyimide or Sil-Pad) under a soft gap filler, as in the Infineon Q-DPAK note.
   - Expect Rth j–heatsink of about 1.5–2.5 K/W per TOLT.
   - Cut the pad to overhang the package by at least a few mm on all sides, toward the drain-lead row too.
   - Hi-pot heatsink to bus at a stated level (Wolfspeed used 4.5 kV DC for 10 s).
3. **Creepage on the card face.**
   - The drain tab and drain leads sit at DC+ (high-side switch) or SW (low-side switch). Keep any PE-side metal (spacers, clip, screws) beyond the clearance distance from the drain leads and switch-node copper.
   - Infineon's EVAL_5K5W main board uses 3.2 mm from primary nets to earth, 1.5 mm between primary nets and 7.0 mm primary to secondary.
   - Don't put foreign-potential copper under the TOLT tie bars (lesson from the Q-DPAK note).
4. **Driver + isolated supply.**
   - Unipolar **+18/0 V** is what Infineon itself runs with CoolSiC G2 TOLT (2EDR9259X, EVAL_5K5W) and with Q-DPAK (1ED3322MC12N, REF-SMD5K). Our IMLT65R040M2H's siblings list 18 V on / 0 V off as recommended and −7…23 V static [U, from IMBG/IMW65R040M2H datasheets; check the IMLT datasheet]. So **+18/−3 V is within ratings for G2** [U]. The "no static VGS below −2 V" warning in KIT_1EDB_AUX_SiC dates from the CoolSiC G1 era.
   - **(a) Bootstrap high side**, as in EVAL_5K5W: one 2EDR9259X / 2EDB-class dual driver, ES1JL plus 1 Ω bootstrap. Cheapest and smallest, but bootstrap needs the low side to switch regularly, which suits 66 kHz DAB and inverter legs but makes start-up and burst modes harder.
   - **(b) Per-channel isolated supplies.**
     - The KIT_1EDB_AUX_SiC pattern: 2EDN7533B push-pull plus XT04 transformer plus TL432, with a regulated +18 V and a −1 to −5 V rail set by three resistors. It is 2.8 mm thick, so it fits on the back face.
     - TI SN6505B plus a small transformer (LMG352x EVM pattern).
     - A module such as UCC14240-Q1 (+18/−4 V class [U]).
     - Wolfspeed used 2 W DC/DC modules giving +15/−3 V on the U2 CLLC.
   - Driver candidates: 1EDB9275F (single, 3 kVrms, DSO-8), 2EDB9259Y/2EDR9259X (dual), or 1ED3322MC12N if DESAT is wanted.
5. **Connector style.**
   - Separate logic and power. The TI card uses a 2×6 100 mil R/A header for logic (PWM_H/L, FAULT/OC per side, TEMP, 12 V, 5 V, AGND) plus 3 thick pins (DC+, SW, DC−).
   - Wolfspeed uses a high-pin-count card edge with DC+ and DC− on opposite faces to overlap the bus loop. That is attractive for our 33 mm wide card if a 2-sided edge with many parallel pins can carry 25 A peak.
   - Keep AGND and PGND functionally separate on the card.
6. **Capacitor placement.**
   - Put the HF bus decoupling right at the TOLT pair:
     - TI: 4× 22 nF 1 kV 1206 + 4× 100 nF 1 kV 1812, X7R
     - Infineon: several 220 nF per bridge
   - With a top-side-cooled device, place the loop capacitors on the **opposite face directly under the switches** and the return plane on the layer below, because no thermal vias are needed (Infineon AN191821 §1.6, Wolfspeed PRD-08182).
   - Add a bleeder and an HV LED (Wolfspeed) and an optional RC snubber across the bus.
7. **Sensing and protection.**
   - Options are DESAT (1ED3322MC12N, 33 pF giving 700 ns blanking) or a shunt (Wolfspeed: 8× 0603 in parallel with an RC compensation network). For DAB current, a card-level shunt or Hall sensor on SW is optional.
   - Wire the FAULT signals so either fault turns both switches off (TI caution).
