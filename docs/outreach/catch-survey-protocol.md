# Two-week manual catch survey (protocol)

> **Status:** protocol, ready to run. No hardware needed. Cost about ₹12,000 for three sites (estimate; line in `finance/grant_budget.py`).
>
> **Why do this first?** The biggest commercial risk is that a unit catches only a few kilos a day. This survey measures, by hand, what floats into an opening the same width as WaterHazard's intake, at the actual sites we would sell to, **before** we spend ₹1 lakh on the prototype. It also gives the pilot letter, the founding offer and the grant application real numbers instead of estimates.

## 1. What we measure

For each site, every day for 14 days:

- **Items:** how many floating items drift into a 1.6 m-wide opening, by type.
- **Weight:** the drained wet weight of those items, in kg.
- **Conditions:** wind direction and strength, recent rain, time of day, anything unusual (festival, cleanup drive, weed bloom).
- **Living things:** any fish, frogs, turtles or birds that end up in the catch (all released at once).

**Question it answers:** at this site, would a WaterHazard catch **at least 1 kg a day** (the pilot gate) and enough items to make a monthly report worth sponsoring?

## 2. Choose three candidate sites

Pick three different kinds, so we learn which is worth selling to:

| Slot | Kind of site | Example candidates (yours to confirm) | Permission from |
|---|---|---|---|
| A | Club jetty on a big lake | **[Yacht Club jetty, Hussain Sagar]** | Club secretary |
| B | Private or campus water | **[gated-community pond / campus lake / lakeside resort]** | Estate manager |
| C | Public edge or outfall mouth (from the bank, never inside a drain) | **[a ghat, or a corner near a drain mouth at a restored lake]** | Lake authority or local corporator, if needed; stay on public paths |

For each site, choose the **downwind corner** where litter visibly gathers, as you would for a real unit. Record GPS, a photo of the spot, and the usual afternoon wind direction.

## 3. The survey frame (what you build)

A floating **funnel boom** that copies the unit's mouth:

- Two lengths of 63 mm PVC or PE pipe (capped, so they float), about **3 m each**, tied in a V with a **1.6 m opening** facing open water and a **0.5 m gap** at the narrow end.
- A **1 mm mesh bag** (same as the unit's) or a fine laundry bag tied across the narrow end.
- A 150 mm mesh skirt hanging under each arm so trash can't slip under.
- Tied to a jetty post, a stake or a tree. Never across a channel, never where boats pass, never inside a drain or culvert.

Materials: pipe, caps, rope, mesh, cable ties. About ₹1,500 a frame (estimate).

## 4. Daily routine (about 20 minutes a site)

Same time every day, ideally **[5–6 pm]** so it covers a full day of afternoon wind.

1. **Photograph** the frame and bag before touching it.
2. **Lift the bag** and tip it onto a tarp. Leave it 5 minutes to drain.
3. **Release** anything alive. Note it.
4. **Sort and count** into these groups (one row per collection in `catch-survey-log.csv`):
   PET bottles · other rigid plastic · plastic bags and film · foam (thermocol) · multilayer packets (chips, gutka) · cups and plates · cloth · flowers, puja and organic offerings · natural (leaves, sticks, weed) · other.
5. **Weigh** plastics together and organics together, using a hanging scale and a bucket (tare the bucket).
6. **Note conditions:** wind (calm / light / strong, and from where), rain in the last 24 h (yes/no), anything unusual.
7. **Bag the waste** and hand it to the site's waste stream or a recycler. Note where it went.
8. **Re-set the bag.**

If you can only visit every other day, that is fine: record the hours since the last empty and the analysis will divide by it.

## 5. Kit (per survey team)

Hanging scale (50 kg, 10 g steps) · 2 buckets · tarp · long-handled net · 3 pairs of thick gloves · tongs · bin bags · hand sanitiser · phone with the log sheet · life jacket for anyone on a jetty edge · first-aid kit.

## 6. Safety rules

- **Never alone** at the water. Two people at every collection.
- **Gloves on**, always. Lake and drain water carries sewage. Wash hands before eating or touching your face. Tetanus up to date; consider typhoid and hepatitis A vaccines for the outfall site.
- **Sharps:** use tongs for glass, needles or blades; put them in a rigid bottle.
- **No one enters the water.** Everything is done from the jetty or bank.
- **Life jacket** for anyone working at a jetty edge.
- Stop and leave if the weather turns, or if anyone at the site asks you to.

## 7. People and cost (estimate)

- You plus one helper, three sites, 14 days. A helper at ₹300 a visit × 42 visits ≈ ₹12,600, or ask two students from a college environment club (and credit them in the report).
- Frames ₹4,500, kit ₹3,000, travel ₹3,000. **Total about ₹12,000** if students help, about ₹23,000 with a paid helper.

## 8. How to read the results

For each site, after 14 days:

- **Median kg per day** (median, not average, so one festival day doesn't skew it) and the busiest day.
- **Items per day** by type, and the top three types (these are the sponsor's story).
- **Effect of wind:** compare downwind days with other days.
- **Decide:**
  - **≥ 1 kg a day median:** strong site. Use these numbers in the pilot letter and founding offer.
  - **0.3–1 kg a day but lots of items:** sellable on items and water data, not on weight. Fine for clubs; harder for CSR.
  - **< 0.3 kg a day and few items:** don't sell a unit here. Try a different corner or a different kind of site.

**Honest caveat:** a passive boom catches what wind and current bring it. The pumped unit should pull in more from the surface around it, but how much more is a design estimate until the pilot measures it. Report the survey as "what reaches a 1.6 m opening", not "what WaterHazard will catch".

## 9. Outputs

- Filled `catch-survey-log.csv` per site (copy the template; keep raw photos in a shared folder).
- A one-page summary per site: the median, the top items, two photos. These go into the founding-site offer, the pilot letter and section 3 of the NIDHI-PRAYAS outline.
- Later, the same categories feed the `emptyings` table in `backend/schema.sql`, so survey numbers and live-unit numbers can be compared directly.
