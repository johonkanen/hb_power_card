# SiC survey (2026-11-21)

Research agent report from manufacturer datasheets (read as PDF text). Stock: one snapshot of LCSC product pages
and DigiKey US; Mouser could not be fetched. "n/v" = not verified. "LCSC: none found" means no listing turned up
through web search, not proof of absence.

## Candidates

| # | Part (mfr) | V_DS | R_DS(on) typ 25 °C / hot | Q_g | E_oss (Q_oss) | Gate rec. (abs) | Package, Kelvin | R_thJC K/W | LCSC | DigiKey US |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | C3M0060065K (Wolfspeed) | 650 | 60 / 80 @175 °C (15 V) | 46 nC | 15 µJ @600 V | −4/+15 (−8/+19) | TO-247-4, yes | 0.99 | C5713511, 76 pcs, $9.53 | 644, $10.22 |
| 2 | C3M0075120K / -A (Wolfspeed) | 1200 | 75 / 100 @150 °C (15 V) | 53 nC | 33 µJ @800 V | −4/+15 (−8/+19) | TO-247-4, yes | 1.1 | -A C7429887, 95 pcs, $6.86; base C5693030 out | n/v |
| 3 | C4MS065120K (Wolfspeed Gen4) | 1200 | 65 (18 V), 75 (15 V) / 122 @175 °C (18 V) | 51 nC | 30 µJ | +15…18 / −4…0 (−10/+23) | TO-247-4, yes | 0.82 | none found | 420, $7.25, 20 wk |
| 4 | IMZA75R040M2H (Infineon G2) | 750 | 40 (18 V), 52 (15 V) / 72 @175 °C | 30 nC | 11.4 µJ (64 nC) @500 V | +18/0 (−7/+23) | TO-247-4, yes | 0.75/1.05 | none found | not listed; IMZA75R050M2H 468, $10.66, 52 wk |
| 5 | IMZA65R040M2H (Infineon G2) | 650 | 40 / 52 (18/15 V); 65 @175 °C | 28 nC | 7.2 µJ (53 nC) @400 V | +18/0 (−7/+23) | TO-247-4, yes | 0.87 max | G1 IMZA65R048M1H C536298, 420, $4.88 | 0, $11.14, 52 wk |
| 6 | NTH4L060N065SC1 (onsemi M2) | 650 | 44 / 60 (18/15 V); 50 @175 °C | 74 nC | Coss 133 pF | −5/+18 (−8/+22) | TO-247-4L, yes | 0.85 | C5209035, 0 | n/v |
| 7 | NTH4L045N065SC1 (onsemi M2) | 650 | 33 / 45 (18/15 V); 41 @175 °C | 105 nC | Coss 162 pF | −5/+18 (−8/+22) | TO-247-4L, yes | 0.8 | C2902168, 0 | n/v |
| 8 | SCT4045DR (ROHM Gen4) | 750 | 45 (18 V); hot n/v | 63 nC | Coss 69 pF @500 V | +15…18 / 0 (−4/+21 DC) | TO-247-4L, yes | 0.98/1.3 | none found | 3515, $14.22 |
| 9 | G3R60MT07K (Navitas) | 750 | 45 / 60 (18/15 V); 61/72 @175 °C | 55 nC | 12 µJ (71 nC) | +15…18 / −5…−3 (−10/+22) | TO-247-4, yes | 0.81 | C25836776, 0 | 238, obsolete (→ G3F45MT06K) |
| 10 | E4M0045075U2 (Wolfspeed, auto) | 750 | 45 / 79 @175 °C (15 V) | 65 nC | 16 µJ @500 V | −4/+15 (−8/+19) | U2 top-side cooled, yes | 0.65/0.845 | none found | not listed; active, reel MOQ 800 |
| 11 | IMDQ75R060M2H (Infineon G2) | 750 | 60 / 81 (18/15 V); 108 @175 °C | 20 nC | 7.5 µJ (42 nC) @500 V | +18/0 (−7/+23) | Q-DPAK top-side cooled, yes | 0.84/1.17 | none found | 0, $8.86, due Nov 2027 |
| 12 | IMLT65R040M2H (Infineon G2) | 650 | 40 / 52; 65 @175 °C | 28 nC | 7.2 µJ @400 V | +18/0 (−7/+23) | TOLT top-side cooled, yes | 0.56 max | IMLT65R060M2H C26312791, 88, $6.38 | 3061, $9.23 |
| 13 | SCT060HU75G3AG (ST) | 750 | 58 (18 V) | 29 nC | n/v | 18 V on (n/v) | HU3PAK top-side cooled, yes | n/v | n/v | last-time-buy 2026-06-30 |
| 14 | IXSJ25N120R1K / IXSJ43N120R1 (Littelfuse) | 1200 | 62 / 36 max @25 °C | n/v | n/v | 0 / +15…18 | ISO247 internally insulated (Si3N4, 2500 VAC); K = Kelvin | n/v | n/v | n/v |

Excluded: C3M0065100K (Last Time Buy; Wolfspeed points to C3M0075120K, C3M0040120K, C4MS065120K); onsemi T2PAK
(only 12–23 mΩ 650 V or 950 V); Navitas isolated TO-247-4 (1.2–3.3 kV only).

## Assessment (agent)

- Conduction at 10–12 A RMS: 11–14 W per switch for 80–100 mΩ-hot parts, 7–10 W for 40–50 mΩ G2 parts. DAB turn-on
  is ZVS, so turn-off at 20–25 A and Q_oss dominate switching; low Q_oss widens light-load ZVS. **Pick a 4-pin
  (Kelvin source) part**, not TO-247-3.
- Recommended: 1. **IMZA75R050M2H / 040M2H** (750 V, lowest Q_g / Q_oss, needs +18 V gate: rails +18/0 or +18/−3);
  2. **C4MS065120K** (runs on today's +15/−4 rails, 1200 V margin, $7.25, in stock; more conduction loss hot, E_oss
  30 µJ); 3. top-side cooled **E4M0045075U2** (+15/−4, R_thJC 0.65, availability unclear) or IMLT65R040M2H
  (TOLT, in stock, 650 V only).
- C3M0060065K: in-stock fallback on today's rails (LCSC too), but 650 V on a 450 V bus plus overshoot is 75–80 % of
  rating (cosmic-ray FIT); acceptable only on the 410 V secondary with good layout.
- Pitfalls: 18 V gate parts lose 30–40 % of their R_DS(on) benefit at +15 V; ROHM SCT4045DR −4 V is its absolute
  DC limit (use 0 V off + Miller clamp); Wolfspeed abs −8/+19 V; top-side pads are drain potential (insulating
  TIM, spring / clamp fixture, no screw hole); D2PAK-7 is bottom-cooled (through FR4, poor fit); **TO-247-4 drain
  (pin 1) next to power source (pin 2) at 2.54 mm pitch leaves about 1.3 mm between the leads at the body**, below
  about 2.5 mm at 450 V PD2 (n/v: check package drawings; options: spread / kink leads, slot, coating,
  high-creepage variants Wolfspeed "K1" / Infineon "IMZC"); ISO247 avoids the pad but is unverified and 1200 V only.

## Sources

Wolfspeed: https://www.wolfspeed.com/c3m0060065k ,
https://assets.wolfspeed.com/uploads/2024/01/Wolfspeed_C3M0060065K_data_sheet.pdf ,
https://www.wolfspeed.com/c3m0065100k ,
https://assets.wolfspeed.com/uploads/2023/08/Wolfspeed_C3M0075120K_data_sheet.pdf ,
https://assets.wolfspeed.com/uploads/2025/11/Wolfspeed_C4MS065120K_data_sheet.pdf ,
https://www.wolfspeed.com/products/power/sic-mosfets/e-series-automotive-qualified-sic-mosfets/e4m0045075u2/ ,
https://assets.wolfspeed.com/uploads/2026/03/Wolfspeed_E4M0045075U2_data_sheet.pdf ,
https://www.wolfspeed.com/products/power/sic-mosfets/1200v-silicon-carbide-mosfets/c3m0075120k1

Infineon: https://www.infineon.com/assets/row/public/documents/24/49/infineon-imza75r040m2h-datasheet-en.pdf ,
https://www.infineon.com/assets/row/public/documents/24/49/infineon-imza65r040m2h-datasheet-en.pdf ,
https://www.infineon.com/assets/row/public/documents/24/49/infineon-imdq75r060m2h-datasheet-en.pdf ,
https://www.infineon.com/assets/row/public/documents/24/49/infineon-imlt65r040m2h-datasheet-en.pdf ,
https://infineon.com/cms/en/product/power/mosfet/silicon-carbide/discretes/imzc120r026m2h

onsemi: https://www.onsemi.com/download/data-sheet/pdf/nth4l045n065sc1-d.pdf ,
https://www.onsemi.com/download/data-sheet/pdf/nth4l060n065sc1-d.pdf ,
https://www.onsemi.com/products/discrete-power-modules/silicon-carbide-sic/silicon-carbide-sic-mosfets/ntt2012n065m3s

ROHM: https://fscdn.rohm.com/en/products/databook/datasheet/discrete/sic/mosfet/sct4045dr-e.pdf ,
https://www.rohm.com/products/sic-power-devices/sic-mosfet/sct4045dr-product

Navitas: https://www.genesicsemi.com/sic-mosfet/G3R60MT07K/G3R60MT07K.pdf

ST: https://st.com/en/power-transistors/sct060hu75g3ag.html ,
https://www.digikey.ca/en/products/detail/stmicroelectronics/SCT060HU75G3AG/22106573

Littelfuse: https://www.littelfuse.com/products/power-semiconductors-control-ics/mosfets-si-sic/silicon-carbide/sic-mosfets/ixsj43n120r1 ,
https://www.mouser.hk/littelfuse-ixjsxn120r1-mosfets

LCSC: C5713511, C7429887, C536298, C2902168, C5209035, C25836776, C26312791 (https://www.lcsc.com/product-image/<code>.html)

DigiKey: C3M0060065K /12525335, C4MS065120K /27574626, IMZA75R050M2HXKSA1 /29177079, IMZA65R040M2HXKSA1 /22157702,
IMDQ75R060M2HXTMA1 /26424560, IMLT65R040M2HXTMA1 /23018594, SCT4045DRC15 /16284144, G3R60MT07K /14205140
(https://www.digikey.com/en/products/detail/...)
