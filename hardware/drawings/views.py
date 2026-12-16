"""WaterHazard Dock v1 drawings: side and front elevations (mm) and the rim detail.
Writes side.svg, front.svg and rim.svg next to this script.

Run: python hardware/drawings/views.py
"""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
import math
INK, Q, RULE = "#12302F", "#5E6E6B", "#C9D3CC"
WATER, HULL, ROOF, CELL, ALU, MARI = "#DCE7E2", "#2B3331", "#12302F", "#1A2836", "#A9B2AF", "#E9A23B"
F = "font-family=\"'Public Sans', sans-serif\""
def t(x, y, s, size=12, anchor="middle", fill=Q, weight=400):
    return f'<text x="{x:.0f}" y="{y:.0f}" font-size="{size}" text-anchor="{anchor}" fill="{fill}" font-weight="{weight}" {F}>{s}</text>'
def dimh(x0, x1, y, label, up=True):
    o = [f'<line x1="{x0}" y1="{y}" x2="{x1}" y2="{y}" stroke="{Q}" stroke-width="1"/>',
         f'<line x1="{x0}" y1="{y-5}" x2="{x0}" y2="{y+5}" stroke="{Q}" stroke-width="1"/>',
         f'<line x1="{x1}" y1="{y-5}" x2="{x1}" y2="{y+5}" stroke="{Q}" stroke-width="1"/>']
    o.append(t((x0 + x1) / 2, y - 7 if up else y + 16, label, 12))
    return "".join(o)
def dimv(x, y0, y1, label, left=True):
    o = [f'<line x1="{x}" y1="{y0}" x2="{x}" y2="{y1}" stroke="{Q}" stroke-width="1"/>',
         f'<line x1="{x-5}" y1="{y0}" x2="{x+5}" y2="{y0}" stroke="{Q}" stroke-width="1"/>',
         f'<line x1="{x-5}" y1="{y1}" x2="{x+5}" y2="{y1}" stroke="{Q}" stroke-width="1"/>']
    o.append(t(x - 8 if left else x + 8, (y0 + y1) / 2 + 4, label, 12, "end" if left else "start"))
    return "".join(o)
def svg(w, h, body, label):
    return f'<svg viewBox="0 0 {w} {h}" width="100%" role="img" aria-label="{label}" xmlns="http://www.w3.org/2000/svg">{body}</svg>'

K = 180  # px per metre
# ---------- side elevation (X horizontal, +X to the right = front) ----------
W, H = 560, 450
ox, wl = 260, 240            # x of unit centre, waterline y
X = lambda m: ox + m * K
Z = lambda m: wl - m * K
b = [f'<rect x="0" y="{wl}" width="{W}" height="{H-wl}" fill="{WATER}"/>',
     f'<line x1="0" y1="{wl}" x2="{W}" y2="{wl}" stroke="#7FA79C" stroke-width="1.2"/>']
# barrel (dashed, under water), basket, pump, outlet
b.append(f'<rect x="{X(-0.25)}" y="{Z(-0.007)}" width="{0.5*K}" height="{0.70*K}" fill="none" stroke="{INK}" stroke-width="1.4" stroke-dasharray="5 4"/>')
b.append(f'<line x1="{X(-0.23)}" y1="{Z(-0.10)}" x2="{X(0.23)}" y2="{Z(-0.10)}" stroke="{INK}" stroke-width="1" stroke-dasharray="2 3"/>')
b.append(f'<rect x="{X(-0.22)}" y="{Z(-0.057)}" width="{0.44*K}" height="{0.26*K}" fill="none" stroke="{Q}" stroke-width="1" stroke-dasharray="3 3"/>')
b.append(f'<rect x="{X(-0.09)}" y="{Z(-0.55)}" width="{0.18*K}" height="{0.13*K}" rx="4" fill="none" stroke="{INK}" stroke-width="1.2"/>')
b.append(f'<path d="M{X(-0.09)} {Z(-0.62)} H{X(-0.36)} L{X(-0.50)} {Z(-0.74)}" fill="none" stroke="{INK}" stroke-width="2.5"/>')
b.append(f'<rect x="{X(-0.13)}" y="{Z(-0.71)}" width="{0.26*K}" height="7" fill="{INK}"/>')
# pontoon (side view: a long rounded bar, 125 mm under, 190 above)
b.append(f'<rect x="{X(-0.80)}" y="{Z(0.19)}" width="{1.6*K}" height="{0.315*K}" rx="{0.1575*K}" fill="{HULL}"/>')
b.append(f'<rect x="{X(-0.78)}" y="{Z(0.02)}" width="{1.56*K}" height="{0.04*K}" fill="{MARI}"/>')
# posts and roof (10 deg, low edge at the front)
zlow, sl = 0.84, math.tan(math.radians(10))
zf = lambda x: zlow + (0.72 - x) * sl
for x in (-0.62, 0.62):
    b.append(f'<rect x="{X(x)-5}" y="{Z(zf(x)-0.05)}" width="10" height="{(zf(x)-0.05-0.19)*K}" fill="{ALU}"/>')
b.append(f'<polygon points="{X(-0.72)},{Z(zf(-0.72))} {X(0.72)},{Z(zf(0.72))} {X(0.72)},{Z(zf(0.72)-0.05)} {X(-0.72)},{Z(zf(-0.72)-0.05)}" fill="{ROOF}"/>')
b.append(f'<polygon points="{X(-0.72)},{Z(zf(-0.72)-0.05)} {X(0.72)},{Z(zf(0.72)-0.05)} {X(0.72)},{Z(zf(0.72)-0.05)+3} {X(-0.72)},{Z(zf(-0.72)-0.05)+3}" fill="{MARI}"/>')
b.append(f'<rect x="{X(0.26)}" y="{Z(0.58)}" width="{0.32*K}" height="{0.22*K}" rx="3" fill="#1C4240"/>')
b.append(f'<circle cx="{X(-0.66)}" cy="{Z(zf(-0.66)+0.09)}" r="7" fill="#F4B54F" stroke="#C9821F" stroke-width="1.2"/>')
# grille ends and flow
b.append(f'<line x1="{X(0.80)}" y1="{Z(0.05)}" x2="{X(0.86)}" y2="{Z(-0.12)}" stroke="{INK}" stroke-width="2"/>')
b.append(f'<path d="M{X(1.25)} {Z(0.01)} H{X(0.95)}" stroke="#4F8A7D" stroke-width="2" stroke-dasharray="3 5" fill="none"/>')
# dims
b.append(dimh(X(-0.80), X(0.80), Z(-0.95) + 18, "1,600"))
b.append(dimv(X(0.95) + 30, Z(zf(0.72)), wl, "840", left=False))
b.append(dimv(X(-0.95) - 10, Z(zf(-0.72)), wl, "1,090"))
b.append(dimv(X(-0.95) - 10, wl, Z(-0.707), "700"))
b.append(t(X(0.95), wl - 10, "front", 11, "start"))
b.append(t(X(-0.55), Z(-0.80), "outlet: back and down", 11, "end"))
b.append(t(X(0.0), Z(zf(0.0)) - 18, "10° roof", 11))
side = svg(W, H, "".join(b), "Side elevation of WaterHazard Dock v1")

# ---------- front elevation (Y horizontal) ----------
W2, H2 = 480, 450
oy = 200
Y = lambda m: oy + m * K
b = [f'<rect x="0" y="{wl}" width="{W2}" height="{H2-wl}" fill="{WATER}"/>',
     f'<line x1="0" y1="{wl}" x2="{W2}" y2="{wl}" stroke="#7FA79C" stroke-width="1.2"/>']
# jetty and post on the right
b.append(f'<rect x="{Y(1.0)}" y="{Z(0.55)}" width="{W2-Y(1.0)}" height="{0.55*K + 70}" fill="#C9C3B5"/>')
b.append(f'<rect x="{Y(0.84)-8}" y="{Z(1.35)}" width="16" height="{1.35*K + 90}" fill="{ALU}"/>')
b.append(f'<rect x="{Y(0.84)-14}" y="{Z(0.37)}" width="28" height="7" fill="#7C8784"/>')
b.append(f'<rect x="{Y(0.84)-16}" y="{Z(0.24)}" width="32" height="{0.22*K}" rx="3" fill="{HULL}"/>')
b.append(f'<rect x="{Y(0.70)}" y="{Z(0.15)}" width="{0.14*K-16}" height="11" fill="{HULL}"/>')
# barrel under water
b.append(f'<rect x="{Y(-0.25)}" y="{Z(-0.007)}" width="{0.5*K}" height="{0.70*K}" fill="none" stroke="{INK}" stroke-width="1.4" stroke-dasharray="5 4"/>')
b.append(f'<path d="M{Y(-0.22)} {Z(-0.057)} L{Y(-0.15)} {Z(-0.15)} M{Y(0.22)} {Z(-0.057)} L{Y(0.15)} {Z(-0.15)}" stroke="{Q}" stroke-width="1"/>')
b.append(f'<line x1="{Y(-0.23)}" y1="{Z(-0.10)}" x2="{Y(0.23)}" y2="{Z(-0.10)}" stroke="{INK}" stroke-width="1" stroke-dasharray="2 3"/>')
b.append(f'<rect x="{Y(-0.13)}" y="{Z(-0.71)}" width="{0.26*K}" height="7" fill="{INK}"/>')
# arms
for s_ in (-1, 1):
    b.append(f'<line x1="{Y(s_*0.25)}" y1="{Z(-0.25)}" x2="{Y(s_*0.48)}" y2="{Z(-0.08)}" stroke="{INK}" stroke-width="4" stroke-linecap="round"/>')
# pontoons
for yc in (-0.55, 0.55):
    b.append(f'<circle cx="{Y(yc)}" cy="{Z(0.0325)}" r="{0.1575*K}" fill="{HULL}"/>')
    b.append(f'<rect x="{Y(yc)-0.15*K}" y="{Z(0.045)}" width="{0.30*K}" height="{0.045*K}" fill="{MARI}"/>')
b.append(f'<rect x="{Y(-0.48)}" y="{Z(-0.0)}" width="{0.96*K}" height="0" />')
# posts, beam, roof (front view: low edge band, high edge behind)
for yc in (-0.55, 0.55):
    b.append(f'<rect x="{Y(yc)-5}" y="{Z(1.04)}" width="10" height="{(1.04-0.19)*K}" fill="{ALU}"/>')
b.append(f'<rect x="{Y(-0.55)}" y="{Z(0.24)}" width="{1.1*K}" height="{0.05*K}" fill="{ALU}"/>')
b.append(f'<rect x="{Y(-0.58)}" y="{Z(1.09)}" width="{1.16*K}" height="{0.25*K}" fill="#1F4A47"/>'); b.append(f'<rect x="{Y(-0.54)}" y="{Z(1.07)}" width="{1.08*K}" height="{0.21*K}" fill="#1A2836"/>')
b.append(f'<rect x="{Y(-0.58)}" y="{Z(0.84)}" width="{1.16*K}" height="{0.05*K}" fill="{ROOF}"/>')
b.append(f'<rect x="{Y(-0.58)}" y="{Z(0.79)+0}" width="{1.16*K}" height="3" fill="{MARI}"/>')
b.append(f'<rect x="{Y(0.20)}" y="{Z(0.58)}" width="{0.28*K}" height="{0.22*K}" rx="3" fill="#1C4240"/>')
b.append(f'<circle cx="{Y(-0.52)}" cy="{Z(1.18)}" r="7" fill="#F4B54F" stroke="#C9821F" stroke-width="1.2"/>')
b.append(dimh(Y(-0.7075), Y(0.7075), Z(-0.95) + 18, "1,415"))
b.append(dimh(Y(-0.25), Y(0.25), Z(-0.007) + 18, "Ø500", up=False))
b.append(dimv(Y(-0.75) - 4, Z(0.19), Z(-0.125), "315"))
b.append(t(Y(0.92), Z(1.42), "jetty post", 11))
front = svg(W2, H2, "".join(b), "Front elevation of WaterHazard Dock v1")

# ---------- rim detail: at rest vs pumping ----------
W3, H3 = 520, 300
def rim(x0, crest_mm, inside_mm, title):
    s = 1.3  # px per mm
    wly = 70
    o = [f'<rect x="{x0}" y="{wly}" width="230" height="180" fill="{WATER}"/>',
         f'<line x1="{x0}" y1="{wly}" x2="{x0+230}" y2="{wly}" stroke="#7FA79C" stroke-width="1.2"/>']
    cy_ = wly + crest_mm * s
    iy = wly + inside_mm * s
    # inside water lower (right of wall)
    o.append(f'<rect x="{x0+120}" y="{wly}" width="110" height="{max(iy-wly,0)}" fill="#FFFFFF"/>')
    o.append(f'<line x1="{x0+120}" y1="{iy}" x2="{x0+230}" y2="{iy}" stroke="#7FA79C" stroke-width="1.2" stroke-dasharray="4 3"/>')
    o.append(f'<rect x="{x0+108}" y="{cy_}" width="12" height="{250-cy_}" fill="{HULL}"/>')
    if inside_mm > crest_mm + 3:
        o.append(f'<path d="M{x0+60} {wly-4} Q{x0+110} {wly-2} {x0+121} {cy_-1} Q{x0+128} {cy_+8} {x0+132} {iy-2}" fill="none" stroke="#2E7D6B" stroke-width="2.4"/>')
        o.append(f'<rect x="{x0+70}" y="{wly-6}" width="12" height="5" rx="2" fill="#D9534F"/>')
    else:
        o.append(f'<rect x="{x0+70}" y="{wly-6}" width="12" height="5" rx="2" fill="#D9534F"/>')
    o.append(f'<line x1="{x0+100}" y1="{wly}" x2="{x0+100}" y2="{cy_}" stroke="{Q}" stroke-width="1"/>')
    o.append(t(x0 + 96, (wly + cy_) / 2 + 4, f"{crest_mm} mm", 12, "end", INK, 600))
    o.append(t(x0, 30, title, 13, "start", INK, 600))
    return "".join(o)
b = [rim(10, 25, 0, "Pump off: rim 25 mm under"), rim(280, 7, 100, "Pumping: rim about 7 mm under")]
b.append(t(395, 285, "inside drops about 10 cm; unit rises 18 mm", 11, "middle"))
b.append(t(125, 285, "inside matches the lake", 11, "middle"))
rimsvg = svg(W3, H3, "".join(b), "Rim detail at rest and while pumping")
for name, s in (("side", side), ("front", front), ("rim", rimsvg)):
    open(os.path.join(HERE, f"{name}.svg"), "w").write(s)
    print(name, len(s))
