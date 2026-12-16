# Handoff

**Last updated:** 2026-12-16 · **Stage:** design v1 (Dock) frozen, prototype not started · **Name:** WaterHazard (was NeerBin, see D13)

Read this first. It says where things stand and what to do next. Update it after every big change.

## Where things stand

| Area | State | Notes |
|---|---|---|
| Product brief and plan | Design v1 | Doc section "Design v1" holds the physics, mechanics, electronics, look, parts and test plan |
| Product visuals | Done | Product sheet canvas: 3/4 view, elevations, rim detail, colours, plaque |
| Financial plan | Updated to v1 costs | Base case ₹61.6 lakh in, ₹9.6 lakh net, lowest −₹5.3 lakh in Dec 2027 |
| Market and competition | Analysis done 2026-12-16 | [Page](https://claude.ai/artifact/8W9NrsNVnvqCWd8hDjmmZP): recommends D12 = ₹1.75L + GST with a ₹1.5L founding rate; flags GST and CSR asset rules |
| Pitch deck | Updated to v1 | Team and contact slides still have [bracketed] placeholders |
| Parts list | 44 lines, priced | ₹95,496 build and install; ₹1,04,943 all-in; 47% from live quotes |
| Engineering model | Done | `engineering/calcs.py`; CI runs it |
| Hardware | Build plan drafted 2026-12-16 | [docs/BUILD_PLAN.md](BUILD_PLAN.md): option C drift trap first (₹49,000, `hardware/bom_c.py`), floats in about 3 weeks; v1 (A) floats about week 7; both side by side at the pilot. Waiting on the person's pick of path, budget and team |
| Firmware | v1.0.0 written, untested | Compiles on a laptop against stub headers; CI compiles it for the ESP32 |
| Backend | Schema v1 draft | No Supabase project yet; ingest function not written |
| Dashboard | Not started | Plan in `dashboard/README.md` |

## Next five actions

0. **Start the fast build** in `docs/BUILD_PLAN.md`: order the long-lead parts (pump first), request three welding quotes, apply for the T-Works Maker Pass, and run the electronics bench in week 1.

1. **Decide prices** (D12): keep ₹1.5 lakh / ₹1.25 lakh, or move to ₹1.75 lakh / ₹1.4 lakh (the market analysis recommends the move, quoted + GST). Then update the sheet's Assumptions and `finance/model.py` together, and add GST, a warranty reserve and insurance to the model.
2. **Get three quotes** for the welded PE100 hull (Jeedimetla / IDA Bollaram) and order the long-lead parts: Jebao pump, Victron charger, 24 V battery, A7670C.
3. **Push this repo to GitHub** as private repo `waterhazard` and check the CI run goes green (first real ESP32 compile of firmware v1).
4. **Book T-Works** for a January 2027 build slot and a tank for the float, trim and self-setting rim tests.
5. **Write to the Yacht Club of Hyderabad** about the jetty post and a 14-day pilot (Feb–Mar 2027). Fill the deck placeholders first.

## Open questions

- First pilot site: Yacht Club jetty on Hussain Sagar, or a gated-community pond with a jetty?
- Who joins for electronics and firmware?
- Does the Jebao controller's port take a 0–10 V speed signal? (Not needed for v1; useful for v2.)
- Trademark check on "WaterHazard" (common golf phrase; may need a stylised mark).
- Freedom-to-operate search on Seabin's patent family before the first sale.
- Company registration: sole proprietorship first, or straight to a private limited for DPIIT and Seed Fund?

## Gates (from the project plan)

- **Gate 1:** v1 skims at least 90% of daylight hours for 14 days at the jetty, catches at least 1 kg a day, loses nothing overnight, and every bag-full alert is real.
- **Gate 2:** three pilot units run 30 days without a pump failure.
- **Gate 3:** the rotomould is ordered only after 15 units are under contract.

## Conventions

Branch per change, small commits, PR into `main`, CI must be green. Secrets in `config.h` and `.env` only. Update this file and `CHANGELOG.md` after every big change; add a paragraph to `DECISIONS.md` for anything costly to reverse.
