# Backend

**Plan:** Supabase (Postgres + an Edge Function). The free tier covers the prototype and the first pilots.

- `schema.sql`: tables for devices, readings and emptying logs. Row level security is on from the start.
- **Ingest (to build):** an Edge Function at `/functions/v1/ingest` that checks the `x-device-key` header against `devices.key_hash`, then inserts one row into `readings`. Devices never get database keys.
- **Commands back to the pod:** the ingest reply can carry `{"command": "hold" | "storm" | "auto" | "clear"}`. The crew app sends `clear` after an emptying, so the pod restarts skimming.
- **Alerts (to build):** when a reading's `alerts` array gains `bag_full`, `pump_fault`, `leak`, `low_battery`, `tilt` or `charger_error`, message the crew lead on Telegram or WhatsApp. If a unit stops reporting for 45 minutes, alert too.

## MVP

Store readings, store emptying logs (the crew weighs each bag), send the bag-full and fault alerts.

## Later

Sponsor logins that see only their units; a monthly CSR report generated as a PDF; lake-wide water-quality maps; a feed of Outfall water levels for FloodLight.
