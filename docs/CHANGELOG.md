# Changelog

All notable changes to WaterHazard. Newest first. Dates are IST.

## 2026-12-16: 3D story polished for sponsor demos (v0.3)

- Sponsor-facing copy in `sim/story.html`: no internal file names, every number still labelled "design estimate".
- New chapter 09 "Adopt a station": three benefits and a founding-site ask, no prices.
- Readable "Adopted by" plaque with a QR-style panel on the unit, framed in daylight.
- Deeper, calmer water colour; mobile cards checked at 390 px.

## 2026-12-16: 3D story simulator and real litter mix

### Added
- **3D scroll story** (`sim/story.html`, [live page](https://claude.ai/artifact/9pA8Xny6UuRHiwuj4vs1Qr)): eight chapters (dawn, the waste, the station, the self-setting rim in cutaway, drift, a solar day, four designs, a week compared, what a sponsor gets) ending in an interactive 3D lab with orbit controls. Every number on the page comes from `sim/model.js`. Built for us and as a sponsor demo. three.js r128 vendored in `sim/vendor/` (MIT).
- **Real litter mix** in `engineering/simulate.py`: composition of 3,599 TACO litter items (CC BY 4.0) from the WasteI project's WasteOS datasets. New waste types: cans and metal, paper and cardboard, cigarette butts, glass (sinks, never reaches a surface skimmer).

### Found (estimates only)
- With the real litter mix (no weed), A, B and C land within about 0.3 kg a day of each other over the sample week (about 1.5–1.7 kg), and C gives about 2.4 times A's catch per rupee. D trails because film and butts pass its belt.

## 2026-12-16: Design simulator (A–D on the water)

### Added
- **`engineering/simulate.py`:** steps a day in 5-minute slices for each structural option (A barrel weir, B long sock, C passive V-boom trap, D lifting belt): sun on the panels, the firmware's mode rules, the pump operating point with a slowly blinding bag, trash drifting to the mouth, and each waste type's chance of getting in. `--check` proves a reference day reproduces `calcs.py` exactly (flow, skim depth and rise at 65/80/100%, 816/600 Wh solar, 519 Wh loads, 9,480 m² a day). `--export` writes `sim/params.js` and `sim/reference.json`.
- **`sim/`:** the browser simulation ([live page](https://claude.ai/artifact/NbyYxWoq1GN7uLL45xKZ5v)): plan view with drifting trash, side cutaway with waves, heel and the self-setting rim, solar day chart, live counters and a one-day / sample-week comparison of all four designs. `sim/model.js` is a JavaScript port checked against the Python by `sim/test_model.cjs`.
- **CI:** new `Simulation` workflow (`.github/workflows/sim.yml`) runs both checks.

### Found (estimates only)
- With the default "lake corner" assumptions (2.5 m/s wind, 30° off the mouth), C catches the most per day (about 5 kg against 1.8 kg for A) and by far the most per rupee, helped by catching around the clock and by weed.
- In dead calm every design catches little (0.1–0.3 kg a day): trash barely moves and a pumping rim only reaches about half a metre. The structural options page assumed A keeps a clear edge in calm air; the simulator doesn't show that, so the rim's real reach is worth measuring in the tank.
- A's 40 L basket fills fastest: about 6 crew visits a week against 3–4 for the others, mostly from thermocol volume.
- Bottles float about 25 mm deep but A's rim sits only 6.9 mm under: if they hang on the rim, bottle catch drops. Worth a specific tank test.
- No numbers in `calcs.py`, `bom_v1.py` or `finance/model.py` changed. Pump stays DCP-8000 in `calcs.py` (issue #2 undecided).

## 2026-12-16: Competition and business analysis

### Added
- **Market and competition page:** https://claude.ai/artifact/8W9NrsNVnvqCWd8hDjmmZP (source `/mnt/project-files/business-analysis/index.html`, outside the repo). Covers worldwide and Indian competitors, a positioning map, India market sizing, buyer segments, pricing benchmarks, model sensitivities, CSR/GST/branding rules, SWOT, export options and ranked revenue streams.
- No code or numbers changed. Sensitivities were run on a copy of `finance/model.py`; the repo file still passes `--check`.

### Found
- GST input credit is blocked on CSR spending: quote all prices "+ GST" (if prices were GST-inclusive, base-case net falls from ₹9.64 lakh to ₹0.24 lakh).
- CSR rules: a capital asset made with CSR money must be held by a public authority, Section 8 company, registered trust/society or beneficiaries, so sponsored units should be handed to the lake authority or an NGO.
- The model has no warranty/pump reserve, insurance or sales commission, and ₹2,600 a month service looks tight.

## 2026-12-16: Renamed to WaterHazard

### Changed
- **Name:** NeerBin is now WaterHazard everywhere in the repo: README, docs, code comments, firmware (`[env:waterhazard-pod]`, `DEVICE_ID "waterhazard-dock-01"`, boot message), `backend/schema.sql`, `hardware/bom_v1.py`, drawing scripts and all SVGs. The sponsorship is now "Adopt-a-WaterHazard". See D13.
- **Diagrams:** `hardware/diagrams/v1-*.png` re-rendered from their SVGs (the old power-and-data PNG was also a step behind its SVG: it said "Small loads" with an overlapping "switches" label).
- **Published pages renamed too:** the brief doc (text, diagram subtitles and captions, title), the financial plan sheet (title and Summary heading), the pitch deck (cover line "Neer means water…" replaced with "Civic furniture for still water.") and the v1 product sheet (headings, plaque now reads WATERHAZARD 01).
- No numbers changed: `calcs.py` output, `bom.csv` and `finance/model.py --check` are identical to before; regenerated drawings match the old ones apart from the name.

## 2026-12-13: Design v1 (Dock) frozen

### Changed
- **Physics fixed.** The rim now sits 25 mm under at rest and sets itself to about 7 mm while pumping, because the whole unit floats and rises as the inside empties (v0 assumed 2–5 cm, which would have pumped mostly clean water). See `engineering/calcs.py`.
- **Hull:** two foam-filled PE100 Ø315 pipe pontoons and a Ø500 barrel replace the four float cans and 200 L drum. 121 kg, 125 mm draft, 190 mm freeboard.
- **Power:** 24 V. Two 100 W panels on a 10° roof, Victron MPPT 75/15 with VE.Direct data, 25.6 V 12 Ah LiFePO4 in a sealed bay below the waterline.
- **Pump:** Jebao DCP-8500 brushless at 80% (6 m³/h, 36 W) replaces the 12 V bilge pump.
- **Sensing:** a bubbler (two air tubes and a differential pressure sensor) replaces the load cell; tilt and leak sensors added. pH, GPS, air pump and mat sensor become bolt-ons.
- **Mount:** Dock version first, on a galvanised square post with a sleeve and storm collar (free-floating is only safe to about 23 m/s wind).
- **Firmware v1.0.0:** modes Skim / Aerate / Hold / Storm / Idle, bubbler level alerts, VE.Direct charger reading, network clock, HTTP POST over the A7670C, server commands. Split into `main.cpp`, `sensors.h`, `vedirect.h`, `modem.h`.
- **Backend schema:** readings now carry mode, alerts, level difference, tilt, leak and charger data; `catch_kg` removed (the crew weighs bags in `emptyings`).
- **Finance:** unit cost ₹74,000 hand-built and ₹66,000 after the rotomould, install ₹8,000, prototype ₹1,05,000. Base case net ₹9.64 lakh (was ₹19.67 lakh), lowest cash −₹5.28 lakh in Dec 2027.
- **CI:** also runs the engineering model and checks `hardware/bom.csv` matches `hardware/bom_v1.py`.

### Added
- `engineering/calcs.py` (hydrostatics, stability, weir, pump, wind, post, energy; `--json` for machines).
- `hardware/bom_v1.py` and a 44-line `bom.csv`: ₹95,496 to build and install, ₹1,04,943 all-in; ₹74,350 a unit at a batch of 10.
- `hardware/diagrams/v1-*` and `hardware/drawings/` (3/4 view, elevations, rim detail, with their scripts).
- Product sheet canvas, and updated doc, sheet and deck (links in README).

### Removed
- The v0 diagrams and the HX711 load-cell code.

## 2026-12-13: Project set up

### Added
- Product brief, build spec, project plan and outreach plan (Claude doc).
- Financial plan sheet: 26-line prototype parts list (₹47,089, 40% from live quotes), unit economics for seven offers, 18-month model with Conservative / Base / Stretch switch.
- 15-slide pitch deck for sponsors, T-Hub and grant panels.
- This repo: README, hardware parts list (`hardware/bom.csv`) and two schematics, firmware v0 for the ESP32 pod (not yet run on hardware), Supabase schema draft, Python cash model with a `--check` that matches the sheet, CI workflow.

### Decided
- Side floats only (four sealed 50 L HDPE cans), so the front stays open for trash to reach the rim.
- Spirulina left out of the product; moved to Liquid Trees R&D (needs pH 9.5–11 and clean culture).
- Dissolved-oxygen probe deferred to v1 to keep the prototype under ₹50,000.
- An Outfall unit never sits inside a culvert or drain throat.
