#!/usr/bin/env python3
"""Check the converted Infineon model (sim/pspice2ngspice.py) in plain ngspice: does it load, and do its static and
small-signal numbers look like the IMLT65R020M2H data sheet? Prints a table; writes nothing else.

  python3 sim/check_model.py [SUBCKT]          (default IMLT65R020M2H_L1)

Measured: R_DS(on) at 25 / 175 C and V_GS 15 / 18 V (I_D 20 A), V_GS(th) (I_D 10 mA, V_DS = V_GS... here at
V_DS 10 V), body diode V_SD at -20 A (V_GS 0 V and -3 V), C_iss / C_oss / C_rss at V_DS 400 V and 100 kHz (AC on the
bias point), and a 400 V / 20 A double pulse (transient options TRAN_OPTS, maximum step 50 ps). Compare with the data sheet.
"""
import os
import re
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB = os.path.join(ROOT, "reference", "infineon_spice", "infineon-coolsic-g2-650v-v1380-ngspice.lib")
SUB = sys.argv[1] if len(sys.argv) > 1 else "IMLT65R020M2H_L1"
# transient settings the converted model needs in ngspice (found on the double pulse): the default abstol 1e-12 A
# stops at t = 0 in the capacitance networks, and steps above about 50 ps fail at the hard turn-on
TRAN_OPTS = ".options temp=25 abstol=1e-9 vntol=1e-5 chgtol=1e-13"


def run(body, control):
    net = f"* check {SUB}\n.include {LIB}\n{body}\n.control\n{control}\nquit\n.endc\n.end\n"
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "t.cir")
        open(p, "w").write(net)
        out = subprocess.run(["ngspice", "-b", p], capture_output=True, text=True, cwd=d, timeout=600).stdout
    vals = {m.group(1): float(m.group(2)) for m in re.finditer(r"^\s*(\w+)\s*=\s*([-+0-9.eE]+)", out, re.M)}
    if not vals:
        print(out[-2000:])
        raise SystemExit("ngspice gave no values")
    return vals


rows = []
# R_DS(on): drain current source 20 A, measure V_DS
for t in (25, 175):
    for vg in (15, 18):
        v = run(f".options temp={t}\nVg g 0 {vg}\nId 0 d 20\nX1 d g 0 0 {SUB}",
                "op\nlet r = v(d)/20\nprint r")
        rows.append((f"R_DS(on) at {t} C, V_GS {vg} V, I_D 20 A", f"{v['r'] * 1e3:.1f} mOhm"))
# V_GS(th): sweep V_GS at V_DS 10 V, find I_D = 10 mA
v = run(".options temp=25\nVg g 0 0\nVd d 0 10\nX1 d g 0 0 " + SUB + "\n.dc Vg 0 8 0.005",
        "run\nlet id = -i(Vd)\nmeas dc vth when id=10m\nprint vth")
rows.append(("V_GS(th) at I_D 10 mA, V_DS 10 V, 25 C", f"{v['vth']:.2f} V"))
# body diode
for vg in (0, -3):
    v = run(f".options temp=25\nVg g 0 {vg}\nId d 0 20\nX1 d g 0 0 {SUB}", "op\nlet vsd = -v(d)\nprint vsd")
    rows.append((f"Body diode V_SD at 20 A, V_GS {vg} V, 25 C", f"{v['vsd']:.2f} V"))
# capacitances at 400 V, 100 kHz: AC on gate (drain AC-shorted) -> C_iss; AC on drain (gate AC-shorted) -> C_oss
v = run(".options temp=25\nVg g 0 dc 0 ac 1\nVd d 0 dc 400\nX1 d g 0 0 " + SUB + "\n.ac lin 1 100k 100k",
        "run\nlet ciss = abs(imag(i(Vg)))/(2*pi*100k)\nlet crss = abs(imag(i(Vd)))/(2*pi*100k)\nprint ciss crss")
rows.append(("C_iss at V_DS 400 V, 100 kHz", f"{v['ciss'] * 1e12:.0f} pF"))
rows.append(("C_rss at V_DS 400 V, 100 kHz", f"{v['crss'] * 1e12:.1f} pF"))
v = run(".options temp=25\nVg g 0 dc 0\nVd d 0 dc 400 ac 1\nX1 d g 0 0 " + SUB + "\n.ac lin 1 100k 100k",
        "run\nlet coss = abs(imag(i(Vd)))/(2*pi*100k)\nprint coss")
rows.append(("C_oss at V_DS 400 V, 100 kHz", f"{v['coss'] * 1e12:.0f} pF"))
# double-pulse turn-off, 400 V / 20 A, R_G,ext 10 R, +18 / -3 V
v = run(TRAN_OPTS + "\nVbus p0 0 400\nRbus p0 p1 10m\nCbus p1 0 10u\nLloop p1 p 2n\nRloop p1 p 100\n"
        "Lload p sw 20u\nXlo sw g 0 0 " + SUB + "\nXhi p gh sw sw " + SUB + "\nVgh gh sw -3\n"
        "Vdrv gd 0 PULSE(-3 18 100n 5n 5n 1u 2u)\nRg gd g 10\n.tran 0.05n 2.5u 0 0.05n",
        "run\nmeas tran i_off find i(Lload) at=1.1u\nmeas tran vds_max max v(sw) from=1.0u to=1.6u\nprint i_off vds_max")
rows.append(("Double pulse 400 V, R_G 10 R, 2 nH loop: current at turn-off", f"{v['i_off']:.1f} A"))
rows.append(("  V_DS max at turn-off", f"{v['vds_max']:.0f} V"))
w = max(len(r[0]) for r in rows)
print(f"check_model: {SUB} from {os.path.relpath(LIB, ROOT)}")
for a, b in rows:
    print(f"  {a:<{w}}  {b}")
