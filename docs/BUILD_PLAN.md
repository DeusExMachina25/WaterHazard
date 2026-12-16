# Fast build plan: first physical WaterHazard

**Written:** 2026-12-16 · **Status:** draft, waiting on the person's pick of path, budget and team · **All figures are design estimates until the bench and tank tests**

## The idea in one paragraph

Get something real on the water in about three weeks, without throwing money away. Build **option C**, the passive V-boom drift trap (no pump), first. Its solar pod and electronics are the same parts as design v1, so the first two weeks are an electronics bench that carries straight over. While C is being built and tested, order v1's long-lead parts (above all the Jebao pump, which is an import) so **option A**, the frozen v1 barrel, floats around week 7. Then both go to the pilot site for 14 days side by side. That answers the biggest commercial question in the plan: how much trash per rupee each design catches in the same weather.

Recommended options this plan assumes (not yet confirmed by the person):

| Open decision | Assumed here |
|---|---|
| Path and 60-day budget | C first, then A: about ₹1.45 lakh in parts |
| Build team | You plus one SortStation member, evenings and weekends; welding and powder coat sent out |
| Pilot site | A private pond with a jetty first, then the Yacht Club of Hyderabad once permission comes |

## What it costs (from code)

| Item | ₹ | Source of the number |
|---|---|---|
| Option C prototype | 49,000 | `python hardware/bom_c.py` (25 lines, 28% from live quotes) |
| Design v1 unit + jetty kit | 95,496 | `python hardware/bom_v1.py` |
| **Parts for both** | **1,44,496** | |
| Not in either list: T-Works Maker Pass | 36,000 + GST a year | ₹3,000 a month billed annually ([T-Works](https://tworks-wiki.gitbook.io/copy-of-t-works-curriculum/start-here/register-for-workshops/maker-pass)); ask about a shorter or startup pass |
| Not in either list: tempo transport, 10% contingency | about 18,000 | guess |

If the budget is closer to ₹50,000, build C only and keep v1 for when a sponsor or grant pays.

## Price and stock check, 16 Dec 2026

Prices in code were **not** changed. These are what the live pages said today; tell me if you want any of them put into the BOM.

| Part | In BOM | Seen today | Note |
|---|---|---|---|
| Victron SmartSolar MPPT 75/15 | ₹8,006 | ₹8,450 on amazon.in, lowest ₹7,730 in June ([tracker](https://pricehistory.app/p/victron-energy-smartsolar-mppt-75v-15-amp-GC8mlxmb)) | Need two (A and C) |
| LiFePO4 25.6 V 12 Ah | ₹8,205 | ₹6,051, in stock, Wattnine 8S2P with BMS ([Quartz Components](https://quartzcomponents.com/products/24v-12ah)) | Check the BMS current rating covers the pump (about 3 A at 24 V) |
| A7670C 4G board | ₹1,794 | Robocraze dev board sold out at ₹1,804; Robocraze ADIY breakout ₹1,309, 49 in stock ([link](https://robocraze.com/products/a7670c-gsm-4g-breakout-board-adiy)) | Check its pins against `firmware/src/modem.h` before buying two |
| Jebao DCP-8500 pump | ₹15,041 | Ubuy page would not load today; Indiefur lists the DEP-8500 (Bluetooth model) at ₹13,900, out of stock ([link](https://www.indiefur.com/product/jebao-dep-8500-vario-dc-water-pump-bluetooth-controlled-8500-litres-per-hour/)) | **Riskiest part.** Order in week 0. Not needed for C |

Known open issue: `engineering/calcs.py` models the pump as a DCP-8000 at 8.0 m³/h while the BOM says DCP-8500. Not changed here; it needs your OK (issue #2). If only the DEP-8500 can be had, its flow curve must be checked before buying.

## Long-lead order list (week 0)

Order these first because everything waits on them. Buy two of the electronics so C and A each get a pod.

| # | Part | Qty | Where | Lead (guess) |
|---|---|---|---|---|
| 1 | Jebao DCP-8500 pump + controller (A only) | 1 | Ubuy India import, or an aquarium dealer who can import (Aquaclub, Aquazones) | 2–4 weeks |
| 2 | Victron SmartSolar MPPT 75/15 | 2 | Amazon India | 3–5 days |
| 3 | LiFePO4 25.6 V 12 Ah (A) and 12.8 V 12 Ah (C) | 1 + 1 | Quartz Components, Robu, IndiaMART | 3–7 days |
| 4 | 100 W 12 V solar panels | 3 | Moglix, or a solar shop in Ameerpet / Secunderabad (often same day) | 2–5 days |
| 5 | A7670C 4G board + IoT SIMs | 2 + 2 | Robocraze; Jio or Airtel IoT plan | 2–4 days |
| 6 | ESP32 boards, sensors (DS18B20, turbidity, TDS, MPU6050, JSN-SR04T, bubbler parts) | 2 sets | Robu, Robocraze | 2–4 days |
| 7 | Three quotes for welded PE100 hull (A) and 200 mm floats + cage (C) | | HDPE tank fabricators in Jeedimetla / IDA Bollaram | quote 2–3 days, build 1–2 weeks |
| 8 | Maker Pass application | 1 | membership@tworks.in, online form | a few days |

Shops close for Sankranti (about 13–15 Jan); plan around it.

## Who does what

| Job | Who | Notes |
|---|---|---|
| HDPE extrusion welding (A hull, C floats and cage) | Outside fabricator, Jeedimetla / IDA Bollaram | Give them the drawings in `hardware/drawings/`; ask for a leak test with soapy water |
| Cut HDPE sheet parts (cage fingers, mouth frame, end caps) | T-Works CNC router, or the fabricator | Confirm with T-Works which machines the pass covers (the FAQ only says "Category-1 equipment") |
| Aluminium cut to length | Section dealer in Ranigunj cuts on the spot | C stays bare aluminium to save a week; A gets powder coat in Balanagar |
| Sensor mounts, gland adapters, probe guards | T-Works 3D printers | PETG or ASA, not PLA, for sun and water |
| Sponsor plaque | Laser at T-Works, or a signage shop | |
| Pod soldering and wiring | You, at T-Works electronics bench or home | |
| Float and tank tests | T-Works tank if they have one; otherwise a sump, a farm pond or a rented above-ground pool (C needs about 2 × 3 m, 0.6 m deep) | |

## Week-by-week (starting Thu 17 Dec 2026)

| Week | Dates | Build | Tests | Done when |
|---|---|---|---|---|
| 0 | 17–20 Dec | Order everything in the list above; send drawings for three quotes; apply for the Maker Pass | | Orders placed, quotes requested |
| 1 | 21–27 Dec | **Electronics bench:** panel, Victron, battery and pod on a table. Flash firmware, see VE.Direct data, send readings over 4G | Bench test B1–B4 below | A reading reaches the backend from the bench |
| 2 | 28 Dec–3 Jan | Buy C floats, sheet and aluminium; fabricator welds C floats and cage; make booms | Leak test floats | C hull and booms in hand |
| 3 | 4–10 Jan | Assemble C (frame, panel, pod, light, plaque) | Tank tests C1–C5 | C floats level, pod reports, fingers hold trash |
| 4 | 11–17 Jan | C out to the private pond for 7 days. Place A hull order if not done | C6–C7 | 7 days of logged catch and energy. **First sponsor-ready photos and video** |
| 5 | 18–24 Jan | A hull back; foam fill; frame cut and coated; pump arrives | | A parts all in hand |
| 6 | 25–31 Jan | Assemble A with the second pod | A1–A2 (float and trim, self-setting rim) | Rim sits 25 ± 5 mm under at rest |
| 7 | 1–7 Feb | Fix what A1–A2 found | A3–A6 | A passes the bench and tank list |
| 8–9 | 8–21 Feb | Both units at the pilot site, 10–20 m apart, C facing the prevailing wind | 14-day side-by-side | Gate 1 data for A; catch per rupee for C vs A |

If the pump is late, weeks 5–7 slide but C keeps running and collecting data, so nothing stands still.

## Bench tests (week 1, the shared electronics)

- **B1 Power:** panel into Victron into battery. Read voltage, current and charge state on the VictronConnect app, then the same numbers on the ESP32 serial log over VE.Direct.
- **B2 Sensors:** DS18B20 in a cup of water against a kitchen thermometer; TDS in tap vs bottled water; turbidity in clear vs muddy water; tilt the box 20° and see the tilt alert; wet the leak sensor.
- **B3 Data:** reading arrives in Supabase and a Telegram alert fires (needs the backend from PR #9).
- **B4 Soak:** leave it running 48 h on the bench. Note average power draw (design estimate 1.3 W).

## Tank and pond tests for option C

Pass marks are design estimates from `engineering/calcs_c.py`.

- **C1 Float:** empty, floats sit about 97 mm deep (± 15 mm) and level within 2°.
- **C2 Load:** add 15 kg of sandbags in the cage. Floats sit about 128 mm deep and still have freeboard.
- **C3 Stability:** push one side down by hand and let go. It should come back level without water over the floats.
- **C4 One-way fingers:** drop 50 floating items (bottles, wrappers, thermocol, flowers) at the mouth and push them in. Make a current the other way with a paddle or a fan for 10 minutes. Count escapes. Target: none.
- **C5 Fill sensor:** fill the cage in steps and match the JSN-SR04T reading to the measured depth; set the "full" alert.
- **C6 Pond week:** each day weigh the catch, count items by type, and log wind from a phone app. Release any live fish. Check moorings hold (each sized for about 700 N, which is 3 × the 229 N estimate).
- **C7 Energy:** 7 days of charger data. Expect a large surplus (one 100 W panel against about 40 Wh a day of loads).

## Tank tests for option A

These are already in `hardware/README.md`: float and trim, self-setting rim, catch and retention, energy, alerts, post and sleeve, then the 14-day jetty pilot.

## Assembly checklist, option C

1. Cap and foam-fill both 200 mm floats; leak-test with soapy water and 0.2 bar if the fabricator can.
2. Weld or bolt the cage between the floats; fit the one-way fingers at the mouth, hinged inward.
3. Hang the 1 mm catch bag inside the cage; check it opens fully.
4. Bolt the aluminium frame to the floats with A4 U-bolts and nylon isolators.
5. Mount the panel on the frame, tilted about 10° to the south.
6. Fit the IP66 pod box under the panel, glands facing down, and the battery in its own sealed box with the fuse within 15 cm of the positive terminal.
7. Run the sensor cables through glands: temperature, turbidity and TDS probes in a guard below the waterline, fill sensor looking down into the cage, leak sensor in the battery box.
8. Fit the amber light at the highest point and the plaque on the front.
9. Attach both booms to the mouth with shackles so they can swing; set them about 30° off the centreline.
10. Tie moorings at the back of the cage and at each boom tip.
11. Photograph every step for the build log and the sponsor deck.

## Assembly checklist, pod (both units)

1. Solder headers; mount ESP32, A7670C, buck converter and terminal board on a backing plate.
2. Wire the Victron VE.Direct port to the ESP32 serial pins named in `firmware/include/config.example.h`.
3. Copy `config.example.h` to `config.h` and fill in the device ID, server address and key (never commit `config.h`).
4. Flash, open the serial monitor, and check each sensor reads before closing the box.
5. Close the box, check every gland is tight, and spray-test it with a hose for one minute.

Firmware note: v1.0.0 assumes a pump. Option C needs a "no pump" build setting so it never tries to run one. That is a small firmware change for week 1; it is not done yet.

## Cheap ways to make money from this build

- **Sensor pod on its own.** The pod plus a small panel is useful without any skimmer, to gated-community ponds, resort water features and fish farms that want water readings on their phone. It reuses this build's work. A price to test is your call.
- **Lite unit.** If C passes, it becomes a cheaper second product for temple tanks and community ponds, and a festival-season rental (light, no pump to clog with flowers).
- **Build log.** Film each week. A short build series gives sponsors something to watch and brings inbound pilot requests at no cost.
- **Paid first site.** The founding-site offer in `docs/outreach/` can ask the private-pond owner for a small pilot fee or in-kind support (jetty, power for tests, security).
