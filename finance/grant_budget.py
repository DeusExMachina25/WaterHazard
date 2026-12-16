"""NIDHI-PRAYAS grant budget draft for WaterHazard (December 2026).

Hardware lines come straight from hardware/bom_v1.py and finance/model.py, so
the grant budget moves when the parts list or the model moves. Lines marked
"estimate (grant draft)" are new numbers that exist only for this application:
check them before the application goes in.

Run:
    python finance/grant_budget.py           # print the budget table
    python finance/grant_budget.py --check   # fail if the total exceeds the grant cap

Nothing here changes a price or an assumption in finance/model.py.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "hardware"))
sys.path.insert(0, HERE)

import bom_v1  # noqa: E402
import model   # noqa: E402

GRANT_CAP = 1_000_000      # NIDHI-PRAYAS: up to Rs 10 lakh per innovator
DO_PROBE = 17_700          # dissolved-oxygen probe, from the brief (estimate, not yet in bom_v1.py)


def budget():
    t = bom_v1.totals()
    proto_all_in = sum(v[0] for v in t.values())          # Rs 1,04,943
    lines = [
        # head, item, amount, source
        ("Equipment and materials", "Prototype v1: unit, jetty kit and bolt-ons (44-line BOM)",
         proto_all_in, "hardware/bom_v1.py"),
        ("Equipment and materials", "Dissolved-oxygen probe for the prototype",
         DO_PROBE, "brief (estimate)"),
        ("Equipment and materials", "Prototype v1.1: second hand-built unit with fixes from the 14-day pilot",
         model.COST_V1, "finance/model.py COST_V1"),
        ("Equipment and materials", "Install of v1.1 at a second site (post kit, labour)",
         model.INSTALL, "finance/model.py INSTALL"),
        ("Fabrication and tooling", "HDPE welding jig and crest-machining fixture (reused for batch builds)",
         30_000, "estimate (grant draft)"),
        ("Testing and validation", "T-Works machine time, Jan-Jun 2027 (6 x Rs 5,000)",
         6 * 5_000, "finance/model.py fixed_costs"),
        ("Testing and validation", "Accredited lab water samples to calibrate turbidity, TDS, pH and DO (about 12)",
         18_000, "estimate (grant draft)"),
        ("Testing and validation", "Manual catch survey at 3 candidate sites (kit and helpers)",
         12_000, "estimate (grant draft), see docs/outreach/catch-survey-protocol.md"),
        ("Manpower", "Part-time electronics and firmware engineer, 6 months",
         6 * 25_000, "estimate (grant draft)"),
        ("Manpower", "Field helper for pilot emptying and logging, 4 months",
         4 * 8_000, "estimate (grant draft)"),
        ("IP and compliance", "Professional freedom-to-operate search (Seabin family WO2018102869)",
         60_000, "estimate (grant draft)"),
        ("IP and compliance", "Trademark filing, 3 classes (startup fee) and attorney",
         25_000, "estimate (grant draft)"),
        ("IP and compliance", "Provisional patent on the self-setting floating rim, drafting and filing",
         45_000, "estimate (grant draft)"),
        ("Connectivity and cloud", "4G IoT SIMs for 2 units and cloud services, 12 months",
         24_000, "estimate (grant draft)"),
        ("Travel and logistics", "Local travel, transport of hull to sites and lake",
         25_000, "estimate (grant draft)"),
    ]
    subtotal = sum(a for _, _, a, _ in lines)
    contingency = int(round(subtotal * 0.10 / 1000.0)) * 1000
    lines.append(("Contingency", "10% of the above, rounded", contingency, "rule of thumb"))
    return lines


def main():
    lines = budget()
    total = sum(a for _, _, a, _ in lines)
    heads = {}
    for head, item, amount, src in lines:
        print(f"{head:24} Rs {amount:>9,}  {item}  [{src}]")
        heads[head] = heads.get(head, 0) + amount
    print("-" * 60)
    for head, amount in heads.items():
        print(f"{head:24} Rs {amount:>9,}  ({amount / total:.0%})")
    print(f"{'TOTAL':24} Rs {total:>9,}  (cap Rs {GRANT_CAP:,}, headroom Rs {GRANT_CAP - total:,})")
    if "--check" in sys.argv:
        assert total <= GRANT_CAP, f"grant budget Rs {total:,} is over the cap Rs {GRANT_CAP:,}"
        print("check passed: budget is within the NIDHI-PRAYAS cap")


if __name__ == "__main__":
    main()
