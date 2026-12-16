# Decisions

One entry per decision that would be costly to reverse. Newest first.

### D14 · 2026-12-16 · New prices: ₹1.75 lakh sponsorship, ₹1.4 lakh sale (+ GST), 60/40 terms, full reserves
Settles D12. **The founder chose ₹1.75 lakh / ₹1.4 lakh on 2026-12-16** (decision card, "Use ₹1.75L / ₹1.4L instead"), rejecting the ₹1.85 lakh / ₹1.45 lakh first proposed in PR #12. In `finance/model.py`: Adopt-a-WaterHazard year one ₹1,75,000 + 18% GST, with ₹1,50,000 + GST kept for the first 5 founding sites; outright sale ₹1,40,000 + GST; monitoring stays ₹2,500 a month (a rise to ₹3,000 was not approved). Domestic terms move from 50/50 (+6 months) to 60% on PO/install and 40% on 30-day commissioning acceptance. Reserves added that the model lacked: ₹3,800 a month crew service (was ₹2,600), 8% warranty reserve on build cost, ₹350 a month insurance per live sponsored unit, 5% sales commission on CSR and export revenue. Base case: ₹78.6 lakh in, ₹18.7 lakh net, lowest −₹4.5 lakh in Aug 2027 (was ₹61.6 lakh / ₹9.6 lakh / −₹5.3 lakh). All prices are quoted "+ GST": GST-inclusive quoting would cut base net to ₹7.1 lakh. **Still an unapproved assumption:** the Golf/Resort/Marina export tier (US$6,500 + US$65 a month, 25 units in months 9–18). It only feeds the "Global / Premium" and "Stretch" scenarios, not the base case, and has no buyer evidence yet.

### D13 · 2026-12-16 · Rename the product from NeerBin to WaterHazard
The founder renamed the product to WaterHazard across the whole project: docs, code comments, firmware (`env:waterhazard-pod`, default `DEVICE_ID "waterhazard-dock-01"`), the schema header, drawings and diagrams. The sponsorship becomes "Adopt-a-WaterHazard". Numbers did not change. Costly to reverse once plaques are etched, the GitHub repo is named and units report under the new device IDs. **Still open:** a trademark search (Class 7/9/37/42). "Water hazard" is a common golf and safety phrase, so a plain word mark may be hard to register; a stylised mark or a distinctive tagline may be needed. Planned GitHub repo name changes from `neerbin` to `waterhazard`.

### D12 · 2026-12-13 · Keep prices, flag the margin squeeze
Design v1 raises the hand-built unit to about ₹74,000 (was ₹60,000), ₹66,000 after the rotomould (was ₹50,000), and an install to ₹8,000 (was ₹5,000). At today's prices the base case nets ₹9.6 lakh over 18 months instead of ₹19.7 lakh, and sponsor year-one margins fall to 25–30%. Raising the sponsorship to ₹1.75 lakh and the sale to ₹1.4 lakh would bring the base case back to about ₹18.3 lakh. **Open: a pricing decision for the founder;** the sheet and `finance/model.py` keep the current prices until then.

### D11 · 2026-12-13 · Over the ₹75,000 prototype target, on purpose
Building and installing v1 costs ₹95,496 (₹1,04,943 with bolt-ons). Getting near ₹78,000 would mean a floating jetty instead of the post and a basic charger with no data port. Rejected, because those are the parts that keep it upright in a storm and let it report its own battery.

### D10 · 2026-12-13 · 24 V system, battery in a cool bay below the waterline
A 25.6 V 12 Ah LiFePO4 pack sits in the left pontoon behind a screw hatch, with a leak sensor; the water keeps it near lake temperature. 24 V halves the current of a 12 V system for the same pump. Rejected: the battery in the pod box under the roof (too hot in April and May).

### D9 · 2026-12-13 · Brushless DC pump, switched on and off by the pod
A Jebao DCP-8500 (24 V, 65 W, 8,500 L/h) on its own controller, set to 80%. Bilge pumps are made for short runs, not 11 hours a day. The pod only switches its supply; the floating body makes a fixed speed good enough. Rejected: speed control from the ESP32 (the controller's control input is not documented).

### D8 · 2026-12-13 · Dock first; free-floating waits for a heavier hull
The 1.35 m² roof is a sail. Free-floating, the unit is safe only to about 23 m/s wind, and Hyderabad's design wind speed is 44 m/s. On a 75 mm square galvanised post with a sleeve and storm collar it can't tip, spin or lift, and the post holds a 35 m/s gust with a safety factor of 4.0. The Lake (free-floating) variant waits for more ballast or a smaller roof.

### D7 · 2026-12-13 · Bubbler level sensing instead of a load cell
A load cell weighs the bag in water, where floating plastic weighs almost nothing. Two air tubes, one inside the barrel and one in the lake, read the level difference instead: inside 18 cm below the lake while pumping means the bag is full; within 2 cm means the pump isn't moving water. The crew weighs each bag at emptying for the sponsor report.

### D6 · 2026-12-13 · The whole unit floats, so the rim sets itself
The pump drops the water inside the barrel by about 10 cm; the lost weight lifts the unit about 18 mm, and the rim settles about 7 mm under the surface, skimming only the top layer where floating trash lives. v0's 2–5 cm rim would have pumped mostly clean water. This also avoids Seabin's patented floating tube that slides inside the bin. Rejected: a sliding or adjustable crest.

### D5 · 2026-12-13 · Sell year-one sponsorships before outright units
Companies pay ₹1.5 lakh per unit for year one (half at install, half at six months), then ₹90,000 a year. CSR budgets move faster than municipal tenders and the sponsor gets a monthly report for their CSR filing. Outright sale (₹1.25 lakh + ₹2,500 a month) is the second offer for gated communities, resorts and clubs. Rejected: earning from EPR plastic credits (only ₹870–1,500 a tonne).

### D4 · 2026-12-13 · No unit inside a culvert or drain throat
A floating bin there could slow storm flow and raise flood risk. The Outfall variant sits just past the drain mouth, inside a short boom pen in open water.

### D3 · 2026-12-13 · Defer the dissolved-oxygen probe to the pilot units
A lab-grade DO probe costs about ₹17,700. The prototype proves the skimmer, power and alerts; aeration runs on a schedule until the probe arrives.

### D2 · 2026-12-13 · Spirulina is not part of the product
Spirulina needs pH 9.5–11 and a protected culture; open lake water would contaminate it within days. The green collar uses a floating wetland of native plants instead. Spirulina moves to the Liquid Trees R&D track.

### D1 · 2026-12-13 · Side floats, open front
A square pontoon would block trash from reaching the rim. Floats sit only at the sides, so the front and back stay open. (v0 used four 50 L HDPE cans; v1 uses two foam-filled 315 mm PE100 pipe pontoons.)
