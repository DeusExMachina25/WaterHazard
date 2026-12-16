# Changelog

All notable changes to WaterHazard. Newest first. Dates are IST.

## 2026-12-16: Backend ingest and crew alerts

### Added
- **Ingest Edge Function** (`backend/supabase/functions/ingest`): checks `x-device-key` against `devices.key_hash` (SHA-256, constant-time), validates the reading against the firmware's actual field names, stores it, and replies `{"ok":true}` or `{"ok":true,"command":"…"}` in the shape `handleReply()` parses. Wrong key or unknown unit → 401; malformed → 400; a bare `NaN` or one odd sensor value doesn't lose the reading.
- **Telegram alerts** for bag full, pump fault, battery low, leak, tilt, charger error (and the mat bolt-on), with de-duplication: one message per reading, 2-hour cooldown on re-raises, 6-hour reminders, "cleared" only after a sent alert, retry if Telegram fails. Per-unit chat override via `devices.alert_chat_id`.
- **check-silence function** plus a `pg_cron` snippet: one alert when a unit is quiet for 45 minutes, "reporting again" when it returns.
- **Commands:** `devices.pending_command` is delivered once (`take_pending_command()`); logging an emptying queues `clear` automatically.
- **Tooling:** `deno task key` makes a device key and the registration SQL; 23 Deno tests with an in-memory store and a fake Telegram; `.github/workflows/backend.yml` runs fmt, lint, type-check, tests, and applies the migrations to Postgres 16 with a smoke test.
- **`backend/README.md`:** step-by-step setup for a free Supabase project and Telegram bot, with curl examples.

### Changed
- `backend/schema.sql` moved to `backend/supabase/migrations/20261216000000_schema_v1.sql` (content unchanged) so the Supabase CLI can apply it. New migration adds `readings.uptime_s`, `devices.last_seen_at / pending_command / command_sent_at / alert_chat_id` and the `alert_state` table.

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
