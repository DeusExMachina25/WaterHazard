"""WaterHazard 18-month cash model (Jan 2027 - Jun 2028).

Implements Decision D14 pricing (₹1.75 L sponsorship, ₹1.4 L sale) (+ GST), 60/40 commissioning payment terms,
realistic crew/warranty/insurance/commission reserves, and the Golf/Resort/Marina
export tier alongside the India CSR & outright-sale business.

Run:
    python finance/model.py               # print all four scenarios + GST stress note
    python finance/model.py --gst-stress  # print full GST-inclusive stress comparison
    python finance/model.py --check       # verify deterministic Base & Global invariants

All amounts are Indian rupees (unless labelled USD). Founder salary and grants
are left out on purpose.
"""

import math
import sys

MONTHS = [
    "Jan 2027", "Feb 2027", "Mar 2027", "Apr 2027", "May 2027", "Jun 2027",
    "Jul 2027", "Aug 2027", "Sep 2027", "Oct 2027", "Nov 2027", "Dec 2027",
    "Jan 2028", "Feb 2028", "Mar 2028", "Apr 2028", "May 2028", "Jun 2028",
]

# Currency & tax (all domestic prices quoted strictly "+ GST")
FX_INR_PER_USD = 88.0
GST_RATE = 0.18

# Domestic pricing & terms (D12/D14)
FEE = 175_000               # Flagship Adopt-a-WaterHazard, year one, per unit (+ GST); founder chose 2026-12-16
FOUNDING_FEE = 150_000      # Founding 5 pilot/anchor sites (+ GST)
FOUNDING_UNITS = 5
UPFRONT = 0.60              # 60% on PO / install, 40% on 30-day commissioning acceptance
BALANCE_LAG_MONTHS = 1
SALE_PRICE = 140_000        # outright India unit sale (+ GST); founder chose 2026-12-16
MON_FEE = 2_500             # monthly monitoring fee for India sold units (+ GST); unchanged, rise not approved
RENTAL = 25_000             # festival rental per unit per event (+ GST)

# Build, install, operations & risk reserves
COST_V1 = 74_000            # unit build cost with bolt-ons, hand-made batch (first 12 months)
COST_V2 = 66_000            # unit build cost after the rotomould
INSTALL = 8_000             # per India unit installed, including the jetty post kit
SERVICE = 3_800             # monthly emptying, probe wipe & upkeep per sponsored unit
MON_COST = 700              # monthly telemetry/support cost per monitored sold unit
FEST_COST = 6_000           # cost per festival rental
PROTO = 105_000             # design v1 prototype all-in, spread over Jan-Mar 2027
MOULD = 150_000             # rotomould tooling, paid in Dec 2027
WARRANTY_RESERVE_RATE = 0.08    # 8% of unit build cost reserved for pump/sensor swaps
INSURANCE_PER_UNIT_MO = 350     # public-liability & asset cover per live sponsored unit/mo
SALES_COMMISSION_RATE = 0.05    # 5% channel/partner commission on CSR & export revenue

# Golf / Resort / Marina Export Tier (UAE, SE Asia, Europe)
EXPORT_PRICE_USD = 6_500
EXPORT_PRICE_INR = round(EXPORT_PRICE_USD * FX_INR_PER_USD)   # Rs 5,72,000
EXPORT_COST_INR = 145_000   # upgraded anodized finish, crating, freight buffer & compliance
EXPORT_MON_USD = 65
EXPORT_MON_INR = round(EXPORT_MON_USD * FX_INR_PER_USD)       # Rs 5,720 / month

# Base volumes per month
NEW_SPONSORED = [0, 0, 0, 0, 0, 0, 0, 5, 0, 5, 0, 5, 0, 5, 0, 5, 0, 5]
UNITS_SOLD = [0, 0, 0, 0, 0, 1, 0, 0, 1, 1, 2, 2, 2, 2, 2, 2, 2, 3]
EXPORT_UNITS = [0] * 8 + [1, 1, 2, 2, 2, 3, 3, 3, 4, 4]      # 25 units in months 9-18
PILOT_BUILDS = [0, 0, 0, 1, 1, 1] + [0] * 12
RENTALS = [0] * 8 + [3] + [0] * 9                             # 3 units for Ganesh festival, Sep 2027

SCENARIOS = {               # (sponsor_scale, sale_scale, export_scale)
    "Conservative": (0.6, 0.5, 0.0),
    "Base (India D12)": (1.0, 1.0, 0.0),
    "Global / Premium": (1.0, 1.0, 1.0),  # adds the export tier: an unapproved assumption
    "Stretch": (2.0, 2.0, 0.0),           # India only, as before #12; export tier lives in Global / Premium
}


def sheet_round(x):
    """Round half away from zero, like the sheet's ROUND."""
    return int(math.floor(x + 0.5))


def fixed_costs(i):
    """Cloud, compliance, travel, marketing, T-Works time and registration for month i."""
    cost = 10_000                 # cloud, travel, marketing every month
    if i >= 5:
        cost += 5_000             # compliance and general ops once units are in water
    if i < 6:
        cost += 5_000             # T-Works machine time during the build
    if i == 0:
        cost += 25_000            # company registration
    return cost


def run(sponsor_scale=1.0, sale_scale=1.0, export_scale=0.0, gst_inclusive=False):
    rows = []
    cohort_fees = []
    sponsored_total = 0
    sponsored_live = monitored = export_live = 0
    cash = lowest = 0
    lowest_month = MONTHS[0]
    gst_divisor = (1.0 + GST_RATE) if gst_inclusive else 1.0

    for i, month in enumerate(MONTHS):
        new_sp = sheet_round(NEW_SPONSORED[i] * sponsor_scale)
        sold = sheet_round(UNITS_SOLD[i] * sale_scale)
        new_exp = sheet_round(EXPORT_UNITS[i] * export_scale)

        founding_here = max(0, min(new_sp, FOUNDING_UNITS - sponsored_total))
        flagship_here = new_sp - founding_here
        cohort_fee = founding_here * FOUNDING_FEE + flagship_here * FEE
        cohort_fees.append(cohort_fee)
        sponsored_total += new_sp

        sp_cash_in = (
            cohort_fee * UPFRONT
            + (cohort_fees[i - BALANCE_LAG_MONTHS] * (1 - UPFRONT) if i >= BALANCE_LAG_MONTHS else 0)
        )
        india_other_in = sold * SALE_PRICE + monitored * MON_FEE + RENTALS[i] * RENTAL
        exp_cash_in = new_exp * EXPORT_PRICE_INR + export_live * EXPORT_MON_INR

        domestic_in = (sp_cash_in + india_other_in) / gst_divisor
        cash_in = domestic_in + exp_cash_in

        sponsored_live += new_sp
        unit_cost = COST_V1 if i < 12 else COST_V2
        hardware_build_cost = (new_sp + sold) * unit_cost + new_exp * EXPORT_COST_INR
        warranty_reserve = hardware_build_cost * WARRANTY_RESERVE_RATE
        commission = ((sp_cash_in / gst_divisor) + exp_cash_in) * SALES_COMMISSION_RATE

        costs = (
            (new_sp + sold) * (unit_cost + INSTALL)
            + new_exp * EXPORT_COST_INR
            + PILOT_BUILDS[i] * COST_V1
            + sponsored_live * (SERVICE + INSURANCE_PER_UNIT_MO)
            + (monitored + export_live) * MON_COST
            + RENTALS[i] * FEST_COST
            + warranty_reserve
            + commission
            + (PROTO / 3 if i < 3 else 0)
            + (MOULD if i == 11 else 0)
            + fixed_costs(i)
        )

        monitored += sold
        export_live += new_exp
        net = cash_in - costs
        cash += net
        if cash < lowest:
            lowest, lowest_month = cash, month
        rows.append(dict(
            month=month, cash_in=cash_in, costs=costs, net=net, cash=cash,
            sponsored_live=sponsored_live, monitored=monitored, export_live=export_live,
        ))

    total_in = sum(r["cash_in"] for r in rows)
    total_costs = sum(r["costs"] for r in rows)
    return dict(
        rows=rows,
        cash_in=total_in,
        cash_in_usd=total_in / FX_INR_PER_USD,
        costs=total_costs,
        net=total_in - total_costs,
        lowest=lowest,
        lowest_month=lowest_month,
        sponsored=sponsored_live,
        sold=monitored,
        exported=export_live,
    )


def inr_fmt(x):
    if abs(x) >= 10_000_000:
        return f"₹{x / 10_000_000:,.2f} cr"
    return f"₹{x / 100_000:,.2f} L"


def print_summary(gst_inclusive=False):
    for name, scales in SCENARIOS.items():
        r = run(*scales, gst_inclusive=gst_inclusive)
        margin = (r["net"] / r["cash_in"] * 100) if r["cash_in"] else 0.0
        print(
            f"{name:18} in {inr_fmt(r['cash_in']):>10} (${r['cash_in_usd']:>7,.0f})  "
            f"costs {inr_fmt(r['costs']):>10}  net {inr_fmt(r['net']):>9} ({margin:4.1f}%)  "
            f"lowest {inr_fmt(r['lowest']):>9} ({r['lowest_month']})  "
            f"units {r['sponsored']}sp/{r['sold']}sl/{r['exported']}ex"
        )


def main():
    print(f"WaterHazard 18-month model (D12/D14, +18% GST excluded from revenue, FX ₹{FX_INR_PER_USD:.0f}/USD):")
    print_summary(gst_inclusive=False)

    stress = run(*SCENARIOS["Base (India D12)"], gst_inclusive=True)
    base = run(*SCENARIOS["Base (India D12)"], gst_inclusive=False)
    print(
        f"\nGST stress note: if India prices are quoted GST-inclusive instead of '+ GST', "
        f"Base (India D12) net drops from {inr_fmt(base['net'])} to {inr_fmt(stress['net'])}."
    )
    if "--gst-stress" in sys.argv:
        print("\nFull GST-inclusive stress scenarios (if 18% GST is absorbed):")
        print_summary(gst_inclusive=True)

    if "--check" in sys.argv:
        glob = run(*SCENARIOS["Global / Premium"])
        expected_base = dict(cash_in=7_862_500, costs=5_994_330, net=1_868_170, lowest=-454_170)
        expected_glob = dict(cash_in=22_642_980, costs=10_707_154, net=11_935_826, lowest=-454_170)
        for label, result, expected in (
            ("Base (India D12)", base, expected_base),
            ("Global / Premium", glob, expected_glob),
        ):
            for key, value in expected.items():
                got = round(result[key])
                assert got == value, f"{label} {key}: expected {value}, got {got}"
        assert base["lowest"] > -527_600, f"expected healthier cash trough than legacy -5.28L, got {base['lowest']}"
        assert glob["cash_in_usd"] >= 250_000, f"expected Global >= $250k, got ${glob['cash_in_usd']:,.0f}"
        assert stress["net"] < base["net"]
        print(
            f"check passed: Base net {inr_fmt(base['net'])}, trough {inr_fmt(base['lowest'])}; "
            f"Global ${glob['cash_in_usd']:,.0f} (>= $250,000)"
        )


if __name__ == "__main__":
    main()
