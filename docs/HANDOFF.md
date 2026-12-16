# Handoff

**Last updated:** 2026-12-16 · **Stage:** design v1 (Dock) frozen, prototype not started · **Name:** WaterHazard (was NeerBin, see D13)

Read this first. It says where things stand and what to do next. Update it after every big change.

## Where things stand

| Area | State | Notes |
|---|---|---|
| Product brief and plan | Design v1 | Doc section "Design v1" holds the physics, mechanics, electronics, look, parts and test plan |
| Product visuals | Done | Product sheet canvas: 3/4 view, elevations, rim detail, colours, plaque |
| Financial plan | Prices set (D14) | ₹1.75L sponsorship / ₹1.4L sale + GST, 60/40 terms, reserves. Base case ₹78.6 lakh in, ₹18.7 lakh net, lowest −₹4.5 lakh in Aug 2027. Sheet, deck and grant outline not yet updated |
| Market and competition | Analysis done 2026-12-16 | [Page](https://claude.ai/artifact/8W9NrsNVnvqCWd8hDjmmZP): recommends D12 = ₹1.75L + GST with a ₹1.5L founding rate; flags GST and CSR asset rules |
| Pitch deck | Updated to v1 | Team and contact slides still have [bracketed] placeholders |
| Parts list | 44 lines, priced | ₹95,496 build and install; ₹1,04,943 all-in; 47% from live quotes |
| Engineering model | Done | `engineering/calcs.py`; CI runs it |
| Hardware | Not started | Build at T-Works, Jan–Feb 2027 |
| Firmware | v1.0.0 written, untested | Compiles on a laptop against stub headers; CI compiles it for the ESP32 |
| Backend | Schema v1 draft | No Supabase project yet; ingest function not written |
| Dashboard | Not started | Plan in `dashboard/README.md` |

## Next five actions

1. **Copy the D14 prices** (₹1.75 lakh / ₹1.4 lakh + GST, ₹1.5 lakh founding rate, 60/40 terms) from `finance/model.py` into the sheet's Assumptions, the deck, the founding-site offer and the NIDHI-PRAYAS outline. Decide whether the export tier (US$6,500) is real enough to pitch.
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

Several AI agents (Claude Code, Codex, Gemini) work on this repo. All follow [`AGENTS.md`](../AGENTS.md): fetch and read this file first, `claude/*` branches belong to Claude and `feat/*` to the others, never push to another agent's branch, never change a price without the founder's yes.

Branch per change, small commits, PR into `main`, CI must be green. Secrets in `config.h` and `.env` only. Update this file and `CHANGELOG.md` after every big change; add a paragraph to `DECISIONS.md` for anything costly to reverse.
