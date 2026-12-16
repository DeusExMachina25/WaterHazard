"""Can WaterHazard catch or measure microplastics? Design estimates only.

Microplastics are plastic pieces smaller than 5 mm. This script puts the
physics behind the microplastics research page (docs/research/microplastics/)
into numbers, using the frozen design v1 (option A) pump model in calcs.py.

Nothing here is measured. Every input below is an estimate or a literature
range, and the outputs are only as good as those inputs. The bench and tank
tests, and real lake samples, must replace them.

Run:
    python engineering/microplastics.py          # print the summary
    python engineering/microplastics.py --json   # same, for machines
"""

import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import calcs  # noqa: E402

# ---------------------------------------------------------------- inputs (estimates)
SKIM_SPEED = 0.80          # pump speed in normal Skim mode (calcs.energy default)
SKIM_HOURS = 11            # hours a day the pump runs (calcs.energy default)

# Floating microplastics (0.3-5 mm) in the thin layer the rim skims, particles per m3.
# Wide on purpose: Indian lake studies report 5-120 particles per LITRE, but they count
# everything down to ~1 micrometre in grab bottles. Net studies (0.3 mm mesh) usually
# find 0.1-10 per m3 in the top 15 cm; the rim skims the top ~7 mm, where buoyant PE/PP
# concentrate, so the skimmed layer can be richer. Low / mid / high:
CONC_PER_M3 = {"low": 1.0, "mid": 10.0, "high": 100.0}

SHARE_OVER_1MM = 0.30      # share of 0.3-5 mm particles (by count) that a 1 mm bag can hold
BAG_EFFICIENCY = 0.80      # share of those the 1 mm bag actually keeps
MG_PER_PARTICLE = 1.0      # mean mass of a 1-5 mm fragment (1 mm3 of PE is ~0.9 mg)

# Fine-mesh (0.3 mm) filtering of the whole pump flow
TSS_G_PER_M3 = 30.0        # suspended solids in a eutrophic Hyderabad lake (estimate)
SHARE_TSS_OVER_03MM = 0.10 # algae flocs, duckweed bits, detritus a 0.3 mm mesh would hold
FINE_FILTER_HEAD_M = 1.5   # extra head across a 0.3 mm screen as it loads (estimate)
WIRE_TO_WATER = 0.25       # small brushless pump efficiency at these heads (estimate)

# Side-stream sampler (the measurement idea): a valve bleeds a little of the pump
# outlet through a 0.3 mm stainless sieve cup, with a flow meter.
SAMPLER_FLOW_M3H = 0.20    # ~3% of pump flow, enough velocity, little fouling
SAMPLER_HOURS = 24         # one composite = 24 pumping hours (about 2 days)
SAMPLER_MESH_MM = 0.30     # matches the 0.3 mm (333 um) nets used in surface surveys

# Reference: a standard surface survey tow with a manta net (57 x 30 cm mouth, half
# immersed) at 1 m/s for 15 minutes.
MANTA_MOUTH_M2 = 0.57 * 0.15
MANTA_SPEED_MS = 1.0
MANTA_MINUTES = 15


def removal(conc):
    """Particles and grams of floating microplastic the 1 mm bag keeps."""
    o = calcs.operating_point(SKIM_SPEED, calcs.D0_TARGET)
    m3_day = o["flow_m3h"] * SKIM_HOURS
    particles_day = m3_day * conc * SHARE_OVER_1MM * BAG_EFFICIENCY
    return dict(m3_per_day=m3_day, particles_per_day=particles_day,
                grams_per_year=particles_day * MG_PER_PARTICLE * 365 / 1000)


def fine_filter():
    """What filtering the whole flow through 0.3 mm would cost in fouling and power."""
    o = calcs.operating_point(SKIM_SPEED, calcs.D0_TARGET)
    q = o["flow_m3h"] / 3600
    gunk_g_day = o["flow_m3h"] * SKIM_HOURS * TSS_G_PER_M3 * SHARE_TSS_OVER_03MM
    extra_hyd_w = calcs.RHO * calcs.G * q * FINE_FILTER_HEAD_M
    extra_elec_w = extra_hyd_w / WIRE_TO_WATER
    extra_wh_day = extra_elec_w * SKIM_HOURS
    e = calcs.energy()
    return dict(solids_g_per_day=gunk_g_day, extra_hydraulic_w=extra_hyd_w,
                extra_electrical_w=extra_elec_w, extra_wh_per_day=extra_wh_day,
                pv_surplus_wh=e["surplus_wh"],
                fits_solar=extra_wh_day < e["surplus_wh"])


def sampler():
    """One side-stream composite sample compared with a standard manta tow."""
    vol = SAMPLER_FLOW_M3H * SAMPLER_HOURS
    manta = MANTA_MOUTH_M2 * MANTA_SPEED_MS * MANTA_MINUTES * 60
    solids = vol * TSS_G_PER_M3 * SHARE_TSS_OVER_03MM
    counts = {k: vol * c for k, c in CONC_PER_M3.items()}
    return dict(volume_m3=vol, manta_tow_m3=manta, share_of_manta=vol / manta,
                solids_g=solids, expected_particles=counts, mesh_mm=SAMPLER_MESH_MM)


def summary():
    return dict(removal={k: removal(c) for k, c in CONC_PER_M3.items()},
                fine_filter=fine_filter(), sampler=sampler())


def main():
    s = summary()
    if "--json" in sys.argv:
        print(json.dumps(s, indent=2))
        return
    print("Design estimates only - not measured.")
    for k, r in s["removal"].items():
        print(f"Removal ({k}, {CONC_PER_M3[k]:g}/m3): {r['m3_per_day']:.0f} m3/day skimmed, "
              f"{r['particles_per_day']:.0f} particles/day kept by the 1 mm bag, "
              f"{r['grams_per_year']:.0f} g a year")
    f = s["fine_filter"]
    print(f"Whole flow through 0.3 mm: {f['solids_g_per_day']:.0f} g/day of algae and detritus "
          f"on the screen, +{f['extra_electrical_w']:.0f} W, +{f['extra_wh_per_day']:.0f} Wh/day "
          f"vs {f['pv_surplus_wh']:.0f} Wh solar surplus -> "
          f"{'fits' if f['fits_solar'] else 'does NOT fit'}")
    m = s["sampler"]
    print(f"Sampler: {m['volume_m3']:.1f} m3 per composite ({m['share_of_manta']:.0%} of a "
          f"{m['manta_tow_m3']:.0f} m3 manta tow), {m['solids_g']:.0f} g solids on the sieve, "
          f"expect {m['expected_particles']['low']:.0f}-{m['expected_particles']['high']:.0f} particles")


if __name__ == "__main__":
    main()
