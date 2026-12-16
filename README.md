# WaterHazard

A solar-powered floating trash skimmer and water station for Indian lakes, drain outfalls and ghats. It skims the top few millimetres of water into a catch bag, reads water quality, reports when it's full, and can switch to aeration mode on low-oxygen nights.

Working name. Built in Hyderabad. Status: **design v1 (Dock) frozen, prototype not started (December 2026)**.

| Where to read more | Link |
|---|---|
| Product brief, build spec and project plan | [WaterHazard doc](https://claude.ai/artifact/DvgnjPuxbMzvYCJoa54gHV) |
| Financial plan (parts list, unit economics, 18-month model) | [WaterHazard sheet](https://claude.ai/artifact/PCFSPZvTZDtGAM2Y3sTcqv) |
| Pitch deck | [WaterHazard deck](https://claude.ai/artifact/A6y7gSrMhhseM5nZMgZME7) |
| Product sheet: v1 look and drawings | [WaterHazard v1 product sheet](https://claude.ai/artifact/KYSdkp8EF5LQjMhC3AUNvf) |
| Design simulator: designs A–D on the water, waste, solar day | [3D story](https://claude.ai/artifact/9pA8Xny6UuRHiwuj4vs1Qr) · [2D lab](https://claude.ai/artifact/NbyYxWoq1GN7uLL45xKZ5v) · [sim/](sim/README.md) |
| Full context for a new chat or agent | [docs/CONTEXT_PACK.md](docs/CONTEXT_PACK.md) |

## What's in this repo

```
waterhazard/
├── docs/          HANDOFF (start here), CHANGELOG, DECISIONS, CONTEXT_PACK
├── engineering/   calcs.py: buoyancy, stability, weir, pump, wind and energy numbers;
│                  simulate.py: day-by-day catch and energy for designs A–D
├── sim/           browser simulation of the designs on water (reads simulate.py's export)
├── hardware/      parts list (bom_v1.py → bom.csv), diagrams, drawings, test notes
├── firmware/      ESP32 smart-pod code (PlatformIO)
├── backend/       database schema for readings and emptying logs (Supabase)
├── dashboard/     plan for the sponsor and operator dashboard (not started)
├── finance/       the 18-month cash model in Python, checked against the sheet
└── .github/       CI: runs the models, checks the parts list, builds the firmware
```

## Quick start

```bash
# Check the money model and the engineering numbers (needs only Python 3)
python finance/model.py --check
python engineering/calcs.py
python engineering/simulate.py --check
python hardware/bom_v1.py

# Build the firmware (needs PlatformIO: pip install platformio)
cd firmware
cp include/config.example.h include/config.h   # then edit config.h
pio run
```

## How we work

1. **One branch per change.** `git switch -c feat/bubbler-calibration`, commit small, open a pull request, merge when CI is green.
2. **Commit messages say why.** `fix: zero the bubbler only while the pump is off`.
3. **Change numbers in code first.** Dimensions go in `engineering/calcs.py`, parts in `hardware/bom_v1.py`, prices in `finance/model.py`, then copy them to the doc and sheet.
4. **Secrets stay out of git.** Device keys live in `firmware/include/config.h` and `.env`, both ignored.
5. **After every big change**, update `docs/HANDOFF.md` (where things stand) and `docs/CHANGELOG.md` (what changed), so any person or agent can pick up the work.
6. **Decisions get one paragraph** in `docs/DECISIONS.md`, with the reason and what was rejected.
