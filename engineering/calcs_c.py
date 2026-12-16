"""WaterHazard option C ("Lite" drift trap) engineering estimates.

Option C has no pump. Two floating booms make a V that funnels wind- or
flow-driven trash into a small floating cage with one-way fingers at the
mouth. A solar pod on the cage reports fill level and water readings.

This is a first-build sizing check, not a frozen design. Every number is a
design estimate until the tank test.

Run:  python engineering/calcs_c.py          (prints the summary)
      python engineering/calcs_c.py --json   (machine-readable)
"""

import json
import math
import sys

RHO = 1000.0   # fresh water, kg/m3
G = 9.81

# ---------------------------------------------------------------- geometry
FLOAT_D = 0.200            # PE pipe OD, foam-filled, capped
FLOAT_L = 1.20             # each, two floats
FLOAT_SPACING = 0.80       # centre to centre
CAGE_W, CAGE_L, CAGE_DEPTH = 0.60, 1.00, 0.35   # catch volume between the floats
MOUTH_W = 0.50             # cage mouth where the booms meet
BOOM_L = 3.0               # each arm
BOOM_ANGLE_DEG = 30        # each arm off the centreline
BOOM_FLOAT_D = 0.110
BOOM_SKIRT = 0.150
PANEL_X, PANEL_Y = 1.01, 0.67   # one 100 W panel

# ---------------------------------------------------------------- masses: (name, kg, z above waterline)
ITEMS = [
    ("two 200 mm floats, caps, foam", 9.0, 0.00),
    ("HDPE cage, fingers, bag", 8.0, -0.15),
    ("aluminium frame and panel mount", 5.0, 0.40),
    ("solar panel 100 W", 7.5, 0.75),
    ("pod box: MPPT, ESP32, modem, sensors", 3.0, 0.55),
    ("battery 12.8 V 12 Ah LiFePO4", 1.6, 0.45),
    ("fasteners, light, plaque", 2.0, 0.50),
]
CATCH_WET_KG = 15.0        # full cage, wet trash and weed (guess)


def segment_area(r, draft):
    """Submerged area of a circle of radius r floating at depth draft."""
    d = min(max(draft, 0.0), 2 * r)
    theta = 2 * math.acos((r - d) / r)
    return 0.5 * r * r * (theta - math.sin(theta))


def draft_for(mass):
    """Bisect the draft at which two floats carry mass."""
    r = FLOAT_D / 2
    lo, hi = 0.0, FLOAT_D
    for _ in range(60):
        mid = (lo + hi) / 2
        if 2 * FLOAT_L * segment_area(r, mid) * RHO < mass:
            lo = mid
        else:
            hi = mid
    return lo


def summary():
    r = FLOAT_D / 2
    m_empty = sum(m for _, m, _ in ITEMS)
    m_full = m_empty + CATCH_WET_KG
    buoy_max = 2 * FLOAT_L * math.pi * r * r * RHO
    d_empty, d_full = draft_for(m_empty), draft_for(m_full)

    # roll stability: two floats, waterplane width b at the draft
    def gm(mass, draft):
        b = 2 * math.sqrt(max(r * r - (r - draft) ** 2, 1e-9))
        i_wp = 2 * (FLOAT_L * b ** 3 / 12 + FLOAT_L * b * (FLOAT_SPACING / 2) ** 2)
        vol = mass / RHO
        bm = i_wp / vol
        kb = -(r - draft) * 0.4 - (draft / 2) * 0.6     # rough centre of buoyancy below the waterline
        zg = sum(m * z for _, m, z in ITEMS) / m_empty
        if mass > m_empty:
            zg = (zg * m_empty + CATCH_WET_KG * -0.15) / mass
        return kb + bm - zg

    # mouth capture width: the V spans this much water across the wind
    span = 2 * BOOM_L * math.sin(math.radians(BOOM_ANGLE_DEG)) + MOUTH_W

    # wind load on the panel at 20 m/s, worst case: full panel area square to the gust, Cd 1.2
    wind = 0.5 * 1.225 * 20 ** 2 * 1.2 * PANEL_X * PANEL_Y
    # drift drag on a full cage plus booms in 0.3 m/s surface current (Cd 1.0 on skirt area)
    drag = 0.5 * RHO * 0.3 ** 2 * 1.0 * (2 * BOOM_L * BOOM_SKIRT * math.sin(math.radians(BOOM_ANGLE_DEG)) + CAGE_W * CAGE_DEPTH)

    return {
        "mass_empty_kg": round(m_empty, 1),
        "mass_full_kg": round(m_full, 1),
        "buoyancy_max_kg": round(buoy_max, 1),
        "reserve_full_pct": round(100 * (buoy_max - m_full) / buoy_max, 0),
        "draft_empty_mm": round(1000 * d_empty, 0),
        "draft_full_mm": round(1000 * d_full, 0),
        "gm_empty_m": round(gm(m_empty, d_empty), 2),
        "gm_full_m": round(gm(m_full, d_full), 2),
        "cage_volume_l": round(1000 * CAGE_W * CAGE_L * CAGE_DEPTH, 0),
        "capture_span_m": round(span, 2),
        "panel_wind_load_20ms_n": round(wind, 0),
        "mooring_load_estimate_n": round(wind + drag, 0),
    }


def main():
    s = summary()
    if "--json" in sys.argv:
        print(json.dumps(s, indent=2))
        return
    print("Option C drift trap, design estimates (not measured)")
    print(f"Mass {s['mass_empty_kg']} kg empty, {s['mass_full_kg']} kg full; floats carry up to {s['buoyancy_max_kg']} kg"
          f" ({s['reserve_full_pct']:.0f}% reserve when full)")
    print(f"Draft {s['draft_empty_mm']:.0f} mm empty, {s['draft_full_mm']:.0f} mm full (float diameter {FLOAT_D * 1000:.0f} mm)")
    print(f"Roll GM {s['gm_empty_m']} m empty, {s['gm_full_m']} m full (positive = stable)")
    print(f"Cage {s['cage_volume_l']:.0f} L; V-booms sweep a {s['capture_span_m']} m wide front")
    print(f"Wind on panel at 20 m/s about {s['panel_wind_load_20ms_n']:.0f} N; size each mooring for "
          f"{s['mooring_load_estimate_n']:.0f} N x 3 safety factor")


if __name__ == "__main__":
    main()
