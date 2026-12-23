"""Helpers for the sheet scripts (tools/sheets/sheetNN.py) of the card.

The generic helpers are p2k.sheetkit. The sheets here are drawn netlist-style: every part pin ends
in a power symbol or a global label with its net name (functions two / chip), grouped by function,
so a net is read by its name and not by following wires. Values, footprints and the variant field
come from tools/parts.py:
  Fit = the variants that fit the part (S Sense, P Plain, D DAB); a part fitted in no variant is
        marked DNP in KiCad.
Each script rebuilds its sheet from scratch. Coordinates: schematic mm, Y down, 1.27 mm grid.
"""
import os
import sys

TOOLS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(TOOLS)
sys.path.insert(0, TOOLS)
sys.path.insert(0, os.path.join(TOOLS, "p2k"))  # proteus2kicad
import parts  # noqa: E402
from p2k.sch_builder import Sheet, lib  # noqa: E402,F401
from p2k.sexpr import Sym, find  # noqa: E402
from p2k.sheetkit import *  # noqa: E402,F401,F403

USED = set()


def fields_of(ref):
    p = parts.BY_REF[ref]
    return {"Fit": p[4] or "-", "MPN": p[5], "Note": p[6]}


def mark(sh, ref):
    """Bookkeeping after a place(): a part fitted in no variant is DNP."""
    assert ref not in USED, f"{ref} placed twice"
    USED.add(ref)
    if not parts.fit(ref):
        node = next(c for c in reversed(sh.tree) if isinstance(c, list) and c[0] == "symbol"
                    and any(isinstance(q, list) and q[:3] == ["property", "Reference", ref] for q in c))
        find(node, "dnp")[1] = Sym("yes")


def _is_power(net):
    sym = lib().get(net)
    return sym is not None and find(sym, "power") is not None


def net_at(sh, p, net, direction, n=2):
    """Wire n grid units from pin point p in `direction` and end in a power symbol (project power
    nets) or a global label named `net`; None = no-connect flag."""
    if net is None:
        sh.no_connect(*p)
        return p
    q = {"left": left, "right": right, "up": up, "down": down}[direction](p, n)
    sh.wire(p, q)
    if _is_power(net):
        power_at(sh, net, q, direction)
    else:
        sh.glabel(net, *q, {"right": 0, "up": 90, "left": 180, "down": 270}[direction])
    return q


def two(sh, ref, x, y, net_a, net_b, a=1, horizontal=False):
    """Two-pin part from the parts table with pin `a` on top (left if horizontal) on net_a."""
    sym = parts.symbol(ref)
    if horizontal:
        _, pa, pb = horiz2(sh, sym, ref, x, y, parts.value(ref), left=a, text="above", fields=fields_of(ref))
        net_at(sh, pa, net_a, "left")
        net_at(sh, pb, net_b, "right")
    else:
        _, pa, pb = vert2(sh, sym, ref, x, y, parts.value(ref), top=a, text="right", fields=fields_of(ref))
        net_at(sh, pa, net_a, "up")
        net_at(sh, pb, net_b, "down")
    mark(sh, ref)


def row(sh, x, y, items, dx=None):
    """A row of vertical two-pin parts: items = [(ref, net_top, net_bottom[, top_pin]), ...]."""
    dx = dx or g(14)
    for i, it in enumerate(items):
        two(sh, it[0], round(x + i * dx, 4), y, it[1], it[2], a=it[3] if len(it) > 3 else 1)


def chip(sh, ref, x, y, nets, n=2, rot=0):
    """Multi-pin part from the parts table: every pin gets its net outward (pins on the left / right
    edge sideways, others up / down). nets = {pin: net or None}; every pin must be listed."""
    u = sh.place(parts.symbol(ref), ref, x, y, rot, value=parts.value(ref), fields=fields_of(ref))
    mark(sh, ref)
    xs = [q[0] for q in u.pins.values()]
    ys = [q[1] for q in u.pins.values()]
    for pin, q in u.pins.items():
        key = int(pin) if pin.isdigit() else pin
        assert key in nets, f"{ref}: pin {pin} has no net"
        net = nets[key]
        if q[1] <= min(ys) + 1e-6 and q[0] not in (min(xs), max(xs)) or len(u.pins) == 1 and rot == 0:
            d = "up"
        elif q[0] <= min(xs) + 1e-6 and min(xs) < max(xs):
            d = "left"
        elif q[0] >= max(xs) - 1e-6 and min(xs) < max(xs):
            d = "right"
        elif q[1] <= min(ys) + 1e-6:
            d = "up"
        else:
            d = "down"
        net_at(sh, q, net, d, n)
    return u


def title(sh, s, x, y):
    sh.text(s, x, y, size=2.0)


def finish(sh, name, refs):
    """Save; every part of the table assigned to this sheet must have been placed."""
    missing = [r for r in refs if r not in USED]
    extra = [r for r in USED if r not in refs]
    assert not missing and not extra, f"{name}: not placed {missing}, unexpected {extra}"
    sh.save()
    print(f"{name}: written, {len(refs)} parts")
