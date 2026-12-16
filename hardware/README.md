# Hardware

Design v1, Dock version, frozen on 13 December 2026. The full spec, physics, test plan and costs are in the [WaterHazard doc](https://claude.ai/artifact/DvgnjPuxbMzvYCJoa54gHV), section "Design v1". The look is on the [WaterHazard v1 product sheet](https://claude.ai/artifact/KYSdkp8EF5LQjMhC3AUNvf).

## Files

- `bom_v1.py`: the parts list as code. Run `python hardware/bom_v1.py` to rewrite `bom.csv` and print the totals. Each line has a group: **Unit** (every WaterHazard), **Jetty kit** (site install) or **Bolt-on** (mounting points designed in; bought after the pilot). CI fails if `bom.csv` doesn't match the script.
- `bom_c.py` → `bom_c.csv`: option C (passive V-boom drift trap, no pump) prototype list for the fast first build, ₹49,000, not frozen. Shared lines use v1 prices. Sizes from `../engineering/calcs_c.py`. Plan in `../docs/BUILD_PLAN.md`.
- `bom.csv`: 44 lines. Prototype: unit ₹87,696, jetty kit ₹7,800, bolt-ons ₹9,447, so ₹95,496 to build and install and ₹1,04,943 all-in. At a batch of 10: ₹74,350 a unit with bolt-ons. `price_status` is `Quoted` (seen on a live listing, Dec 2026) or `Estimate` (confirm at the shop).
- `diagrams/v1-section-and-plan`: cross-section and plan with the numbered parts.
- `diagrams/v1-power-and-data`: how power and signals run from the roof to the pod and the cloud.
- `drawings/`: the product-sheet drawings (3/4 view, side and front elevations in mm, rim detail) and the Python scripts that draw them.
- `../engineering/calcs.py`: the numbers behind the design (buoyancy, stability, weir, pump, wind, post, energy). Change a dimension there first.

## Key numbers (from `engineering/calcs.py`)

| | |
|---|---|
| Mass, draft, freeboard | 121 kg, 125 mm, 190 mm |
| Rim at rest / while pumping at 80% | 25 mm under / about 7 mm under |
| Flow and power at 80% | 6.0 m³/h, 36 W |
| Solar in, loads out (average day) | 816 Wh, 519 Wh |
| Free-floating safe up to | about 23 m/s wind |
| On the jetty post at a 35 m/s gust | 62 MPa in the post, safety factor 4.0 |

## Bench and tank test order

1. **Float and trim:** float the hull with ballast in a tank. The rim should sit 25 ± 5 mm under at rest, level within 1°.
2. **Self-setting rim:** run the pump at 65%, 80% and 100%. Measure the inside drop (about 9–11 cm), the unit's rise (about 17–19 mm) and the outlet flow with a drum and a stopwatch.
3. **Catch and retention:** seed 100 items and count the catch after an hour; stop the pump overnight and count what escapes (target: none).
4. **Energy:** log solar yield and battery charge from the charger for 7 days and compare with 816 Wh a day.
5. **Alerts:** clog the bag until the bag-full alert fires; wet the leak sensor; tilt the unit to 20°.
6. **Post and sleeve:** lift the unit by hand to check the storm collar; pull it sideways with 300 N on a hanging scale.
7. **14-day jetty pilot:** kilograms a day, uptime, alert accuracy, emptying time and bycatch. Release live fish at every emptying.

v1 passes if it skims at least 90% of daylight hours for 14 days, catches at least 1 kg a day, loses nothing overnight, every bag-full alert is real, and it needs no hands-on fix beyond emptying more than once a week.

## Safety

- 24 V only on the unit; no mains near the water.
- Fuse the battery positive within 15 cm of the terminal, with an isolator the crew can reach.
- The battery bay sits in the left pontoon behind a screw hatch, with a leak sensor. Keep all wiring inside the IP66 pod; sealed glands only.
- Stainless A4 fasteners with nylon isolators wherever steel meets aluminium.
- Never mount a unit inside a culvert or drain throat.
