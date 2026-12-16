# Handoff

**Last updated:** 2026-12-16 · **Stage:** design v1 (Dock) frozen, prototype not started · **Name:** WaterHazard (was NeerBin, see D13)

Read this first. It says where things stand and what to do next. Update it after every big change.

## Where things stand

| Area | State | Notes |
|---|---|---|
| Product brief and plan | Design v1 | Doc section "Design v1" holds the physics, mechanics, electronics, look, parts and test plan |
| Product visuals | Done | Product sheet canvas: 3/4 view, elevations, rim detail, colours, plaque |
| Financial plan | Prices set (D14) | ₹1.75L sponsorship / ₹1.4L sale + GST, 60/40 terms, reserves. Base case ₹78.6 lakh in, ₹18.7 lakh net, lowest −₹4.5 lakh in Aug 2027. Sheet and deck match |
| Market and competition | Analysis done 2026-12-16 | [Page](https://claude.ai/artifact/8W9NrsNVnvqCWd8hDjmmZP): recommends D12 = ₹1.75L + GST with a ₹1.5L founding rate; flags GST and CSR asset rules |
| Outreach drafts | Drafted 2026-12-16, nothing sent | `docs/outreach/`: pilot request letter, NIDHI-PRAYAS outline (budget ₹7.22 lakh from `finance/grant_budget.py`), founding-site offer, 2-week catch-survey protocol |
| Pitch deck | Updated to v1 | Team and contact slides still have [bracketed] placeholders |
| Parts list | 44 lines, priced | ₹95,496 build and install; ₹1,04,943 all-in; 47% from live quotes |
| Engineering model | Done | `engineering/calcs.py`; CI runs it |
| Hardware | Not started | Build at T-Works, Jan–Feb 2027 |
| Firmware | v1.0.0 written, untested on hardware | Builds for the ESP32 in CI (24% flash, 7% RAM; with and without bolt-ons). VE.Direct reader has a byte-stream test |
| GitHub and CI | Set up 2026-12-16 | [Repo](https://github.com/DeusExMachina25/WaterHazard): CI (finance, engineering, bom, firmware), labels, 4 milestones, issue/PR templates, issues #2–#8 for known gaps |
| Backend | Schema v1 draft | No Supabase project yet; ingest function not written |
| Dashboard | Not started | Plan in `dashboard/README.md` |

## Next five actions

1. **Prices are set (D14)** and copied to the sheet, deck, founding-site offer and NIDHI-PRAYAS outline. Still open: monitoring fee (₹2,500, a rise to ₹3,000 was proposed), whether the US$6,500 export tier is real enough to pitch, and a founding discount for buyers.
2. **Get three quotes** for the welded PE100 hull (Jeedimetla / IDA Bollaram) and order the long-lead parts: Jebao pump, Victron charger, 24 V battery, A7670C.
3. **Work through the GitHub issues**: decide the pump mismatch (#2), prices (#7) and pilot site (#8). Every change now goes branch → pull request → green CI → merge.
4. **Book T-Works** for a January 2027 build slot and a tank for the float, trim and self-setting rim tests.
5. **Run the 2-week catch survey** (`docs/outreach/catch-survey-protocol.md`) at three candidate sites, then send the pilot letter (`docs/outreach/pilot-request-letter.md`) with its numbers. Fill the deck placeholders first.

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

## GitHub

- Repo: https://github.com/DeusExMachina25/WaterHazard (currently **public**; the plan said private, see the note in the thread).
- CI (`.github/workflows/ci.yml`) runs on every pull request: `finance` (model + grant budget checks), `engineering` (calcs.py and its JSON), `bom` (bom.csv matches bom_v1.py), `firmware` (VE.Direct test, ESP32 build without and with bolt-ons).
- Labels: hardware, firmware, backend, finance, docs, outreach, decision-needed. Milestones: Bench build (Jan 2027), 14-day pilot (Mar 2027), Pilot units (Jun 2027), First sponsor (Aug 2027).
- Open issues: #2 pump mismatch (calcs.py DCP-8000 vs BOM DCP-8500), #3 offline buffering, #4 ingest function, #5 catch survey, #6 trademark and FTO, #7 D12 prices, #8 pilot site.

## Who is working on what

Every agent adds a row before starting and removes it when its PR merges or closes. Check here before you touch a file.

| Agent | Branch / PR | Files | Started |
|---|---|---|---|
| Claude Code | `claude/project-thread-rpltiv` · #1 | CI, templates, firmware fixes, outreach docs | 2026-12-16 |
| Claude Code | `claude/project-thread-u8qldu` · #9 | `backend/` (Supabase ingest, Telegram alerts) | 2026-12-16 |
| Claude Code | `claude/project-thread-vd6izt` · #10 | `sim/`, `engineering/simulate.py` | 2026-12-16 |
| Claude Code | `claude/project-thread-jhse9n` · #11 | `docs/BUILD_PLAN.md`, option C sizing and BOM | 2026-12-16 |
| Codex or Antigravity | `feat/finance-d12-export` · #12 | `finance/model.py` (superseded by #15; close after #15 merges) | 2026-12-16 |
| Codex or Antigravity | `feat/dashboard-mvp` · #13 | `dashboard/` (needs an RLS fix before live use) | 2026-12-16 |
| Codex or Antigravity | `feat/sim-flagship` · #14 | `sim/story.html`, `sim/model.js`, `engineering/simulate.py` (on top of #10) | 2026-12-16 |
| Claude Code | `claude/project-thread-4401ai` · #15 | `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `finance/model.py` (D14 prices), docs | 2026-12-16 |

Merge order: #1, #15, #9, #13, #10, #14, #11; then close #12.

## Conventions

Three AI agents (Claude Code, Codex, Antigravity/Gemini) work on this repo. All follow [`AGENTS.md`](../AGENTS.md): fetch and read this file first, branch as `claude/*`, `codex/*` or `antigravity/*`, never push to another agent's branch, never change a price without the founder's yes.

Branch per change, small commits, PR into `main`, CI must be green. Secrets in `config.h` and `.env` only. Update this file and `CHANGELOG.md` after every big change; add a paragraph to `DECISIONS.md` for anything costly to reverse.
