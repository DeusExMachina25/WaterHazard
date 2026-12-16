# Changelog

All notable changes to WaterHazard. Newest first. Dates are IST.

## 2026-12-16: Prices set, D14 (branch `claude/project-thread-4401ai`)

### Changed
- **`finance/model.py`:** brings in PR #12 (60/40 terms, reserves, export tier, GST stress) with the founder's prices instead of #12's: sponsorship ₹1,75,000 (was ₹1,85,000 in #12, ₹1,50,000 on main), sale ₹1,40,000 (#12 ₹1,45,000, main ₹1,25,000), monitoring kept at ₹2,500. `--check` updated: base ₹78.6 lakh in, ₹18.7 lakh net, lowest −₹4.5 lakh (Aug 2027).
- **DECISIONS D14** rewritten to record the founder's choice; **HANDOFF** and **CONTEXT_PACK** now show the new prices.
- **Copied to:** the financial plan sheet (Assumptions now has founding fee, 60/40, ₹3,800 service, warranty, insurance, commission and ₹88/US$; the 18-month plan gains "Year-one fees billed" and "Sponsor cash in" columns; the base case matches `model.py` to the rupee), the pitch deck (offers, numbers chart, ask, sources), `docs/outreach/founding-site-offer.md` and `docs/outreach/nidhi-prayas-outline.md`.
- **`finance/model.py` Stretch** set back to 2.0× sponsored / 2.0× sold, India only, as before #12 (which had quietly changed it to 1.6× / 1.5× plus export). The export tier stays only in "Global / Premium", flagged as unapproved.
- This branch now includes PR #1 (merged in so the outreach docs could be updated); merge #1 first.

## 2026-12-16: Two agents, one repo (branch `claude/project-thread-4401ai`)

### Added
- **Three agents:** Antigravity (Gemini) added beside Claude Code and Codex: branch prefixes `claude/`, `codex/`, `antigravity/`; `GEMINI.md` points to `AGENTS.md`; HANDOFF gains a **Who is working on what** table every agent updates.
- **`AGENTS.md`:** shared rules for Claude Code, Codex and Gemini: fetch first, read HANDOFF, one branch per change, `claude/*` vs `feat/*` ownership, never push to another agent's branch, no price changes without the founder's yes, how to resolve CHANGELOG conflicts. `CLAUDE.md` points to it.
- **`.gitattributes`:** LF line endings everywhere so Windows edits do not rewrite whole files (`hardware/bom.csv` left byte-exact for the CI diff check).
- **`.gitignore`:** `node_modules/`, `.next/`, `out/`, `*.tsbuildinfo` for the dashboard.

### Found (overlap review of all open PRs, no numbers changed)
- Codex/Gemini PRs #12 (finance), #13 (dashboard), #14 (sim) merge cleanly into `main`. Only `docs/CHANGELOG.md` and `docs/HANDOFF.md` conflict, between Claude PRs #9, #10/#14 and #11.
- #12 changes prices (₹1.85 lakh sponsorship, ₹1.45 lakh sale, 60/40 terms, export tier). Waiting on the founder's decision; docs still show the old prices.
- #13's `dashboard_rls.sql` lets any signed-in user update every column of `devices` and read `key_hash`; live charts use demo series. Needs a fix before it touches a real Supabase project.
- Pump DCP-8000 (calcs) vs DCP-8500 (BOM) is still open (issue #2); no PR changes it.
## 2026-12-16: On GitHub, CI green, first real ESP32 build

### Added
- **GitHub repo** https://github.com/DeusExMachina25/WaterHazard: initial import on `main`, then PR #1.
- **CI** (`.github/workflows/ci.yml`): `finance` (`model.py --check`, `grant_budget.py --check`), `engineering` (`calcs.py --json`), `bom` (bom.csv must match bom_v1.py), `firmware` (VE.Direct byte-stream test, then PlatformIO builds `waterhazard-pod` and `waterhazard-pod-boltons`).
- `.gitignore` (config.h, .env, .pio, Python caches), PR template (asks about HANDOFF, CHANGELOG, DECISIONS, prices, secrets, estimates), issue templates (task, bug, decision).
- `firmware/test/host/`: VE.Direct byte-stream test with a tiny Arduino stand-in (5 cases). The brief said this test existed; it wasn't in the folder.
- `[env:waterhazard-pod-boltons]` in platformio.ini; `HAS_*` in config.example.h now accept build flags.
- Labels, 4 milestones and issues #2–#8 (pump mismatch, offline buffering, ingest function, catch survey, trademark/FTO, D12, pilot site).

### Fixed (first real ESP32 build)
- `#include "config.h"` picked up a config.h from the ESP32 framework, so no pins or thresholds were defined. New `firmware/src/settings.h` loads `firmware/include/config.h` (or config.example.h) by a path that can only match ours, with an `#error` if the wrong file loads.
- `Tilt::degrees()` clashed with Arduino's `degrees()` macro; renamed `angleDeg()`.
- Build size: 24% of flash, 7% of RAM. No behaviour changes; still untested on hardware.

### Not changed
- No numbers in calcs.py, bom_v1.py or model.py. The pump mismatch is logged as issue #2 for a decision.

## 2026-12-16: Outreach drafts

### Added
- `docs/outreach/` (drafts only, nothing sent): a reusable 14-day pilot request letter (written for the Yacht Club of Hyderabad, all site details in brackets), a NIDHI-PRAYAS application outline for IITH i-TIC, a one-page founding-site offer (advance credited against purchase, refunded if the pilot or site survey fails), a 2-week manual catch-survey protocol for three sites, and a blank survey log (`catch-survey-log.csv`).
- `finance/grant_budget.py`: the grant budget in code. Hardware lines come from `bom_v1.py` and `model.py`; new lines are marked "estimate (grant draft)". Total ₹7,21,643, under the ₹10 lakh cap. `--check` fails if it goes over.
- No prices or model assumptions changed; `finance/model.py --check` still passes. All prices in the drafts are D12 placeholders, quoted + GST; plaque stays text-only.

### Found
- NIDHI-PRAYAS requires a startup to be under 2 years old and pre-revenue; founding-site advances may count as revenue, so ask i-TIC first.
- The founding-site advance needs a CA's check on GST timing and on the 2019 deposit-schemes act (keep it credited against the purchase within a year).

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
