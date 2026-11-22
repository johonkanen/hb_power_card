# TIM, press-bar mechanics and DAB split capacitors (2026-11-22)

Research agent report. "Primary" means read from the manufacturer's datasheet, catalog or product page (some
PDFs are manufacturer documents hosted by a distributor; that is noted). Anything marked **(unverified)** came
from a search-engine summary or a distributor listing and was not read in a manufacturer document.
WebFetch only; DigiKey, Murata PIM, TDK product center and t-Global pages could not be read (403, JS or TLS
errors), so most stock and availability statements are unverified.

Pressure context: TOLT top area ≈ 10 × 10 mm = 1 cm². 20 N → 0.2 MPa ≈ 29 psi; 100 N → 1.0 MPa ≈ 145 psi.
So the datasheet points at 50–100 psi correspond to about 35–70 N per package.

## 1. Thermal interface sheet (one sheet ≈ 33 × 55 mm, 450 V DC to PE, hi-pot 2.5–4 kV)

| Material | k (W/m·K) | Thickness | Thermal impedance | Breakdown (ASTM D149) | Hardness | Carrier | Sheets / stock | Source |
|---|---|---|---|---|---|---|---|---|
| Bergquist Sil-Pad TSP 3500 (= Sil-Pad 2000) | 3.5 | 0.254–0.508 mm | 0.33 °C·in²/W @50 psi, 0.25 @100 psi, 0.20 @200 psi (0.010" sample) | 4,000 VAC (thickness not stated; values listed with the 0.010" data) | Shore A 90 (hard) | fiberglass | Sheets and die-cut, with or without PSA (primary). DigiKey SP2000-0.010-00-1212, 12"×12" sheet, BER376-ND; -AC- = adhesive one side **(unverified stock)** | https://datasheets.tdx.henkel.com/BERGQUIST-SIL-PAD-TSP-3500-en_GL.pdf (TDS Nov 2018) |
| Bergquist Gap Pad TGP 3500ULM | 3.5 | 0.508–3.175 mm (no thinner) | 0.39–0.50 °C·in²/W at 30–10 % deflection, measured at 0.040" only | >5,000 VAC (minimum value at 20 mil) | Shore 000 70, modulus 27.5 kPa (very soft) | fiberglass or none | Sheet and die-cut (primary) | https://datasheets.tdx.henkel.com/BERGQUIST-GAP-PAD-TGP-3500ULM-en_GL.pdf (TDS Oct 2018) |
| Fujipoly Sarcon 20GAR / 30GAR / 45GAR | 3.0 (hot wire) | 0.20 / 0.30 / 0.45 mm | 1.27 / 1.74 / 2.09 K·cm²/W (0.19 / 0.26 / 0.32 K·in²/W) at 1.5 MPa (≈218 psi); no low-pressure data | 10 / 11 / 12 kV AC | IRHD 80 / 87 / 87 (hard) | glass cloth | Tape and die-cut (primary); DigiKey/Mouser/LCSC **unverified** | https://marianinc.com/wp-content/uploads/2026/01/SARCON-GAR-series.pdf (Fujipoly ES_DS1080 v3.0, 2022-04-20, distributor-hosted) |
| Kerafol Keratherm 86/60 (pink) | 4.5 | 0.250 mm measured (0.15–0.5 mm possible) | Rti 56 °C·mm²/W = 0.079 K·in²/W (test pressure not in the table; curve to 70 N/cm²) | 5.0 kV AC (20 kV/mm) | Shore A 45–60 (softest of the insulators listed) | **none** (tensile 0.5 N/mm², fragile); 86/60K = one-side adhesive | Sheet; distributors **unverified** | https://www.hilltech.com/pdf/keratherm/Kerafol_Catalog_Keratherm_10-19.pdf (Kerafol catalog 10-19, p. 19, distributor-hosted) |
| Keratherm 86/82 (red) and 86/50 (same catalog) | 6.5 / 3.5 | 0.250 / 0.225 mm | 0.09 / 0.16 K/W (catalog Rth) | **1.0 / 1.5 kV**: too low for the hi-pot | Shore A 60–70 / 70–80 | fiberglass / – | – | same catalog |
| Laird Tflex HR600 (HR610-FG = 0.25 mm) | 3.0 | 0.25–5.0 mm | 0.35 °C·in²/W @40 mil, 10 psi | **not specified**: do not use as the insulation | Shore 00 40 | fiberglass standard at 0.010" | 18"×18" and 9"×9" sheets (primary) | https://gotopac.com/mwdownloads/download/link/id/4297 (Laird DS 052323, distributor-hosted) |
| t-Global GT30 | 3.2 | 0.35 mm | n/v | ≥3.1 kV AC / ≥5.1 kV DC | n/v | fiberglass | **(unverified: search summary only; tglobalcorp.com TLS error)** | https://www.tglobalcorp.com/downloads-detail/gt30-en |
| Bergquist Sil-Pad TSP A2000 (for reference) | 2.0 | – | 0.42 °C·in²/W @50 psi | 6,000 VAC | – | fiberglass | **(unverified: search summary of Henkel page)** | https://datasheets.tdx.henkel.com/BERGQUIST-SIL-PAD-TSP-A2000-en_GL.pdf |

Polyimide-reinforced pads (Bergquist Sil-Pad K-series, Laird Tgard) have high breakdown but are in the 0.9–1.3 W/m·K
range **(unverified, not looked up)**, so they miss the ≥3 W/m·K target.

Notes from primary sources:
- Infineon AN for TOLT (AN_2205 V1.1, 2022-12-06): package height tolerance ±0.05 mm and standoff tolerance
  0.01–0.16 mm. Typical TIMs are 3–6 W/m·K. A 300–500 µm TIM at 3–4 W/m·K gives R_th(j-h) 1.5–2.4 K/W. Its
  example TIM list includes Bergquist Gap Pad HC 5.0, 3500ULM and Laird T-flex. The exposed top pad is not
  tin-plated, so it stays flat.
  https://www.infineon.com/assets/row/public/documents/24/42/infineon-power-mosfet-to-leaded-top-side-cooling-tolt-package-applicationnotes-en.pdf
- Wolfspeed PRD-08182 (Rev. 1, Aug 2025) used Bergquist TSP 1800ST (0.203 mm, fiberglass) as the "silicone gap
  pad" option for TSC packages, with a pressure bar and screws on both sides of the packages.
  https://assets.wolfspeed.com/uploads/2025/08/Wolfspeed_PRD-08182_Designing_with_Wolfspeed_Top_Side_Cooled_Packages_Application_Note.pdf

Assessment (agent):
- Breakdown margin: a single 0.254 mm TSP 3500 has 4 kV AC typical. A 3–4 kV production hi-pot on that is only
  0–25 % margin, and the figure is a typical lab value, not a minimum. For a 2.5 kV hi-pot it is acceptable
  (about 1.6×). For 3–4 kV use TSP 3500 at 0.38–0.508 mm, or Sarcon 30GAR (11 kV) / 20GAR (10 kV).
- Conformance over 0.1 mm of height tolerance: the hard sheets (TSP 3500 Shore A 90, GAR IRHD 80+) barely
  compress, so 0.1 mm height difference has to be taken up by PCB bending or per-package bars, not by the pad.
  Keratherm 86/60 (Shore A 45–60, 5 kV, 4.5 W/m·K at 0.25 mm) is the best compromise found between softness,
  breakdown and conductivity. It has no carrier, though, so cut-through on sharp edges and handling are risks.
  Gap Pad 3500ULM (>5 kV, very soft) conforms fully, but its minimum thickness is 0.508 mm, which roughly doubles
  the TIM ΔT compared with 0.25 mm.
- Estimated TIM resistance per package (1 cm²): TSP 3500 0.254 mm ≈ 2.1 K/W @50 psi, ≈ 1.6 K/W @100 psi
  (0.33 / 0.25 °C·in²/W ÷ 0.155 in²); 20GAR ≈ 1.3 K/W, but only at 1.5 MPa, a pressure the 20–100 N bars do
  not reach.
- Suggested ranking: (1) Keratherm 86/60 at 0.25–0.3 mm if a 5 kV typical breakdown is enough for the chosen
  hi-pot; (2) Sil-Pad TSP 3500 0.38 mm (stocked sheets, well-known, hard); (3) Sarcon 30GAR when the hi-pot is
  4 kV or more and the bars can be stiff.

## 2. Press bar, screws, springs, clips

Primary data:
- Infineon TOLT AN_2205 §4.2–4.3: reliability (TCoB, 3,000 cycles) was tested with 20 N on top; the package
  withstands more than 1,500 N. For a heatsink bolted over the board, it gives 0.5–1.0 Nm bolting torque and
  warns that PCB bending changes the gap. The AN does not recommend any clip. (URL above.)
- Wolfspeed PRD-08182 §5.5 (U2 package, not TOLT): flat aluminium bars with M3 screws on both sides of each
  package. 1 Nm is stated as about 660 N and 1.5 Nm as about 1,000 N; no damage after temperature cycling or
  HTS. Wolfspeed recommends at most 1–1.5 Nm, with the force applied at the centre of the body. (URL above.)
- Lesjöfors DSS 8×3.2×0.3 stainless disc spring (fits M2.5, d = 3.2 mm): l0 0.55 mm, h0 0.25 mm. Force 42 N @
  0.062 mm, 73 N @ 0.125 mm, 96 N @ 0.187 mm (75 %, tolerance +24/−7.2 N), 116 N flat @ 0.25 mm.
  https://shop.lesjofors.com/fi/en-US/all-products/disc-springs-washers/dss-8x32x03-7900/

Unverified:
- DIN 6796 M2.5 conical spring washer: 2.7 × 6 × 0.5–0.6 mm, h 0.61–0.72 mm, flat load ≈ 946 N
  (https://fasten.it/en/norms/norm/din_6796, a copy of the DIN table). This is a lock washer whose flat load is
  about 10× the target force, so it cannot set 20–100 N.
- Fischer Elektronik THFU 3 (TO-218/220/247/264 retaining spring), 50 N spring force, per element14
  https://au.element14.com/fischer-elektronik/thfu-3/clip/dp/1892352. It snaps into a heatsink groove and does
  not press through a PCB.
- Boyd/Aavid 5901G clip for TO-220/218/247 (DigiKey listing, no force given):
  https://www.digikey.ca/en/products/detail/boyd-laconia-llc/5901G/1625698
- No ready-made through-PCB clip for TOLT was found from Infineon, Boyd/Aavid, ATS, Kunze or Fischer. Industry
  practice in the Infineon and Wolfspeed notes is screws plus a bar (or the heatsink bolted to the board).
- G10/FR4 bar stock 6 × 3–4 mm and glass-filled PEEK/PA spacers: not researched against a specific vendor
  datasheet (unverified). G10 is generic, available as flat bar or cut from 3.2 mm laminate.

Torque-to-force estimate (agent calculation, not a datasheet value): F ≈ T / (K·d) with K ≈ 0.2 and d = 2.5 mm
gives F ≈ 2,000 N per Nm. So 20–100 N needs only 0.01–0.05 Nm, which a screwdriver cannot set repeatably.
Wolfspeed's own M3 conversion (660 N/Nm) implies K ≈ 0.5, which shows how uncertain the conversion is.
Recommendation: tighten the screw to a hard stop (a shoulder screw, or a bar resting on a spacer/standoff) and
let a spring set the force:
- One Lesjöfors DSS 8×3.2×0.3 per screw, with the stop set so it compresses about 0.06–0.19 mm, gives 42–96 N.
  The travel is very small, so the stop height must hold about ±0.05 mm. Two springs in series double the
  travel (0.12–0.37 mm for the same force), which tolerates the 0.1–0.16 mm package/TIM stack better.
- Alternative: a small coil compression spring over the screw, e.g. rate about 10–20 N/mm preloaded 3–5 mm,
  is far less sensitive to tolerance. No specific part was checked.
- The bar must stay rigid so the force lands at the package centre (Wolfspeed). Keep the screws close to the
  packages so the 33 × 58 mm card does not bow. Bow also cracks 2220 MLCCs; see §3.

## 3. DAB half-bridge split capacitors (2 × ≈4.4 µF at 225 V DC bias, 10 A RMS each at 66 kHz)

Ripple voltage check (agent): 10 A / (2π·66 kHz·4.4 µF) ≈ 5.5 V RMS per half, so it is small.

### (a) MLCC 2220

- **TDK C5750X6S2W225K250KA**: 2.2 µF ±10 %, **450 V DC**, X6S, 5.7 × 5.0 × 2.5 mm, land 4.1–4.8 × 4.0–5.0 mm
  (primary: TDK-generated part sheet dated 2020-05-26, read as PDF and graphs read off the image;
  https://static.chipdip.ru/lib/879/DOC031879897.pdf, a mirror of the TDK website data).
  - DC-bias curve: about 0.70 µF at 225 V (the temperature curve at 225 V bias also reads ≈0.7 µF, flat from
    −55 to 105 °C).
  - ESR ≈ 5–8 mΩ around 100 kHz.
  - Ripple temperature rise at 100 kHz: ≈ 3 K @1.5 A, ≈ 10 K @2.7 A, ≈ 20 K @3.9 A (single part on TDK's test
    board).
  - LCSC C2168251 exists **(unverified stock)**:
    https://www.lcsc.com/product-detail/multilayer-ceramic-capacitors-mlcc-smd-smt_tdk-c5750x6s2w225k250ka_C2168251.html
  - **Needed per half: 7 pieces** (7 × 0.70 = 4.9 µF), 10/7 = 1.43 A each, ≈ 3 K single-part rise. Clustered
    parts heat each other, so estimate under 10 K; well inside 20 K.
- No 630 V 2.2 µF part exists in a single 2220 chip from TDK or Murata. The largest 630 V 2220 X7T parts found
  are Murata stacked KC355WD7LQ125 (1.2 µF) and KR355TD7LQ105 (1 µF) **(unverified, Farnell listings)**.
- **Murata KC355WD7LP225MV01L**: 2.2 µF 450 V X7T, two chips stacked in a metal frame, 6.4 mm tall
  **(unverified: Farnell listing; Murata PIM page would not load)**.
  https://jp.farnell.com/en-JP/murata/kc355wd7lp225mv01l/cap-mlc-stacked-2-2uf-450vdc-2220/dp/4541690
  X7T should keep more capacitance at 225 V than X6S, and the metal frame tolerates board flex. Its bias and
  ripple data must be checked in SimSurfing before use.
- **TDK CeraLink LP B58031U5105M062** (J-style; I-style = L leads): 500 V, Cnom 1 µF, Ceff 0.6 µF at Vop = 400 V.
  At 225 V the small-signal curve reads about 60 % of Ceff, ≈ 0.37 µF. Body 7.14 × 7.85 × 4 mm, land
  2.45-4.6-2.45 × 8.85 mm. Permissible current ≈ 8 A at 66 kHz, but that rating is at T_device 150 °C (no
  forced cooling), not a 20 K rise.
  Primary: https://www.tdk-electronics.tdk.com/inf/20/10/ds/B58031_LP.pdf (v6.4, 2025-04-24).
  At 225 V bias it would take about 12 per half, so it is the wrong part for a 225 V bias.

### (b) KEMET KC-LINK

The largest 2220 parts are about 0.2 µF 500 V C0G (CKC21C204KCGLCTU) and 0.22 µF is only in 3640
**(unverified, element14/Mouser listings)**. https://sg.element14.com/kemet/ckc21c204kcglctu/cap-0-2uf-500v-mlcc-2220/dp/3677976
C0G has no bias loss, but 4.4 µF needs about 22 pieces per half. Ripple capability is ample, but it is far
over the area budget.

### (c) Polypropylene film

- **TDK B32674 (MKP DC-link, Dec 2021)**, lead spacing 27.5 mm. Primary:
  https://sy-dep-epc-lpc.web.cern.ch/components/datasheets/epc-lpc%20(converters)/MKP_B32674_678_Film-Capacitors_(EPCOS-TDK).pdf
  (TDK PDF, CERN-hosted). I_RMS is the maximum at 70 °C and 10 kHz for ΔT ≤ 20 K. Above 10 kHz the
  I_RMS-vs-frequency curves are flat to slightly falling, so at 66 kHz expect about 0.9–1.0× the 10 kHz value.
  - D3 = 300 V at 85 °C, 450 V Vop at 70 °C:
    - B32674D3475, 4.7 µF: 14.0 × 24.5 × 31.5 mm, 8.5 A, 8.9 mΩ.
    - B32674D3685, 6.8 µF: 18 × 27.5 × 31.5 mm, 11.5 A.
  - D4 = 450 V at 85 °C:
    - B32674D4225, 2.2 µF: 12.5 × 21.5 × 31.5 mm, 6.0 A.
    - B32674D4475, 4.7 µF: 18 × 27.5 × 31.5 mm, 10.5 A, 7.5 mΩ.
  - All are 19–37 mm tall: **they fail the 18 mm height limit standing up**. Laid flat, the height is 11–18 mm
    but the footprint is about 31.5 × 21.5–27.5 mm (≈ 700–870 mm²) per half.
- KEMET R76 630 V 2.2 µF: ≈ 41.5 × 40 × 20 mm, about 11 A @100 kHz **(unverified, search summary of the
  YAGEO/KEMET spec sheet)**. https://www.yageogroup.com/component-documentation/download/specsheet/R76PW433050H3J?lang=en
- WIMA MKP4 400 V: 2.2 µF ≈ 15 × 26 × 31.5 mm (27.5 mm pitch); 4.7 µF ≈ 19 × 32 × 41.5 mm (37.5 mm pitch)
  **(unverified)**. https://wima.de/en/our-product-range/metallized-capacitors/mkp-4
- Vishay MKP1848 / MKP1848S: the datasheet could not be read; low-profile types are listed as 12–24 mm tall
  **(unverified)**. https://www.vishay.com/en/product/28164

### Recommendation (agent)

- Use **7 × TDK C5750X6S2W225K250KA per half** (14 in total): ≈ 4.9 µF per half at 225 V, ≈ 1.4 A per part,
  estimated rise under 10 K.
- Area: one part with pads is about 6.6 × 5.4 mm. Seven on one side take about 250 mm², more than the 13 × 12 mm
  = 156 mm² budget. Splitting 4 on top (2 × 2 ≈ 13.5 × 11.5 mm) and 3 on the bottom of the same 13 × 12 mm fits,
  as long as the back side under the caps is not taken by the press bars. Otherwise allow about 13 × 20 mm per
  half on one side.
- 450 V parts on a 225 V half give 50 % voltage derating. They need the balancing resistors to keep each half
  at or below about 300 V during start-up.
- Flex-crack risk is the main concern: the card is clamped against the heatsink and Infineon notes that the PCB
  bends. Keep the 2220s away from the press-bar screws, orient them along the bending axis, or use the
  metal-frame Murata KC355WD7LP225MV01L (unverified data; if its X7T keeps ≈ 1.1 µF at 225 V, 4–5 per half
  would do).
- Film capacitors cannot meet the 18 mm height and 13 × 12 mm area. Smallest compliant film option: 2 ×
  B32674D3475 per half laid flat, or 1 × B32674D3685 (11.5 A) per half, at about 800 mm² per half.
