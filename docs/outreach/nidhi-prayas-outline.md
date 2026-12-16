# NIDHI-PRAYAS application outline (draft)

> **Status:** outline, not submitted. Built from the public NIDHI-PRAYAS guidelines (checked 16 Dec 2026 on a PRAYAS centre's page) and our repo. IITH i-TIC's own page could not be read from here, so **get i-TIC's current form, budget heads and call dates before writing the final text**, and reshape the sections below to match their form.
>
> **Budget source:** `python finance/grant_budget.py` (hardware lines come from `hardware/bom_v1.py` and `finance/model.py`). Re-run it after any parts change and copy the new table here.

## 0. What NIDHI-PRAYAS is, in plain words

A Department of Science and Technology grant, given through approved incubators called PRAYAS centres, that pays to turn an idea into a working **physical** prototype. Key points from the guidelines:

- **Up to ₹10 lakh** per innovator. It's a grant, so you don't give up shares.
- **Who can apply:** an Indian citizen aged 18 or over, or a startup that is already incubated at a PRAYAS centre, is **under 2 years old**, has **no significant revenue**, and is building a new product not funded before.
- **What it funds:** physical product development only. Software-only projects and pure research don't qualify. **Water, clean-tech, energy and IoT are priority areas**, and we touch all four.
- **Conditions:** you register for pre-incubation or incubation at the centre for the whole programme; you can get it only once; the same idea can't already be funded by another central government body; you must be committed to building the prototype.
- **Preferred:** bootstrapped or co-invested founders, a clear plan to sell, young and women innovators.

**Timing tip:** apply **before** registering the company if you go as an individual, or keep the company under 2 years old and pre-revenue at the time of applying. Taking founding-site advances (see `founding-site-offer.md`) may count as revenue; ask i-TIC before you take any.

## 1. Applicant

- Lead applicant: **[YOUR NAME]**, **[age]**, **[qualification]**, Hyderabad.
- Route: **[individual innovator / startup incubated at IITH i-TIC]**.
- Team: **[electronics/firmware lead, e.g. from SortStation team]**, **[fabrication partner]**, mentor **[name, i-TIC]**.
- Related work: FloodLight (flash-flood sensing, Saroornagar pilot), SortStation. *Explain these show you can ship hardware.*
- Declaration: no other central government funding for this concept.

## 2. Title and one-line summary

**WaterHazard: a solar, off-grid floating skimmer and water-quality station for the still-water edges of Indian lakes.**
A fixed unit that sits at jetties, ghats and drain-outfall mouths, skims floating trash all day on solar power, and reports water data every 15 minutes.

## 3. Problem (half a page)

- Floating litter piles up at **lake edges, corners, ghats and outfall mouths**. Today it is cleaned by hand, if at all.
- India's market is served at the two big ends: barriers on rivers and skimmer boats on big lakes. Indian skimmer boats cost about ₹25–40 lakh. Nothing serves the edges.
- Hyderabad is restoring lakes at scale (HYDRAA: 6 restored, 14 in phase two, 18 more planned; ₹227.98 crore sanctioned for four lakes). Restored lakes need upkeep every day.
- Imported marina bins (Seabin) need grid power and a dock, and report catches of about 1.5–4 kg a day. We found none in India.

## 4. Innovation (one page; the most important section)

1. **A rim that sets itself.** The whole unit floats. When the pump runs, the water inside the barrel drops about 10 cm, the unit rises about 18 mm, and the rim settles about 7 mm under the surface, which is the depth where floating trash spills in. There are no moving parts in the crest. *(Design estimates from `engineering/calcs.py`; bench test 2 measures them.)*
2. **Off-grid by design.** 2 × 100 W solar, 24 V LiFePO4, about 816 Wh a day in and 519 Wh a day used, and about 7.9 days with no sun at all *(design estimates)*. No mains near water.
3. **It measures its own catch without weighing it.** A two-tube air bubbler reads the level difference between the barrel and the lake. This tells us the bag is full or the pump has failed, which a load cell can't do for floating plastic.
4. **A water station, too.** Temperature, turbidity and TDS now; pH, dissolved oxygen and night-time aeration as bolt-ons. Every reading goes to a public page for the unit.
5. **Built for Indian still water and Indian buyers:** jetties, ghats and temple tanks first; outfall mouths later (never inside a drain, so it can't raise flood risk); sold as civic furniture through CSR sponsorship.

**IP position:** different mechanism from Seabin's patented sliding float (WO2018102869; no Indian application found in that family). The grant pays for a professional freedom-to-operate search and a provisional patent on the self-setting rim.

## 5. Current stage (TRL)

- Design v1 frozen on 13 Dec 2026: engineering model, 44-line priced BOM, drawings, firmware v1.0.0 (compiles, not yet run on hardware), database schema.
- Estimated **TRL 3** (analysis and design done). The grant takes it to **TRL 6** (prototype proven in the real environment for 14+ days).

## 6. Objectives and milestones (12 months)

| # | Milestone | Month | How we prove it |
|---|---|---|---|
| M1 | Prototype v1 built and bench-tested at T-Works | 2 | Float and trim: rim 25 ± 5 mm under at rest, level within 1° |
| M2 | Self-setting rim and catch proven in a tank | 3 | At 65/80/100% pump: inside drops 9–11 cm, unit rises 17–19 mm; 100 seeded items, none escape overnight |
| M3 | 14-day jetty pilot | 4 | Skims ≥ 90% of daylight hours, catches ≥ 1 kg a day, loses nothing overnight, every bag-full alert real |
| M4 | Sensors validated against an accredited lab | 5 | Turbidity, TDS, pH, DO within agreed error of lab samples |
| M5 | Prototype v1.1 with pilot fixes, at a second site | 7 | 30 days without a pump failure |
| M6 | IP filed, first customer letter | 9 | FTO opinion, provisional patent filed, ≥ 1 signed letter of intent or advance |

## 7. Budget (from `finance/grant_budget.py`, 16 Dec 2026)

| Head | Amount (₹) | What it covers |
|---|---:|---|
| Equipment and materials | 2,04,643 | Prototype v1 all-in ₹1,04,943 (BOM); DO probe ₹17,700; prototype v1.1 ₹74,000; second-site install ₹8,000 |
| Fabrication and tooling | 30,000 | HDPE welding jig and crest-machining fixture |
| Testing and validation | 60,000 | T-Works time ₹30,000; lab water samples ₹18,000; catch survey ₹12,000 |
| Manpower | 1,82,000 | Part-time electronics/firmware engineer 6 months; field helper 4 months |
| IP and compliance | 1,30,000 | FTO search ₹60,000; trademark ₹25,000; provisional patent ₹45,000 |
| Connectivity and cloud | 24,000 | 4G SIMs and cloud, 12 months |
| Travel and logistics | 25,000 | Local travel, hull transport |
| Contingency (10%) | 66,000 | |
| **Total** | **7,21,643** | Under the ₹10 lakh cap by ₹2,78,357 |

How sure are these numbers? 47% of the prototype BOM is priced from live listings; the rest, and every "grant draft" line, are estimates. **Check i-TIC's allowed heads**: some centres cap manpower or exclude IP costs. If a head is not allowed, move that money to a third prototype unit or a longer pilot.

**Using the headroom (optional):** add a third unit for the pilot-units stage (₹74,000 + ₹8,000 install), a custom pod PCB run (₹6,500 a board at a batch of 10, plus setup), or a rotomould design study. Don't pad: panels trust tight budgets.

## 8. Market and commercial plan (half a page)

- **Offers:** Adopt-a-WaterHazard CSR sponsorship (year one fee **₹1.75 lakh + GST**, ₹1.5 lakh for the first five founding sites; 60% on purchase order, 40% on commissioning; renewal ₹90,000); unit plus monitoring for clubs, campuses and gated communities (**₹1.4 lakh + GST** plus ₹2,500 a month); festival rental ₹25,000 per event.
- **Base case** (Jan 2027–Jun 2028, `finance/model.py`): 30 sponsored, 20 sold, ₹78.6 lakh in, ₹18.7 lakh net after service, insurance, warranty and commission reserves. Lowest cash −₹4.5 lakh in Aug 2027; **this grant covers that dip.**
- **First buyers:** clubs and gated campuses (fast decisions, private water), then CSR sponsors via T-SIG and lake NGOs, then HYDRAA/GHMC.
- **Later:** water-quality data subscriptions for lake agencies, GeM listing, export kits.

## 9. Social and environmental impact

Plastic kept out of lakes, counted and reported each month; open water-quality data for restored lakes; local jobs for emptying crews (one operator per ~15 units); made in Hyderabad from recyclable PE.

## 10. Risks and how we handle them

Small catch → report items and water health, not only kilos, and site downwind (see the catch survey). Theft → start inside clubs and campuses; tilt, leak and GPS alerts. Weed mats → grille and clog alerts. Monsoon → storm mode and a lift-out drill. Wildlife → shallow rim, grille gaps, release log.

## 11. Attachments to prepare

- [ ] ID and age proof; NOC if you are employed or studying anywhere
- [ ] Product sheet (drawings), engineering summary (`python engineering/calcs.py` output), BOM (`hardware/bom.csv`)
- [ ] Letter of support from a pilot host (see `pilot-request-letter.md`)
- [ ] Catch-survey results from 3 sites (see `catch-survey-protocol.md`): strong evidence for the panel
- [ ] Pitch deck (fill the team and contact placeholders first)

## Open questions for you

1. Apply as an **individual** or wait for a **company**? (Individual is simpler and keeps the "under 2 years, no revenue" rules easy.)
2. Is the electronics/firmware lead named yet? Panels look hard at team.
3. Do we also plan to apply for the Startup India Seed Fund later? Check that taking NIDHI-PRAYAS first doesn't block it.
