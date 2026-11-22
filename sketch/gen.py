#!/usr/bin/env python3
"""Generate the half-bridge card fit sketch (HTML + inline SVG, all geometry in mm)."""
import sys

out = sys.argv[1]

# ---------------- constants (mm) ----------------
TIM, TOLT_H, PCB = 0.25, 2.3, 1.6
A_FACE = TIM + TOLT_H            # card side A distance from heatsink face
B_FACE = A_FACE + PCB            # card side B
ENVELOPE = 20.0                  # back-side component height
CARD_W = 42.0
CARD_BOT, CARD_TOP, LID = 15.6, 62.0, 70.0   # card bottom = Samtec PETC/PESC mated height
LS_C, HS_C = 32.0, 49.0          # package centre heights above baseboard
PETC_L, PETC_H, PETC_ZONE = 39.37, 12.5, 13.0  # PETC-01-12-01-RA: length, height above side B, tail zone on the card
PESC_H, PESC_D = 12.64, 12.0     # PESC-VT on the baseboard: body height, depth
ROW = 6.85                       # footprint centre to pad-row centre
PAD_W, PAD_L, PITCH = 0.8, 2.7, 1.2
BODY_W, BODY_L = 10.1, 10.3
SCREW_DX = 12.5                  # screw offset from card centre
CARD_PITCH = 43.0
ROW_X0 = 117.3 - 3 * CARD_PITCH  # row right-aligned to the right end of today's TO-247 rows (x 117.3)
BOARD = (-128.2, 118.6, -71.7, 83.0)
HS_PRI_Y, HS_ISO_Y = 85.0, -73.7      # heatsink face: 2 mm beyond the board edges (83.0 / -71.7)
JOINT = 10.4                      # PESC contact centre line from the wall (approx.: PETC-RA print not read yet)

def f(v):
    return f"{v:.2f}".rstrip('0').rstrip('.')

# ---------------- drawing 1: top view ----------------
def top_view():
    x0, x1 = -16.0, 125.0
    y0, y1 = -80.0, 92.0
    s = []
    s.append(f'<svg viewBox="{f(x0)} {f(y0)} {f(x1-x0)} {f(y1-y0)}" class="dwg" role="img" '
             f'aria-label="Top view of the baseboard power area with both heatsink walls and six cards">')
    # board
    s.append(f'<rect x="{x0}" y="{BOARD[2]}" width="{x1-x0}" height="{BOARD[3]-BOARD[2]}" class="board"/>')
    s.append(f'<text x="-14" y="{BOARD[2]+80}" class="lbl muted">baseboard outline (ac_psu.kicad_pcb, v5), x ≥ −16 shown</text>')
    s.append(f'<text x="-14" y="{BOARD[2]+85}" class="lbl muted">← board edge continues to x −128</text>')
    # heatsinks
    for y, d, name in ((HS_PRI_Y, 1, 'primary heatsink (PE) — P domain'),
                       (HS_ISO_Y, -1, 'ISO heatsink (PE) — I domain')):
        h = 6.0
        ry = y if d > 0 else y - h
        s.append(f'<rect x="{f(ROW_X0-2)}" y="{f(ry)}" width="{f(117.3-ROW_X0+4)}" height="{h}" class="hs"/>')
        for i in range(0, 39):
            fx = ROW_X0 - 2 + 1 + i * 3.4
            fy = ry + h if d > 0 else ry - 3
            s.append(f'<rect x="{f(fx)}" y="{f(fy)}" width="1.2" height="3" class="hs"/>')
        ty = ry + h + 7 if d > 0 else ry - 5
        s.append(f'<text x="{f(ROW_X0-2)}" y="{f(ty)}" class="lbl">{name}</text>')
    # ghost TO-247s
    pri = [('Q2', 28.75), ('Q4', 45.75), ('Q3', 62.75), ('Q1', 79.75), ('Q9', 97.211), ('Q10', 114.15)]
    iso = [('Q7', 17.789), ('Q5', 34.789), ('Q6', 51.789), ('Q8', 68.789), ('Q11', 86.789), ('Q12', 103.789)]
    for ref, x in pri:
        s.append(f'<rect x="{f(x-13.51)}" y="{f(79.8-2.81)}" width="16.12" height="5.25" class="ghost"/>')
        s.append(f'<text x="{f(x-5.45)}" y="{f(79.8-4)}" class="tiny ghosttxt" text-anchor="middle">{ref}</text>')
    for ref, x in iso:
        s.append(f'<rect x="{f(x-2.61)}" y="{f(-68.1-2.44)}" width="16.12" height="5.25" class="ghost"/>')
        s.append(f'<text x="{f(x+5.45)}" y="{f(-68.1+5.6)}" class="tiny ghosttxt" text-anchor="middle">{ref}</text>')
    # cards
    legs_pri = ['AFE leg 1 · Q1/Q2', 'AFE leg 2 · Q3/Q4', 'DAB primary · Q9/Q10']
    legs_iso = ['Inverter B · Q7/Q8', 'Inverter A · Q5/Q6', 'DAB secondary · Q11/Q12']
    for row, legs in (('pri', legs_pri), ('iso', legs_iso)):
        for i, name in enumerate(legs):
            cx = ROW_X0 + CARD_PITCH * i + CARD_PITCH / 2
            xl = cx - CARD_W / 2
            if row == 'pri':
                a = HS_PRI_Y - A_FACE
                env_y, env_h = a - PCB - ENVELOPE, ENVELOPE
                plate_y = a - PCB
                conn_y = a - PCB - 2.6
                txt_y = env_y + 8
            else:
                a = HS_ISO_Y + A_FACE
                env_y, env_h = a + PCB, ENVELOPE
                plate_y = a
                conn_y = a + PCB + 2.6
                txt_y = env_y + 13
            s.append(f'<rect x="{f(xl)}" y="{f(env_y)}" width="{CARD_W}" height="{env_h}" class="env"/>')
            s.append(f'<rect x="{f(xl)}" y="{f(plate_y)}" width="{CARD_W}" height="{PCB}" class="card"/>')
            # PESC socket on the baseboard and its pins (power blades 2 x 4, signals 2 x 6, 2.54 grid)
            jy = HS_PRI_Y - JOINT if row == 'pri' else HS_ISO_Y + JOINT
            s.append(f'<rect x="{f(xl+(CARD_W-PETC_L)/2)}" y="{f(jy-PESC_D/2)}" width="{PETC_L}" height="{PESC_D}" class="pesc"/>')
            for px, cls in conn_pins():
                n = 4 if cls != 'ctrl' else 1
                for k in range(n):
                    for r in (-1.27, 1.27):
                        s.append(f'<circle cx="{f(xl+px+(k-(n-1)/2)*2.54)}" cy="{f(jy+r)}" r="0.55" class="pin {cls}"/>')
            s.append(f'<text x="{f(cx)}" y="{f(txt_y)}" class="lbl" text-anchor="middle">{name}</text>')
            s.append(f'<text x="{f(cx)}" y="{f(txt_y+4.2)}" class="tiny muted" text-anchor="middle">42 × 46.4 mm card</text>')
    # dimension: pitch
    y = 30
    for i in range(4):
        x = ROW_X0 + CARD_PITCH * i
        s.append(f'<line x1="{f(x)}" y1="{y-2}" x2="{f(x)}" y2="{y+2}" class="dim"/>')
    s.append(f'<line x1="{ROW_X0}" y1="{y}" x2="{f(ROW_X0+3*CARD_PITCH)}" y2="{y}" class="dim"/>')
    for i in range(3):
        s.append(f'<text x="{f(ROW_X0+CARD_PITCH*i+CARD_PITCH/2)}" y="{y-1.5}" class="tiny" text-anchor="middle">{f(CARD_PITCH)}</text>')
    s.append(f'<text x="{f(ROW_X0+1.5*CARD_PITCH)}" y="{y+5}" class="tiny muted" text-anchor="middle">3 cards × {f(CARD_PITCH)} mm = {f(3*CARD_PITCH)} mm (x {f(ROW_X0)}…117.3); today\'s TO-247 rows use x 15.2…117.3</text>')
    # legend
    ly = -14
    items = [('card', 'card PCB'), ('env', 'back-side parts, ≤ 20 mm'), ('ghost', 'today\'s TO-247 (v5 position)')]
    for i, (cls, t) in enumerate(items):
        s.append(f'<rect x="{f(40)}" y="{f(ly+i*5)}" width="5" height="3" class="{cls}"/>')
        s.append(f'<text x="{f(47)}" y="{f(ly+i*5+2.6)}" class="tiny">{t}</text>')
    s.append(f'<rect x="40" y="{f(ly+15)}" width="5" height="3" class="pesc"/><text x="47" y="{f(ly+17.6)}" class="tiny">PESC-01-12-01 socket on the baseboard: DC+ blade · 12 CTRL pins · DC− blade</text>')
    s.append('</svg>')
    return '\n'.join(s)


def conn_pins():
    """Connector pin x positions along the card bottom edge (card-local, mm, seen from side B).

    PETC-01-12-01: one power blade at each end, 12 signal pins (2 x 6 at 2.54) between them.
    Blade centres are estimated (about 6 mm in from each end) until the PETC-RA print is read.
    """
    e = (CARD_W - PETC_L) / 2
    pins = [(e + 6.0, 'dcp')]
    for i in range(6):
        pins.append((CARD_W / 2 + (i - 2.5) * 2.54, 'ctrl'))
    pins.append((CARD_W - e - 6.0, 'dcn'))
    return pins


# ---------------- drawing 2: card elevations ----------------
def tolt(cx, cy, label, drain_top=True, mirror=False):
    s = []
    s.append(f'<rect x="{f(cx-BODY_W/2)}" y="{f(cy-BODY_L/2)}" width="{BODY_W}" height="{BODY_L}" class="pkg"/>')
    s.append(f'<rect x="{f(cx-3.2)}" y="{f(cy-3.6)}" width="6.4" height="7.2" class="tab"/>')
    for row, cls in ((-1, 'drainpad'), (1, 'srcpad')):
        yc = cy + row * ROW  # svg y grows down: row -1 = top
        for i in range(8):
            px = cx - 4.2 + i * PITCH
            if mirror:
                idx = 7 - i
            else:
                idx = i
            c = cls
            if row == 1 and idx >= 6:
                c = 'gatepad'
            s.append(f'<rect x="{f(px-PAD_W/2)}" y="{f(yc-PAD_L/2)}" width="{PAD_W}" height="{PAD_L}" class="{c}"/>')
    s.append(f'<text x="{f(cx)}" y="{f(cy+1)}" class="lbl" text-anchor="middle">{label}</text>')
    return '\n'.join(s)


def elevation(side):
    """side = 'A' (viewed from the heatsink) or 'B' (viewed from inside the box)."""
    W = CARD_W
    x0, x1, y0, y1 = -9.0, W + 30.0, -2.0, LID + 6.0
    def Y(h):  # height above baseboard -> svg y
        return LID + 2 - h
    s = []
    s.append(f'<svg viewBox="{f(x0)} {f(y0)} {f(x1-x0)} {f(y1-y0)}" class="dwg" role="img" '
             f'aria-label="Card side {side} elevation">')
    # lid and baseboard
    s.append(f'<line x1="{x0}" y1="{f(Y(LID))}" x2="{x1}" y2="{f(Y(LID))}" class="pe"/>')
    s.append(f'<text x="{f(x0+0.5)}" y="{f(Y(LID)-1)}" class="tiny">lid (PE) 70</text>')
    s.append(f'<rect x="{x0}" y="{f(Y(0))}" width="{x1-x0}" height="1.6" class="board"/>')
    s.append(f'<text x="{f(x0+0.5)}" y="{f(Y(0)+4.5)}" class="tiny muted">baseboard 0</text>')
    # card
    mir = side == 'A'
    def X(x):  # card-local x -> svg (mirror for the side A view)
        return W - x if mir else x
    s.append(f'<rect x="0" y="{f(Y(CARD_TOP))}" width="{W}" height="{f(CARD_TOP-CARD_BOT)}" class="cardface"/>')
    if side == 'A':
        # insulating sheet
        s.append(f'<rect x="0.6" y="{f(Y(CARD_TOP-0.6))}" width="{W-1.2}" height="{f(CARD_TOP-CARD_BOT-6)}" class="sheet"/>')
        # power copper zones
        s.append(f'<rect x="{f(W/2-6)}" y="{f(Y(HS_C+ROW+2.2))}" width="12" height="{f(4.4)}" class="cu dcp"/>')
        s.append(f'<rect x="{f(W/2-6)}" y="{f(Y(HS_C-ROW+2.2))}" width="12" height="{f((HS_C-ROW+2.2)-(LS_C+ROW-2.2))}" class="cu sw"/>')
        s.append(f'<rect x="{f(W/2-6)}" y="{f(Y(LS_C-ROW+2.2))}" width="12" height="{f(4.4)}" class="cu dcn"/>')
        s.append(tolt(W/2, Y(HS_C), 'HS', mirror=True))
        s.append(tolt(W/2, Y(LS_C), 'LS', mirror=True))
    else:
        # zones on side B
        bx = 27.0
        # switch-node domain (HS driver output side + HS supply) vs DC- domain: functional spacing only
        mid = (LS_C + HS_C) / 2          # band between the press bars
        s.append(f'<rect x="0.8" y="{f(Y(CARD_TOP-0.8))}" width="{f(W-1.6)}" height="{f(CARD_TOP-0.8-(HS_C-3.4))}" class="swzone"/>')
        s.append(f'<text x="{f(W-1.5)}" y="{f(Y(HS_C-2.6))}" class="tiny" text-anchor="end">SW domain ↑ (HS driver, gate supply)</text>')
        # parts
        def part(x, h, w, hh, t, cls='part'):
            s.append(f'<rect x="{f(x)}" y="{f(Y(h+hh/2))}" width="{w}" height="{hh}" class="{cls}"/>')
            s.append(f'<text x="{f(x+w/2)}" y="{f(Y(h)+0.8)}" class="tiny" text-anchor="middle">{t}</text>')
        # top band, above the HS bar
        part(1.2, 57.0, 9, 9, 'gate xfmr', 'part xf')
        part(11.2, 57.0, 4.4, 8, 'IXDD', 'part ctrlpart')
        part(16.6, 57.5, 13, 6, 'HS drv', 'part drv')
        for i in range(4):
            part(30.8 + i * 2.7, 57.5, 2.2, 3.2, '', 'part mlcc')
            part(4.8 + i * 2.7, LS_C, 2.2, 3.2, '', 'part mlcc')   # under the LS bar end
        s.append(f'<text x="{f(35.3)}" y="{f(Y(60.6))}" class="tiny" text-anchor="middle">630 V MLCC ×8</text>')
        # LS driver, standing beside the LS bar
        part(36.8, LS_C + 2.5, 4.4, 10.5, '', 'part drv')
        s.append(f'<text x="{f(39)}" y="{f(Y(LS_C+2.5)+0.8)}" class="tiny" text-anchor="middle">LS</text>')
        # middle band: SW terminal, MID / shunt, DAB split capacitors
        s.append(f'<rect x="0.8" y="{f(Y(mid+4))}" width="8" height="8" class="part swterm"/>')
        s.append(f'<circle cx="4.8" cy="{f(Y(mid))}" r="1.6" class="swhole"/>')
        s.append(f'<text x="4.8" y="{f(Y(mid-5.6))}" class="tiny" text-anchor="middle">SW M3</text>')
        s.append(f'<rect x="9.6" y="{f(Y(mid+4))}" width="8" height="8" class="part dabonly"/>')
        s.append(f'<circle cx="13.6" cy="{f(Y(mid))}" r="1.6" class="swhole"/>')
        s.append(f'<text x="13.6" y="{f(Y(mid+4.6))}" class="tiny" text-anchor="middle">MID / shunt</text>')
        s.append(f'<text x="13.6" y="{f(Y(mid-5.6))}" class="tiny" text-anchor="middle">+ ADuM7701</text>')
        for i in range(3):
            for j in range(2):
                part(18.6 + i * 6.0, mid - 2.7 + j * 5.4, 5.7, 5.0, '', 'part dabonly')
        s.append(f'<text x="21" y="{f(Y(mid+4.6))}" class="tiny">6×2220 (DAB)</text>')
        # PETC right-angle terminal body over its tail zone
        e = (W - PETC_L) / 2
        s.append(f'<rect x="{f(e)}" y="{f(Y(CARD_BOT+PETC_ZONE))}" width="{PETC_L}" height="{PETC_ZONE}" class="part petc"/>')
        s.append(f'<text x="{f(W/2)}" y="{f(Y(CARD_BOT+PETC_ZONE)+2.4)}" class="tiny" text-anchor="middle">PETC-01-12-01-RA</text>')
        # press bars
        for hc in (HS_C, LS_C):
            s.append(f'<rect x="{f(SCREW_DX*-1+W/2-2.5)}" y="{f(Y(hc+3))}" width="{f(2*SCREW_DX+5)}" height="6" class="bar"/>')
            s.append(f'<rect x="{f(W/2-3)}" y="{f(Y(hc+2.5))}" width="6" height="5" class="foot"/>')
        s.append(f'<text x="{f(W/2)}" y="{f(Y(LS_C+4.2))}" class="tiny" text-anchor="middle">press bar, foot behind package</text>')
    # screws
    for hc in (HS_C, LS_C):
        for dx in (-SCREW_DX, SCREW_DX):
            cx, cy = W/2 + dx, Y(hc)
            s.append(f'<circle cx="{f(cx)}" cy="{f(cy)}" r="2.5" class="washer"/>')
            s.append(f'<circle cx="{f(cx)}" cy="{f(cy)}" r="1.35" class="hole"/>')
    # PESC socket on the baseboard; contacts run from the card edge down into it
    e = (W - PETC_L) / 2
    s.append(f'<rect x="{f(e)}" y="{f(Y(PESC_H))}" width="{PETC_L}" height="{PESC_H}" class="pesc"/>')
    for px, cls in conn_pins():
        x = X(px)
        w = 5.0 if cls != 'ctrl' else 0.8
        s.append(f'<rect x="{f(x-w/2)}" y="{f(Y(CARD_BOT+1.5))}" width="{w}" height="{f(CARD_BOT+1.5-PESC_H+3)}" class="pinbar {cls}"/>')
    labels = [(conn_pins()[0][0], 'DC+'), (W / 2, 'CTRL 2×6'), (conn_pins()[-1][0], 'DC−')]
    for px, t in labels:
        s.append(f'<text x="{f(X(px))}" y="{f(Y(PESC_H/2)+0.7)}" class="tiny" text-anchor="middle">{t}</text>')
    s.append(f'<text x="{f(W/2)}" y="{f(Y(2.2))}" class="tiny muted" text-anchor="middle">PESC-01-12-01-VT on the baseboard</text>')
    # dimensions right side
    dx = W + 3
    for h in (CARD_BOT, LS_C, HS_C, CARD_TOP, LID):
        s.append(f'<line x1="{f(W+1)}" y1="{f(Y(h))}" x2="{f(dx+2)}" y2="{f(Y(h))}" class="dim"/>')
    s.append(f'<line x1="{f(dx)}" y1="{f(Y(0))}" x2="{f(dx)}" y2="{f(Y(LID))}" class="dim"/>')
    for h, t in ((CARD_BOT, f'card bottom {f(CARD_BOT)}'), (LS_C, f'LS centre {f(LS_C)}'), (HS_C, f'HS centre {f(HS_C)}'),
                 (CARD_TOP, f'card top {f(CARD_TOP)}'), ):
        s.append(f'<text x="{f(dx+3)}" y="{f(Y(h)+1)}" class="tiny">{t}</text>')
    # width dim
    s.append(f'<line x1="0" y1="{f(Y(LID)+3)}" x2="{W}" y2="{f(Y(LID)+3)}" class="dim"/>')
    s.append(f'<text x="{f(W/2)}" y="{f(Y(LID)+2.2)}" class="tiny" text-anchor="middle">{f(W)}</text>')
    # side labels
    if side == 'A':
        s.append(f'<text x="{f(W/2)}" y="{f(Y(CARD_TOP)+3.6)}" class="tiny" text-anchor="middle">insulating sheet over the whole face</text>')
        s.append(f'<text x="{f(W/2)}" y="{f(Y(HS_C+ROW+3.6))}" class="tiny" text-anchor="middle">drain row = DC+</text>')
        s.append(f'<text x="{f(W/2)}" y="{f(Y(LS_C-ROW-3.6)+1.2)}" class="tiny" text-anchor="middle">source row = DC−</text>')
        s.append(f'<text x="{f(W+16)}" y="{f(Y((LS_C+HS_C)/2)+1)}" class="tiny">SW rows</text>')
        s.append(f'<line x1="{f(W/2+6)}" y1="{f(Y((LS_C+HS_C)/2))}" x2="{f(W+15.5)}" y2="{f(Y((LS_C+HS_C)/2))}" class="leader"/>')
    s.append('</svg>')
    return '\n'.join(s)


# ---------------- drawing 3: section ----------------
def section():
    x0, x1, y0, y1 = -14.0, 48.0, -3.0, LID + 7
    def Y(h):
        return LID + 2 - h
    s = []
    s.append(f'<svg viewBox="{f(x0)} {f(y0)} {f(x1-x0)} {f(y1-y0)}" class="dwg" role="img" '
             f'aria-label="Section through card and heatsink wall">')
    # heatsink wall with fins (x<0)
    s.append(f'<rect x="-6" y="{f(Y(LID))}" width="6" height="{LID}" class="hs"/>')
    for i in range(9):
        h = 4 + i * 7.6
        s.append(f'<rect x="-13" y="{f(Y(h+2.2))}" width="7" height="2.2" class="hs"/>')
    s.append(f'<text x="-12.5" y="{f(Y(LID)-1)}" class="tiny">heatsink (PE)</text>')
    # lid and baseboard
    s.append(f'<line x1="-6" y1="{f(Y(LID))}" x2="{x1}" y2="{f(Y(LID))}" class="pe"/>')
    s.append(f'<text x="22" y="{f(Y(LID)-1)}" class="tiny">lid (PE)</text>')
    s.append(f'<rect x="2" y="{f(Y(0))}" width="{f(x1-2)}" height="1.6" class="board"/>')
    s.append(f'<text x="0.2" y="{f(Y(0)+4.6)}" class="tiny">2 mm</text>')
    s.append(f'<text x="22" y="{f(Y(0)+4.6)}" class="tiny muted">baseboard</text>')
    # today's ghost: TO-247 + gate card
    s.append(f'<rect x="0.3" y="{f(Y(25))}" width="5" height="20" class="ghost"/>')
    s.append(f'<rect x="24" y="{f(Y(40))}" width="1.6" height="34" class="ghost"/>')
    s.append(f'<text x="26.3" y="{f(Y(38))}" class="tiny ghosttxt">today\'s gate card</text>')
    s.append(f'<text x="26.3" y="{f(Y(35))}" class="tiny ghosttxt">≈ 22–25 mm</text>')
    # TIM sheet
    s.append(f'<rect x="0" y="{f(Y(CARD_TOP-0.6))}" width="{TIM}" height="{f(CARD_TOP-CARD_BOT-6)}" class="sheet solid"/>')
    # TOLT packages
    for hc in (HS_C, LS_C):
        s.append(f'<rect x="{TIM}" y="{f(Y(hc+BODY_L/2))}" width="{TOLT_H}" height="{BODY_L}" class="pkg"/>')
        # gull wing leads
        for sgn in (-1, 1):
            ly = Y(hc + sgn * ROW)
            s.append(f'<line x1="{f(TIM+TOLT_H*0.5)}" y1="{f(Y(hc+sgn*BODY_L/2))}" x2="{f(A_FACE)}" y2="{f(ly)}" class="lead"/>')
    # card
    s.append(f'<rect x="{f(A_FACE)}" y="{f(Y(CARD_TOP))}" width="{PCB}" height="{f(CARD_TOP-CARD_BOT)}" class="card"/>')
    # back components envelope
    s.append(f'<rect x="{f(B_FACE)}" y="{f(Y(CARD_TOP-1))}" width="{ENVELOPE-1}" height="{f(CARD_TOP-CARD_BOT-2)}" class="env"/>')
    # parts on back
    s.append(f'<rect x="{f(B_FACE)}" y="{f(Y(57.5))}" width="10" height="9" class="part xf"/>')
    s.append(f'<text x="{f(B_FACE+5)}" y="{f(Y(53))}" class="tiny" text-anchor="middle">xfmr</text>')
    # switch-node terminal (REDCUBE-type M3) with ring lug and wire
    sw = (LS_C + HS_C) / 2
    s.append(f'<rect x="{f(B_FACE)}" y="{f(Y(sw+4))}" width="5" height="8" class="part swterm"/>')
    s.append(f'<rect x="{f(B_FACE+5)}" y="{f(Y(sw+3.5))}" width="0.8" height="7" class="lug"/>')
    s.append(f'<rect x="{f(B_FACE+5.8)}" y="{f(Y(sw+2.5))}" width="2" height="5" class="screw"/>')
    s.append(f'<path d="M{f(B_FACE+5.4)} {f(Y(sw-3.5))} L{f(B_FACE+5.4)} {f(Y(sw-9))} Q{f(B_FACE+5.4)} {f(Y(sw-12))} {f(B_FACE+9)} {f(Y(sw-12))} L{f(B_FACE+22)} {f(Y(sw-12))}" class="wire"/>')
    s.append(f'<text x="{f(B_FACE+10)}" y="{f(Y(sw-9.5))}" class="tiny">SW wire to DAB xfmr / inverter choke</text>')
    # press bars + screws
    for hc in (HS_C, LS_C):
        s.append(f'<rect x="{f(B_FACE)}" y="{f(Y(hc+3))}" width="5" height="6" class="bar"/>')
        s.append(f'<rect x="-4.5" y="{f(Y(hc)-0.6)}" width="{f(B_FACE+5+4.5+1)}" height="1.2" class="screw"/>')
        s.append(f'<rect x="{f(B_FACE+5)}" y="{f(Y(hc+2.2))}" width="1.4" height="4.4" class="screw"/>')
    s.append(f'<text x="{f(B_FACE+8)}" y="{f(Y(HS_C)+1)}" class="tiny">M2.5 + spring washer</text>')
    s.append(f'<text x="{f(B_FACE+8)}" y="{f(Y(LS_C)+1)}" class="tiny">press bar</text>')
    # Samtec PETC right-angle terminal on side B, mated into a vertical PESC on the baseboard
    s.append(f'<rect x="{f(B_FACE)}" y="{f(Y(CARD_BOT+PETC_ZONE))}" width="{PETC_H}" height="{PETC_ZONE}" class="part petc"/>')
    s.append(f'<rect x="{f(JOINT-PESC_D/2)}" y="{f(Y(PESC_H))}" width="{PESC_D}" height="{PESC_H}" class="pesc"/>')
    s.append(f'<path d="M{f(JOINT)} {f(Y(CARD_BOT+4))} L{f(JOINT)} {f(Y(4))}" class="rapin"/>')
    s.append(f'<text x="{f(B_FACE+PETC_H+1)}" y="{f(Y(CARD_BOT+8))}" class="tiny">PETC-RA</text>')
    s.append(f'<text x="{f(JOINT+PESC_D/2+1)}" y="{f(Y(7))}" class="tiny">PESC-VT; contacts</text>')
    s.append(f'<text x="{f(JOINT+PESC_D/2+1)}" y="{f(Y(4.6))}" class="tiny">≈ {f(JOINT)} from wall (est.)</text>')
    s.append(f'<text x="{f(B_FACE+PETC_H+1)}" y="{f(Y(CARD_BOT)+0.7)}" class="tiny">card edge {f(CARD_BOT)} (mated)</text>')
    # dimensions at top
    yd = Y(LID) + 4
    for x in (0, A_FACE, B_FACE, B_FACE + ENVELOPE - 1):
        s.append(f'<line x1="{f(x)}" y1="{f(yd-1.5)}" x2="{f(x)}" y2="{f(yd+1.5)}" class="dim"/>')
    s.append(f'<line x1="0" y1="{f(yd)}" x2="{f(B_FACE+ENVELOPE-1)}" y2="{f(yd)}" class="dim"/>')
    s.append(f'<text x="{f(B_FACE/2)}" y="{f(yd+3.6)}" class="tiny" text-anchor="middle">4.15</text>')
    s.append(f'<text x="{f(B_FACE+9.5)}" y="{f(yd+3.6)}" class="tiny" text-anchor="middle">≤ 19 parts</text>')
    s.append(f'<text x="{f(1.3)}" y="{f(Y(HS_C+BODY_L/2+1.2))}" class="tiny">TOLT</text>')
    s.append('</svg>')
    return '\n'.join(s)


CSS = """
:root{
  /* Layout: engineering sheet — title block, then three to-scale views, then a review checklist */
  --bg:#f3f4f2; --paper:#fbfcfa; --ink:#1e2622; --muted:#66706b; --rule:#c9cfcb;
  --hs:#3b4240; --board:#d5e3cf; --card:#2f6db3; --env:rgba(47,109,179,.10);
  --dcp:#c8462f; --sw:#d18a1c; --dcn:#3c5a8a; --ctrl:#1f8a72; --pe:#6b8f1d;
  --pkg:#2a2e2c; --tab:#9aa3a0; --sheet:rgba(140,90,200,.16); --bar:#8a7a5a;
  --f-display:"IBM Plex Sans Condensed","Arial Narrow",sans-serif; --f-body:"IBM Plex Sans",system-ui,sans-serif;
  --f-mono:"IBM Plex Mono",ui-monospace,monospace;
}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]){
  --bg:#141917; --paper:#1b211f; --ink:#e3e8e5; --muted:#97a19c; --rule:#34403b;
  --hs:#7d8682; --board:#25372a; --card:#6aa5ea; --env:rgba(106,165,234,.12);
  --dcp:#ec6a52; --sw:#e9a43a; --dcn:#7f9fd6; --ctrl:#3cc2a0; --pe:#9fc64a;
  --pkg:#0c0f0e; --tab:#6a726f; --sheet:rgba(170,120,235,.20); --bar:#b2a27e; color-scheme:dark}}
:root[data-theme="dark"]{
  --bg:#141917; --paper:#1b211f; --ink:#e3e8e5; --muted:#97a19c; --rule:#34403b;
  --hs:#7d8682; --board:#25372a; --card:#6aa5ea; --env:rgba(106,165,234,.12);
  --dcp:#ec6a52; --sw:#e9a43a; --dcn:#7f9fd6; --ctrl:#3cc2a0; --pe:#9fc64a;
  --pkg:#0c0f0e; --tab:#6a726f; --sheet:rgba(170,120,235,.20); --bar:#b2a27e; color-scheme:dark}
body{background:var(--bg);color:var(--ink);font-family:var(--f-body);line-height:1.5;
  padding-left:max(16px,env(safe-area-inset-left,0px));padding-right:max(16px,env(safe-area-inset-right,0px));padding-block:24px 48px}
main{max-width:1100px;margin:0 auto;display:grid;gap:28px}
header{display:grid;gap:6px;border-bottom:2px solid var(--ink);padding-bottom:14px}
h1{font-family:var(--f-display);font-weight:600;font-size:2rem;margin:0;letter-spacing:.01em;text-wrap:balance}
h2{font-family:var(--f-display);font-weight:600;font-size:1.25rem;margin:0;text-wrap:balance}
.meta{font-family:var(--f-mono);font-size:.78rem;color:var(--muted);display:flex;flex-wrap:wrap;gap:6px 18px}
p{margin:0;max-width:68ch}
section{display:grid;gap:10px}
.sheet-frame{background:var(--paper);border:1px solid var(--rule);padding:10px;overflow-x:auto}
.views{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:16px}
.views figure{margin:0;display:grid;gap:6px;min-width:0}
figcaption{font-family:var(--f-mono);font-size:.75rem;color:var(--muted)}
.dwg{width:100%;height:auto;display:block}
.dwg text{fill:var(--ink);font-family:var(--f-mono)}
.lbl{font-size:3px}.tiny{font-size:1.9px}
.views .lbl{font-size:2.4px}
.muted{fill:var(--muted)!important}
.board{fill:var(--board);stroke:none}
.hs{fill:var(--hs)}
.ghost{fill:none;stroke:var(--muted);stroke-width:.25;stroke-dasharray:1 .8}
.ghosttxt{fill:var(--muted)!important}
.card{fill:var(--card)}
.cardface{fill:var(--paper);stroke:var(--card);stroke-width:.5}
.env{fill:var(--env);stroke:var(--card);stroke-width:.2;stroke-dasharray:.8 .6}
.pin{stroke:none}.pin.dcp,.pinbar.dcp,.cu.dcp{fill:var(--dcp)}.pin.sw,.pinbar.sw,.cu.sw{fill:var(--sw)}
.pin.dcn,.pinbar.dcn,.cu.dcn{fill:var(--dcn)}.pin.ctrl,.pinbar.ctrl{fill:var(--ctrl)}
.cu{opacity:.35}
.pkg{fill:var(--pkg)}.tab{fill:var(--tab)}
.pkg + .tab{opacity:.9}
.drainpad{fill:var(--dcp)}.srcpad{fill:var(--sw)}.gatepad{fill:var(--ctrl)}
.sheet{fill:var(--sheet);stroke:#8a5ac8;stroke-width:.25;stroke-dasharray:1 .6}
.sheet.solid{stroke:none;fill:#8a5ac8}
.washer{fill:none;stroke:var(--pe);stroke-width:.35}.hole{fill:var(--pe);opacity:.6}
.pe{stroke:var(--pe);stroke-width:.6}
.dim{stroke:var(--muted);stroke-width:.15}.leader{stroke:var(--muted);stroke-width:.15}
.swzone{fill:var(--sw);fill-opacity:.07;stroke:var(--sw);stroke-width:.2;stroke-dasharray:1 .7}
.barrier{stroke:var(--ctrl);stroke-width:.3;stroke-dasharray:1.2 .8}
.part{fill:var(--paper);stroke:var(--ink);stroke-width:.2}
.drv{stroke:var(--ctrl)}.xf{stroke:var(--sw)}.mlcc{fill:var(--tab)}.film{stroke:var(--dcn)}.ctrlpart{stroke:var(--ctrl)}
.bar{fill:var(--bar);opacity:.55}.foot{fill:var(--bar)}
.swterm{fill:var(--sw);fill-opacity:.35;stroke:var(--sw)}.swhole{fill:var(--paper);stroke:var(--sw);stroke-width:.3}
.dabonly{fill:var(--paper);stroke:var(--dcn);stroke-dasharray:.8 .5;stroke-width:.25}
.lug{fill:var(--sw)}.rapin{fill:none;stroke:var(--dcn);stroke-width:1.0}.dcnbody{stroke:var(--dcn)}.wire{fill:none;stroke:var(--sw);stroke-width:1.6;stroke-linecap:round;opacity:.8}
.screw{fill:var(--pe)}
.petc{fill:var(--ctrl);fill-opacity:.12;stroke:var(--ink)}.pesc{fill:var(--tab);fill-opacity:.45;stroke:var(--ink);stroke-width:.2}
.lead{stroke:var(--tab);stroke-width:.35;fill:none}
.legend{display:flex;flex-wrap:wrap;gap:8px 18px;font-size:.8rem}
.legend span{display:inline-flex;align-items:center;gap:6px}
.sw-dot{width:12px;height:12px;border-radius:2px;display:inline-block}
ol.review{margin:0;padding-left:1.3em;display:grid;gap:6px;max-width:80ch}
ol.review li::marker{font-family:var(--f-mono);color:var(--muted)}
.tag{font-family:var(--f-mono);font-size:.72rem;padding:1px 6px;border:1px solid var(--rule);border-radius:3px;color:var(--muted);margin-left:6px}
table{border-collapse:collapse;font-size:.85rem;font-variant-numeric:tabular-nums}
td,th{border-bottom:1px solid var(--rule);padding:4px 10px;text-align:left}
th{font-family:var(--f-mono);font-weight:500;font-size:.72rem;color:var(--muted);text-transform:uppercase;letter-spacing:.06em}
.tablewrap{overflow-x:auto}
"""

legend = """
<div class="legend">
 <span><i class="sw-dot" style="background:var(--dcp)"></i>DC+</span>
 <span><i class="sw-dot" style="background:var(--sw)"></i>switch node</span>
 <span><i class="sw-dot" style="background:var(--dcn)"></i>DC−</span>
 <span><i class="sw-dot" style="background:var(--ctrl)"></i>CTRL / gate pins</span>
 <span><i class="sw-dot" style="background:var(--pe)"></i>PE (heatsink, lid, screws)</span>
 <span><i class="sw-dot" style="background:#8a5ac8"></i>insulating sheet</span>
</div>"""

html = f"""<title>Half-Bridge Card Fit</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&family=IBM+Plex+Sans+Condensed:wght@600&family=IBM+Plex+Sans:wght@400;600&display=swap">
<style>{CSS}</style>
<main>
<header>
  <h1>Half-bridge card fit on the AC PSU heatsinks</h1>
  <div class="meta"><span>concept draft 2 · 42 mm cards · Samtec PETC joint</span><span>2 × IMLT65R020M2H (TOLT)</span><span>all views to scale, mm</span><span>2026-11-22</span></div>
  <p>Six vertical half-bridge cards, three per heatsink wall, replace the twelve TO-247s and six gate cards. Positions come from the v5 board file; card heights come from the 70 mm lid measurement. Rough sketch for review, not a layout.</p>
</header>

<section>
  <h2>Top view: both heatsink walls</h2>
  {legend}
  <div class="sheet-frame">{top_view()}</div>
  <p>Three 42 mm cards per wall at a 43 mm pitch need 129 mm of wall. The row is drawn right-aligned to the right end of today's TO-247 rows (x 117.3), so it starts at x −11.7, 27 mm further left than today. The heatsink walls must run that far. Card PCB sits 2.55 mm from the heatsink face (0.25 mm sheet + 2.3 mm TOLT). The dashed box is the 20 mm back-side height, which is about the depth today's TO-247 + gate card use. One Samtec PETC-01-12-01 per card carries everything the baseboard supplies: the DC+ blade at one end, the DC− blade at the other, and 12 CTRL pins between them. The switch node leaves each card on a wire. The PESC socket sits about 4–16 mm from the wall (estimate), inside the 2 mm board-edge gap.</p>
</section>

<section>
  <h2>One card: both faces and a section</h2>
  <div class="views">
    <figure><div class="sheet-frame">{elevation('A')}</div><figcaption>Side A, seen from the heatsink. Two stacked TOLTs; pads DC+ / SW / SW / DC− top to bottom; gate + Kelvin pins (teal) at the end of each source row.</figcaption></figure>
    <figure><div class="sheet-frame">{elevation('B')}</div><figcaption>Side B, seen from inside the box. No CTRL barrier on the card: the baseboard isolators (U16, U20) already put PWM, 5 V and 15 V in the power domain. Upper area (dashed orange) is the switch-node domain; 2.5 mm functional spacing to the DC− domain. The MID terminal position holds the current shunt + ADuM7701 on AFE and inverter cards (today's R48/U5 and R91/U4 move onto the card). The PETC takes the bottom 13 mm of side B. The switch-node M3 terminal, the MID / shunt position and the DAB split caps share the band between the press bars, at the SW rows. Dashed blue: fitted on DAB cards only (midpoint terminal and the 6 × 2.2 µF 450 V 2220 split capacitors, 3 per half), so the transformer's two fly leads land side by side on the card. Press bars (G10, not metal) over the MLCCs, feet behind the package centres. Positions are a rough fit, not a placement.</figcaption></figure>
    <figure><div class="sheet-frame">{section()}</div><figcaption>Section through the card centre. Heatsink left, baseboard below, lid above. Dashed outlines: today's TO-247 and gate card.</figcaption></figure>
  </div>
</section>

<section>
  <h2>Key numbers</h2>
  <div class="tablewrap"><table>
   <tr><th>Item</th><th>Value</th><th>Source</th></tr>
   <tr><td>Card size</td><td>42 × 46.4 mm (15.6 → 62 mm above the baseboard), 43 mm pitch, 129 mm per wall</td><td>user 2026-11-22, PETC length, 70 mm lid</td></tr>
   <tr><td>Heatsink face → card side B</td><td>4.15 mm</td><td>sheet 0.25 + TOLT 2.3 + PCB 1.6</td></tr>
   <tr><td>Back-side part height</td><td>≤ 19–20 mm</td><td>photo: heatsink → gate card ≈ 22–25 mm</td></tr>
   <tr><td>Package centres</td><td>LS 32.0 mm, HS 49.0 mm</td><td>TOLT footprint 16.4 mm over pads; LS bar clears the PETC (top at 28.6)</td></tr>
   <tr><td>Clamp</td><td>2 bars, 4 × M2.5 at ±12.5 mm, 20–100 N per package</td><td>Infineon TOLT / Q-DPAK notes</td></tr>
   <tr><td>Baseboard joint</td><td>Samtec PETC-01-12-01-RA on side B (39.37 mm) into PESC-01-12-01-VT on the baseboard: 1 power blade per net, 31 A per blade (catalogue, 1 pin powered), 920 VDC; 12 signal pins at 2.54 mm, 5.7 A, 636 VDC; creepage 3.66 mm. Mated, the card edge is 15.6 mm above the baseboard</td><td>BASEBOARD.md §7c, Samtec catalogue</td></tr>
   <tr><td>Currents</td><td>inverter 20 kHz, 16 A min / 25 A RMS target, ≈ 50 A recurring peak; DAB 15–20 A RMS → IMLT65R020M2H on every card (datasheet: 20 mΩ typ, 33 mΩ at 175 °C, R<sub>th(j-c)</sub> 0.33 K/W): ≈ 10.3 + 0.6 W per inverter switch at 25 A, ≈ 6.6 W per DAB switch at 20 A</td><td>user 2026-11-22</td></tr>
   <tr><td>Switch node</td><td>on the card: M3 terminal (REDCUBE-type) on side B, ring lug, wire leaves parallel to the card</td><td>user 2026-11-22</td></tr>
   <tr><td>DAB split caps</td><td>on the DAB cards: 6 × C5750X6S2W225K250KA 2.2 µF 450 V 2220, 3 per half (today 2 per half: C1/C35/C45/C46, C47–C50) + MID terminal next to SW; same PCB, not fitted on AFE / inverter cards</td><td>user 2026-11-22, v5 board</td></tr>
   <tr><td>Top edge to lid</td><td>8 mm</td><td>≥ 5 mm kept from power copper</td></tr>
  </table></div>
</section>

<section>
  <h2>What to check</h2>
  <ol class="review">
    <li>Do the heatsink walls run along the board edges at y = 83 and y = −71.7 over x ≈ −13…119 (129 mm of cards), and can they take tapped M2.5 holes at a 43 mm card pitch?<span class="tag">mechanics</span></li>
    <li>PETC right-angle print (blade positions, PESC contact line from the wall, whether -RA needs the -SD screw-down or -LC clip option): the print download was refused (403), so blade centres and the 10.4 mm contact line are estimates.<span class="tag">joint</span></li>
    <li>PETC power blade 31 A (1 pin powered) against 25 A RMS on the inverter cards: about 80 % of rating, roughly 20 K contact rise if the rating is the usual 30 K. Fine for the DAB (20 A). Acceptable for the inverter, or ask Samtec for a derating curve?<span class="tag">joint</span></li>
    <li>Screws at ±12.5 mm sit 8.5 mm from the card edge; neighbouring cards' screws are 18 mm apart.<span class="tag">clamp</span></li>
    <li>Overcurrent: the FPGA runs a short sinc filter on the ADuM7701 bit stream (≈ 0.5–1.5 µs) and blanks the PWMs (accepted). Every leg has a series inductor: AFE choke, inverter output choke, and on the DAB the transformer's own leakage, which the user says is wound high enough to need no external inductor. The DAB primary card keeps its shunt footprint unfitted.<span class="tag">protection</span></li>
        <li>Switch-node terminal: an M3 screw terminal with a ring lug (about 10 mm from side B, inside the 19 mm envelope) or a 6.3 mm Faston tab with a flag receptacle? The card is screwed to the heatsink, so the wire force goes into the clamp and not into the connector. Where do the inverter and AFE choke wires run from each card? On the DAB cards both transformer fly leads land on the card (SW and MID, 10 mm apart), so the HF current loop never touches the baseboard.<span class="tag">wiring</span></li>
    <li>Order of the legs along each wall (AFE / AFE / DAB on the primary wall; inverter / inverter / DAB on the ISO wall) is a guess that keeps the DAB cards where Q9–Q12 are today.<span class="tag">phase 4</span></li>
  </ol>
</section>
</main>
"""

open(out, 'w').write(html)
print('ok', len(html))
