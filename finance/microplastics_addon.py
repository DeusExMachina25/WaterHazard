"""Microplastic sampling add-on ("MicroWatch"): a what-if, NOT in the base case.

Every price here is a PROPOSAL for the founder to decide. Nothing in
finance/model.py changes, and `python finance/model.py --check` still passes.
Costs are estimates (see docs/research/microplastics/ for sources).

The idea: a sponsored or sold WaterHazard unit gets a side-stream sampler
(engineering/microplastics.py). Each quarter the service crew takes one 24-hour
composite on their normal visit, a partner lab counts and identifies the
particles, and the sponsor gets a "lake microplastics" page in their report.

Run:
    python finance/microplastics_addon.py
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import model  # noqa: E402

# Costs (estimates)
SAMPLER_KIT = 8_000          # valve, flow meter, 316L 0.3 mm sieve cup, tubing, fitting time
FIELD_PER_SAMPLE = 1_000     # glass jars, labels, cold box, courier, 30 extra minutes on a visit
LAB_PER_SAMPLE = 4_000       # partner lab: stereo-microscope count + FTIR on a subsample (est.)
#   Sourced range: ₹500 (IndiaMART listing, quality unverified) to ~₹45,000
#   (EU lab, €390 + €97 fee, 10 um limit). ₹4,000 assumes an Indian academic partner.

# Prices (PROPOSED - founder has not decided)
ADDON_PER_YEAR = 60_000      # per site, 4 quarterly composites + report page + open data
RESEARCH_SAMPLE = 15_000     # raw composite sold to a research group that does its own lab work

# Volumes (assumptions)
SAMPLES_PER_YEAR = 4         # pre-monsoon, monsoon, post-monsoon, winter
ATTACH_RATE = 0.30           # share of sponsored units whose sponsor adds it
RESEARCH_SAMPLES_18M = 12    # e.g. one university project buying a year of monthly samples


def per_site_year():
    cost = SAMPLES_PER_YEAR * (FIELD_PER_SAMPLE + LAB_PER_SAMPLE)
    return dict(revenue=ADDON_PER_YEAR, running_cost=cost, kit=SAMPLER_KIT,
                year_one_margin=ADDON_PER_YEAR - cost - SAMPLER_KIT,
                later_margin=ADDON_PER_YEAR - cost)


def eighteen_months():
    """Add-on cash over the model's 18 months, on base-case sponsored units."""
    active = 0
    site_months = 0
    kits = 0
    for new in model.NEW_SPONSORED:
        added = round(new * ATTACH_RATE)
        kits += added
        active += added
        site_months += active
    revenue = site_months * ADDON_PER_YEAR / 12
    cost = site_months * SAMPLES_PER_YEAR / 12 * (FIELD_PER_SAMPLE + LAB_PER_SAMPLE)
    research = RESEARCH_SAMPLES_18M * (RESEARCH_SAMPLE - FIELD_PER_SAMPLE)
    net = revenue - cost - kits * SAMPLER_KIT + research
    return dict(sites=kits, site_months=site_months, revenue=revenue + RESEARCH_SAMPLES_18M * RESEARCH_SAMPLE,
                net=net)


def main():
    p = per_site_year()
    e = eighteen_months()
    print("PROPOSED add-on, not in the base case. Estimates only.")
    print(f"Per site: ₹{p['revenue']:,}/yr, running cost ₹{p['running_cost']:,}, kit ₹{p['kit']:,} -> "
          f"year-one margin ₹{p['year_one_margin']:,}, later ₹{p['later_margin']:,}")
    print(f"18 months on base-case units: {e['sites']} sites, {e['site_months']} site-months, "
          f"revenue ₹{e['revenue']:,.0f}, net ₹{e['net']:,.0f} (≈US${e['net'] / 93:,.0f})")


if __name__ == "__main__":
    main()
