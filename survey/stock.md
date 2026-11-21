# Distributor stock check (2026-11-21)

One snapshot. JLC figures come from the JLCPCB parts API (the same stock as LCSC). The full filtered JLC list is in
`jlc_stock_2026-11-21.csv`: SiC and GaN, ≥ 600 V, 20–90 mΩ, stock > 0, 218 rows.

DigiKey figures are from digikey.com (US) product pages, fetched by an agent. Mouser could not be fetched; every
request timed out, and a fetch with a browser user agent was refused. Mouser numbers are search snippets only.

## Caveats

- **JLC "RDS(on)" attribute:** not consistent. Some rows give the typical value and others the maximum, e.g.
  C3M0060065K is listed at 79 mΩ (its maximum). Check the datasheet.
- **HXY MOSFET "...-HXY" listings:** these carry other makers' part numbers, some of which are Si superjunction
  parts, with generic copied specs. Treat them as unknown clones and do not use them.
- **JLC library:** every row is an "extended" library part, which carries the extended-part fee for assembly.
  Through-hole TO-247 parts would be hand- or wave-soldered anyway.
- **DigiKey through-hole price breaks:** 1/30/60/120. Qty 10 costs the same per part as qty 1.

## Shortlist parts

| Part | Pkg | JLC stock / $1 | DigiKey stock / $1 / $10 | Status / note |
|---|---|---|---|---|
| C3M0065090D (today) | TO-247-3 | 0 (C5713513) | 751 / $21.33 | **DigiKey: NRND**; SUPSiC "GC3M0065090D" clone 190 pcs at JLC |
| C4MS065120K | TO-247-4 | 0 | 420 / $7.25 | active, 20 wk |
| C3M0075120K | TO-247-4 | 163 (C5693030); -A 95 (C7429887, $6.86) | 455 / $10.38 | active; Mouser snippet 76 US / 314 EU |
| C3M0060065K | TO-247-4 | 76 / $9.44 (C5713511) | 644 / $10.22 | active |
| C3M0045065K | TO-247-4 | 41 / $7.41 (C7457638) | 473 / $10.70 | active |
| C3M0025065K | TO-247-4 | 98 / $11.12 (C5588735) | n/c | 25 mΩ, 650 V |
| IMZA75R040M2H | TO-247-4 | 0 | 452 / $11.81 | 52 wk lead |
| IMZA75R050M2H | TO-247-4 | 0 | 468 / $10.66 | 52 wk lead |
| IMZA65R040M2H | TO-247-4 | 0 | 0 / $11.14 | 52 wk, no restock date |
| IMZA65R027M1H | TO-247-4 | **1342** / $8.23 (C536297) | n/c | G1, 650 V, 27 mΩ typ |
| IMZA65R048M1H | TO-247-4 | 420 / $4.85 (C536298) | 60 / $11.00 | **Last Time Buy Sep 2027** |
| IMZA65R057M1H | TO-247-4 | 170 / $5.07 (C6879295) | n/c | G1 |
| NTH4L032N065M3S | TO-247-4 | 15 / $9.65 (C32257348) | 35 / $10.67 | 75 wk lead |
| SCT4045DR | TO-247-4 | none | 3515 / $14.22 / $9.94 | active |
| E4M0045075U2 | U2 TSC | 0 | not stocked (reel 800 at $4.10) | part number unconfirmed |
| IMLT65R040M2H | TOLT | 52 / $9.17 (C28760654) | 3061 / $9.23 / $6.30 | 650 V |
| IMLT65R060M2H | TOLT | 88 / $6.32 (C26312791) | n/c | 650 V |
| IMDQ75R060M2H | Q-DPAK TSC | 52 / $7.49 (C47146885) | 0, due Nov 2027 | 750 V; JLC has it, DigiKey does not |
| TP65H030G4PRS | TOLT | 0 (TOLL PQS variant 5 pcs) | 2154 / $10.65 / $7.33 | 16 wk |
| TP65H070G4RS | TOLT | 0 | 0, restock past due | |
| LMG3522R030 | VQFN-52 | 17 + 11 (Q1 variants C22457192 / C22450808) | 1378 / $31.07 / $22.69 | |
| LMG3522R050 | VQFN-52 | 0 | 1746 / $21.75 / $17.39 | |
| IGLT65R025D2 | TOLT | 10 (C43313400) | 0, 1222 due 23 Nov 2026 | |
| IGLT65R045D2 | TOLT | 2 | 469 / $8.57 / $5.83 | |
| IGT65R035D2 | TOLL (bottom-cooled) | 36 / $7.03 (C42669718) | n/c | |
| GS66516T | GaNPX | 0 | **obsolete** (DigiKey suggests IGLT65R025D2) | |
| NV6524 | TOLT | 0 | 1134 / $46.11 | |

n/c = not checked.

## Chinese SiC at JLC (in stock, Kelvin TO-247-4, 650–900 V)

Very cheap, but datasheet quality, gate-oxide reliability and how hot R_DS(on) rises are unknown. Characterise
before use.

| Part | V | mΩ (JLC) | Stock / $1 | LCSC |
|---|---|---|---|---|
| Sichainsemi SG2M040075LJ | 750 | 40 | 70 / $3.02 | C42456088 |
| XNRUSEMI XRC75R40P | 750 | 40 | 30 / $2.83 | C53330224 |
| Bestirpower BCZ65N45M2 | 650 | 45 | 286 / $1.96 | C55087160 |
| Bestirpower BCZS65N45M1 (4S) | 650 | 45 | 450 / $1.65 | C55502718 |
| HIMINGWAY HC034N065R4R | 650 | 43 | 50 / $2.96 | C54864532 |
| GOODWORK GKH80R053HK | 800 | 53 | 4 / $2.06 | C55194762 |
| NCE NCES090P050T4 | 900 | 50 | 18 / $2.47 | C54425836 |
| NCE NCES075P025T4 | 750 | 25 | 10 / $2.21 | C54425822 |
