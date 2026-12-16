# Firmware: smart pod, design v1

ESP32 code that runs the pump modes, reads the sensors and the solar charger, raises alerts and posts one JSON reading every 15 minutes over 4G.

**Status:** written, not yet run on hardware. CI builds it for the ESP32 on every pull request, twice: `waterhazard-pod` (no bolt-ons) and `waterhazard-pod-boltons` (every `HAS_*` switch on). CI also runs the VE.Direct byte-stream test in `test/host/`. Nothing replaces the bench.

## How the code is laid out

| File | What it does |
|---|---|
| `src/main.cpp` | The modes (Skim, Aerate, Hold, Storm, Idle), the alerts and the 15-minute report |
| `src/sensors.h` | Bubbler level, water temperature, turbidity, TDS, pH, tilt, leak, GPS and mat sensor |
| `src/vedirect.h` | Reads the Victron charger: battery volts and amps, solar watts, charge state, errors |
| `src/modem.h` | A7670C AT commands: network clock and the HTTP POST |
| `src/settings.h` | Loads `include/config.h`, or `config.example.h` when there is none (CI) |
| `include/config.example.h` | Pins, schedule, thresholds and which bolt-ons are fitted |
| `test/host/` | VE.Direct byte-stream test that runs on a laptop with g++ (a tiny Arduino stand-in) |

The pod decides on its own; the cloud only listens. The server can answer a reading with `{"command": "hold" | "storm" | "auto" | "clear"}`; the crew sends `clear` after emptying the bag.

## Set up

```bash
pip install platformio
cp include/config.example.h include/config.h   # device key, APN, and set HAS_* for fitted bolt-ons
pio run -e waterhazard-pod -t upload && pio device monitor
```

Run the charger-reader test from the repo root (no ESP32 needed):

```bash
g++ -std=c++17 -Wall -Wextra -I firmware/test/host -I firmware/src firmware/test/host/test_vedirect.cpp -o /tmp/test_vedirect && /tmp/test_vedirect
```

Bench keys in the serial monitor: `s` pretends it's 07:00 and clears faults (pump on), `h` holds, `c` clears faults, `r` reports now.

## Wiring

| Part | ESP32 pin |
|---|---|
| A7670C TX / RX | 26 / 27 (Serial1) |
| Victron VE.Direct TX | 16 (Serial2, 19200 baud, read only) |
| I2C SDA / SCL: ADS1115, MPU6050, GPS | 21 / 22 |
| DS18B20 water temperature | 13 (4.7k pull-up) |
| Battery-bay leak sensor | 34 (LOW when wet) |
| Pump supply MOSFET | 25 |
| Air pump MOSFET (bolt-on) | 32 |
| Bubbler purge pump MOSFET | 14 |
| Amber light MOSFET | 23 |
| TDS probe power | 33 |
| JSN-SR04T trigger / echo (bolt-on) | 18 / 19 (1k/2k divider on echo) |

ADS1115 channels: A0 bubbler (MPX5010DP through a 10k/20k divider), A1 turbidity (same divider), A2 TDS, A3 pH. Check whether your charger's VE.Direct port is 3.3 V or 5 V; on a 5 V port, put a divider on the TX line, and never power the pod from the port.

## Bench steps

1. **Charger:** connect VE.Direct only; the first readings should show battery volts within 0.1 V of a multimeter.
2. **Bubbler:** with both tube tips in one bucket at the same depth, the level should read 0 ± 5 mm. Lower one tip 100 mm: it should read about 100 mm.
3. **Self-setting rim:** in the tank, run the pump (key `s`); the level should settle near 100 mm, and a ruler on the hull should show the unit rising about 18 mm.
4. **Bag full and pump fault:** cover the bag with a cloth until `bag_full` fires; pinch the pump intake until `pump_fault` fires.
5. **Tilt and leak:** tilt the pod to 20°; wet the leak sensor. Both should alert and stop the pump.
6. **pH (bolt-on):** dip in buffer 7, note the volts; dip in buffer 4, note the volts; put both into `WaterSensors::ph()`.
7. **Modem by hand:** with a USB-serial adapter, check `AT`, `AT+CPIN?`, `AT+CSQ` and `AT+CCLK?` answer before trusting the code's HTTP steps.

## Not yet in v1

Over-the-air updates, deep sleep at night, storing readings offline when there's no signal, the dissolved-oxygen probe, and a custom PCB in place of the dev boards (planned for the pilot units).
