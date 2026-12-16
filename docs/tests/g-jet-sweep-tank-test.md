# Tank test: does design G's jet sweep move trash in a calm?

**Status:** planned, not run. Chosen by the founder on 2026-12-16 ("Tank-test the jet sweep first").
**Why:** design G scores 86 on the comparison only if two jets along the booms push floating trash about 3 m to the cage in still air. If they don't, G is just option C (score 78). This test decides that for about ₹5,000 before any build money moves.
**Model numbers** come from `engineering/options.py` (`jet_sweep()`). They are textbook round-jet estimates, not measurements.

| Prediction (options.py) | Value |
|---|---|
| Flow, two nozzles | 3.0 m³/h (1.5 each) |
| Nozzle bore, exit speed | 22 mm, 1.1 m/s |
| Surface current at 1 / 2 / 3 m | about 15 / 7 / 5 cm/s |
| Pump power | about 10 W |

## Where

Any still water at least 4 m long, 2 m wide and 0.4 m deep, indoors or out of the wind: the T-Works tank if it is big enough, a society or club pool before opening hours, or a tarpaulin fish-farming pond. Wind over 1 m/s spoils the result, so test early morning and note the wind.

## Parts (about ₹5,000, estimates, not quotes)

| Part | Est. ₹ |
|---|---|
| 12 or 24 V DC fountain or solar pond pump, about 3 m³/h, with its controller | 2,500 |
| 8 m of 32 mm PVC pipe, a tee, two 32→22 mm reducers as nozzles, elbows, clamps | 800 |
| Two 3 m booms: 110 mm PVC pipe, capped (or pool noodles tied to a rope) | 1,200 |
| A plastic mesh crate as the cage, with a screened intake hose to the pump | 300 |
| Test floats: 50 bottle caps, 20 strips of plastic film, 10 small PET bottles, a handful of leaves, 10 oranges as drifters | 200 |
| A borrowed 12 V battery or bench supply, a cheap inline power meter | (borrow) |
| Masking tape for 0.5 m marks on the booms, a stopwatch, a phone on a pole for overhead video | (have) |

## Set-up

1. Float the booms in a V, each at 30° off the centreline, with the crate at the point (as in option C: a 0.5 m mouth).
2. Run the pipe along the top of each boom to a nozzle at its far end, aimed along the boom toward the crate, with the nozzle just under the surface (about 20 mm).
3. The pump draws from inside the crate through its screen, so the water just circulates.
4. Mark the booms every 0.5 m. Film from above.

## Runs (do each one three times)

1. **Jet speed.** Pump on. Drop an orange 0.5 m in front of a nozzle and time it over each 0.5 m mark. Record speed at about 1, 2 and 3 m.
2. **Sweep, jets off (control).** Scatter 50 caps and 10 film strips in a 0.3 m band along both booms. Count how many reach the crate after 5, 10 and 15 minutes.
3. **Sweep, jets on.** Same scatter, pump on. Same counts.
4. **Middle of the V.** Scatter 20 items in the open middle of the V, jets on. Count at 15 minutes. (Reported, not part of pass or fail.)
5. **Retention.** With the crate full, switch the pump off for 10 minutes and count anything that floats back out.
6. **Power.** Read volts and amps on the meter while pumping.

## Pass or fail

| Check | Pass if |
|---|---|
| Surface speed 2 m from the nozzle | at least 5 cm/s (model says 7) |
| Boom-band items reaching the crate in 15 min, jets on | at least 80% |
| Same, jets off | under 20% (proves the jets did it) |
| Pump power | 15 W or less |
| Items escaping in 10 min with the pump off | none |

**If it passes:** G keeps its calm-catch score of 4 (86 overall). Record the measured speeds in `engineering/options.py` next to the predictions, and propose G add-ons for the option C build in `docs/BUILD_PLAN.md` (PR #11), including a firmware jet mode.

**If it fails:** try once each: nozzles 10 mm higher or lower, a third nozzle halfway along each boom, or 50% more flow. If it still fails, set G's calm-catch score to 2 in `options.py` (G becomes 78, below C) and drop G.

## Results

| Date | Site | Wind | Speed at 1 / 2 / 3 m | Reached crate, off / on | Middle of V | Escaped | Watts | Verdict |
|---|---|---|---|---|---|---|---|---|
| | | | | | | | | |
