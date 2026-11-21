# GaN survey (2026-11-21)

Research agent report, web sources. Stock and price figures are search-engine snapshots of DigiKey regional sites,
element14 and LCSC; LCSC / Mouser pages could not be read directly. Indicative only. **(U)** = unverified or from
memory.

## Candidates

| # | Part (mfr) | V_DS / transient | R_DS(on) 25 °C / hot | Q_g | Q_oss / E_oss @400 V | Gate drive | Package, cooling | R_thJC K/W | Price / stock |
|---|---|---|---|---|---|---|---|---|---|
| 1 | GS66508T (GaN Systems → Infineon) | 650 / 750 V (U) | 50 / ~129 mΩ @150 °C (U) | 6.1 nC | ~57 nC / ~7 µJ (U) | e-mode 0/+6 V (−3/+6), abs −10/+7 V | GaNPX-T 9×7.6, top | ~0.5 (U) | LCSC C2856304 ~$25, 0 stock |
| 2 | GS66516T | 650 / 750 V (U) | 25 / ~65 mΩ (U) | 14.2 nC | ~113 nC / ~15 µJ (U) | as #1 | GaNPX-T, top | ~0.27 (U) | LCSC C35293157, stock ? |
| 3 | IGLT65R045D2 (Infineon CoolGaN G5) | 650 / 900 V transient | 45 typ, 54 max / 96 mΩ @150 °C | 6 nC | 45 nC / 6.6 µJ | GIT gate, RC network or 1EDF driver; −8 V clamp | TOLT, top | 1.0 | not found |
| 4 | IGLT65R025D2 | 650 / 900 V (U) | 25 / 30 max | (U) | (U) | as #3 | TOLT, top | (U) | not found |
| 5 | IGOT65R055D2 | 650 / 900 V (U) | 55 max | 4.7 nC | (U) | as #3 | DSO-20-91, top | ~1 (U) | DigiKey UK ~655, £5.15, 35 wk |
| 6 | TP65H070G4RS (Renesas SuperGaN, cascode) | 650 / 800 V | 72 typ, 85 max / 148 mΩ @150 °C | 9 nC | 78 nC / ~8.4 µJ | ±20 V abs, Vth 4 V, standard driver | TOLT, top, source tab | 1.0 | DigiKey NL ~1440, €7.31 |
| 7 | TP65H030G4PRS (cascode) | 650 / 800 V | ~30 (U), 37 max / 62 mΩ @150 °C | 24.5 nC | 135 nC | ±20 V | TOLT, top | 0.65 | (U) |
| 8 | LMG3522R050 (TI) | 650 / 720 V surge, 800 V ringing | 43 typ, 55 max / 73 mΩ @125 °C | integrated | 100 nC | integrated driver, 9–18 V unipolar, 5 V logic, OCP / SC / OT, slew control | VQFN-52 12×12, top | 0.68 | DigiKey UK £15.41 (£9.88 @100), 18 wk |
| 9 | LMG3522R030 (TI) | as #8 | ~30 (U) | — | — | as #8 | as #8 | (U) | (U) |
| 10 | NV6522 GaNSafe (Navitas) | 650 / 800 V (U) | 55 max | — | (U) | integrated, 4-pin, SC 350 ns | TOLT, top | (U) | (U) |
| 11 | NV6524 GaNSafe | as #10 | 25 max | — | (U) | as #10 | TOLT, top | (U) | (U) |
| 12 | ISG6124TP SolidGaN (Innoscience) | 700 V | (U) | — | (U) | integrated (U) | TOLT, top | 0.48 | (U) |

Ruled out: LMG2650 (95 mΩ, bottom-cooled), NV6247 (160 mΩ), LMG3650R035 and TP65H050G4QS (bottom-cooled TOLL),
EPC (not in this voltage / current class), IGLT65R110B2 (bidirectional), CoolGaN G1 600 V (NRND), no 650 V GaN
half-bridge modules small enough.

## Assessment (agent)

- **650 V on 450 V bus** = 69 %: acceptable but tight; GaN has no avalanche, margin comes from transient ratings
  (Infineon G5 900 V, Transphorm 800 V, TI 720/800 V). Needs a tight commutation loop and bus clamping (MOV/TVS);
  no overshoot above about 520 V.
- **Conduction loss is the main finding:** GaN R_DS(on) roughly doubles hot (SiC ×1.3–1.5). At 12 A RMS a 50 mΩ GaN
  part dissipates 14–19 W vs 11–14 W for today's 65 mΩ SiC. To match the SiC part on the DAB leg pick the
  **25–35 mΩ GaN class**; 50–70 mΩ only for lighter legs.
- **GaN vs SiC at 66 kHz:** the DAB is mostly ZVS, so the gain is a wider ZVS range at light load; modest overall.
  Costs: higher dv/dt (EMI, CMTI; Si8271 is 200 kV/µs), less robustness.
- **Gate drive:** e-mode GaNPX reuses Si8271 only with a +6 V rail (SiC rails destroy the gate); Infineon GIT needs an
  RC drive (redesign); **cascode SuperGaN reuses the Si8271 + transformer split rail almost as is** (+12/0 V);
  integrated TI / Navitas parts replace the Si8271 with a digital isolator and need an isolated 12 V per switch.
- **Short circuit:** discrete GaN survives a few hundred ns to about 1 µs (U); the inverter needs sub-300 ns OCP.
  TI LMG3522 and Navitas GaNSafe have it built in.
- **Thermal:** top-side pad + insulating TIM to an earthed heatsink, about 1–1.6 K/W junction to heatsink, 15–25 K
  at 15 W. Check which net the top pad is (TP65H070G4RS: source). Capacitance to the earthed heatsink is a
  common-mode path; the TIM must meet the insulation rating. Thin packages need even clip / spring pressure.

Agent's ranking: 1. TP65H030G4PRS / TP65H070G4RS (lowest-risk swap), 2. LMG3522R050 / R030 (protection, best for
inverter / PFC), 3. GS66516T (continue the e-mode GaNPX concept).

## Sources

- TP65H070G4RS https://renesas.com/en/document/dst/tp65h070g4rs-datasheet
- TP65H030G4PRS https://www.renesas.com/en/document/dst/tp65h030g4prs-datasheet
- TP65H050G4QS https://www.renesas.com/en/document/dst/tp65h050g4qs-datasheet
- IGLT65R045D2 https://docs.rs-online.com/f738/A700000013462275.pdf
- IGOT60R070D1 https://www.infineon.com/assets/row/public/documents/24/49/infineon-igot60r070d1-datasheet-en.pdf
- IGOT65R055D2 https://www.digikey.co.uk/en/products/detail/infineon-technologies/IGOT65R055D2AUMA1/25664309
- LMG3522R050 https://www.ti.com/product/LMG3522R050 , https://www.ti.com/lit/gpn/LMG3522R050 ,
  https://www.digikey.co.uk/en/products/detail/texas-instruments/LMG3522R050RQSR/21737569
- LMG3650R035 https://www.ti.com/product/LMG3650R035 ; LMG2650 https://www.ti.com/product/LMG2650
- GS66516T https://www.mouser.com/datasheet/3/70/1/GS66516T-DS-Rev-210727.pdf ,
  https://www.lcsc.com/product-detail/gan-transistors-gan-hemt_infineon-technologies-gs66516t-mr_C35293157.html
- GS66508T https://lcsc.com/product-detail/GaN-Transistors-GaN-HEMT_GaN-Systems-GS66508T-MR_C2856304.html ,
  https://infineon.com/cms/en/product/power/gan-hemt-gallium-nitride-transistor/gs66508t-tr
- TP65H070G4RS stock https://www.digikey.nl/en/products/detail/renesas-electronics-corporation/TP65H070G4RS-TR/22468942
- Navitas GaNSafe https://navitassemi.com/gansafe/ ; NV6522
  https://navitassemi.com/wp-content/plugins/gb-navitas-stock-checker/product_files/NV6522-Q_GaNSafe_TOLT_55mO%20Max_Datasheet_2024-09-17.pdf
- Innoscience 700 V https://www.semiconductor-today.com/news_items/2025/aug/innoscience-250825.shtml
