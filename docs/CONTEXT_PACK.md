# WaterHazard context pack

Paste or attach this file at the start of a new chat or agent session. It holds everything needed to continue the project without the original conversation.

## 1. Who and why

- **Founder:** Hyderabad-based, amateur coder learning by building with AI ("vibe coding"). Wants to be taught while overseeing the work.
- **Goal:** about US$250,000 in 18 months from India, while moving abroad for work and travel. Looks for low-cost ways to earn early.
- **Working style:** ask clarifying questions before big tasks; list MVP and later features before coding; keep the codebase clean for GitHub and hosting; update `docs/HANDOFF.md` and `docs/CHANGELOG.md` after every big change; visual outputs should look professionally designed, not templated.
- **Related projects:** FloodLight (flash-flood GeoAI for Hyderabad, Saroornagar pilot), SortStation (AI waste-sorting bin), Liquid Trees (microalgae panels, where spirulina now lives).

## 2. The product: design v1 (Dock), frozen 13 Dec 2026

A fixed, solar, off-grid floating trash skimmer and water station for Indian still water. It reads as civic furniture: calm, well made and plainly useful.

- **Hull:** two foam-filled PE100 Ø315 SDR41 pipe pontoons, 1.6 m long at ±0.55 m; a PE100 Ø500 barrel, 700 mm tall, joined by submerged HDPE arms. Front and back stay open.
- **Catch:** 40 L basket with a 1 mm mesh bag and a retention cone; 2:1 lifting block; weed grilles at 100 mm gaps; a 3 m boom arm.
- **Pump:** Jebao DCP-8500 brushless (24 V, 65 W, 8,500 L/h) on its own controller at 80%; the pod only switches it. Outlet aims back and down.
- **Power:** 24 V. Two 100 W panels on a 10° deep-green aluminium roof; Victron SmartSolar MPPT 75/15 (VE.Direct); 25.6 V 12 Ah LiFePO4 in a sealed bay in the left pontoon, below the waterline.
- **Smart pod:** ESP32 + A7670C 4G; bubbler level sensing (two air tubes, MPX5010DP, ADS1115); water temperature, turbidity, TDS; tilt (MPU6050); battery-bay leak sensor. Modes: Skim 07:00–18:00, Aerate 03:00–06:00, Hold, Storm, Idle. Uploads every 15 minutes.
- **Bolt-ons (after the pilot):** pH kit with isolator, air pump and diffuser, GPS, floating-mat sensor, spare bag.
- **Mount:** galvanised 75×75×4 mm square post on the jetty, square HDPE sleeve with UHMW pads, storm collar 150 mm above the float line.
- **Look:** black PE hull, deep green #12302F frame and roof, one marigold #E9A23B band at the waterline and roof edge, natural aluminium, etched sponsor plaque with QR, one amber light. Fonts in our materials: Fraunces and Public Sans.
- **Variants:** Dock first (jetties, ghats, temple tanks). Lake (free-floating) waits for a heavier hull or smaller roof. Outfall sits just past a drain mouth, never inside a culvert.
- **Deferred:** dissolved-oxygen probe (about ₹17,700) to the pilot units. **Rejected:** spirulina in the product.

### Physics in one paragraph

The rim is 1.57 m of weir. At 6 m³/h it only needs to sit about 7 mm under the surface. The whole unit floats: when the pump drops the water inside by about 10 cm, the unit rises about 18 mm and the rim settles by itself (25 mm under at rest; trim window 11–52 mm). Mass 121 kg, draft 125 mm, freeboard 190 mm, GM 2.34 m across. Energy: about 816 Wh a day from the roof (600 Wh in the monsoon) against 519 Wh of loads. Free-floating it is safe only to about 23 m/s wind; on the post it rides out a 35 m/s gust with a safety factor of 4.0. Numbers come from `engineering/calcs.py`.

## 3. Money

- **Prototype:** ₹95,496 to build and install (unit ₹87,696 + jetty kit ₹7,800), ₹1,04,943 with bolt-ons, against a ₹75,000 target. 47% of the all-in value is from live listings. At a batch of 10: ₹74,350 a unit with bolt-ons, jetty kit ₹6,500.
- **Unit cost in the model:** ₹74,000 hand-built, ₹66,000 after the rotomould, install ₹8,000.
- **Offers (D14, all + GST):** Adopt-a-WaterHazard CSR sponsorship ₹1.75 lakh a unit in year one (₹1.5 lakh for the first 5 founding sites; 60% on PO/install, 40% on 30-day commissioning), ₹90,000 a year after; outright sale ₹1.4 lakh plus ₹2,500 a month monitoring; festival rental ₹25,000 a unit per event. Model estimate with the new reserves: year-one sponsor margin about 16%, sale margin about 37% (v1 build cost).
- **18-month outlook (Jan 2027 – Jun 2028), founder salary and grants excluded:**

| Scenario | Cash in | Net | Lowest cash | Units |
|---|---|---|---|---|
| Conservative | ₹37.4 lakh | ₹2.9 lakh | −₹5.3 lakh (Dec 2027) | 18 sponsored, 12 sold |
| Base | ₹61.6 lakh | ₹9.6 lakh | −₹5.3 lakh (Dec 2027) | 30 sponsored, 20 sold |
| Stretch | ₹1.23 crore | ₹26.5 lakh | −₹4.8 lakh (Aug 2027) | 60 sponsored, 40 sold |

- **Open pricing decision:** a ₹1.75 lakh sponsorship and ₹1.4 lakh sale would bring the base case back to about ₹18.3 lakh net. Not applied yet.
- Base case cash in is about US$66,000 at ₹93 to the dollar, well short of the US$250,000 goal on its own. Stretch, export versions or licensing the design would be needed to get close.
- `finance/model.py` reproduces these numbers; `--check` fails if the base case drifts.

## 4. Plan and gates

- Jan–Feb 2027: build and bench-test at T-Works. Feb–Mar 2027: 14-day pilot at a jetty.
- Apr–Jun 2027: three pilot units. Aug 2027: first sponsor's five units live.
- Dec 2027: 15 sponsored units; rotomould ordered. Jun 2028: 30 sponsored, 20 sold.
- Gates: 14-day pilot passes; pilots run 30 days without a pump failure; mould waits for 15 units under contract.

## 5. Who to reach (in order)

T-Works (prototyping, Dec 2026) → parts sellers (Jebao distributor or Ubuy, Victron dealer, Robocraze, DigiKey, PE pipe and HDPE fabricators in Jeedimetla / IDA Bollaram) → NIDHI-PRAYAS via IITH i-TIC (grant, from Dec 2026) → company registration and DPIIT → Yacht Club of Hyderabad (pilot host) → Dhruvansh (floating wetlands) → CIPET (materials) → Startup India Seed Fund incubators (from Oct 2027) → T-SIG → CSR sponsors (Nexus Select, GEF India and others) → HYDRAA → HMDA, GHMC and the new city corporations → gated communities → rotomoulders.

## 6. Artifacts

- Doc: https://claude.ai/artifact/DvgnjPuxbMzvYCJoa54gHV
- Sheet: https://claude.ai/artifact/PCFSPZvTZDtGAM2Y3sTcqv
- Deck: https://claude.ai/artifact/A6y7gSrMhhseM5nZMgZME7
- Product sheet (v1 look and drawings): https://claude.ai/artifact/KYSdkp8EF5LQjMhC3AUNvf
- Repo layout and conventions: see `README.md` and `docs/HANDOFF.md`.

## 7. Later features (after the MVP)

Camera that counts the catch by brand (sells data to brand owners for EPR), quiet skimmer for resort pools, marina version, low-cost kit for village tanks, pond aerator and monitor for fish and shrimp farms, lake-wide water-quality network, FloodLight outfall node.
