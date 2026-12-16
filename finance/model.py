"""WaterHazard 18-month cash model (Jan 2027 - Jun 2028).

This mirrors the "18-month plan" tab of the WaterHazard financial plan sheet,
so you can check the sheet's numbers or try ideas in code.

Run:
    python finance/model.py            # print all three scenarios
    python finance/model.py --check    # fail if the base case drifts from the sheet

All amounts are Indian rupees. Founder salary and grants are left out on purpose.
"""

import math
import sys

MONTHS = [
    "Jan 2027", "Feb 2027", "Mar 2027", "Apr 2027", "May 2027", "Jun 2027",
    "Jul 2027", "Aug 2027", "Sep 2027", "Oct 2027", "Nov 2027", "Dec 2027",
    "Jan 2028", "Feb 2028", "Mar 2028", "Apr 2028", "May 2028", "Jun 2028",
]

# Prices and costs (same names as the sheet's Assumptions tab)
FEE = 150_000          # Adopt-a-WaterHazard, year one, per unit
UPFRONT = 0.5          # share of the fee paid at install; the rest at +6 months
SALE_PRICE = 125_000   # outright unit sale
MON_FEE = 2_500        # monthly monitoring fee for sold units
RENTAL = 25_000        # festival rental per unit per event
COST_V1 = 74_000       # unit build cost with bolt-ons, hand-made batch (design v1, first 12 months)
COST_V2 = 66_000       # unit build cost after the rotomould
INSTALL = 8_000        # per unit installed, including the jetty post kit
SERVICE = 2_600        # monthly emptying and upkeep per sponsored unit
MON_COST = 700         # monthly cost to monitor a sold unit
FEST_COST = 6_000      # cost per festival rental
PROTO = 105_000        # design v1 prototype all-in, spread over Jan-Mar 2027
MOULD = 150_000        # rotomould tooling, paid in Dec 2027

# Base-case volumes per month
NEW_SPONSORED = [0, 0, 0, 0, 0, 0, 0, 5, 0, 5, 0, 5, 0, 5, 0, 5, 0, 5]
UNITS_SOLD = [0, 0, 0, 0, 0, 1, 0, 0, 1, 1, 2, 2, 2, 2, 2, 2, 2, 3]
PILOT_BUILDS = [0, 0, 0, 1, 1, 1] + [0] * 12
RENTALS = [0] * 8 + [3] + [0] * 9  # three units for Ganesh festival, Sep 2027

SCENARIOS = {               # (sponsor scale, sale scale)
    "Conservative": (0.6, 0.5),
    "Base": (1.0, 1.0),
    "Stretch": (2.0, 2.0),
}


def sheet_round(x):
    """Round half away from zero, like the sheet's ROUND (Python's round() differs)."""
    return int(math.floor(x + 0.5))


def fixed_costs(i):
    """Cloud, compliance, travel, marketing, T-Works time and registration for month i."""
    cost = 10_000                 # cloud, travel, marketing every month
    if i >= 5:
        cost += 5_000             # compliance and insurance once units are in water
    if i < 6:
        cost += 5_000             # T-Works machine time during the build
    if i == 0:
        cost += 25_000            # company registration
    return cost


def run(sponsor_scale=1.0, sale_scale=1.0):
    rows, sponsored_hist = [], []
    sponsored_live = monitored = 0
    cash = lowest = 0
    lowest_month = MONTHS[0]
    for i, month in enumerate(MONTHS):
        new_sp = sheet_round(NEW_SPONSORED[i] * sponsor_scale)
        sold = sheet_round(UNITS_SOLD[i] * sale_scale)
        sponsored_hist.append(new_sp)

        cash_in = (
            new_sp * FEE * UPFRONT
            + (sponsored_hist[i - 6] * FEE * (1 - UPFRONT) if i >= 6 else 0)
            + sold * SALE_PRICE
            + monitored * MON_FEE
            + RENTALS[i] * RENTAL
        )
        sponsored_live += new_sp
        unit_cost = COST_V1 if i < 12 else COST_V2
        costs = (
            (new_sp + sold) * (unit_cost + INSTALL)
            + PILOT_BUILDS[i] * COST_V1
            + sponsored_live * SERVICE
            + monitored * MON_COST
            + RENTALS[i] * FEST_COST
            + (PROTO / 3 if i < 3 else 0)
            + (MOULD if i == 11 else 0)
            + fixed_costs(i)
        )
        monitored += sold
        net = cash_in - costs
        cash += net
        if cash < lowest:
            lowest, lowest_month = cash, month
        rows.append(dict(month=month, cash_in=cash_in, costs=costs, net=net, cash=cash,
                         sponsored_live=sponsored_live, monitored=monitored))
    return dict(
        rows=rows,
        cash_in=sum(r["cash_in"] for r in rows),
        costs=sum(r["costs"] for r in rows),
        lowest=lowest,
        lowest_month=lowest_month,
        sponsored=sponsored_live,
        sold=monitored,
    )


def lakh(x):
    return f"₹{x / 100_000:,.2f} lakh"


def main():
    for name, (sp, sa) in SCENARIOS.items():
        r = run(sp, sa)
        print(f"{name:13} in {lakh(r['cash_in'])}  costs {lakh(r['costs'])}  "
              f"net {lakh(r['cash_in'] - r['costs'])}  lowest {lakh(r['lowest'])} ({r['lowest_month']})  "
              f"units {r['sponsored']} sponsored / {r['sold']} sold")

    if "--check" in sys.argv:
        base = run()
        expected = dict(cash_in=6_162_500, costs=5_198_500, lowest=-527_600)
        for key, value in expected.items():
            got = round(base[key])
            assert got == value, f"base {key}: expected {value}, got {got}"
        print("check passed: base case matches the financial plan sheet")


if __name__ == "__main__":
    main()
