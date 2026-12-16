"""WaterHazard ideation: can a skimmer run with no electricity, and can a
pumped "conveyor sock" carry trash to a big store moored offshore?

Design estimates for comparing ideas, not a frozen design. Every number
below is a guess or a textbook rule until a tank or site test confirms it.
Physics shared with design v1 (pump curve, weir) comes from calcs.py.

Run:  python engineering/options.py          (prints the summary)
      python engineering/options.py --json   (machine-readable)
"""

import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import calcs  # noqa: E402

RHO, G, RHO_AIR = calcs.RHO, calcs.G, calcs.RHO_AIR

# ---------------------------------------------------------------- shared assumptions
DRIFT_FRACTION = 0.03        # wind-driven surface drift is about 3% of the wind speed
SUN_WH_PER_W = calcs.energy()["pv_wh"] / 200     # daily Wh per W of panel (Hyderabad average)
SKIM_HOURS = 11

# ---------------------------------------------------------------- 1. unpowered energy sources
ROTOR_AREA = 0.5             # m2 swept, a Savonius rotor that fits under the roof
ROTOR_CP = 0.15              # Savonius power coefficient, typical
WAVE_EFF = 0.20              # share of wave energy a bobbing float pump captures
WAVE_WIDTH = 1.6             # m of wave crest the unit intercepts


def wind_rotor_w(v):
    """Shaft power from a small Savonius wind rotor."""
    return 0.5 * RHO_AIR * ROTOR_AREA * v ** 3 * ROTOR_CP


def wave_pump_w(height, period):
    """Deep-water wave power per metre of crest x width x capture share."""
    flux = RHO * G ** 2 * height ** 2 * period / (64 * math.pi)
    return flux * WAVE_WIDTH * WAVE_EFF


def a_hydraulic_w():
    """Water power design A's pump actually delivers at 80% (rho g Q H)."""
    op = calcs.operating_point(0.8, calcs.D0_TARGET)
    return RHO * G * op["flow_m3h"] / 3600 * op["head_m"]


# ---------------------------------------------------------------- 2. outfall sock trap (unpowered, E)
OUTFALL_MOUTH_W, OUTFALL_MOUTH_H = 1.2, 0.4     # net mouth just past a drain outlet, m
OUTFALL_SPEED = 0.3                              # dry-weather surface speed, m/s (guess)
OUTFALL_STORM_SPEED = 1.5                        # monsoon outflow, m/s (guess)
NET_CD = 1.3                                     # drag coefficient of a part-blinded net bag


def outfall_trap():
    area = OUTFALL_MOUTH_W * OUTFALL_MOUTH_H
    flow = area * OUTFALL_SPEED
    load = 0.5 * RHO * NET_CD * area * OUTFALL_SPEED ** 2
    storm = 0.5 * RHO * NET_CD * area * OUTFALL_STORM_SPEED ** 2
    return dict(mouth_m2=area, flow_l_s=flow * 1000, swept_m2_day=OUTFALL_MOUTH_W * OUTFALL_SPEED * 86400,
                net_load_n=load, storm_load_n=storm)


# ---------------------------------------------------------------- 3. conveyor sock to an offshore store (F)
TUBE_D = 0.150               # m: must pass a 2 L bottle or a coconut sideways
TRANSPORT_V = 0.40           # m/s: keeps floating trash moving without jams (guess)
TUBE_L = 20.0                # m from the unit to the moored store
TUBE_F = 0.025               # friction factor, corrugated hose
K_FITTINGS = 2.5             # entry, two gentle bends, exit into the store
STORE_MESH_LOSS = 0.03       # m across the store's net
EDUCTOR_EFF = 0.25           # jet pump: clean-water jet pushes trash without an impeller
PUMP_EFF = 0.45              # brushless pump hydraulic efficiency
STORE_M3 = 1.5               # moored net pen


def conveyor(duty=1.0, flush=False):
    """duty: share of skim hours the conveyor runs. flush=True keeps A's own
    pump skimming into its basket and runs the conveyor only to empty it."""
    area = math.pi / 4 * TUBE_D ** 2
    q = area * TRANSPORT_V
    head = (TUBE_F * TUBE_L / TUBE_D + K_FITTINGS) * TRANSPORT_V ** 2 / (2 * G) + STORE_MESH_LOSS
    hydraulic = RHO * G * q * head
    electric = hydraulic / (EDUCTOR_EFF * PUMP_EFF) + calcs.P_OVERHEAD
    skim = calcs.weir_head(q)                     # through A's 1.57 m rim
    day_wh = electric * SKIM_HOURS * duty
    base = calcs.energy()["load_wh"]
    loads = base + day_wh if flush else base - calcs.energy()["loads"]["skimming"] + day_wh
    return dict(flow_m3h=q * 3600, head_m=head, hydraulic_w=hydraulic, electric_w=electric,
                skim_depth_mm=skim * 1000, duty=duty, loads_wh=loads,
                panels_100w=math.ceil(loads / (100 * SUN_WH_PER_W) * 1.25),
                store_vs_basket=STORE_M3 * 1000 / 40)


# ---------------------------------------------------------------- 4. long sock as the store (B stretched)
def sock_litres(length, mouth=(0.6, 0.3), tail=(0.25, 0.15)):
    a1, a2 = mouth[0] * mouth[1], tail[0] * tail[1]
    return length / 3 * (a1 + a2 + math.sqrt(a1 * a2)) * 1000


# ---------------------------------------------------------------- 5. swept drift trap (G = C + jet sweep + E tail)
# Option C's V-booms and cage, plus a small pump that draws water out of the
# cage (through its mesh) and returns it as two surface jets running along the
# booms toward the mouth. In a calm the jets make the "wind drift" that is
# missing; in wind or at an outfall the pump stays off and it is plain C or E.
JET_NOZZLES = 2
JET_Q_EACH = 1.5 / 3600       # m3/s per nozzle
JET_D = 0.022                 # nozzle bore, m
JET_K = 1.5                   # pipe, tee, bends to the nozzle (velocity heads)
JET_PIPE_HEAD = 0.10          # m, 3 m of 32 mm pipe along each boom
SMALL_PUMP_EFF = 0.25         # small DC fountain pump, wire to water
SMALL_PUMP_MIN_W = 10.0       # such pumps rarely draw less than this
CALM_HOURS = 6                # daylight hours a day with wind under ~1.5 m/s (guess; check the catch survey)
G_MOUTH_W, G_MOUTH_DEPTH = 0.50, 0.35
G_PANEL_W = 100               # C's single panel
ROUND_JET_K = 6.2             # centreline decay u = K u0 d / x for a round free jet (conservative near a boom)


def jet_sweep():
    area = math.pi / 4 * JET_D ** 2
    u0 = JET_Q_EACH / area
    q = JET_Q_EACH * JET_NOZZLES
    head = (1 + JET_K) * u0 ** 2 / (2 * G) + JET_PIPE_HEAD
    electric = max(RHO * G * q * head / SMALL_PUMP_EFF, SMALL_PUMP_MIN_W)
    speed = {x: ROUND_JET_K * u0 * JET_D / x for x in (1.0, 2.0, 3.0)}
    loads = electric * CALM_HOURS + 1.3 * 24 + 0.5 * 12 + 4
    pv = G_PANEL_W * SUN_WH_PER_W
    return dict(nozzle_speed_m_s=u0, flow_m3h=q * 3600, head_m=head, pump_w=electric,
                sweep_speed_m_s=speed, equivalent_wind_m_s={x: v / DRIFT_FRACTION for x, v in speed.items()},
                mouth_inflow_m_s=q / (G_MOUTH_W * G_MOUTH_DEPTH), loads_wh=loads, pv_wh=pv,
                energy_margin=pv / loads)


# ---------------------------------------------------------------- 6. scoring (copied to the comparison page)
# Fixed weights; scores 1-5 are judgement calls from the numbers above.
WEIGHTS = {"calm catch": 20, "wind/outfall catch": 10, "build cost": 15, "energy margin": 10,
           "crew time and reliability": 15, "wildlife safety": 10, "distance from Seabin": 10, "sponsor story": 10}
SCORES = {
    "A": [4, 3, 2, 3, 3, 3, 4, 4], "B": [4, 3, 2, 3, 4, 3, 5, 3], "C": [2, 5, 5, 5, 4, 4, 5, 3],
    "D": [2, 5, 2, 4, 2, 3, 5, 5], "E": [1, 5, 5, 5, 3, 3, 5, 2], "F": [4, 3, 1, 2, 3, 2, 4, 2],
    # G: calm catch 4 ONLY if the tank test shows the jets sweep trash along 3 m booms.
    "G": [4, 5, 4, 5, 4, 4, 5, 4],
}


def weighted(scores):
    return sum(w * s / 5 for w, s in zip(WEIGHTS.values(), scores))


# ---------------------------------------------------------------- rough costs (Rs, prototype, ESTIMATES, not quotes)
COSTS = {
    "E outfall sock trap, no electronics": {
        "3 m knotless HDPE net sock, 2-3 mm": 3000, "316L hoops and mouth frame": 5000,
        "two floats and short wing booms": 4000, "bank anchors or posts, lines": 5000,
        "breakaway link and tie-off tail": 1000},
    "E add-on: small solar data pod (as option C)": {"pod, 30 W panel, battery, sensors": 14000},
    "G swept drift trap": {
        "option C prototype (hardware/bom_c.py, PR 11)": 49000, "24 V brushless fountain pump, about 3 m3/h": 4000,
        "32 mm pipe along both booms, two 22 mm nozzles": 3000, "screened pump intake in the cage": 1000,
        "cup anemometer (runs jets only in a calm)": 2500, "clear polycarbonate viewing window on the cage": 3000},
    "F conveyor sock over design A": {
        "design A unit (bom_v1.py, unit group)": 87696, "eductor and jet pipework": 4000,
        "20 m of 150 mm suction hose and floats": 16000, "1.5 m3 moored net store": 15000,
        "moorings for the store": 5000, "jam sensor and reverse-flush valve": 6000},
}


def cost_totals():
    return {k: sum(v.values()) for k, v in COSTS.items()}


def summary():
    return dict(
        a_hydraulic_w=a_hydraulic_w(),
        a_electric_w=calcs.operating_point(0.8, calcs.D0_TARGET)["power_w"],
        wind_rotor_w={v: wind_rotor_w(v) for v in (2, 3, 5)},
        wave_pump_w={"boat wake 5 cm, 1.5 s": wave_pump_w(0.05, 1.5), "breeze chop 2 cm, 1 s": wave_pump_w(0.02, 1.0)},
        drift_m_s={v: v * DRIFT_FRACTION for v in (2, 3, 5)},
        outfall=outfall_trap(),
        conveyor_continuous=conveyor(1.0),
        conveyor_flush=conveyor(1 / 6, flush=True),
        sock_litres={l: sock_litres(l) for l in (1.5, 3.0)},
        costs=cost_totals(),
        jet_sweep=jet_sweep(),
        scores={k: weighted(v) for k, v in SCORES.items()},
        g_if_calm_sweep_fails=weighted([2] + SCORES["G"][1:]),
    )


if __name__ == "__main__":
    s = summary()
    if "--json" in sys.argv:
        print(json.dumps(s, indent=2, default=float))
        sys.exit(0)
    print("WaterHazard ideation, design estimates (not measured)")
    print(f"Design A's pump puts {s['a_hydraulic_w']:.1f} W into the water (draws {s['a_electric_w']:.0f} W)")
    for v, w in s["wind_rotor_w"].items():
        print(f"Wind {v} m/s: Savonius rotor {w:.1f} W; surface drift {s['drift_m_s'][v]:.2f} m/s already moves trash")
    for k, w in s["wave_pump_w"].items():
        print(f"Wave pump, {k}: {w:.2f} W")
    o = s["outfall"]
    print(f"Outfall sock trap: {o['flow_l_s']:.0f} L/s through a {o['mouth_m2']:.2f} m2 mouth, "
          f"{o['swept_m2_day']:.0f} m2 of surface a day, net load {o['net_load_n']:.0f} N (storm {o['storm_load_n']:.0f} N)")
    for k in ("conveyor_continuous", "conveyor_flush"):
        c = s[k]
        print(f"Conveyor sock, {'flush 10 min an hour' if c['duty'] < 1 else 'continuous'}: {c['flow_m3h']:.1f} m3/h, head {c['head_m']:.3f} m, "
              f"{c['hydraulic_w']:.1f} W in water, {c['electric_w']:.0f} W electric, skims {c['skim_depth_mm']:.1f} mm, "
              f"loads {c['loads_wh']:.0f} Wh/day, needs {c['panels_100w']} x 100 W panels, store = {c['store_vs_basket']:.0f} baskets")
    for k, v in s["costs"].items():
        print(f"Cost estimate, {k}: Rs {v:,}")
    j = s["jet_sweep"]
    print(f"G jet sweep: {j['flow_m3h']:.1f} m3/h, nozzles {j['nozzle_speed_m_s']:.2f} m/s, pump about {j['pump_w']:.0f} W; "
          f"surface speed " + ", ".join(f"{v * 100:.0f} cm/s at {x:.0f} m (like a {j['equivalent_wind_m_s'][x]:.1f} m/s breeze)"
                                        for x, v in j['sweep_speed_m_s'].items()))
    print(f"G mouth inflow {j['mouth_inflow_m_s'] * 100:.1f} cm/s; loads {j['loads_wh']:.0f} Wh/day vs {j['pv_wh']:.0f} Wh"
          f" from one panel ({j['energy_margin']:.1f}x)")
    print("Weighted scores:", {k: round(v) for k, v in s["scores"].items()},
          f"| G if the calm sweep fails: {s['g_if_calm_sweep_fails']:.0f}")
    print("Sock volume:", {k: round(v) for k, v in s["sock_litres"].items()}, "litres")
