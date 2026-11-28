"""Step 4: DAB card check (IMLT65R020M2H half bridge, Si8271 +18 / -3 V, R_on = R_off = 10R) at 140 kHz.

Per switch, from the dab_wave steady state (split caps at their 225 V bias value):
- conduction: (I_wind_rms^2 / 2) R_DS(on)(Tj); R_DS(on) 20 mOhm at 25 C, 33 at 175 C [DS], linear in between [est]
- ZVS turn-off: the channel current falls linearly in t_f while the node capacitance (2 Co(tr) + winding) takes the
  rest: E_off = I^2 t_f^2 / (24 C). t_f with R_off 10R: 8 ns [est from the card's generic-model sim: 96 uJ at
  50 A / 450 V]; bounds 5 / 15 ns. The Infineon-model SPICE run of step 6 replaces this.
- dead time: the node swings in t_tr = Q / |I_edge|, Q = 2 Qoss(V) + Q_winding; after that the body diode conducts
  for (t_dead - t_tr) at V_SD = 4.5 V [est, DS 4.3 V at 46.9 A, V_GS 0; -3 V adds a little]. If t_tr > t_dead the
  switch turns on into the remaining voltage: E = Co(er)-based energy of the unswung part [est].
- gate: Q_G x 21 V x f [DS Q_G 57 nC at 0 / 18 V; the -3 V part is not in Q_G, +10 % est].
- junction rise: P x (Rth(j-c) 0.33 K/W [DS] + R_TIM) over the heatsink, R_TIM = 1.0 K/W [est, insulating pad
  under a TOLT].
"""
from __future__ import annotations

import math

import dab_wave as W
import mp7109 as C
import tdk_cap as T
from sweep import wave_at

F = 140e3
QOSS = {400: 108e-9, 450: 118e-9, 360: 100e-9}    # per switch [DS 108 nC at 400 V; others scaled est]
CO_TR, CO_ER = 271e-12, 183e-12
C_WIND = 50e-12                                   # transformer + lead capacitance per node [est]
VSD = 4.5
QG = 57e-9 * 1.1
RTH = 0.33 + 1.0


def rds(tj):
    return 20e-3 + (33e-3 - 20e-3) * (tj - 25) / 150


def bridge_losses(i_rms, i_edge, v, t_dead, tf=8e-9, tj=100.0):
    i = abs(i_edge)
    c_node = 2 * CO_TR + C_WIND
    q = 2 * QOSS[v] + C_WIND * v
    p_cond = i_rms ** 2 / 2 * rds(tj)
    p_off = F * i ** 2 * tf ** 2 / (24 * c_node) if i_edge < 0 else F * 0.5 * i * v * tf   # hard turn-off if not ZVS
    t_tr = q / i if i > 0 else math.inf
    if i_edge < 0 and t_tr <= t_dead:
        p_diode = F * VSD * i * (t_dead - t_tr)
        p_on = 0.0
        swing = 1.0
    else:
        p_diode = 0.0
        swing = min(1.0, t_dead / t_tr) if i_edge < 0 else 0.0
        dv = v * (1 - swing)
        p_on = F * (2 * CO_ER + C_WIND) * dv ** 2 / 2       # energy of the unswung node, dumped in the channel
    p_gate = QG * 21 * F
    tot = p_cond + p_off + p_diode + p_on
    return {"cond": p_cond, "off": p_off, "diode": p_diode, "on": p_on, "sum": tot, "gate_W": p_gate,
            "t_tr_ns": t_tr * 1e9, "swing": swing, "dTj": tot * RTH}


def run(N=26, Ls=5.8e-6, t_deads=(50e-9, 100e-9, 150e-9)):
    W.C_SPLIT = 6 * T.c_bias(225)
    L = W.coupled_L(Ls, C.lm_of_turns(N, 100), 1.0, 0.5)
    rows = []
    for P, v1, v2 in ((200, 400, 400), (500, 400, 400), (2000, 400, 400), (2000, 450, 400), (4000, 400, 400),
                      (4000, 400, 360), (4000, 450, 400)):
        ph, w = wave_at(L, F, P, v1, v2)
        if w is None:
            rows.append((P, v1, v2, None))
            continue
        s = W.summary(w)
        for td in t_deads:
            pri = bridge_losses(s["I1rms"], s["i1_at_pri_edge"], v1, td)
            sec = bridge_losses(s["I2rms"], s["i2_at_sec_edge"], v2 if v2 in QOSS else 400, td)
            rows.append((P, v1, v2, td, ph, s, pri, sec))
    return rows


if __name__ == "__main__":
    import sys
    N, Ls = (int(sys.argv[1]), float(sys.argv[2]) * 1e-6) if len(sys.argv) > 2 else (26, 5.8e-6)
    print(f"N {N}, Ls {Ls*1e6:.1f} uH, {F/1e3:.0f} kHz; per switch W: cond / off / diode / on = sum, dTj; "
          f"gate {QG*21*F:.3f} W per switch")
    for r in run(N, Ls):
        if r[3] is None:
            print(f"{r[0]} W {r[1]}/{r[2]}: not reachable")
            continue
        P, v1, v2, td, ph, s, pri, sec = r
        f = lambda b: (f"{b['cond']:.2f}/{b['off']:.2f}/{b['diode']:.2f}/{b['on']:.2f} = {b['sum']:.2f} W "
                       f"(t_tr {b['t_tr_ns']:.0f} ns, swing {b['swing']*100:.0f} %, dTj {b['dTj']:.0f} K)")
        print(f"{P:5d} W {v1}/{v2} phi {ph:5.1f} td {td*1e9:3.0f} ns | I {s['I1rms']:5.1f} A | edges "
              f"{s['i1_at_pri_edge']:+6.1f} / {s['i2_at_sec_edge']:+6.1f} A | PRI {f(pri)} | SEC {f(sec)}")
