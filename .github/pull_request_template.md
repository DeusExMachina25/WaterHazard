## What changed and why

<!-- One or two sentences. Link the issue: "Closes #12". -->

## Area

- [ ] hardware
- [ ] firmware
- [ ] backend
- [ ] finance
- [ ] docs
- [ ] outreach

## Checklist

- [ ] CI is green (finance, engineering, bom, firmware)
- [ ] **docs/HANDOFF.md** updated (where things stand), or not needed because: …
- [ ] **docs/CHANGELOG.md** updated (what changed), or not needed because: …
- [ ] Anything costly to reverse has a paragraph in **docs/DECISIONS.md**
- [ ] Numbers changed in code first (`engineering/calcs.py`, `hardware/bom_v1.py`, `finance/model.py`), then copied to the doc, sheet and deck
- [ ] After a finance change: `python finance/model.py --check` passes
- [ ] No prices changed without the founder's OK
- [ ] No secrets: device keys only in `firmware/include/config.h`, others only in `.env`
- [ ] Estimates are labelled as estimates; nothing is called "measured" until a bench or tank test confirms it

## How it was checked

<!-- Commands run, bench or tank test, screenshots. -->
