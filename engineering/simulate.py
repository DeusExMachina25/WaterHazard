"""WaterHazard design simulator: daily catch and energy for structural options A-D.

A design-estimate tool, not CFD. It steps a day in 5-minute slices and asks, for
each slice: how much sun reaches the panels, which mode the controller picks,
how much water the pump moves (with the bag slowly blinding), how much floating
trash drifts to the mouth, and how much of each waste type gets in and stays.

Physics come from engineering/calcs.py (pump curve, weir, self-setting rim,
buoyancy, energy). Everything calcs.py does not model, such as how likely a
plastic bag is to slip under a boom, is a labelled ASSUMPTION in the tables
below. Change those numbers here first; the browser simulation in sim/ reads
them from sim/params.js, which this script writes.

Run:
  python engineering/simulate.py               one-day and sample-week summary
  python engineering/simulate.py --check       CI: agrees with calcs.py, files up to date
  python engineering/simulate.py --export      rewrite sim/params.js and sim/reference.json
  python engineering/simulate.py --json        machine-readable summary
"""

import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import calcs  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DT_S = 300                      # time step: 5 minutes
STEPS = 24 * 3600 // DT_S

# ------------------------------------------------------------------ controller (mirrors firmware/include/config.example.h)
SKIM_START_H, SKIM_END_H, SKIM_LATE_END_H = 7.0, 18.0, 19.0
AERATE_START_H, AERATE_END_H = 3.0, 6.0
LOW_BATTERY_SOC = 0.30          # LOW_BATTERY_V 25.9 V is about 30% charge
LATE_SKIM_SOC = 0.80            # LATE_SKIM_BATTERY_V 26.7 V is about 80% charge
RESUME_SOC = 0.90               # ASSUMPTION: charger reaches absorption at about 90%
STORM_WIND = 12.0               # ASSUMPTION: m/s at which tilt sway trips storm mode
BAG_FULL_MM = 180.0             # BAG_FULL_MM: inside level this far down = bag full
MAX_INSIDE_MM = (calcs.BARREL_H - 0.08) * 1000  # pump intake sits ~620 mm below rim
NIGHT = (18.0, 6.0)             # navigation light on (calcs.energy: 12 h)

# ------------------------------------------------------------------ site and drift (ASSUMPTIONS)
WIND_DRIFT = 0.03               # surface drift is about 3% of wind speed
EDDY_DRIFT = 0.01               # m/s random drift in dead calm (eddies, boats, birds)
PULL_RADIUS = 0.5               # m: a pumping rim draws trash in from about the last half metre
FETCH_M = 500.0                 # open water upwind, for wave height only
SERVICE_HOUR = 9.0              # crew visits at 09:00
CATCH_WEIGHT_SHARE = 0.3        # share of wet catch weight the float carries (rest is held by water)

SEASONS = {
    # GHI kWh/m2/day (annual 5.44 and monsoon 4.0 are calcs.energy values), sunrise, sunset
    "annual":       {"label": "Annual average", "ghi": 5.44, "rise": 6.2, "set": 18.2},
    "winter":       {"label": "Winter (Dec-Feb)", "ghi": 5.0, "rise": 6.6, "set": 17.9},
    "summer":       {"label": "Summer (Mar-May)", "ghi": 6.2, "rise": 5.8, "set": 18.8},
    "monsoon":      {"label": "Monsoon (Jun-Sep)", "ghi": 4.0, "rise": 5.9, "set": 18.8},
    "postmonsoon":  {"label": "Post-monsoon (Oct-Nov)", "ghi": 5.0, "rise": 6.1, "set": 17.9},
}
PV_DERATE = 0.75                # calcs.energy derate

# Waste types. mass = wet kg per item, vol = litres in the bag, draft = mm the item
# floats below the surface, blind = m2 of mesh it blinds. ALL ASSUMPTIONS until the
# catch survey (docs/outreach/catch-survey-protocol.md) gives real numbers.
WASTE = {
    "pet":      {"label": "PET bottles",          "mass": 0.025, "vol": 0.80, "draft": 25, "blind": 0.003, "colour": "#7fb7d6"},
    "film":     {"label": "Plastic bags and film", "mass": 0.012, "vol": 0.25, "draft": 2,  "blind": 0.060, "colour": "#e6e1d3"},
    "foam":     {"label": "Thermocol",             "mass": 0.010, "vol": 1.50, "draft": 6,  "blind": 0.010, "colour": "#ffffff"},
    "wrapper":  {"label": "Wrappers and sachets",  "mass": 0.004, "vol": 0.05, "draft": 1,  "blind": 0.012, "colour": "#d9534f"},
    "flowers":  {"label": "Flowers and puja waste", "mass": 0.060, "vol": 0.40, "draft": 15, "blind": 0.010, "colour": "#E9A23B"},
    "weed":     {"label": "Water hyacinth and weed", "mass": 0.400, "vol": 3.00, "draft": 60, "blind": 0.050, "colour": "#4f8a3c"},
    "oil":      {"label": "Oil sheen patches",     "mass": 0.000, "vol": 0.00, "draft": 0,  "blind": 0.020, "colour": "#8c6bb1"},
    "can":      {"label": "Cans and metal",        "mass": 0.020, "vol": 0.35, "draft": 40, "blind": 0.004, "colour": "#b8c2c4"},
    "paper":    {"label": "Paper and cardboard",   "mass": 0.030, "vol": 0.20, "draft": 3,  "blind": 0.040, "colour": "#c9a878"},
    "butt":     {"label": "Cigarette butts",       "mass": 0.0005, "vol": 0.002, "draft": 3, "blind": 0.0005, "colour": "#efe4c8"},
    "glass":    {"label": "Glass (sinks)",         "mass": 0.200, "vol": 0.30, "draft": 0,  "blind": 0.000, "colour": "#7fb39a",
                 "sinks": True},
}

# Real-world litter composition from TACO (Trash Annotations in Context, CC BY 4.0,
# doi 10.5281/zenodo.3587843): 3,599 object crops prepared in the WasteI project's
# WasteOS datasets. Measured shares: plastic 58.6%, metal 14.0%, cigarette 7.1%,
# cardboard 6.9%, paper 6.8%, glass 5.3%, other 1.3%. TACO is mostly land litter
# photographed outdoors, not floating lake waste, and gives counts, not density.
# ASSUMPTION: plastic splits 25% bottles, 40% bags and film, 35% wrappers.
TACO_COUNTS = {"plastic": 2110, "metal": 504, "cigarette": 255, "cardboard": 250, "paper": 244,
               "glass": 191, "other": 45}
_TACO_N = sum(TACO_COUNTS.values())
_tp = TACO_COUNTS["plastic"] / _TACO_N
TACO_SHARE = {"pet": _tp * .25, "film": _tp * .40, "wrapper": _tp * .35 + TACO_COUNTS["other"] / _TACO_N,
              "can": TACO_COUNTS["metal"] / _TACO_N, "butt": TACO_COUNTS["cigarette"] / _TACO_N,
              "paper": (TACO_COUNTS["cardboard"] + TACO_COUNTS["paper"]) / _TACO_N,
              "glass": TACO_COUNTS["glass"] / _TACO_N}

# Waste mixes: items per 100 m2 of water near the unit, and the share of each type.
MIXES = {
    "litter":  {"label": "Real litter mix (TACO data)", "density": 1.0, "share": TACO_SHARE,
                "source": "TACO, 3,599 litter items (CC BY 4.0), via the WasteI project"},
    "corner":  {"label": "Lake corner, typical", "density": 1.0,
                "share": {"pet": .15, "film": .25, "foam": .10, "wrapper": .30, "flowers": .08, "weed": .10, "oil": .02}},
    "outfall": {"label": "Drain outfall mouth", "density": 3.0,
                "share": {"pet": .20, "film": .35, "foam": .08, "wrapper": .25, "flowers": .02, "weed": .05, "oil": .05}},
    "ghat":    {"label": "Ghat after a festival", "density": 4.0,
                "share": {"pet": .08, "film": .12, "foam": .20, "wrapper": .10, "flowers": .45, "weed": .03, "oil": .02}},
    "weed":    {"label": "Weed season", "density": 2.0,
                "share": {"pet": .05, "film": .10, "foam": .05, "wrapper": .10, "flowers": .05, "weed": .63, "oil": .02}},
}

for _m in MIXES.values():
    for _k in WASTE:
        _m["share"].setdefault(_k, 0.0)

# Designs. Geometry and prices come from the structural options page (2026-12-16).
# p_entry = chance an item that reaches the mouth gets in and stays (ASSUMPTION).
DESIGNS = {
    "A": {"label": "Barrel weir", "note": "Frozen v1 Dock design",
          "kind": "weir", "panel_w": 200, "battery_wh": 25.6 * 12, "aeration": True,
          "crest_m": calcs.CREST_LENGTH, "a_in_m2": calcs.A_IN, "mass_kg": None,
          "mouth_m": 0.50, "boom_m": 3.0 * math.sin(math.radians(45)), "pull": True,
          "mesh_m2": 0.50, "capacity_l": 40, "cost_inr": 87696,
          "p_entry": {"pet": .95, "film": .80, "foam": .70, "wrapper": .90, "flowers": .75, "weed": .15, "oil": .50,
                      "can": .85, "paper": .80, "butt": .90, "glass": 0.0}},
    "B": {"label": "Long mesh sock", "note": "U-weir and a 1.5 m sock (estimate)",
          "kind": "weir", "panel_w": 200, "battery_wh": 25.6 * 12, "aeration": True,
          "crest_m": 1.60, "a_in_m2": 0.37, "mass_kg": 115.0,
          "mouth_m": 0.75, "boom_m": 3.0 * math.sin(math.radians(45)), "pull": True,
          "mesh_m2": 1.95, "capacity_l": 150, "cost_inr": 92500,
          "p_entry": {"pet": .95, "film": .85, "foam": .55, "wrapper": .90, "flowers": .80, "weed": .20, "oil": .50,
                      "can": .85, "paper": .85, "butt": .90, "glass": 0.0}},
    "C": {"label": "Passive drift trap", "note": "V-booms and a cage, no pump (estimate)",
          "kind": "passive", "panel_w": 30, "battery_wh": 12.8 * 12, "aeration": False,
          "mouth_m": 0.0, "boom_m": 3.0, "pull": False,
          "mesh_m2": 0.0, "capacity_l": 140, "cost_inr": 42500,
          "base_loads_wh": 2.0,
          "p_entry": {"pet": .90, "film": .55, "foam": .90, "wrapper": .60, "flowers": .85, "weed": .50, "oil": .05,
                      "can": .90, "paper": .60, "butt": .35, "glass": 0.0}},
    "D": {"label": "Lifting belt", "note": "Inclined belt into a dry hopper (estimate)",
          "kind": "belt", "panel_w": 200, "battery_wh": 25.6 * 12, "aeration": True,
          "mouth_m": 0.60, "boom_m": 1.5, "pull": False, "belt_w": 40.0, "belt_duty": 0.30,
          "mesh_m2": 0.0, "capacity_l": 80, "cost_inr": 100000,
          "p_entry": {"pet": .95, "film": .60, "foam": .95, "wrapper": .65, "flowers": .90, "weed": .80, "oil": .15,
                      "can": .90, "paper": .70, "butt": .30, "glass": 0.0}},
}

# Default conditions. wind_dir_deg: 0 = blowing straight into the mouth.
DEFAULTS = {"design": "A", "mix": "corner", "density": None, "wind": 2.5, "wind_dir_deg": 30,
            "current": 0.0, "season": "annual", "pump": 0.80, "aeration": True,
            "service_days": 2, "start_soc": 0.70, "late_skim": True, "days": 1}

# A sample week of weather for the comparison (ASSUMPTION): wind and sun relative to the
# chosen conditions. Day 4 is dead calm and cloudy, day 7 gusty.
WEEK = [
    {"wind": 1.0, "sun": 1.00}, {"wind": 0.6, "sun": 0.95}, {"wind": 1.3, "sun": 1.05},
    {"wind": 0.1, "sun": 0.70}, {"wind": 1.1, "sun": 1.00}, {"wind": 0.8, "sun": 1.00},
    {"wind": 1.6, "sun": 0.95},
]


# ------------------------------------------------------------------ physics helpers
def wind_profile(h):
    """Diurnal shape: calm night and morning, afternoon breeze. Mean over a day is 1."""
    raw = 0.45 + 1.1 * max(0.0, math.sin(math.pi * (h - 9.0) / 12.0))
    return raw / _WIND_MEAN


_WIND_MEAN = sum(0.45 + 1.1 * max(0.0, math.sin(math.pi * ((i + 0.5) / 288 * 24 - 9.0) / 12.0))
                 for i in range(288)) / 288


def irradiance(h, season, sun=1.0):
    """W/m2 on the panels: a half-sine between sunrise and sunset whose daily total is GHI."""
    s = SEASONS[season]
    length = s["set"] - s["rise"]
    if not s["rise"] < h < s["set"]:
        return 0.0
    peak = s["ghi"] * sun * 1000 * math.pi / (2 * length)
    return peak * math.sin(math.pi * (h - s["rise"]) / length)


def wave_height_m(wind):
    """Fetch-limited wave height (simplified SMB), for the animation and for storm mode."""
    return 0.0016 * wind * math.sqrt(FETCH_M / calcs.G)


def base_volume_kg(design):
    """Water the float must displace with the pump off, before any catch."""
    if design["mass_kg"] is None:
        return calcs.total_mass() - calcs.submerged_solids()
    return design["mass_kg"] - calcs.submerged_solids() * design["mass_kg"] / calcs.total_mass()


def operating_point(design, speed, mesh_loss=calcs.MESH_LOSS, extra_kg=0.0):
    """calcs.operating_point, generalised to any weir length, inside area, mass and a
    blinding bag. With design A, a clean bag and no catch it returns exactly calcs'."""
    draft = calcs.solve_draft((base_volume_kg(design) + extra_kg) / calcs.RHO)
    _, a_wp, _, _ = calcs.waterplane(draft)
    k = design["a_in_m2"] / a_wp
    kw = 0.62 * (2 / 3) * math.sqrt(2 * calcs.G) * design["crest_m"]
    area = math.pi / 4 * calcs.DISCHARGE_ID ** 2
    delta, q = 0.05, calcs.pump_flow(speed, 0.1)
    for _ in range(300):
        head = delta + mesh_loss + calcs.K_SYSTEM * (q / area) ** 2 / (2 * calcs.G)
        q = 0.5 * q + 0.5 * calcs.pump_flow(speed, head)
        d_star = (q / kw) ** (2 / 3)
        delta = 0.7 * delta + 0.3 * (calcs.D0_TARGET + extra_kg / (calcs.RHO * a_wp) - d_star) / k
    return dict(flow_m3h=q * 3600, skim_mm=d_star * 1000, delta_mm=delta * 1000,
                rise_mm=k * delta * 1000, draft_mm=draft * 1000, head_m=head,
                power_w=calcs.P_MAX * speed ** 3 + calcs.P_OVERHEAD)


def in_window(h, start, end):
    return start <= h < end if start < end else (h >= start or h < end)


# ------------------------------------------------------------------ the day loop
def new_state(cond):
    return {"soc": cond["start_soc"], "low": False, "bag_l": 0.0, "bag_kg": 0.0,
            "blind_m2": 0.0, "jam": 0.0, "day": 0}


def simulate(cond=None, timeline=False):
    """Run cond['days'] days. Returns per-day totals (and a 5-minute timeline if asked)."""
    c = dict(DEFAULTS)
    c.update(cond or {})
    d = DESIGNS[c["design"]]
    mix = MIXES[c["mix"]]
    density = (c["density"] if c["density"] is not None else mix["density"]) / 100.0   # items per m2
    theta = math.radians(c["wind_dir_deg"])
    align = max(0.0, math.cos(theta))
    state = new_state(c)
    days, tl = [], []
    op_cache = {}
    for day in range(c["days"]):
        wx = WEEK[day % len(WEEK)] if c["days"] > 1 else {"wind": 1.0, "sun": 1.0}
        t = {"pv_wh": 0.0, "load_wh": 0.0, "curtailed_wh": 0.0, "unmet_wh": 0.0,
             "pump_h": 0.0, "pumped_m3": 0.0, "skimmed_m2": 0.0, "arrived": 0.0,
             "caught": {k: 0.0 for k in WASTE}, "escaped": 0.0, "overflow": 0.0,
             "kg": 0.0, "visits": 0, "full_alert_h": None, "min_soc": state["soc"],
             "modes": {"skim": 0.0, "aerate": 0.0, "idle": 0.0, "hold": 0.0, "storm": 0.0}}
        for i in range(STEPS):
            h = (i + 0.5) * DT_S / 3600
            dt_h = DT_S / 3600
            # crew visit
            if i == int(SERVICE_HOUR * 3600 / DT_S):
                due = (day + 1) % max(1, c["service_days"]) == 0
                if due or t["full_alert_h"] is not None or state.get("alert"):
                    if state["bag_l"] > 0 or state["blind_m2"] > 0 or state["jam"] > 0:
                        t["visits"] += 1
                    state.update(bag_l=0.0, bag_kg=0.0, blind_m2=0.0, jam=0.0, alert=False)
            wind = c["wind"] * wx["wind"] * wind_profile(h)
            g = irradiance(h, c["season"], wx["sun"])
            pv_w = d["panel_w"] * PV_DERATE * g / 1000
            # controller
            if state["soc"] < LOW_BATTERY_SOC:
                state["low"] = True
            if state["low"] and state["soc"] >= RESUME_SOC:
                state["low"] = False
            skim_end = SKIM_LATE_END_H if (c["late_skim"] and state["soc"] >= LATE_SKIM_SOC) else SKIM_END_H
            if d["kind"] == "passive":
                mode = "idle"
            elif wind >= STORM_WIND:
                mode = "storm"
            elif state["low"]:
                mode = "hold"
            elif SKIM_START_H <= h < skim_end:
                mode = "skim"
            elif c["aeration"] and d["aeration"] and AERATE_START_H <= h < AERATE_END_H:
                mode = "aerate"
            else:
                mode = "idle"
            t["modes"][mode] += dt_h
            # loads
            load_w = 1.3 + (0.5 if in_window(h, *NIGHT) else 0.0)
            load_w += d.get("base_loads_wh", 8.0) / 24
            op = None
            if mode == "skim" and d["kind"] == "weir":
                blind = min(0.9, 0.5 * state["blind_m2"] / d["mesh_m2"])
                mesh_loss = calcs.MESH_LOSS / (1 - blind) ** 2
                key = (round(c["pump"], 3), round(mesh_loss, 4),
                       math.floor(state["bag_kg"] * CATCH_WEIGHT_SHARE * 2 + 0.5) / 2)
                if key not in op_cache:
                    op_cache[key] = operating_point(d, c["pump"], key[1], key[2])
                op = op_cache[key]
                load_w += op["power_w"]
                t["pump_h"] += dt_h
                t["pumped_m3"] += op["flow_m3h"] * dt_h
                t["skimmed_m2"] += op["flow_m3h"] * dt_h / (op["skim_mm"] / 1000)
                inside_mm = min(MAX_INSIDE_MM, op["delta_mm"] + (mesh_loss - calcs.MESH_LOSS) * 1000)
                if inside_mm >= BAG_FULL_MM:
                    state["alert"] = True
            elif mode == "skim" and d["kind"] == "belt":
                load_w += d["belt_w"] * d["belt_duty"]
                t["pump_h"] += dt_h
            if mode == "aerate":
                load_w += 25.0
            # battery
            net_wh = (pv_w - load_w) * dt_h
            t["pv_wh"] += pv_w * dt_h
            t["load_wh"] += load_w * dt_h
            soc = state["soc"] + net_wh / d["battery_wh"]
            if soc > 1:
                t["curtailed_wh"] += (soc - 1) * d["battery_wh"]
                soc = 1.0
            if soc < 0:
                t["unmet_wh"] += -soc * d["battery_wh"]
                soc = 0.0
            state["soc"] = soc
            t["min_soc"] = min(t["min_soc"], soc)
            if timeline and i % 3 == 0:
                tl.append({"day": day, "h": round(h, 3), "mode": mode, "soc": round(soc, 4),
                           "pv_w": round(pv_w, 1), "load_w": round(load_w, 1), "wind": round(wind, 2),
                           "bag": round(state["bag_l"] / d["capacity_l"], 4), "kg": round(t["kg"], 3),
                           "skim_mm": round(op["skim_mm"], 2) if op else None})
            # trash reaching the mouth: wind drift along the boom, current, and calm-water eddies
            active = (mode == "skim") if d["kind"] in ("weir", "belt") else True
            pull = 2 * PULL_RADIUS * math.sqrt(op["flow_m3h"] / 6.0) if (op and d["pull"]) else 0.0
            w_wind = d["mouth_m"] + pull + d["boom_m"] * align
            w_flow = d["mouth_m"] + pull + d["boom_m"]           # unit placed facing the outfall
            w_eddy = d["mouth_m"] + pull + d["boom_m"] / math.pi  # random direction
            flux = density * (WIND_DRIFT * wind * w_wind + c["current"] * w_flow + EDDY_DRIFT * w_eddy) * DT_S
            floating = flux * sum(mix["share"][k] for k, w in WASTE.items() if not w.get("sinks"))
            t["arrived"] += floating          # sinking items (glass) never reach a surface skimmer
            if not active or density == 0:
                t["escaped"] += floating
                continue
            for k, w in WASTE.items():
                if w.get("sinks"):
                    continue
                n_arr = flux * mix["share"][k]
                p = d["p_entry"][k] * (1 - state["jam"])
                if op:  # items floating deeper than the skim layer may hang on the rim (tank-test this)
                    p *= 0.6 + 0.4 * min(1.0, op["skim_mm"] / max(w["draft"], 1))
                n = n_arr * p
                room = d["capacity_l"] - state["bag_l"]
                if w["vol"] > 0 and n * w["vol"] > room:
                    fit = max(room, 0) / w["vol"]
                    t["overflow"] += n - fit
                    n = fit
                    state["alert"] = True
                    if t["full_alert_h"] is None:
                        t["full_alert_h"] = h
                t["escaped"] += n_arr - n
                t["caught"][k] += n
                t["kg"] += n * w["mass"]
                state["bag_l"] += n * w["vol"]
                state["bag_kg"] += n * w["mass"]
                if d["mesh_m2"]:
                    state["blind_m2"] += n * w["blind"]
                if d["kind"] == "passive" and k == "weed":
                    state["jam"] = min(0.6, state["jam"] + n * 0.01)     # weed jams the fingers
                if d["kind"] == "belt" and k == "film":
                    state["jam"] = min(0.5, state["jam"] + n * 0.002)    # film wraps the belt
        t["items"] = sum(t["caught"].values())
        t["end_soc"] = state["soc"]
        t["bag_fill"] = state["bag_l"] / d["capacity_l"]
        t["surplus_wh"] = t["pv_wh"] - t["load_wh"]
        days.append(t)
    out = {"conditions": c, "days": days}
    if timeline:
        out["timeline"] = tl
    return out


def totals(run):
    days = run["days"]
    keys = ("pv_wh", "load_wh", "kg", "items", "pump_h", "visits", "overflow", "escaped", "arrived", "unmet_wh")
    t = {k: sum(dd[k] for dd in days) for k in keys}
    t["days"] = len(days)
    t["kg_per_day"] = t["kg"] / len(days)
    t["capture_rate"] = t["items"] / t["arrived"] if t["arrived"] else 0.0
    return t


# ------------------------------------------------------------------ checks against calcs.py
def reference_conditions():
    """A day that matches calcs.energy(): 80% pump, 11 h skim, 3 h aeration, no storm,
    battery never limiting (late skim off), no trash."""
    return {"design": "A", "pump": 0.80, "aeration": True, "late_skim": False,
            "density": 0.0, "wind": 2.0, "season": "annual", "start_soc": 0.6, "days": 1}


def check():
    problems = []

    def near(name, got, want, tol):
        ok = abs(got - want) <= tol * max(abs(want), 1e-9)
        print(f"  {'ok ' if ok else 'BAD'} {name}: sim {got:.3f} vs calcs {want:.3f}")
        if not ok:
            problems.append(name)

    print("Simulation agrees with calcs.py:")
    for s in (0.65, 0.8, 1.0):
        a = operating_point(DESIGNS["A"], s)
        b = calcs.operating_point(s, calcs.D0_TARGET)
        near(f"flow at {s:.0%}", a["flow_m3h"], b["flow_m3h"], 1e-9)
        near(f"skim depth at {s:.0%}", a["skim_mm"], b["skim_depth_mm"], 1e-9)
        near(f"unit rise at {s:.0%}", a["rise_mm"], b["rise_mm"], 1e-9)
    for season, ghi in (("annual", 5.44), ("monsoon", 4.0)):
        r = simulate(dict(reference_conditions(), season=season))["days"][0]
        e = calcs.energy(ghi=ghi)
        near(f"PV per day ({season})", r["pv_wh"], e["pv_wh"], 0.002)
        near(f"loads per day ({season})", r["load_wh"], e["load_wh"], 0.002)
    r = simulate(reference_conditions())["days"][0]
    s = calcs.summary()
    near("surface skimmed per day", r["skimmed_m2"], s["skimmed_surface_m2_per_day"], 0.002)
    near("pump hours", r["pump_h"], 11.0, 1e-6)
    b = operating_point(DESIGNS["B"], 0.8)
    print(f"  info design B at 80%: skim {b['skim_mm']:.1f} mm, inside down {b['delta_mm']:.0f} mm")
    # Sanity: catch is never more than what arrived, and every design runs a week.
    for k in DESIGNS:
        t = totals(simulate({"design": k, "days": 7}))
        if t["items"] > t["arrived"] + 1e-6 or t["kg"] < 0:
            problems.append(f"design {k} mass balance")
    # The browser files must match this script.
    for path, data in exported().items():
        full = os.path.join(ROOT, path)
        current = open(full).read() if os.path.exists(full) else ""
        ok = current == data
        print(f"  {'ok ' if ok else 'BAD'} {path} is up to date")
        if not ok:
            problems.append(f"{path} out of date: run python engineering/simulate.py --export")
    if problems:
        print("FAILED:", "; ".join(problems))
        return 1
    print("All checks passed.")
    return 0


# ------------------------------------------------------------------ files for the browser simulation
def params():
    hs = calcs.hydrostatics()
    designs = {}
    for k, d in DESIGNS.items():
        dd = dict(d)
        if d["kind"] == "weir":
            dd["base_volume_kg"] = base_volume_kg(d)
        dd.pop("mass_kg", None)
        designs[k] = dd
    return {
        "_note": "Generated by engineering/simulate.py --export. Do not edit by hand.",
        "calcs": {k: getattr(calcs, k) for k in (
            "RHO", "G", "PONTOON_D", "PONTOON_L", "PONTOON_Y", "BARREL_OD", "BARREL_H", "Q_MAX", "H_MAX",
            "P_MAX", "P_OVERHEAD", "DISCHARGE_ID", "K_SYSTEM", "MESH_LOSS", "D0_TARGET", "CREST_LENGTH", "A_IN")},
        "hydrostatics": {k: hs[k] for k in ("mass_kg", "draft_mm", "freeboard_mm", "gm_transverse_m", "mm_per_kg")},
        "heel": [{"v": v, "deg": math.degrees(calcs.wind(v)["heel_nm"] / (hs["mass_kg"] * calcs.G * hs["gm_transverse_m"]))}
                 for v in (0, 5, 10, 15, 20)],
        "controller": {"SKIM_START_H": SKIM_START_H, "SKIM_END_H": SKIM_END_H, "SKIM_LATE_END_H": SKIM_LATE_END_H,
                       "AERATE_START_H": AERATE_START_H, "AERATE_END_H": AERATE_END_H,
                       "LOW_BATTERY_SOC": LOW_BATTERY_SOC, "LATE_SKIM_SOC": LATE_SKIM_SOC, "RESUME_SOC": RESUME_SOC,
                       "STORM_WIND": STORM_WIND, "BAG_FULL_MM": BAG_FULL_MM, "NIGHT": list(NIGHT)},
        "site": {"WIND_DRIFT": WIND_DRIFT, "EDDY_DRIFT": EDDY_DRIFT, "PULL_RADIUS": PULL_RADIUS, "FETCH_M": FETCH_M,
                 "SERVICE_HOUR": SERVICE_HOUR, "CATCH_WEIGHT_SHARE": CATCH_WEIGHT_SHARE, "PV_DERATE": PV_DERATE,
                 "DT_S": DT_S, "WIND_MEAN": _WIND_MEAN},
        "seasons": SEASONS, "waste": WASTE, "mixes": MIXES, "designs": designs,
        "defaults": DEFAULTS, "week": WEEK,
    }


def reference():
    """Scenarios the browser model must reproduce (checked by sim/test_model.mjs)."""
    cases = []
    for k in DESIGNS:
        for extra in ({}, {"mix": "outfall", "current": 0.05, "days": 7}, {"mix": "litter", "days": 2},
                      {"mix": "ghat", "season": "monsoon", "wind": 0.5, "days": 3}):
            cond = dict({"design": k}, **extra)
            run = simulate(cond)
            cases.append({"cond": cond, "days": [
                {"kg": dd["kg"], "items": dd["items"], "pv_wh": dd["pv_wh"], "load_wh": dd["load_wh"],
                 "end_soc": dd["end_soc"], "pump_h": dd["pump_h"], "visits": dd["visits"]} for dd in run["days"]]})
    return {"_note": "Generated by engineering/simulate.py --export.", "cases": cases}


def _dump(obj):
    return json.dumps(obj, indent=1, default=float) + "\n"


def exported():
    return {"sim/params.js": "window.WH_PARAMS = " + _dump(_round(params())),
            "sim/reference.json": _dump(_round(reference()))}


def _round(o):
    if isinstance(o, float):
        return float(f"{o:.6g}")
    if isinstance(o, dict):
        return {k: _round(v) for k, v in o.items()}
    if isinstance(o, list):
        return [_round(v) for v in o]
    return o


def summary():
    rows = {}
    for k, d in DESIGNS.items():
        day = simulate({"design": k})["days"][0]
        week = totals(simulate({"design": k, "days": 7}))
        rows[k] = {"label": d["label"], "kg_day": day["kg"], "items_day": day["items"],
                   "pv_wh": day["pv_wh"], "load_wh": day["load_wh"], "end_soc": day["end_soc"],
                   "week_kg": week["kg"], "week_visits": week["visits"],
                   "kg_per_lakh_week": week["kg"] / (d["cost_inr"] / 1e5)}
    return rows


if __name__ == "__main__":
    if "--check" in sys.argv:
        sys.exit(check())
    if "--export" in sys.argv:
        for path, data in exported().items():
            with open(os.path.join(ROOT, path), "w") as f:
                f.write(data)
            print("wrote", path)
        sys.exit(0)
    s = summary()
    if "--json" in sys.argv:
        print(json.dumps(s, indent=2, default=float))
        sys.exit(0)
    print("Default conditions: lake corner mix, 2.5 m/s mean wind 30 deg off the mouth, annual sun, pump 80%.")
    print("ESTIMATES ONLY: capture chances and waste mix are assumptions until the catch survey and tank tests.\n")
    print(f"{'':3}{'design':22}{'kg/day':>8}{'items':>8}{'PV Wh':>8}{'load Wh':>9}{'battery':>9}"
          f"{'kg/week':>9}{'visits':>8}{'kg/wk per lakh':>16}")
    for k, r in s.items():
        print(f"{k:3}{r['label']:22}{r['kg_day']:8.2f}{r['items_day']:8.0f}{r['pv_wh']:8.0f}{r['load_wh']:9.0f}"
              f"{r['end_soc']:9.0%}{r['week_kg']:9.1f}{r['week_visits']:8d}{r['kg_per_lakh_week']:16.1f}")
