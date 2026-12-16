"""WaterHazard design v1 engineering calculations (Dock version).

Every number in the "Design v1" section of the product doc comes from here.
Run:  python engineering/calcs.py          (prints the summary)
      python engineering/calcs.py --json   (machine-readable, used by CI)

Units: metres, kilograms, seconds, watts. z is height above the outside
water surface with the pump off (negative = below the surface).
"""

import json
import math
import sys

RHO = 1000.0        # fresh water, kg/m3
G = 9.81
RHO_AIR = 1.225

# ---------------------------------------------------------------- geometry
PONTOON_D = 0.315          # PE100 pipe OD
PONTOON_L = 1.60           # each
PONTOON_Y = 0.55           # centreline offset from the middle
BARREL_OD = 0.500          # PE100 pipe, SDR 41
BARREL_WALL = 0.0122
BARREL_H = 0.70
BARREL_ID = BARREL_OD - 2 * BARREL_WALL
CREST_LENGTH = math.pi * BARREL_OD          # water spills over the outer edge
A_IN = math.pi / 4 * BARREL_ID ** 2         # free surface inside the barrel
BASKET_D, BASKET_DEPTH = 0.44, 0.26
CANOPY_X, CANOPY_Y = 1.34, 1.01             # two 100 W panels, 1010 x 670 mm
CANOPY_TILT_DEG = 10
D0_TARGET = 0.025                            # crest depth with the pump off

# ---------------------------------------------------------------- pump: Jebao DCP-8000
Q_MAX = 8.0 / 3600         # m3/s at zero head, full speed
H_MAX = 5.2                # m
P_MAX = 65.0               # W
P_OVERHEAD = 3.0           # controller and regulator losses, W
DISCHARGE_ID = 0.040
K_SYSTEM = 3.5             # entry, two bends, exit, bulkhead fitting
MESH_LOSS = 0.02           # m across a clean 1 mm bag

# ---------------------------------------------------------------- masses: (name, kg, z, submerged solid volume m3)
# Pontoons are handled separately as closed displacing bodies.
ITEMS = [
    ("pontoon shells, caps, foam, hatch", 30.7, None, 0.0),
    ("barrel, base and crest ring", 16.4, -0.37, 16.4 / 955),
    ("submerged arms (15 mm HDPE)", 3.6, -0.25, 3.6 / 955),
    ("pump (DCP-8000)", 2.5, -0.62, 0.0016),
    ("discharge pipe and fittings", 1.0, -0.60, 0.0008),
    ("catch basket, bag and retention cone", 3.5, -0.15, 0.0025),
    ("air diffuser and hose", 0.8, -1.00, 0.0005),
    ("ballast plates (steel)", 15.0, -0.72, 15.0 / 7850),
    ("cross-beams (aluminium)", 4.0, 0.22, 0.0),
    ("canopy posts (aluminium)", 4.3, 0.55, 0.0),
    ("canopy frame and fascia", 4.0, 0.92, 0.0),
    ("solar panels, 2 x 100 W", 15.0, 0.94, 0.0),
    ("pod box: MPPT, controller, air pump", 5.0, 0.60, 0.0),
    ("battery in pontoon bay", 3.5, -0.03, 0.0),
    ("navigation light", 0.4, 1.05, 0.0),
    ("dock sleeve and pads", 6.0, 0.15, 0.0),
    ("weed grilles", 2.0, -0.05, 0.0005),
    ("fasteners, boom fittings, plaque", 3.0, 0.25, 0.0),
]


def segment_area(r, depth):
    """Submerged area of a circle of radius r floating at the given depth."""
    depth = min(max(depth, 0.0), 2 * r)
    theta = 2 * math.acos((r - depth) / r)
    return r * r / 2 * (theta - math.sin(theta))


def segment_centroid_depth(r, depth):
    """Depth below the waterline of the centroid of the submerged segment."""
    n, a_sum, m_sum = 400, 0.0, 0.0
    for i in range(n):
        y = (i + 0.5) / n * depth             # depth below waterline
        h = 2 * r - (depth - y)               # height above the circle bottom
        w = 2 * math.sqrt(max(r * r - (h - r) ** 2, 0.0))
        a_sum += w
        m_sum += w * y
    return m_sum / a_sum


def solve_draft(volume_needed):
    """Pontoon draft that displaces the needed volume (two pontoons)."""
    r = PONTOON_D / 2
    lo, hi = 0.0, PONTOON_D
    for _ in range(60):
        mid = (lo + hi) / 2
        if 2 * PONTOON_L * segment_area(r, mid) < volume_needed:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def waterplane(draft):
    r = PONTOON_D / 2
    b = 2 * math.sqrt(max(draft * (PONTOON_D - draft), 0.0))
    area = 2 * PONTOON_L * b
    i_t = 2 * (PONTOON_L * b ** 3 / 12 + PONTOON_L * b * PONTOON_Y ** 2)
    i_l = 2 * (b * PONTOON_L ** 3 / 12)
    return b, area, i_t, i_l


def pump_flow(speed, head):
    """Pump curve model H = s^2 Hmax (1 - (Q / (s Qmax))^2)."""
    h_shut = speed ** 2 * H_MAX
    if head >= h_shut:
        return 0.0
    return speed * Q_MAX * math.sqrt(1 - head / h_shut)


def weir_head(q):
    """Sharp-crested weir: Q = Cd (2/3) sqrt(2g) L h^1.5, Cd = 0.62."""
    k = 0.62 * (2 / 3) * math.sqrt(2 * G) * CREST_LENGTH
    return (q / k) ** (2 / 3)


def operating_point(speed, d0, extra_kg=0.0):
    """Self-regulating equilibrium: pumping lowers the inside level by delta,
    the lost water lifts the whole unit, which raises the crest until the
    inflow over the crest equals the pump flow."""
    base_volume = total_mass() - submerged_solids()
    draft = solve_draft((base_volume + extra_kg) / RHO)
    _, a_wp, _, _ = waterplane(draft)
    k = A_IN / a_wp
    area = math.pi / 4 * DISCHARGE_ID ** 2
    delta, q = 0.05, pump_flow(speed, 0.1)
    for _ in range(300):
        head = delta + MESH_LOSS + K_SYSTEM * (q / area) ** 2 / (2 * G)
        q = 0.5 * q + 0.5 * pump_flow(speed, head)
        d_star = weir_head(q)
        delta = 0.7 * delta + 0.3 * (d0 + extra_kg / (RHO * a_wp) - d_star) / k
    return dict(flow_m3h=q * 3600, skim_depth_mm=d_star * 1000, delta_mm=delta * 1000,
                head_m=head, rise_mm=k * delta * 1000, feedback_k=k,
                power_w=P_MAX * speed ** 3 + P_OVERHEAD)


def total_mass():
    return sum(m for _, m, _, _ in ITEMS)


def submerged_solids():
    return sum(v for _, _, _, v in ITEMS) * RHO


def hydrostatics():
    mass = total_mass()
    solids_kg = submerged_solids()
    draft = solve_draft((mass - solids_kg) / RHO)
    b, a_wp, i_t, i_l = waterplane(draft)
    r = PONTOON_D / 2
    pont_vol = 2 * PONTOON_L * segment_area(r, draft)
    pont_cb = -segment_centroid_depth(r, draft)
    # centre of buoyancy
    moments = pont_vol * pont_cb + sum(v * z for _, _, z, v in ITEMS if v and z is not None)
    volume = pont_vol + solids_kg / RHO
    kb = moments / volume
    # centre of gravity (pontoon shells sit at their own centre)
    pontoon_z = PONTOON_D / 2 - draft
    kg = sum(m * (pontoon_z if z is None else z) for _, m, z, _ in ITEMS) / mass
    free_surface = math.pi * (BARREL_ID / 2) ** 4 / 4 / volume
    gm_t = kb + i_t / volume - kg - free_surface
    gm_l = kb + i_l / volume - kg - free_surface
    full_buoyancy = 2 * PONTOON_L * math.pi / 4 * PONTOON_D ** 2 * RHO + solids_kg
    return dict(mass_kg=mass, draft_mm=draft * 1000, freeboard_mm=(PONTOON_D - draft) * 1000,
                waterplane_m2=a_wp, mm_per_kg=1 / (RHO * a_wp) * 1000,
                reserve_buoyancy_kg=full_buoyancy - mass, kb_m=kb, kg_m=kg,
                gm_transverse_m=gm_t, gm_longitudinal_m=gm_l)


def wind(v, cf_uplift=0.9, cf_drag=1.2):
    """EN 1991-1-4 free monopitch canopy, 10 degree pitch, no blockage."""
    q = 0.5 * RHO_AIR * v * v
    area = CANOPY_X * CANOPY_Y
    uplift = q * cf_uplift * area
    side_area = 0.12 + 0.10 + 0.135          # posts, pod box, fascia
    hull_area = (PONTOON_D - 0.123) * PONTOON_L  # windward pontoon above water
    drag = uplift * math.sin(math.radians(CANOPY_TILT_DEG)) + q * cf_drag * side_area + q * 1.0 * hull_area
    clr = -0.30                               # barrel acts as a keel
    heel = (uplift * 0.2 * CANOPY_Y
            + uplift * math.sin(math.radians(CANOPY_TILT_DEG)) * (0.92 - clr)
            + q * cf_drag * side_area * (0.55 - clr)
            + q * hull_area * (0.10 - clr))
    weight = total_mass() * G
    net_weight = weight - uplift
    righting_max = max(net_weight, 0) * PONTOON_Y   # one pontoon lifting clear
    return dict(v=v, uplift_n=uplift, uplift_share=uplift / weight, drag_n=drag,
                heel_nm=heel, righting_max_nm=righting_max,
                free_floating_ok=righting_max > 1.3 * heel)


def post_check(v=35.0, free_length=1.2, side=0.075, wall=0.004, pad_spacing=0.40):
    w = wind(v)
    moment = w["drag_n"] * free_length + w["heel_nm"]
    inner = side - 2 * wall
    z = (side ** 4 - inner ** 4) / 12 / (side / 2)
    stress = moment / z / 1e6
    return dict(v=v, post="SHS 75 x 75 x 4 galvanised", moment_nm=moment,
                stress_mpa=stress, safety_factor=250 / stress,
                pad_couple_n=w["heel_nm"] / pad_spacing)


def energy(ghi=5.44, derate=0.75, skim_hours=11, skim_speed=0.80, aerate_hours=3):
    pv = 200 * ghi * derate
    loads = {
        "skimming": (P_MAX * skim_speed ** 3 + P_OVERHEAD) * skim_hours,
        "aeration (air pump 25 W)": 25 * aerate_hours,
        "electronics and 4G (1.3 W avg)": 1.3 * 24,
        "navigation light (0.5 W, 12 h)": 0.5 * 12,
        "charger and converter losses": 8.0,
    }
    total = sum(loads.values())
    battery_wh = 25.6 * 12
    night = loads["aeration (air pump 25 W)"] + 1.3 * 12 + 6 + 4
    return dict(ghi=ghi, pv_wh=pv, loads=loads, load_wh=total, surplus_wh=pv - total,
                battery_wh=battery_wh, night_wh=night, night_dod=night / battery_wh,
                survival_days=battery_wh * 0.9 / (1.3 * 24 + 4))


def summary():
    hs = hydrostatics()
    ops = {s: operating_point(s, D0_TARGET) for s in (0.65, 0.8, 1.0)}
    o = ops[0.8]
    window = (weir_head(o["flow_m3h"] / 3600) + o["feedback_k"] * 0.020,
              weir_head(o["flow_m3h"] / 3600) + o["feedback_k"] * 0.250)
    return dict(
        geometry=dict(crest_length_m=CREST_LENGTH, barrel_id_m=BARREL_ID, inner_area_m2=A_IN,
                      basket_litres=math.pi / 4 * BASKET_D ** 2 * BASKET_DEPTH * 1000,
                      canopy_m2=CANOPY_X * CANOPY_Y),
        hydrostatics=hs,
        operating=ops,
        trim_window_mm=[w * 1000 for w in window],
        skimmed_surface_m2_per_day=o["flow_m3h"] * 11 / (o["skim_depth_mm"] / 1000),
        wind={v: wind(v) for v in (20, 25, 30, 35)},
        post=post_check(),
        energy_avg=energy(),
        energy_monsoon=energy(ghi=4.0),
    )


if __name__ == "__main__":
    s = summary()
    if "--json" in sys.argv:
        print(json.dumps(s, indent=2, default=float))
        sys.exit(0)
    hs = s["hydrostatics"]
    print(f"Mass {hs['mass_kg']:.1f} kg | draft {hs['draft_mm']:.0f} mm | freeboard {hs['freeboard_mm']:.0f} mm"
          f" | {hs['mm_per_kg']:.2f} mm per kg | reserve {hs['reserve_buoyancy_kg']:.0f} kg")
    print(f"GM transverse {hs['gm_transverse_m']:.2f} m, longitudinal {hs['gm_longitudinal_m']:.2f} m"
          f" (KB {hs['kb_m']:.3f}, KG {hs['kg_m']:.3f})")
    for sp, op in s["operating"].items():
        print(f"Pump {sp:.0%}: {op['flow_m3h']:.1f} m3/h, skims top {op['skim_depth_mm']:.1f} mm,"
              f" inside level {op['delta_mm']:.0f} mm down, unit rises {op['rise_mm']:.0f} mm,"
              f" {op['power_w']:.0f} W, head {op['head_m']:.2f} m")
    print(f"Crest trim window (pump off): {s['trim_window_mm'][0]:.0f} to {s['trim_window_mm'][1]:.0f} mm; target 25 mm")
    print(f"Equivalent surface skimmed per day: {s['skimmed_surface_m2_per_day']:.0f} m2")
    for v, w in s["wind"].items():
        print(f"Wind {v} m/s: uplift {w['uplift_n']:.0f} N ({w['uplift_share']:.0%} of weight),"
              f" heel {w['heel_nm']:.0f} N m vs righting {w['righting_max_nm']:.0f} N m,"
              f" free-floating {'OK' if w['free_floating_ok'] else 'NOT OK'}")
    p = s["post"]
    print(f"Post at {p['v']} m/s: {p['moment_nm']:.0f} N m, {p['stress_mpa']:.0f} MPa, SF {p['safety_factor']:.1f}, pad couple {p['pad_couple_n']:.0f} N")
    for k in ("energy_avg", "energy_monsoon"):
        e = s[k]
        print(f"{k}: PV {e['pv_wh']:.0f} Wh, loads {e['load_wh']:.0f} Wh, surplus {e['surplus_wh']:.0f} Wh,"
              f" night {e['night_wh']:.0f} Wh = {e['night_dod']:.0%} of battery, survival {e['survival_days']:.1f} days")
    print("Loads:", {k: round(v) for k, v in s["energy_avg"]["loads"].items()})
    print("Geometry:", {k: round(v, 3) for k, v in s["geometry"].items()})
