"""WaterHazard option C ("Lite" drift trap) prototype parts list.

Not frozen. This is the shopping list for the fast first build in
docs/BUILD_PLAN.md. Lines shared with design v1 use the same price as
hardware/bom_v1.py so the two lists stay comparable; new lines are
estimates to confirm at the shop. Sizes come from engineering/calcs_c.py.

Each line: subsystem, item, qty, prototype unit price (Rs), status, source,
lead (days, a guess), shared_with_v1 (True if the same part as in bom_v1.py).

Run: python hardware/bom_c.py   -> writes hardware/bom_c.csv and prints totals
"""
import csv
import os

PARTS = [
    # subsystem, item, qty, price, status, source, lead_days, shared_with_v1
    ("Trap", "PE pipe 200 mm, 2 x 1.2 m floats, capped and foam-filled", 1, 2800, "Estimate", "PE pipe dealer, Jeedimetla", 3, False),
    ("Trap", "HDPE sheet cage (10 mm), one-way flap fingers, mouth frame", 1, 3500, "Estimate", "Plastic sheet dealer, Hyderabad", 3, False),
    ("Trap", "Extrusion welding of floats and cage", 1, 2500, "Estimate", "HDPE tank fabricator, Jeedimetla / IDA Bollaram", 5, False),
    ("Trap", "Catch bag, 1 mm mesh", 1, 400, "Estimate", "Fishing-net / mesh supplier", 2, True),
    ("Trap", "Boom arm 3 m (110 mm PE float, 150 mm skirt)", 2, 1800, "Estimate", "PE pipe dealer + net supplier", 3, True),
    ("Frame", "Aluminium angle frame and panel mount (~5 kg)", 1, 2500, "Estimate", "Aluminium section dealer, Ranigunj", 2, False),
    ("Frame", "A4 (316) fasteners, U-bolts, nylon isolators", 1, 1800, "Estimate", "Fastener dealer, Ranigunj", 1, False),
    ("Mooring", "2 concrete sinkers, galvanised chain, rope, shackles", 1, 2500, "Estimate", "Hardware store / marine supplier", 2, False),
    ("Power", "Solar panel 100 W 12 V, 1010 x 670 mm", 1, 3700, "Quoted", "Moglix (Odin PCSP100)", 4, True),
    ("Power", "Victron SmartSolar MPPT 75/15 (VE.Direct data port)", 1, 8006, "Quoted", "Amazon India via price tracker", 4, True),
    ("Power", "LiFePO4 battery 12.8 V 12 Ah with BMS", 1, 3500, "Estimate", "Robu / Quartz / IndiaMART", 5, False),
    ("Power", "Fuse, isolator, MC4 leads, tinned cable", 1, 1500, "Estimate", "Local electrical store", 1, False),
    ("Pod", "ESP32 development board", 1, 500, "Estimate", "Robu / Robocraze", 2, True),
    ("Pod", "A7670C 4G LTE board with antenna", 1, 1794, "Quoted", "Robocraze", 3, True),
    ("Pod", "4G IoT SIM and data, 6 months", 1, 1000, "Estimate", "Jio / Airtel IoT plan", 2, True),
    ("Pod", "Water temperature probe DS18B20", 1, 200, "Estimate", "Robu / Robocraze", 2, True),
    ("Pod", "Turbidity sensor (analog)", 1, 1000, "Estimate", "Robu / Robocraze", 2, True),
    ("Pod", "TDS sensor (analog)", 1, 800, "Estimate", "Robu / Robocraze", 2, True),
    ("Pod", "Ultrasonic fill sensor JSN-SR04T (cage fullness)", 1, 450, "Estimate", "Robu", 2, True),
    ("Pod", "Tilt sensor (MPU6050) and leak sensor", 1, 350, "Estimate", "Robu", 2, True),
    ("Pod", "Buck converter, terminal board, MOSFET board", 1, 800, "Estimate", "Robu", 2, False),
    ("Pod", "IP66 polycarbonate box, vent, glands", 1, 2500, "Estimate", "Local electronics market", 1, True),
    ("Finish", "Amber marker light, 12-24 V, IP67", 1, 900, "Estimate", "Marine / industrial lighting dealer", 3, True),
    ("Finish", "Sponsor plaque (etched aluminium, QR) and reflective tape", 1, 1400, "Estimate", "Signage shop", 4, True),
    ("Build", "Sealants, cable ties, tank-test sundries", 1, 1000, "Estimate", "Various", 1, False),
]


def total():
    return sum(q * p for _, _, q, p, *_ in PARTS)


def write_csv(path):
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["subsystem", "item", "qty", "unit_price_inr", "line_total_inr", "price_status",
                    "where_to_buy", "lead_days_guess", "shared_with_v1"])
        for s, item, q, p, st, src, lead, shared in PARTS:
            w.writerow([s, item, q, p, q * p, st.lower(), src, lead, "yes" if shared else "no"])


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    write_csv(os.path.join(here, "bom_c.csv"))
    by = {}
    for s, _, q, p, *_ in PARTS:
        by[s] = by.get(s, 0) + q * p
    for s, v in by.items():
        print(f"{s:8} Rs {v:>7,}")
    t = total()
    quoted = sum(q * p for _, _, q, p, st, *_ in PARTS if st == "Quoted")
    pod_power = by["Pod"] + by["Power"]
    print(f"Option C prototype Rs {t:,}  (quoted share {quoted / t:.0%})")
    print(f"Pod + power (same electronics as v1, reusable) Rs {pod_power:,}")
