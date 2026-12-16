"""WaterHazard design v1 (Dock) parts list.

Each line: group, item, qty, prototype unit price (Rs), status, source,
production unit price at a batch of 10 (Rs), production note.
Groups: Unit (built into every WaterHazard), Jetty kit (site install),
Bolt-on (mounting points designed in; buy after the 14-day pilot).

Run: python hardware/bom_v1.py   -> writes hardware/bom.csv and prints totals
"""
import csv
import os

PARTS = [
    # group, subsystem, item, qty, proto_price, status, source, prod_price, prod_note
    ("Unit", "Hull", "PE100 pipe 315 mm SDR 41, 3.4 m (two 1.6 m pontoons)", 1, 3650, "Quoted", "TradeIndia, Rs 145/kg x 25 kg", 3300, "Full 6 m lengths"),
    ("Unit", "Hull", "PE100 pipe 500 mm SDR 41, 0.75 m (barrel)", 1, 1950, "Quoted", "TradeIndia, Rs 145/kg x 13.4 kg", 1800, "Pipe offcuts"),
    ("Unit", "Hull", "HDPE sheet 10/15 mm: end caps, base, arms, crest ring", 1, 2500, "Estimate", "Plastic sheet dealer, Hyderabad", 2000, ""),
    ("Unit", "Hull", "Extrusion welding and crest machining", 1, 4500, "Estimate", "HDPE tank fabricator, Jeedimetla / IDA Bollaram", 3000, "Welding jig"),
    ("Unit", "Hull", "EPS foam fill and 250 mm screw hatch for battery bay", 1, 1800, "Estimate", "Packaging foam dealer; tank-fittings shop", 1400, ""),
    ("Unit", "Frame", "Aluminium 6063 posts, beams and canopy rails (~11 kg)", 1, 4200, "Estimate", "Aluminium section dealer, Ranigunj", 3800, ""),
    ("Unit", "Frame", "Powder coat (deep green) and cutting", 1, 1800, "Estimate", "Powder-coating shop, Balanagar", 1200, "Batch coating"),
    ("Unit", "Frame", "A4 (316) fasteners, U-bolts, nylon isolators, anti-seize", 1, 2800, "Estimate", "Fastener dealer, Ranigunj", 2200, ""),
    ("Unit", "Frame", "Galvanised steel ballast plates, 3 x 5 kg", 1, 900, "Estimate", "Local fabricator", 800, ""),
    ("Unit", "Catch", "Catch basket (perforated HDPE, 316 rim, bail) and retention cone", 1, 2800, "Estimate", "Local fabricator", 2000, ""),
    ("Unit", "Catch", "Catch bag, 1 mm mesh (urban litter; swap pair with 4 mm algae bag)", 1, 400, "Estimate", "Fishing-net / mesh supplier", 300, ""),
    ("Unit", "Catch", "Weed grilles, front (30-45 deg backward-sloped deflector) and back (HDPE rod, 100 mm gaps)", 1, 1200, "Estimate", "Local fabricator", 900, ""),
    ("Unit", "Catch", "2:1 lifting block and hook", 1, 600, "Estimate", "Hardware store", 500, ""),
    ("Unit", "Power", "Solar panel 100 W 12 V, 1010 x 670 mm", 2, 3700, "Quoted", "Moglix (Odin PCSP100)", 3200, "Distributor price"),
    ("Unit", "Power", "Victron SmartSolar MPPT 75/15 (VE.Direct data port)", 1, 8006, "Quoted", "Amazon India via price tracker", 4500, "EPEver Tracer 1210AN with RS-485"),
    ("Unit", "Power", "LiFePO4 battery 25.6 V 12 Ah with BMS", 1, 8205, "Quoted", "IndiaMART (EEE Energy)", 6500, "Pack maker, batch"),
    ("Unit", "Power", "Regulator 20-36 V in, 24 V 5 A out (feeds pump controller)", 1, 1200, "Estimate", "Robu / Amazon", 900, ""),
    ("Unit", "Power", "Fuses, battery isolator, busbar, MC4 leads, tinned cable", 1, 2500, "Estimate", "Local electrical store", 2000, ""),
    ("Unit", "Pump", "Jebao DCP-8500 brushless pump with controller (24 V, 65 W)", 1, 15041, "Quoted", "Ubuy India (import listing)", 10000, "Distributor price"),
    ("Unit", "Pump", "Stainless pump-intake pre-screen cage (blocks string algae)", 1, 600, "Estimate", "Local stainless mesh fabricator", 450, ""),
    ("Unit", "Pump", "40 mm bulkhead fitting, elbow and discharge pipe", 1, 700, "Estimate", "Plumbing dealer", 600, ""),
    ("Unit", "Pod", "ESP32 development board", 1, 500, "Estimate", "Robu / Robocraze", 0, "Custom PCB line below"),
    ("Unit", "Pod", "A7670C 4G LTE board with antenna", 1, 1794, "Quoted", "Robocraze", 0, "Custom PCB line below"),
    ("Unit", "Pod", "Custom pod PCB (ESP32 + A7670C modules, ADC, drivers), assembled", 0, 0, "Estimate", "PCB fab + assembly, batch of 10", 6500, "Replaces dev boards and modules"),
    ("Unit", "Pod", "4G IoT SIM and data, 6 months", 1, 1000, "Estimate", "Jio / Airtel IoT plan", 1000, ""),
    ("Unit", "Pod", "Water temperature probe DS18B20", 1, 200, "Estimate", "Robu / Robocraze", 150, ""),
    ("Unit", "Pod", "Turbidity sensor (analog)", 1, 1000, "Estimate", "Robu / Robocraze", 700, ""),
    ("Unit", "Pod", "TDS sensor (analog)", 1, 800, "Estimate", "Robu / Robocraze", 600, ""),
    ("Unit", "Pod", "Bubbler level sensing: MPX5010DP, ADS1115, purge pump, tubing", 1, 1900, "Estimate", "Robu / Probots", 900, "On custom PCB"),
    ("Unit", "Pod", "Tilt sensor (MPU6050) and battery-bay leak sensor", 1, 350, "Estimate", "Robu", 250, ""),
    ("Unit", "Pod", "Black HDPE light-shield probe tube (cuts sensor biofouling)", 1, 400, "Estimate", "PE pipe offcut + cap, Hyderabad", 300, ""),
    ("Unit", "Pod", "MOSFET switch boards x4 (incl. spare 24 V port for 10-15 W ultrasonic bolt-on), 24-to-5 V buck, terminal board", 1, 1200, "Estimate", "Robu", 0, "On custom PCB"),
    ("Unit", "Pod", "IP66 polycarbonate box, vent, glands, M12 connectors", 1, 2500, "Estimate", "Local electronics market", 1800, ""),
    ("Unit", "Finish", "Amber marker light, 24 V, IP67", 1, 900, "Estimate", "Marine / industrial lighting dealer", 700, ""),
    ("Unit", "Finish", "Sponsor plaque (etched aluminium, QR) and reflective tape", 1, 1400, "Estimate", "Signage shop", 900, ""),
    ("Unit", "Build", "T-Works machine time, tank test, sealants, calibration buffers", 1, 2000, "Estimate", "T-Works, various", 0, "Prototype only"),
    ("Jetty kit", "Mount", "Galvanised SHS post 75 x 75 x 4 mm, 3 m", 1, 2500, "Estimate", "Steel dealer, Ranigunj", 2200, ""),
    ("Jetty kit", "Mount", "Jetty clamps x2 (galvanised plate, through-bolts)", 1, 1500, "Estimate", "Local fabricator", 1200, ""),
    ("Jetty kit", "Mount", "Square sleeve carriage, UHMW pads, storm up-stop collar", 1, 2000, "Estimate", "Local fabricator", 1600, ""),
    ("Jetty kit", "Mount", "Boom arm 3 m (110 mm PE float, 150 mm skirt)", 1, 1800, "Estimate", "PE pipe dealer + net supplier", 1500, ""),
    ("Bolt-on", "Sensors", "DFRobot Gravity analog pH kit V2", 1, 3497, "Quoted", "DigiKey India", 3000, ""),
    ("Bolt-on", "Sensors", "Analog signal isolator for the pH probe", 1, 1000, "Estimate", "Robu / DFRobot", 0, "On custom PCB"),
    ("Bolt-on", "Aeration", "12 V air pump (~35 L/min), 24-to-12 V converter, diffuser, check valve", 1, 3200, "Estimate", "Aquaculture supplier / Amazon", 2700, ""),
    ("Bolt-on", "Sensors", "GPS module NEO-M8N with I2C", 1, 900, "Estimate", "Robu / Robocraze", 700, ""),
    ("Bolt-on", "Sensors", "Ultrasonic mat-height sensor JSN-SR04T", 1, 450, "Estimate", "Robu", 350, ""),
    ("Bolt-on", "Catch", "4 mm algae/duckweed-season catch bag (2-bag swap/sun-dry rotation)", 1, 400, "Estimate", "Fishing-net / mesh supplier", 300, "Ships with 1 mm bag for 2-grade kit"),
]


def totals():
    out = {}
    for g, _, _, q, p, _, _, pp, _ in PARTS:
        t = out.setdefault(g, [0, 0])
        t[0] += q * p
        t[1] += (q if q > 0 else 1) * pp
    return out


def write_csv(path):
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["group", "subsystem", "item", "qty", "unit_price_inr", "line_total_inr", "price_status",
                    "where_to_buy", "production_line_inr", "production_note"])
        for g, s, item, q, p, st, src, pp, note in PARTS:
            w.writerow([g, s, item, q, p, q * p, st.lower(), src, (q if q > 0 else 1) * pp, note])


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    write_csv(os.path.join(here, "bom.csv"))
    t = totals()
    proto = sum(v[0] for v in t.values())
    quoted = sum(q * p for g, _, _, q, p, st, *_ in PARTS if st == "Quoted")
    for g, (a, b) in t.items():
        print(f"{g:10} prototype Rs {a:>7,}   production Rs {b:>7,}")
    print(f"All-in prototype Rs {proto:,}  (quoted share {quoted / proto:.0%})")
    print(f"Build now (unit + jetty kit) Rs {t['Unit'][0] + t['Jetty kit'][0]:,}")
    prod_unit = t['Unit'][1] + t['Bolt-on'][1]
    print(f"Production unit incl. bolt-ons Rs {prod_unit:,}; jetty kit Rs {t['Jetty kit'][1]:,}")
    hull = sum(r[7] for r in PARTS if r[1] == "Hull")
    print(f"Hull share of production cost Rs {hull:,}")
