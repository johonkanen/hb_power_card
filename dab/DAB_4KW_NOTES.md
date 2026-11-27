# DAB 4 kW: working notes (branch `dab-4kw`)

Running log of the work on `DAB_4KW_PLAN.md`. Labels: **[DS]** datasheet, **[user]** user statement,
**[MKF]** OpenMagnetics, **[FD]** own 3-D field model, **[dL]** de León et al. 2014, **[est]** estimate.

## 2026-11-27: started (steps 1, 2 done in first form; step 3 begun)

### Built unit, user information (step 0 partial)
- Runs at **140 kHz** [user]. Leakage believed **about 10 µH** [user, not measured: transformer is assembled].
- Winding: **4 P + 4 S sectors alternating**, wound symmetrically around the core [user]. About 20 turns per winding
  (plan §2), so 5 turns per sector [est].
- Not known yet: wire OD and type, unwound gap between sectors, how the 10 µH was obtained, firmware phase shift at a
  known power, dead time.

### Step 1: core model (`tools/mp7109.py`, `tools/mkf_mp7109.py`)
- Pair: AL 434.8 nH/N² [DS] → Lm = 174 µH at 20 T, 250 µH at 24 T (25 °C; +16 % at 100 °C, bulletin p. 4).
- MKF custom shape (bare core 56.4 / 38.2 / 14.5 mm, 0.4 mm epoxy coat assumed [est]) + custom material
  "MICROLITE 245" (µ 192.6 on the bare rectangle, fitted to AL; Steinmetz fits per band from the bulletin formula):
  **MKF Lm 173.9 µH at 20 T = AL 434.8 nH/N²** (exact match by construction of µ; checks shape and stacking).
- MKF's geometric Ae is 2.64 cm² against Ac 2.06 cm² [DS]: the datasheet Ac includes the ribbon stacking factor.
  B is computed with the datasheet Ac (conservative).
- Core loss: bulletin formula, square-wave form: hysteresis term unchanged (f¹: energy per cycle), eddy term × 8/π².
  Mass 217 g (Vol × 7.18, upper bound [est]). 20 T, ±200 V: **140 kHz 0.087 T 17.4 W**, 200 kHz 11.1 W, 250 kHz 8.7 W;
  24 T 140 kHz 11.1 W. MKF's own core-loss call needs a full MAS; not used.

### Step 2: sector-winding leakage (`tools/toroid_fd3d.py`, `tools/built_unit.py`)
MKF cannot sector a toroid winding (plan §5). Own 3-D model: T-Ω finite volume on an (r, θ, z) grid, θ periodic over
one P+S pair, midplane mirror, windings as current sheets at the wire centre line (single layer), core µ 192.6.
- Validation: air toroid vs closed form **−0.01 %**; cored pair, uniform winding: **AL 434.8 nH/N²** (datasheet).
- Grid convergence: 60 k / 113 k / 294 k cells → 5.77 / 5.78 / 5.79 µH.
- **Independent check, 2 sectors (1 P + 1 S, 20:20, 164° each, 196° unwound):** FD Ls 39.4 µH, de León eq. (9)
  40.0 µH [dL] (−1.5 %). dL's fit is for 2-sector windings, N = 400, cores of 4–13 in OD; ours is extrapolated in
  size but agrees. dL has no formula for interleaved (4 P + 4 S) sectors: there only the FD applies.
  Paper saved in `reference/papers/deleon_2014_sector_winding_leakage.pdf`.

Built unit geometry, 20:20, 4 P + 4 S, Lsc [FD] (primary referred, secondary shorted; Ls = series L of the T model):

| Wire OD | Gap between sectors | Lsc µH | Lm (L11) µH | k |
|---|---|---|---|---|
| 2.5 mm | 4° (touching turns at ID) | **5.79** | 175.9 | 0.983 |
| 2.0 mm | 12.7° (touching at ID) | 7.76 | 176.5 | 0.978 |
| 3.0 mm | 0° | 4.84 | 175.7 | 0.986 |
| 3.5 mm | 0° | 4.74 | 175.8 | 0.986 |
| 2.5 mm | 10° | 7.02 | 176.3 | 0.980 |
| 2.5 mm | 20° | 9.21 | 177.1 | 0.974 |

Sensitivity: core µ_r 20 (radial) or µ_r = µ_z = 20 (anisotropic ribbon core): −0.7 / −1.0 %; µ 260 instead of 193:
+0.3 %. **Leakage is set by geometry (sector count, unwound gap, winding build), not by the core material.**
Sector count at 2.5 mm wire, 20:20: 1 pair 37.3 µH, 2 pairs 14.5 µH, 4 pairs 5.8 µH.

So the user's 10 µH fits a 4 + 4 winding with about 20° of unwound gap between sectors, or about 6 µH of
transformer plus about 4 µH of leads and terminals (to be checked).

### Step 3 begun: operating points at 140 kHz (`tools/dab_point.py`, dab_wave copied from the tube PSU)
Lm 174 µH, split caps 4.2 µF per side for AC (3 + 3 × 0.7 µF at bias [est]), dead time ignored:

| Ls total | Pmax (90°) 400/400 V | φ at 4 kW 400/400 | I_rms at 4 kW | φ at 4 kW 400/360 | I_rms |
|---|---|---|---|---|---|
| 5.0 µH | 7.1 kW | 26° | 22.3 A | 30° | 24.5 A |
| 5.8 µH | 6.2 kW | 32° | 23.0 A | 37° | 25.1 A |
| 7.0 µH | 5.1 kW | 43° | 24.2 A | 50° | 26.8 A |
| 8.0 µH | 4.5 kW | 54° | 25.7 A | 66° | 29.3 A |
| 10 µH | **3.6 kW** | not reachable | | not reachable | |

- **At 140 kHz, 4 kW needs Ls ≤ about 6.5 µH including leads**; 10 µH cannot reach 4 kW at any phase shift.
- Light load 400/400 V: the magnetising current (2.05 A peak at 20 T, 140 kHz) gives −2.9 A at both edges (ZVS).
  With 450/400 V the secondary edge turns positive (+5…+7 A, hard switching) below about 1 kW: the usual
  voltage-mismatch light-load problem, independent of the transformer.
- Transformer current at 4 kW **22–25 A RMS**, above the card's 15–20 A: step 4 must check the cards.

## Next
- Lead / terminal inductance estimate; copper loss (litz vs the present wire) and window fill at 22–25 A.
- Sweep f × N × sectors × gap × wire (step 3), card check (step 4), material comparison (step 5).
