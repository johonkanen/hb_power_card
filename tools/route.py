#!/usr/bin/env python3
"""Signal routing of the card: a small grid router that knows the insulation groups (system python3 with numpy;
the board is read and written by tools/route_io.py under KiCad's python; deterministic, no random numbers).

  tools/route.sh [NET ...]      export, route all nets of ORDER (or only the named ones, for a test), import

Grid 0.1 mm, four layers, 45 degree tracks, through vias 0.6 / 0.3. For the net being routed every pad, via, zone
and track of another net is blocked with the clearance of the two groups (tools/placement.py gap; 0.2 mm inside a
group) plus half the track width; clamp circles, the card edge and the bar feet (vias) likewise. Layers:
  F.Cu, B.Cu   every net
  In1.Cu       DC- group only: the tracks lie in slots of the DC- plane, never under the power loop (LOOP box)
  In2.Cu       outside the DC+ plane (x < 12.9: the signal channel)
Nets with a zone or plane are joined to it: reaching the zone copper (or the plane by a via) ends the search.
The result is judged by the KiCad DRC (tools/fill.sh), not by this script.
"""
import heapq
import math
import os
import sys

import json

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import copper_data as CD  # noqa: E402
import placement as PL  # noqa: E402

GEOM = os.path.join(ROOT, "build", "route_geom.json")
OUT = os.path.join(ROOT, "build", "route_out.json")
G = 0.1
NX, NY = int(round(PL.W / G)) + 1, int(round(PL.H / G)) + 1
LAYERS = ["F.Cu", "In1.Cu", "In2.Cu", "B.Cu"]
VIA_D, VIA_DRILL, VIA_COST, DIAG = 0.6, 0.3, 40.0, 1.41421
LOOP = (12.0, 18.2, 21.4, 50.5)          # no In1 slot here: the return path of the commutation loop
CHANNEL = (8.2, 17.5, 12.05, 54.5)        # signal channel of the DC- group on In1 / In2: no via of another group
# the nets of the lane bus (copper_data.LANES) are 0.2 mm everywhere: a wider track cannot enter its 0.4 mm lane
WIDE = {"GND": 0.2, "5V": 0.2, "15V": 0.2, "3V3": 0.2, "TR_P1": 0.3, "TR_P2": 0.3, 
        "LS_TA": 0.2, "LS_TB": 0.2, "LS_KS": 0.2, "LS_VP": 0.2, "LS_VN": 0.2, "LS_REF": 0.2, "HS_VN": 0.2, "HS_VP": 0.2}
ORDER = ["HS_KS", "HS_TA", "HS_TB", "HS_G", "HS_ON", "HS_OFF", "HS_VP", "HS_VN",
         "LS_G", "LS_ON", "LS_OFF", "LS_VP", "LS_VN", "LS_KS", "LS_TA", "LS_TB", "TR_P1", "TR_P2",
         "PWM_HI", "PWM_TRANS", "5V", "PWM_LO", "GND", "15V",
         "DC+", "DC-", "MID"]
PLANE = {"DC-": 1, "DC+": 2}             # net -> plane layer index


def width(net):
    """0.2 mm everywhere (the part rows leave 0.6 - 0.7 mm between pads); the gate nets 0.3 mm."""
    if net in WIDE:
        return WIDE[net]
    return 0.3 if net in ("HS_G", "HS_ON", "HS_OFF", "LS_G", "LS_ON", "LS_OFF") else 0.2


class Ob:
    """Obstacle: rectangle (x0, h0, x1, h1) or circle (cx, ch, r) of a net on a set of layer indices."""
    def __init__(self, net, layers, rect=None, circle=None, zone=False):
        self.net, self.layers, self.rect, self.circle, self.zone = net, set(layers), rect, circle, zone
        self.group = PL.group(net) if net else None


def fill(a, ob, d):
    if ob.circle:
        cx, ch, r = ob.circle
        r += d
        i0, i1 = max(0, int(math.ceil((cx - r) / G - 1e-9))), min(NX - 1, int(math.floor((cx + r) / G + 1e-9)))
        j0, j1 = max(0, int(math.ceil((ch - r) / G - 1e-9))), min(NY - 1, int(math.floor((ch + r) / G + 1e-9)))
        if i0 > i1 or j0 > j1:
            return
        xs = (np.arange(i0, i1 + 1) * G - cx)[:, None]
        hs = (np.arange(j0, j1 + 1) * G - ch)[None, :]
        a[i0:i1 + 1, j0:j1 + 1] |= xs * xs + hs * hs < r * r - 1e-6     # exactly the clearance away is allowed
    else:
        x0, h0, x1, h1 = ob.rect
        i0, i1 = max(0, int(math.ceil((x0 - d) / G - 1e-9))), min(NX - 1, int(math.floor((x1 + d) / G + 1e-9)))
        j0, j1 = max(0, int(math.ceil((h0 - d) / G - 1e-9))), min(NY - 1, int(math.floor((h1 + d) / G + 1e-9)))
        if i0 <= i1 and j0 <= j1:
            a[i0:i1 + 1, j0:j1 + 1] = True


def pc(ob, L):
    """Cells of a pad, or of a drawn piece of copper, on layer L."""
    if hasattr(ob, "masks"):
        return ob.masks[L]
    a = np.zeros((NX, NY), bool)       # a track must end inside the pad, not on its edge
    fill(a, ob, -0.06)
    return a if a.any() else cells(ob)


def cells(ob):
    a = np.zeros((NX, NY), bool)
    fill(a, ob, 0.0)
    return a


class Router:
    def __init__(self, geom):
        self.obs = []
        self.pads = {}                   # net -> [(ref, num, Ob)]
        for p in geom["pads"]:
            ob = Ob(p["net"], p["layers"], rect=tuple(p["rect"]) if p["rect"] else None,
                    circle=tuple(p["circle"]) if p["circle"] else None)
            ob.smd = p["smd"]
            self.obs.append(ob)
            if p["net"] and not p["net"].startswith("unconnected"):
                self.pads.setdefault(p["net"], []).append((p["ref"], p["num"], ob))
        for v in geom["vias"]:
            self.obs.append(Ob(v["net"], [0, 1, 2, 3], circle=(v["x"], v["h"], v["r"])))
        self.pre = {}                    # net -> [(layer, x, h)] cells of drawn tracks (part of the net's tree)
        for net, layer, w, x0, h0, x1, h1 in CD.TRACKS:
            L = LAYERS.index(layer)
            n = max(1, int(round(max(abs(x1 - x0), abs(h1 - h0)) / G)))
            for k in range(n + 1):
                x, h = x0 + (x1 - x0) * k / n, h0 + (h1 - h0) * k / n
                self.obs.append(Ob(net, [L], circle=(x, h, w / 2)))
                self.pre.setdefault(net, []).append((L, int(round(x / G)), int(round(h / G))))
        for net, x, h in CD.SIGNAL_VIAS:     # a drawn via joins all layers of its net
            for L in range(4):
                self.pre.setdefault(net, []).append((L, int(round(x / G)), int(round(h / G))))
        for name, layer, net, rects, _ in CD.ZONES:
            for r in rects:
                self.obs.append(Ob(net, [LAYERS.index(layer)], rect=r, zone=True))
        self.pe = [Ob(None, [0, 1, 2, 3], circle=(x, h, PL.HOLE_PE_D / 2 + PL.PE_GAP)) for x, h in PL.HOLES.values()]
        self.new_tracks, self.new_vias = [], []

    def blocked(self, net, half, via=False):
        """[4 x (NX, NY)] cells where the centre of a track (half width `half`) of `net` may not be."""
        g = PL.group(net)
        out = []
        for L in range(4):
            a = np.zeros((NX, NY), bool)
            e = int(math.ceil((0.3 + half) / G - 1e-9))
            a[:e, :] = a[-e:, :] = a[:, :e] = a[:, -e:] = True
            for ob in self.pe:
                fill(a, ob, half)
            for ob in self.obs:
                if L not in ob.layers or ob.net == net:
                    continue
                if ob.zone and L == 1 and ob.net == "DC-" and g == "DCN":
                    continue             # DC- group tracks lie in the plane (slots)
                if ob.zone and L == 2 and ob.net == "GND" and g == "DCN":
                    continue             # the GND pour on In2 gives way to the DC- group's tracks
                if ob.zone and via and (L in (1, 2) or ob.group == g):
                    continue             # a via through a plane or a pour of its own group: the zone fill makes room
                if {net, ob.net} == {"LS_TB", "HS_TA"}:
                    d = 1.3              # T1 pins 5 and 8 are neighbours (DRC rule "T1 pin row")
                elif ob.group is None or ob.group == g:
                    d = 0.2
                else:
                    d = PL.gap(g, ob.group, outer=L in (0, 3))
                fill(a, ob, d + half)
            if L == 1:
                if g != "DCN":
                    a[:] = a | (not via)
                elif not via:
                    fill(a, Ob(None, [1], rect=LOOP), 0.0)
            out.append(a)
        return out

    def pieces(self, net):
        """The drawn tracks and vias of a net as connected pieces: lists of (layer, i, j)."""
        cellset = set(self.pre.get(net, []))
        vias = {(int(round(x / G)), int(round(h / G))) for n, x, h in CD.SIGNAL_VIAS if n == net}
        out = []
        while cellset:
            stack = [cellset.pop()]
            piece = []
            while stack:
                L, i, j = stack.pop()
                piece.append((L, i, j))
                near = [(L, i + di, j + dj) for di in (-1, 0, 1) for dj in (-1, 0, 1) if di or dj]
                if (i, j) in vias:
                    near += [(m, i, j) for m in range(4) if m != L]
                for c in near:
                    if c in cellset:
                        cellset.remove(c)
                        stack.append(c)
            out.append(piece)
        return sorted(out, key=lambda p: -len(p))

    @staticmethod
    def main_part(free, padmasks):
        """The connected part of a pour's free cells that holds the most pad cells (4-connected)."""
        best, bestn = np.zeros_like(free), -1
        left = free.copy()
        seeds = np.zeros_like(free)
        for m in padmasks:
            seeds |= m
        while True:
            idx = np.argwhere(left & seeds)
            if not len(idx):
                break
            comp = np.zeros_like(free)
            comp[idx[0][0], idx[0][1]] = True
            while True:
                grow = comp.copy()
                grow[1:, :] |= comp[:-1, :]; grow[:-1, :] |= comp[1:, :]
                grow[:, 1:] |= comp[:, :-1]; grow[:, :-1] |= comp[:, 1:]
                grow &= left
                if (grow == comp).all():
                    break
                comp = grow
            n = int((comp & seeds).sum())
            if n > bestn:
                best, bestn = comp, n
            left &= ~comp
        return best

    def route(self, net):
        w = width(net)
        pads = self.pads.get(net, [])
        if len(pads) < 2 and net not in PLANE:
            return 0, 0
        blk = self.blocked(net, w / 2)
        for _, _, ob in pads:            # inside an own pad the track is pad copper: free
            for L in ob.layers:
                if L in (0, 3):
                    blk[L] &= ~cells(ob)
        vb = self.blocked(net, VIA_D / 2, via=True)
        viaok = ~(vb[0] | vb[1] | vb[2] | vb[3])
        for a, b, c, e in CD.FEET:
            fill(viaok, Ob(None, [0], rect=(a, b, c, e)), VIA_D / 2)
            i0, i1, j0, j1 = int(a / G), int(c / G) + 1, int(b / G), int(e / G) + 1
            viaok[i0:i1 + 1, j0:j1 + 1] = False
        for _, _, ob in pads:
            if getattr(ob, "smd", False):
                viaok &= ~cells(ob)      # no via in an own SMD pad
        if PL.group(net) != "DCN":
            viaok &= ~cells(Ob(None, [0], rect=CHANNEL))
        # tree = copper of the net already there: its zones, plane, and the first pad
        tree = [np.zeros((NX, NY), bool) for _ in range(4)]
        for ob in self.obs:
            if ob.net == net and ob.zone:
                for L in ob.layers:
                    if net in PLANE and L == PLANE[net]:
                        tree[L] |= cells(ob)
                    else:
                        # a pour: only the part that other copper has left in one piece with a pad of the net
                        tree[L] |= self.main_part(cells(ob) & ~blk[L], [cells(o) for _, _, o in pads if L in o.layers])
        has_zone = any(t.any() for t in tree)
        todo = sorted(pads, key=lambda p: (p[0], p[1]))
        # drawn copper: every piece that is not in one piece with the tree is a thing to connect, like a pad
        for k, piece in enumerate(self.pieces(net)):
            if any(tree[L][i, j] for L, i, j in piece):
                for L, i, j in piece:
                    tree[L][i, j] = True
            else:
                po = Ob(net, sorted({L for L, _, _ in piece}), circle=(0, 0, 0))
                po.masks = {L: np.zeros((NX, NY), bool) for L in po.layers}
                for L, i, j in piece:
                    po.masks[L][i, j] = True
                todo.append(("drawn", str(k + 1), po))
        if not has_zone:
            first = todo.pop(0)
            for L in first[2].layers:
                tree[L] |= pc(first[2], L)
        done = fail = 0
        while todo:
            best = None
            for k, (ref, num, ob) in enumerate(todo):
                src = [(L, pc(ob, L)) for L in sorted(ob.layers)]
                if any((tree[L] & c).any() for L, c in src):
                    best = (0.0, k, None)
                    break
                r = self.search(src, tree, blk, viaok)
                if r and (best is None or r[0] < best[0]):
                    best = (r[0], k, r[1])
                if not has_zone and best:
                    pass
            if best is None:
                # nothing reaches the tree: the rest starts a tree of its own, so that pads standing together
                # still get joined; every extra tree is one open connection
                fail += 1
                print(f"route: {net}: no path between the routed part and " + " ".join(f"{r}.{n}" for r, n, _ in todo))
                if os.environ.get("ROUTE_WHY"):
                    self.why(net, w, todo[0], tree, blk, viaok)
                tree = [np.zeros((NX, NY), bool) for _ in range(4)]
                first = todo.pop(0)
                for L in first[2].layers:
                    tree[L] |= pc(first[2], L)
                continue
            _, k, path = best
            ref, num, ob = todo.pop(k)
            for L in ob.layers:
                tree[L] |= pc(ob, L)
            if path:
                self.commit(net, w, path, tree)
            done += 1
        return done, fail

    def search(self, src, tree, blk, viaok):
        dist = {}
        heap = []
        for L, c in src:
            for i, j in zip(*np.nonzero(c)):
                dist[(L, i, j)] = 0.0
                heap.append((0.0, L, int(i), int(j)))
        heapq.heapify(heap)
        prev = {}
        while heap:
            d, L, i, j = heapq.heappop(heap)
            if d > dist.get((L, i, j), 1e18):
                continue
            if tree[L][i, j]:
                path = [(L, i, j)]
                while path[-1] in prev:
                    path.append(prev[path[-1]])
                return d, path
            b = blk[L]
            for di, dj, c in ((1, 0, 1.0), (-1, 0, 1.0), (0, 1, 1.0), (0, -1, 1.0),
                              (1, 1, DIAG), (1, -1, DIAG), (-1, 1, DIAG), (-1, -1, DIAG)):
                ni, nj = i + di, j + dj
                if 0 <= ni < NX and 0 <= nj < NY and not b[ni, nj]:
                    if di and dj and (b[ni, j] or b[i, nj]):
                        continue
                    nd = d + c * (1.0 if L in (0, 3) else 1.15)
                    if nd < dist.get((L, ni, nj), 1e18):
                        dist[(L, ni, nj)] = nd
                        prev[(L, ni, nj)] = (L, i, j)
                        heapq.heappush(heap, (nd, L, ni, nj))
            if viaok[i, j]:
                for nl in range(4):
                    if nl != L and (not blk[nl][i, j] or tree[nl][i, j]):
                        nd = d + VIA_COST
                        if nd < dist.get((nl, i, j), 1e18):
                            dist[(nl, i, j)] = nd
                            prev[(nl, i, j)] = (L, i, j)
                            heapq.heappush(heap, (nd, nl, i, j))
        return None

    def why(self, net, w, pad, tree, blk, viaok):
        """Diagnosis of a failed connection: the cheapest path when a blocked cell costs 40 instead of being closed,
        and for each blocked stretch on it where it is and which nets block it."""
        ref, num, ob = pad
        soft = [np.where(b, 40.0, 0.0) for b in blk]
        dist, prev, heap = {}, {}, []
        for L in sorted(ob.layers):
            for i, j in zip(*np.nonzero(cells(ob))):
                dist[(L, i, j)] = 0.0
                heap.append((0.0, L, int(i), int(j)))
        heapq.heapify(heap)
        end = None
        while heap:
            d, L, i, j = heapq.heappop(heap)
            if d > dist.get((L, i, j), 1e18):
                continue
            if tree[L][i, j]:
                end = (L, i, j)
                break
            for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                ni, nj = i + di, j + dj
                if 0 <= ni < NX and 0 <= nj < NY:
                    nd = d + 1.0 + soft[L][ni, nj]
                    if nd < dist.get((L, ni, nj), 1e18):
                        dist[(L, ni, nj)] = nd
                        prev[(L, ni, nj)] = (L, i, j)
                        heapq.heappush(heap, (nd, L, ni, nj))
            for nl in range(4):
                if nl != L:
                    nd = d + VIA_COST + (0.0 if viaok[i, j] else 60.0) + soft[nl][i, j]
                    if nd < dist.get((nl, i, j), 1e18):
                        dist[(nl, i, j)] = nd
                        prev[(nl, i, j)] = (L, i, j)
                        heapq.heappush(heap, (nd, nl, i, j))
        if end is None:
            print(f"route:   why {ref}.{num}: no tree to reach")
            return
        path = [end]
        while path[-1] in prev:
            path.append(prev[path[-1]])
        path.reverse()
        g = PL.group(net)
        runs, cur = [], None
        for k, (L, i, j) in enumerate(path):
            via_bad = k and path[k - 1][0] != L and not viaok[i, j]
            if blk[L][i, j] or via_bad:
                if cur and cur[0] == L and not via_bad:
                    cur[2] = (i, j)
                else:
                    cur = [L, (i, j), (i, j), bool(via_bad)]
                    runs.append(cur)
            else:
                cur = None
        for L, a, b, via_bad in runs[:6]:
            x, h = (a[0] + b[0]) / 2 * G, (a[1] + b[1]) / 2 * G
            who = set()
            for o in self.obs:
                if L not in o.layers or o.net == net:
                    continue
                d = 0.2 if (o.group is None or o.group == g) else PL.gap(g, o.group, outer=L in (0, 3))
                if o.rect:
                    dx = max(o.rect[0] - x, 0, x - o.rect[2]); dy = max(o.rect[1] - h, 0, h - o.rect[3])
                    dd = math.hypot(dx, dy)
                else:
                    dd = math.hypot(x - o.circle[0], h - o.circle[1]) - o.circle[2]
                if dd < d + w / 2 + 0.15:
                    who.add(f"{o.net}{' zone' if o.zone else ''}")
            print(f"route:   why {ref}.{num}: {'via not allowed' if via_bad else 'blocked'} on {LAYERS[L]} "
                  f"({a[0] * G:.1f}, {a[1] * G:.1f})-({b[0] * G:.1f}, {b[1] * G:.1f}) by {sorted(who) or '(edge / PE / rule)'}")

    def commit(self, net, w, path, tree):
        segs, a = [], path[0]
        last_dir = None
        start = a
        for b in path[1:]:
            if b[0] != a[0]:
                if start != a:
                    segs.append((start, a))
                x, h = a[1] * G, a[2] * G
                self.new_vias.append((net, x, h))
                self.obs.append(Ob(net, [0, 1, 2, 3], circle=(x, h, VIA_D / 2)))
                for L in range(4):
                    tree[L][a[1], a[2]] = True
                start, last_dir = b, None
            else:
                d = (b[1] - a[1], b[2] - a[2])
                if last_dir is not None and d != last_dir:
                    segs.append((start, a))
                    start = a
                last_dir = d
            tree[b[0]][b[1], b[2]] = True
            a = b
        if start != a:
            segs.append((start, a))
        for p, q in segs:
            self.new_tracks.append((net, w, p[0], p[1] * G, p[2] * G, q[1] * G, q[2] * G))
            n = max(abs(q[1] - p[1]), abs(q[2] - p[2]))
            for k in range(n + 1):
                x = (p[1] + (q[1] - p[1]) * k / n) * G
                h = (p[2] + (q[2] - p[2]) * k / n) * G
                self.obs.append(Ob(net, [p[0]], circle=(x, h, w / 2)))

def main():
    r = Router(json.load(open(GEOM)))
    nets = sys.argv[1:] or ORDER
    missing = sorted(set(r.pads) - set(ORDER) - {"SW"})
    assert not missing, f"nets without a routing order: {missing}"
    tot = bad = 0
    for net in nets:
        d, f = r.route(net)
        tot += d
        bad += f
        print(f"route: {net:10s} {d} connections" + (f", {f} FAILED" if f else ""), flush=True)
    json.dump({"tracks": [[n, w, LAYERS[L], round(a, 3), round(b, 3), round(c, 3), round(e, 3)] for n, w, L, a, b, c, e in r.new_tracks],
               "vias": [[n, round(x, 3), round(h, 3)] for n, x, h in r.new_vias], "via": [VIA_D, VIA_DRILL]}, open(OUT, "w"))
    print(f"route: {tot} connections routed, {bad} failed, {len(r.new_tracks)} segments, {len(r.new_vias)} vias")


main()
