"""WaterHazard Dock v1, 3/4 view beside a jetty. Writes hero.svg next to this script.

Run: python hardware/drawings/hero.py
"""
import os
import math
S = 300.0
CX, CY = 560, 470
def P(x, y, z):
    return (CX + (x * 0.94 - y * 0.62) * S, CY + (x * 0.20 + y * 0.30) * S - z * S)
def pts(points):
    return " ".join(f"{a:.1f},{b:.1f}" for a, b in points)
def poly(points3, fill, stroke="none", sw=0, extra=""):
    p = [P(*q) for q in points3]
    s = f' stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"' if stroke != "none" else ""
    return f'<polygon points="{pts(p)}" fill="{fill}"{s}{extra}/>'
def poly2(p2, fill, stroke="none", sw=0):
    s = f' stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"' if stroke != "none" else ""
    return f'<polygon points="{pts(p2)}" fill="{fill}"{s}/>'
def hull(points):
    points = sorted(set((round(a, 2), round(b, 2)) for a, b in points))
    def cross(o, a, b): return (a[0]-o[0])*(b[1]-o[1]) - (a[1]-o[1])*(b[0]-o[0])
    lower, upper = [], []
    for p in points:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0: lower.pop()
        lower.append(p)
    for p in reversed(points):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0: upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]

INK, PAPER = "#12302F", "#F6F3EA"
WATER, WATER2, WATER3 = "#DCE7E2", "#CBDAD3", "#B7CBC2"
HULL, HULL2, HULL3 = "#1E2322", "#2F3735", "#4B5654"
ALU, ALU2 = "#A9B2AF", "#7E8986"
MARIGOLD = "#E9A23B"
CELL, CELLLINE = "#1A2836", "#33475C"
out = []
# water plane
out.append(poly([(-2.6, -2.4, 0), (2.6, -2.4, 0), (2.6, 2.6, 0), (-2.6, 2.6, 0)], WATER))
for k, (x0, y0, r) in enumerate([(1.4, 0.2, 0.5), (1.9, 1.2, 0.7), (-1.6, 1.5, 0.6), (0.6, 2.0, 0.8)]):
    a = [P(x0 + r * math.cos(t), y0 + r * 0.35 * math.sin(t), 0) for t in [i * math.pi / 12 for i in range(0, 7)]]
    out.append(f'<polyline points="{pts(a)}" fill="none" stroke="{WATER3}" stroke-width="1.2" stroke-linecap="round" opacity="0.7"/>')
# jetty on the far side (Y negative)
JY0, JY1, JZ = -2.4, -1.0, 0.55
out.append(poly([(-2.6, JY0, JZ), (2.6, JY0, JZ), (2.6, JY1, JZ), (-2.6, JY1, JZ)], "#C9C3B5"))
for i in range(-12, 13):
    x = i * 0.2
    a, b = P(x, JY0, JZ), P(x, JY1, JZ)
    out.append(f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="#B7B0A0" stroke-width="1"/>')
out.append(poly([(-2.6, JY1, JZ), (2.6, JY1, JZ), (2.6, JY1, 0), (-2.6, JY1, 0)], "#ABA494"))
for x in (-2.0, -0.4, 1.2):
    out.append(poly([(x, JY1, 0), (x + 0.12, JY1, 0), (x + 0.12, JY1, -0.05), (x, JY1, -0.05)], "#8F8878"))
# dock post (square) at Y=-0.84
PX, PY, PW = 0.0, -0.84, 0.075
def boxpoly(x0, x1, y0, y1, z0, z1, top, front, side):
    o = []
    o.append(poly([(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], front))   # +X face
    o.append(poly([(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)], side))    # +Y face
    o.append(poly([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], top))     # top
    return o
out += boxpoly(PX - PW/2, PX + PW/2, PY - PW/2, PY + PW/2, -0.05, 1.45, "#C4CBC8", "#8C9794", "#A3ADAA")
# storm collar and sleeve
out += boxpoly(PX - 0.06, PX + 0.06, PY - 0.06, PY + 0.06, 0.34, 0.37, "#D0D5D3", "#7C8784", "#98A3A0")
out += boxpoly(PX - 0.07, PX + 0.07, PY - 0.07, PY + 0.07, 0.02, 0.24, "#3A4442", "#1E2322", "#2C3533")
# bracket from sleeve to far pontoon
out += boxpoly(PX - 0.03, PX + 0.03, PY + 0.07, -0.70, 0.10, 0.15, "#3A4442", "#1E2322", "#2C3533")

def pontoon(yc):
    r, zc, L = 0.1575, 0.0325, 0.8
    sil = []
    for x in (-L, L):
        for i in range(0, 73):
            t = i * 2 * math.pi / 72
            y, z = yc + r * math.cos(t), zc + r * math.sin(t)
            if z >= 0: sil.append(P(x, y, z))
        for sgn in (-1, 1):
            yy = yc + sgn * math.sqrt(r * r - zc * zc)
            sil.append(P(x, yy, 0))
    o = [poly2(hull(sil), HULL)]
    # lit top band
    band = []
    for x in (-L, L):
        for i in range(30, 101, 5):
            t = math.radians(i)
            band.append(P(x, yc + r * math.cos(t) * 0.98, zc + r * math.sin(t) * 0.98))
    o.append(poly2(hull(band), HULL2))
    hl = [P(x, yc + r * math.cos(math.radians(70)), zc + r * math.sin(math.radians(70))) for x in (-L + 0.05, L - 0.05)]
    o.append(f'<line x1="{hl[0][0]:.1f}" y1="{hl[0][1]:.1f}" x2="{hl[1][0]:.1f}" y2="{hl[1][1]:.1f}" stroke="{HULL3}" stroke-width="3" stroke-linecap="round"/>')
    # marigold waterline band on the +Y side
    t1, t2 = math.asin(-zc / r) + 0.02, math.asin((0.045 - zc) / r)
    q = [P(-L, yc + r * math.cos(t1), zc + r * math.sin(t1)), P(L, yc + r * math.cos(t1), zc + r * math.sin(t1)),
         P(L, yc + r * math.cos(t2), zc + r * math.sin(t2)), P(-L, yc + r * math.cos(t2), zc + r * math.sin(t2))]
    o.append(poly2(q, MARIGOLD))
    # front end cap
    cap = [P(L, yc + r * math.cos(math.radians(i)), max(zc + r * math.sin(math.radians(i)), 0)) for i in range(-12, 193, 6)]
    o.append(poly2(cap, "#2A3130", "#3C4644", 1))
    return o

# far pontoon
out += pontoon(-0.55)
# far posts (Y = -0.55)
def post(x, y, z0, z1):
    w = 0.025
    return boxpoly(x - w, x + w, y - w, y + w, z0, z1, ALU, ALU2, "#939D9A")
# barrel opening, retention cone hint, inner water
def ell(xc, yc, z, r, n=48):
    return [P(xc + r * math.cos(t), yc + r * math.sin(t), z) for t in [i * 2 * math.pi / n for i in range(n)]]
out.append(poly2(ell(0, 0, 0.0, 0.27), WATER2))
out.append(poly2(ell(0, 0, 0.0, 0.25), "#2B3A37", "#59706A", 1.5))
out.append(poly2(ell(0, 0, -0.06, 0.20), "#3B514C"))
out.append(poly2(ell(0, 0, -0.10, 0.15), "#22302D"))
for a in range(0, 360, 30):
    t = math.radians(a)
    p1, p2 = P(0.25 * math.cos(t), 0.25 * math.sin(t), 0), P(0.2 * math.cos(t), 0.2 * math.sin(t), -0.06)
    out.append(f'<line x1="{p1[0]:.1f}" y1="{p1[1]:.1f}" x2="{p2[0]:.1f}" y2="{p2[1]:.1f}" stroke="#8FB0A8" stroke-width="1" opacity="0.6"/>')
# floating litter drifting in from the front
for (x, y, w, h, c) in [(0.72, 0.05, 0.06, 0.03, "#D9534F"), (1.0, -0.12, 0.05, 0.05, "#F2F2F2"), (1.25, 0.18, 0.09, 0.03, "#4A90C2"), (0.55, -0.15, 0.04, 0.04, "#E3B341"), (1.5, -0.05, 0.05, 0.03, "#F2F2F2")]:
    out.append(poly([(x, y, 0.005), (x + w, y, 0.005), (x + w, y + h, 0.005), (x, y + h, 0.005)], c, "#00000033", 0.8))
# flow arrows on the water toward the rim
for (x0, y0) in [(1.6, 0.0), (1.4, 0.35), (1.4, -0.35)]:
    a, b = P(x0, y0, 0.002), P(0.42 * x0 / 1.5, 0.42 * y0 / 1.5 * 0.6, 0.002)
    out.append(f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="#7FA79C" stroke-width="2" stroke-dasharray="2 7" stroke-linecap="round"/>')
# cross beams on the far pontoon side are hidden; posts on the far pontoon
for x in (-0.62, 0.62):
    out += post(x, -0.55, 0.19, 0.84 + (0.62 - x) * 0.17)
# boom arm from the near pontoon's front, floating out to the right
b0, b1 = (0.82, 0.62), (2.0, 1.15)
seg = 8
for i in range(seg):
    xa = b0[0] + (b1[0] - b0[0]) * i / seg; ya = b0[1] + (b1[1] - b0[1]) * i / seg
    xb = b0[0] + (b1[0] - b0[0]) * (i + 0.85) / seg; yb = b0[1] + (b1[1] - b0[1]) * (i + 0.85) / seg
    pa, pb = P(xa, ya, 0.03), P(xb, yb, 0.03)
    out.append(f'<line x1="{pa[0]:.1f}" y1="{pa[1]:.1f}" x2="{pb[0]:.1f}" y2="{pb[1]:.1f}" stroke="{HULL}" stroke-width="9" stroke-linecap="round"/>')
    out.append(f'<line x1="{pa[0]:.1f}" y1="{pa[1]-2:.1f}" x2="{pb[0]:.1f}" y2="{pb[1]-2:.1f}" stroke="{HULL3}" stroke-width="2" stroke-linecap="round"/>')
# cross-beams over the gap (visible between the pontoons)
for x in (-0.62, 0.62):
    out += boxpoly(x - 0.025, x + 0.025, -0.55, 0.55, 0.19, 0.24, ALU, ALU2, "#939D9A")
# near pontoon
out += pontoon(0.55)
# pod box under the roof on the near side
out += boxpoly(0.26, 0.58, 0.44, 0.56, 0.36, 0.58, "#1C4240", INK, "#174039")
# plaque on the pod box near face (+Y)
out.append(poly([(0.31, 0.561, 0.39), (0.54, 0.561, 0.39), (0.54, 0.561, 0.54), (0.31, 0.561, 0.54)], "#D7DCD8"))
out.append(poly([(0.34, 0.562, 0.505), (0.46, 0.562, 0.505), (0.46, 0.562, 0.52), (0.34, 0.562, 0.52)], INK))
out.append(poly([(0.34, 0.562, 0.47), (0.43, 0.562, 0.47), (0.43, 0.562, 0.48), (0.34, 0.562, 0.48)], "#7C8784"))
out.append(poly([(0.47, 0.562, 0.41), (0.52, 0.562, 0.41), (0.52, 0.562, 0.46), (0.47, 0.562, 0.46)], INK))
# near posts
for x in (-0.62, 0.62):
    out += post(x, 0.55, 0.19, 0.84 + (0.62 - x) * 0.17)
# roof: frame 1.44 (X) x 1.16 (Y), tilted 10 deg: low edge at +X
X0, X1, Y0, Y1 = -0.72, 0.72, -0.58, 0.58
zlow, slope = 0.84, math.tan(math.radians(10))
zf = lambda x: zlow + (X1 - x) * slope
T = 0.05
# fascia faces (+X and +Y)
out.append(poly([(X1, Y0, zf(X1) - T), (X1, Y1, zf(X1) - T), (X1, Y1, zf(X1)), (X1, Y0, zf(X1))], INK))
out.append(poly([(X0, Y1, zf(X0) - T), (X1, Y1, zf(X1) - T), (X1, Y1, zf(X1)), (X0, Y1, zf(X0))], "#183F3D"))
# marigold edge stripe along the fascia bottom
out.append(poly([(X0, Y1, zf(X0) - T), (X1, Y1, zf(X1) - T), (X1, Y1, zf(X1) - T + 0.012), (X0, Y1, zf(X0) - T + 0.012)], MARIGOLD))
out.append(poly([(X1, Y0, zf(X1) - T), (X1, Y1, zf(X1) - T), (X1, Y1, zf(X1) - T + 0.012), (X1, Y0, zf(X1) - T + 0.012)], MARIGOLD))
# roof top frame
out.append(poly([(X0, Y0, zf(X0)), (X1, Y0, zf(X1)), (X1, Y1, zf(X1)), (X0, Y1, zf(X0))], "#1F4A47"))
# two panels with cells
for (px0, px1) in ((-0.67, -0.005), (0.005, 0.67)):
    py0, py1 = -0.505, 0.505
    out.append(poly([(px0, py0, zf(px0) + 0.002), (px1, py0, zf(px1) + 0.002), (px1, py1, zf(px1) + 0.002), (px0, py1, zf(px0) + 0.002)], CELL))
    for i in range(1, 6):
        x = px0 + (px1 - px0) * i / 6
        a, b = P(x, py0, zf(x) + 0.003), P(x, py1, zf(x) + 0.003)
        out.append(f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="{CELLLINE}" stroke-width="1"/>')
    for j in range(1, 9):
        y = py0 + (py1 - py0) * j / 9
        a, b = P(px0, y, zf(px0) + 0.003), P(px1, y, zf(px1) + 0.003)
        out.append(f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="{CELLLINE}" stroke-width="1"/>')
# sheen on the panels
sh = [P(-0.6, -0.45, zf(-0.6) + 0.004), P(-0.2, -0.45, zf(-0.2) + 0.004), P(-0.45, 0.45, zf(-0.45) + 0.004), P(-0.6, 0.45, zf(-0.6) + 0.004)]
out.append(poly2(sh, "#FFFFFF") .replace('/>', ' opacity="0.06"/>'))
# amber marker light on the high corner, near side
lx, ly = X0 + 0.06, Y1 - 0.06
out += boxpoly(lx - 0.012, lx + 0.012, ly - 0.012, ly + 0.012, zf(lx), zf(lx) + 0.07, ALU, ALU2, "#939D9A")
c = P(lx, ly, zf(lx) + 0.1)
out.append(f'<circle cx="{c[0]:.1f}" cy="{c[1]:.1f}" r="22" fill="{MARIGOLD}" opacity="0.18"/>')
out.append(f'<circle cx="{c[0]:.1f}" cy="{c[1]:.1f}" r="9" fill="#F4B54F" stroke="#C9821F" stroke-width="1.5"/>')
body = "\n".join(out)
svg = f'<svg viewBox="0 0 1120 820" width="100%" role="img" aria-label="WaterHazard Dock v1 on the water beside a jetty" xmlns="http://www.w3.org/2000/svg">{body}</svg>'
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "hero.svg"), "w").write(svg)
print(len(svg))
