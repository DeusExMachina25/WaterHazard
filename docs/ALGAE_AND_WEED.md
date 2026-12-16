# Seaweed, Algae & Biofouling Hardening Spec (Design v1)

Approved additions to handle floating macrophytes (water hyacinth, *Sargassum* wrack, duckweed), filamentous string algae, microscopic cyanobacterial blooms, and tropical biofouling without starving the weir or fouling telemetry probes.

## 1. Mechanical Hardening (`+₹1,000` prototype / `+₹750` production)

Added to `hardware/bom_v1.py`:
- **Sloped front weed grille (`30–45°` backward rake):** Replaces a vertical bar grille so heavy interlocking hyacinth or seaweed mats deflect around the hull rather than pinning flat across the mouth. Keep `HAS_MAT_SENSOR` (`JSN-SR04T`) to alert crew when a mat stalls.
- **Black HDPE light-shield probe tube (`₹400`):** Submerged dark pipe housing around the turbidity, TDS, and pH probes blocks direct sunlight and slows periphyton biofilm growth on optical/glass sensor faces.
- **Stainless pump-intake pre-screen cage (`₹600`):** Rigid mesh guard around the Jebao DCP-8500 suction port stops stray string-algae strands from wrapping the impeller.

## 2. Two-Grade Catch Bag Kit & Swap/Sun-Dry SOP

- Standardize on **two mesh grades**:
  - **`1 mm` urban litter bag** (captures wrappers, cigarette butts, fragments, flowers).
  - **`4 mm` algae/duckweed-season bag** (lets small duckweed pass without instant blinding while retaining bottles, wrappers, and bulky debris).
- **2-bag rotation SOP:** Crew never scrubs a slimy bag at the jetty. Swap the pulled bag for a dry spare (`₹400` / `₹300` prod) and sun-dry the fouled bag between visits so UV and drying kill biofilm completely.
- **30-second probe wipe:** Every emptying log includes wiping the turbidity, TDS, and pH sensor faces clean.

## 3. T-Works Tank Test Protocol: Pulse-Rest Mesh Sloughing

- Before committing changes to `firmware/src/main.cpp`, test **pulse-rest sloughing** in the T-Works tank under simulated film and string-algae blinding:
  - When `level_delta_mm` climbs rapidly (e.g., `> 140 mm`) while skimming, pause the pump for **60–90 s** so barrel water backfills through the mesh and relaxes pinned film/algae before resuming.
  - Log whether drawdown drops meaningfully after rest; if effective, implement as a configurable cooldown before `BAG_FULL_MM` (`180 mm`) triggers a crew Hold.

## 4. `algal_bloom_risk` Derived Alert Rule (Backend & Dashboard)

Microscopic cyanobacteria (`2–50 µm`) cannot be strained by a `1 mm` skimmer mesh, but blooms leave a clear multi-sensor signature once the `pH` and `DO` bolt-ons are active alongside night aeration (`03:00–06:00`):
- **Trigger (`algal_bloom_risk`):**
  `turbidity_v < 1.8` (high turbidity, site-calibrated) **AND** (`ph > 8.6` daytime photosynthetic CO₂ draw **OR** `do_mg_l < 4.0` pre-dawn oxygen sag).
- **Clear hysteresis:**
  `turbidity_v >= 2.0` **OR** (`ph <= 8.3` AND `do_mg_l >= 4.8`).

## 5. Golf / Resort / Export Ultrasonic Roadmap (`AUX_24V`)

- Keep the pod's 4th 24 V MOSFET channel (`AUX_24V`) reserved on the switch/PCB layout for a future **10–15 W solar ultrasonic cyanobacteria-control transducer** (120–180 Wh/day over 12 h, fitting within v1's ~297 Wh average daily solar surplus).
- Targets high-margin Golf Water Hazards, luxury resorts, and marinas in the export tier (`finance/model.py`).
