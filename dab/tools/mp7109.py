"""Metglas MICROLITE MP7109MDGC data (two stacked) and the derived numbers used by the DAB work.

Source (datasheet): reference/datasheets/metglas_microlite_toroids_bulletin.pdf
  page 5 table: OD max 57.21, ID min 37.44, HT max 15.32 mm (epoxy case "M" included), lm 14.64 cm,
                Ac 1.03 cm2, Vol 15.13 cm3, Wa 11.01 cm2, initial perm 245, AL 217.4 nH/N2 (one core)
  page 3:       loss W/kg = 275 f B^2.6 + 0.114 f^2 B^2  (f kHz, B peak T, sine, 25 C)
  page 4:       L(T)/L(25 C): about 0.98 at 25 C reference ... 1.24 at 140 C (read from the chart)
  page 2:       mu vs DC bias: >= 95 % below 5 Oe (nominal curve)
  page 1:       density 7.18 g/cm3 (ribbon), Bsat 1.56 T, continuous service 150 C
"""
from __future__ import annotations

import math

MU0 = 4e-7 * math.pi

# datasheet, one core
OD_CASE = 57.21e-3
ID_CASE = 37.44e-3
HT_CASE = 15.32e-3
LM = 14.64e-2
AC1 = 1.03e-4
VOL1 = 15.13e-6
AL1 = 217.4e-9
DENSITY = 7180.0          # ribbon density; the bulletin's W/kg uses this per Vol (assumption, see core_mass)
STACKS = 2

# estimate: bare magnetic material inside the epoxy case (0.4 mm coat assumed on every face)
COAT = 0.4e-3
R_IN = ID_CASE / 2 + COAT          # 19.12 mm
R_OUT = OD_CASE / 2 - COAT         # 28.21 mm
H1 = HT_CASE - 2 * COAT            # 14.52 mm per core

AC = STACKS * AC1
VOL = STACKS * VOL1
AL = STACKS * AL1


def core_mass() -> float:
    """kg, Vol x 7.18 g/cm3 (upper bound if Vol is the case volume; the bulletin gives no mass)."""
    return VOL * DENSITY


def mu_geometric() -> float:
    """Isotropic relative permeability of the bare rectangular cross-section (R_IN..R_OUT x H1) that gives
    the datasheet AL. Used by the 3-D field model."""
    return AL1 / (MU0 * H1 * math.log(R_OUT / R_IN) / (2 * math.pi))


def lm_of_turns(n: int, temp_c: float = 25.0) -> float:
    return AL * n * n * l_temp_factor(temp_c)


def l_temp_factor(temp_c: float) -> float:
    """Inductance vs temperature, linear fit of bulletin page 4 (0.90 at -60 C, 1.24 at 140 C), normalised to 25 C."""
    f = lambda t: 0.90 + (1.24 - 0.90) * (t + 60) / 200
    return f(temp_c) / f(25.0)


def bpk_square(v_half: float, f: float, n: int) -> float:
    """Peak flux density for a +-v_half square wave, 50 % duty: B = V / (4 f N Ac)."""
    return v_half / (4 * f * n * AC)


def loss_density_sine(f: float, b: float) -> float:
    """W/kg, bulletin formula (sine)."""
    fk = f / 1e3
    return 275 * fk * b ** 2.6 + 0.114 * fk ** 2 * b ** 2


def loss_density_square(f: float, b: float) -> float:
    """W/kg for a 50 % square voltage (triangular B). The hysteresis term goes as f^1 (energy per cycle, waveform
    independent for the same peak B); the eddy term goes as mean (dB/dt)^2: triangle (4 f B)^2 vs sine
    (2 pi f B)^2 / 2, ratio 8 / pi^2 = 0.81."""
    fk = f / 1e3
    return 275 * fk * b ** 2.6 + (8 / math.pi ** 2) * 0.114 * fk ** 2 * b ** 2


def core_loss_square(v_half: float, f: float, n: int) -> float:
    return loss_density_square(f, bpk_square(v_half, f, n)) * core_mass()


if __name__ == "__main__":
    print(f"mass (Vol x 7.18) {core_mass()*1e3:.0f} g, mu_geometric {mu_geometric():.1f}, AL pair {AL*1e9:.1f} nH/N2")
    print("check against the bulletin chart (sine): 100 kHz 1 kG", round(loss_density_sine(100e3, 0.1), 1), "W/kg;",
          "300 kHz 1 kG", round(loss_density_sine(300e3, 0.1), 1), "W/kg")
    for n in (16, 20, 24):
        for f in (100e3, 140e3, 200e3, 250e3):
            print(f"N {n} f {f/1e3:.0f} kHz  Lm {lm_of_turns(n)*1e6:5.0f} uH  B {bpk_square(200, f, n):.3f} T  "
                  f"Pcore {core_loss_square(200, f, n):5.1f} W  Im_pk {200/(4*f*lm_of_turns(n)):.2f} A")
