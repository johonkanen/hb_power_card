# Card-to-baseboard joint: parts survey (2026-11-22)

Web-only search. Labels:
- **[DS]**: read from the manufacturer's datasheet or catalogue PDF.
- **[MFR-web]**: read from the manufacturer's product web page, not the datasheet.
- **[unverified]**: from a distributor listing, a search snippet, or my own estimate.

## Geometry used

- The card face is 2.55 mm from the wall. The card is 1.6 mm thick, so the **back face is at 4.15 mm** from the wall.
- The joint must land in the baseboard at 6–9 mm from the wall. That means each part has to go **about 2–5 mm out from the back face** and then down.
- The baseboard edge is at 2 mm, so baseboard holes near 6 mm keep the annular ring clear of the edge.
- Requirements per net: 25 A RMS continuous, 50 A recurring peak, 450 V DC between DC+ and DC−, and ≥ 2.5 mm creepage.

---

## 1. Right-angle solder contacts and terminals (soldered on both boards)

### 1a. Mill-Max 37xx right-angle PCB pins, .060" / .080" (3760-0-..., 3780-0-14-15-00-00-03-0)
- What it is: a machined brass pin bent 90°. One leg solders through a card hole and the other leg goes down into a baseboard hole. This matches the required geometry exactly. Mill-Max describes the 37xx family as daughter-card pins for perpendicular board-to-board use. [MFR-web]
- 3780: 2.03 mm diameter on both legs, brass, 10 µin Au, solder termination. DigiKey ED10072-ND showed 1,178 in stock, USD 1.09 each at qty 1, 5-week lead time. [unverified, DigiKey listing]
- **Mill-Max publishes no current rating** for these pins. They say the rating depends on the mating socket. Leg lengths were not read because the Mill-Max datasheet fetch failed. [unverified]
- My estimate: a 2.03 mm brass pin has about 3.2 mm² of brass (about 28 % IACS), which is roughly equal to 0.9 mm² of copper. Expect **3 pins per net** to reach 25 A RMS at a modest temperature rise, and this needs to be measured. [unverified]
- Pitch is free. With 3 pins per net plus creepage, the joint fits easily in 33 mm.
- URLs:
  - https://www.digikey.com.mx/en/products/detail/mill-max-manufacturing-corp/3780-0-14-15-00-00-03-0/6012375
  - https://mill-max.com/new_products/detail/140

### 1b. Würth REDCUBE WP-SMRA (SMT, right angled) on the card plus WP-THRBU (THR, M3) on the baseboard
- **7466300R WP-SMRA**: SMT right-angle terminal with a Ø3.3 mm hole (M3), brass, tin-plated, **50 A max @ 20 °C**, MSL1, tape and reel. [DS]
  - Drawing dimensions: 5.0 mm wide, legs about 7.0 mm and 5.0 mm, 0.5 mm wall in the section, 3.0 mm dimension near the hole. [DS, but I read the leg assignment from the drawing text layer, so check it on the drawing]
  - Variants with M2, M2.5 and M3 threads: 7466302R, 74663025R and 7466303R, all 50 A. [MFR-web]
  - Würth lists it for board-to-board and for 90° board-to-board use. [MFR-web]
- **74650173 WP-THRBU**: THR (reflow through-hole), M3 blind-hole internal thread, 7 × 6 mm, **50 A @ 20 °C**. [MFR-web; the current figure comes via a datasheet mirror, unverified]
- How it works: the SMRA is soldered to the card back face, and its horizontal leg lies over the baseboard. An M3 screw goes down into the THRBU on the baseboard.
  - The joint is **screwed, not soldered**. It is still permanent and has a known current rating.
  - Use 1 set per net, or 2 sets per net for margin. The 50 A rating is at 20 °C ambient, not at a stated temperature rise.
- Würth's general REDCUBE THR flyer shows a "90° Board-to-Board" use case. [DS, flyer]
- Availability: DigiKey and Mouser stock REDCUBE parts. Stock for these exact part numbers was not checked. [unverified]
- URLs:
  - https://we-online.com/en/components/products/WP-SMRA_WOPINS
  - https://www.we-online.com/components/products/datasheet/7466300R.pdf
  - https://www.we-online.com/catalog/en/WP-THRBU_BLIND_HOLE
  - https://www.we-online.com/components/media/o664221v410%20info-redcube-terminals.pdf

### 1c. Würth REDCUBE PRESS-FIT right angled, edge position (WP-RAFE), e.g. 74622103
- Size and rating: 7 × 14 mm, M3 internal thread (4 mm), 6 press-fit pins, **130 A**, brass and tin. [MFR-web]
- How it works: the press-fit pins go into the baseboard and the threaded face stands vertical, so the card would be bolted to that face.
- Problems with it:
  - It is press-fit, not solder, and needs a press tool.
  - The screw head would sit in the 2.55 mm gap between the card and the wall, or the thread has to be reversed.
  - A pending PCN (2023-11) is listed for 74622103.
- **Not recommended.**
- URL: https://www.we-online.com/catalog/en/article/74622106 (family page; 74622103 datasheet at https://www.we-online.com/components/products/datasheet/74622103.pdf)

### 1d. Checked and rejected
- **Keystone right-angle power taps** (7690, 7790, 7794, 8190; 6-32 / M3 / M4 screw): rated 15 A, screw terminals, and no board-to-board solder version. [unverified, DigiKey]
  - Keystone 30 A terminals (8196, 8199) are vertical snap-in screw terminals.
  - **No Keystone PCB bus bar part was found.**
  - URL: https://www.digikey.com/en/products/detail/keystone-electronics/7790/2171010
- **Würth WR-PHD**: rated 3 A, signal only. [DS, see section 4]
- **IHI shunt jumpers** (14257 / 14259, 40–115 A, THT staple): these are staples with two parallel legs and cannot make a 90° joint. [unverified] URL: https://lugsdirect.com/14257-45-(40-57A-AMP)-Shunt-Jumper-PCB-Staple-THT.htm
- **TE ELCON, Harwin, Phoenix Contact**: the searches turned up no right-angle board-to-board power part in the 25 A / 450 V class. Not checked further.

---

## 2. Ready-made right-angle board-to-board power (+ signal) connector pairs (pluggable, soldered on both boards)

### 2a. Samtec PowerStrip/40: PET (right-angle terminal) on the card, PES (vertical socket) on the baseboard (best rated fit)
- Ratings [DS, Samtec "High Power Systems" catalogue page F-226]:
  - Pitch 6.35 mm, **58.7 A per blade (1 pin powered)**.
  - **450 VAC / 636 VDC**.
  - Adjacent-blade creepage **3.66 mm**, clearance 3.31 mm.
  - LCP housing, Sn or Au plating, lead-free solderable through-hole. Right-angle and vertical orientations exist.
- Current: the derating with 2 blades powered was not read. With 1 blade per net the margin over 25 A is probably about 2×. [unverified]
- **PETC/PESC combo** (6.35 mm power plus 2.54 mm signal): power blades are 650 VAC / 920 VDC at 31 A, and signal pins are 450 VAC / 636 VDC at 5.7 A. [DS]
  - The smallest standard combo, PETC-01-12-01, is **39.37 mm long, which is too wide for the 33 mm card**. [DS]
  - So use power-only PET/PES plus a separate 2×5 header.
- Still open: the length of PET-02, the RA body height, and the blade offset from the card face. These decide whether the PES holes land at 6–9 mm from the wall, so get the Samtec print. [unverified]
- Availability: Samtec sells direct and through DigiKey and Mouser. [unverified]
- URLs:
  - https://suddendocs.samtec.com/catalog_english/petc.pdf
  - https://suddendocs.samtec.com/catalog_english/mpt.pdf
  - https://www.samtec.com/rugged-power/power-systems/

### 2b. Samtec PowerStrip/30, MPT-RA / MPS (5.00 mm pitch)
- Ratings: 28 A (1 pin powered), 575 VAC / 813 VDC, creepage 2.95 mm. [DS]
- 28 A at 1 pin powered leaves almost no margin at 25 A, so it would need 2 blades per net.
- The **MPTC/MPSC combo is only 250 VAC / 353 VDC, so it is not usable at 450 V**. [DS]
- URL: https://suddendocs.samtec.com/catalog_english/mpt.pdf

### 2c. Samtec mPOWER, UMPT-RA / UMPS (2.00 mm pitch)
- Current per contact: 17.8 A with 1 pin, 15.5 A with 2, 12.9 A with 4. [DS]
- 460 VAC / 651 VDC. [DS]
- **Creepage is 2.20 mm, below 2.5 mm** unless a position is left unloaded between the nets. [DS]
- 25 A per net would need 2 blades per net with 4 powered, which gives about 25.8 A. **That is marginal, so rejected.**
- URLs:
  - https://www.samtec.com/products/UMPT-RA
  - https://suddendocs.samtec.com/catalog_english/umpt-ra.pdf

### 2d. Amphenol PwrBlade+ (right-angle header or receptacle plus vertical receptacle)
- Ratings [DS, Amphenol PwrBlade+ catalogue]:
  - High-power contacts: **58 A at 30 °C rise, 912 V max**, DWV 2500 V.
  - Low-power and signal contacts: 124 V max.
  - Solder or press-fit tails. Power and signal contacts can share one housing.
- Standard part numbers:
  - 2P+16S+2P: right-angle header 10106124-4004001LF, right-angle receptacle 10106126-4004001LF.
  - 10HDP+32S: right-angle header 10106132-A008001LF, vertical receptacle 10106139-A008001LF.
- Problem: **the standard configurations are probably wider than 33 mm** (not measured). A smaller layout would be a custom configuration from Amphenol. [unverified]
- URL: https://www.amphenol.co.jp/military/catalog/pwr_pwrblade_plus.pdf

### 2e. Molex EXTreme Ten60Power (46437 right-angle header / 46562 vertical receptacle; Samtec second source ET60T/ET60S)
- Current: up to 60 A per blade. [MFR-web]
- Voltage sources disagree:
  - Molex: "600 AC / 250 DC", with 600 V tied to the 7.50 mm power pitch.
  - Samtec ET60: 300 VAC / 424 VDC.
- **The DC rating may be below 450 V, so it is unverified and not recommended.** The datasheet fetch timed out.
- URL: https://www.molex.com/en-us/products/connectors/board-to-board-connectors/extreme-power-products/extreme-ten60

---

## 3. Low-tech option: a bent copper strip soldered on the card back and into a baseboard slot

- **I found no standard catalogue part** for an L-shaped busbar with solder tails, about 6–8 mm wide, from Keystone, Würth, Eaton or Mersen.
  - Würth WP-BUTR and the right-angle REDCUBE parts are press-fit, rated 300+ A, and far too big. [MFR-web]
  - The Molex 213205 right-angle busbar connector is silver-plated, rated 200 A, for 4.8 mm bars, and out of stock. [unverified]
- Sources for a custom part (catalogue-style, made to drawing):
  - Würth PowerElement custom busbars: https://powerelement.we-online.de/media_content/pdf1/we-ics-brochure-powerelement-v1.pdf
  - Amphenol IPC PCB busbars, formed tabs, tin, wave-solder: https://amphenol-ipc.com/product/pcb/
  - Mersen formed PCB bus bars: https://www.mersen.com/sites/default/files/files_imported/5-spm-bus-bar-solutions-guide-mersen.pdf
- DIY version, my estimate [unverified]:
  - Strip: tinned Cu, 6 × 0.8 mm (4.8 mm²). At 25 A that is about 5.2 A/mm², which is fine for a joint 5–10 mm long.
  - Card end: the long leg lies flat on an SMD or THT pad on the card back face, or two tabs go through card slots.
  - Bend: about 2–4 mm out from the back face.
  - Baseboard end: the short leg goes into a plated milled slot of about 6.3 × 1.0 mm at 6–8 mm from the wall.
  - Two strips, DC+ and DC−, placed side by side along the 33 mm width with ≥ 2.5 mm gap.
  - This is the lowest-tech option and has the most copper of all. The risks are hand assembly and needing to fixture the solder joint.

---

## 4. Right-angle 2×5 signal header (through-hole on both boards)

- How it mounts: the header's short tails solder into the card from the back face. The long "mating" pins point down and solder into the baseboard.

- **Würth WR-PHD 61301021021**, 2.54 mm, angled dual-row 2×5, THT [DS]
  - 3 A, 250 VAC working voltage, 500 VAC withstand.
  - PA6T housing, UL94 V-0, Au plating.
  - Length 12.7 mm, rows 2.54 mm apart.
  - The drawing shows 6 mm and 3 mm pin-leg dimensions and a 1.5 mm offset. I read this as a 6 mm mating pin and a 3 mm tail.
  - If that reading is right, the mating-pin rows sit about 1.5 mm and 4 mm from the card back face, which is about 5.7 mm and 8.2 mm from the wall. This lands inside the 6–9 mm window, but **the row offsets need checking on the drawing**.
  - URL: https://www.we-online.com/components/products/datasheet/61301021021.pdf
- **Samtec TSW-105-08-G-D-RA** (or -T-D-RA, tin): standard 2.54 mm 2×5 right-angle THT header. Dimensions not read. [unverified]
  - Samtec MTSW-105-xx-x-D-xxx-RA lets you set custom pin lengths.
  - URL: https://www.digikey.com/en/products/detail/samtec-inc/TSW-105-08-T-D-RA/1102319
- **1.27 mm option**: Samtec FTSH-105-01-L-DH-A is SMD right-angle. RS lists the "-DH-TR" as through-hole, but DigiKey lists the base part as SMD. **This is conflicting and unverified, so prefer 2.54 mm.**
  - URL: https://uk.rs-online.com/web/p/pcb-headers/2081447

---

## Recommendation (25 A RMS per net, joint 6–9 mm from the wall)

1. **Lowest electrical and rating risk: Samtec PowerStrip/40.**
   - Parts: power-only PET-02 RA on the card back with PES-02 VT on the baseboard (2 blades: DC+ and DC−).
   - Ratings: 58.7 A per blade, 636 VDC, 3.66 mm creepage, so 1 blade per net has about 2× margin.
   - Signals: Würth 61301021021 2×5 RA header beside it.
   - Condition: first get the Samtec print and confirm that the PET-02 length fits the 33 mm card with the header, and that the PES holes land 6–9 mm from the wall. It is pluggable, which is allowed.
2. **If the joint must be soldered and have no connector: a formed tinned-copper strip, 6 × 0.8 mm, one per net.**
   - It needs a slot in the baseboard. A custom part from Würth PowerElement or Amphenol IPC is better than hand-bending.
   - It has the most copper margin of any option and needs no datasheet rating, but it has to be fixtured during soldering.
3. **Rated, permanent and catalogue: Würth WP-SMRA 7466300R on the card plus WP-THRBU 74650173 on the baseboard, with an M3 screw (each part 50 A @ 20 °C).**
   - Use 1–2 sets per net. It is screwed rather than soldered.
4. **Not recommended:**
   - Mill-Max right-angle pins: no current rating, and they need 3 or more pins per net.
   - mPOWER: creepage and current are marginal.
   - MPTC: 353 VDC.
   - Ten60: DC rating unclear.
   - REDCUBE press-fit: needs a press tool, and the screw would sit in the 2.55 mm gap.
