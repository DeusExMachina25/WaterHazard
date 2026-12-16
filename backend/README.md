# Backend

Supabase (Postgres plus two Edge Functions) and a Telegram bot for crew alerts. The free tiers of both cover the prototype and the first pilots.

**Status:** written and tested with an in-memory database and a fake Telegram (23 tests, plus an SQL smoke test on Postgres 16). No Supabase project exists yet, so it has never run on the real platform or talked to a real pod.

## How it works

```
pod (every 15 min) ──POST reading + x-device-key──▶ ingest ──▶ readings table
        ▲                                             │
        └──── {"ok":true,"command":"clear"} ◀─────────┤  (one waiting command, if any)
                                                      └──▶ Telegram, if an alert switched on or off

pg_cron (every 5 min) ──▶ check-silence ──▶ Telegram, if a unit has been quiet for 45 min
```

- **ingest** (`supabase/functions/ingest`): checks the pod's key against `devices.key_hash` (SHA-256, compared in constant time), checks the JSON matches what `firmware/src/main.cpp` sends, stores one row in `readings`, and replies. Wrong key or unknown unit: `401`. Malformed reading: `400`.
- **Commands to the pod:** set `devices.pending_command` to `hold`, `storm`, `auto` or `clear`. The next reply carries it once, then the column empties. **Logging an emptying** (a row in `emptyings`) queues `clear` automatically, so the pod leaves Hold and starts skimming again.
- **Alerts:** bag full, pump fault, battery low, leak, tilt, charger error (and the floating-mat bolt-on), plus "stopped reporting" after 45 minutes. One message per reading at most; an alert that stays on isn't repeated every 15 minutes (reminder every 6 hours); a kind that re-appears within 2 hours isn't re-sent (a clogged pump retries every 30 minutes); a "cleared" line follows only alerts the crew was told about. If Telegram is down, the alert is retried on the next reading, and the reading is never lost.
- **check-silence** (`supabase/functions/check-silence`): called by `pg_cron`, protected by a shared secret (`x-cron-secret`).

The logic lives in `supabase/functions/_shared/` as plain functions, so the tests in `supabase/functions/tests/` exercise the same code the platform runs.

| File | What it is |
|---|---|
| `supabase/migrations/…_schema_v1.sql` | Tables: devices, readings, emptyings (was `backend/schema.sql`) |
| `supabase/migrations/…_ingest_and_alerts.sql` | `last_seen_at`, `pending_command`, `alert_chat_id`, `alert_state`, the emptying → clear trigger |
| `supabase/snippets/schedule_silence_check.sql` | One-time SQL that schedules the 45-minute check |
| `supabase/config.toml` | Turns off the platform's login check for the two functions (they check their own keys) |
| `tools/make_device_key.ts` | Makes a device key and the SQL to register the unit |
| `tests/sql_smoke.sql` | CI applies the migrations to Postgres and runs this |

## Run the tests (no accounts needed)

Install [Deno](https://docs.deno.com/runtime/getting_started/installation/) once, then from `backend/`:

```bash
deno task test     # 23 tests: keys, payload, commands, alerts, silence
deno task check    # type-check the functions
```

CI runs the same thing on every pull request that touches `backend/` (`.github/workflows/backend.yml`).

## Set it up for real (about 30 minutes)

You need: a laptop with Node.js (for `npx`) and Deno, a phone with Telegram. Nothing here costs money.

### 1. Make the Telegram bot (5 minutes, on your phone)

1. In Telegram, open a chat with **@BotFather** (the blue tick one) and send `/newbot`.
2. Give it a name (e.g. `WaterHazard Alerts`) and a username ending in `bot` (e.g. `waterhazard_alerts_bot`).
3. BotFather replies with a **token** like `123456789:AA…`. Treat it like a password: don't paste it in chats, commits or screenshots.
4. Open your new bot and send it any message, e.g. `hi`. (A bot can only message people who wrote to it first.)
5. In a browser, open `https://api.telegram.org/bot<TOKEN>/getUpdates` (your token in place of `<TOKEN>`). Find `"chat":{"id":` followed by a number. That number is your **chat id**.
   - For a crew group: add the bot to the group, send a message there, reload the page. Group ids start with `-`.

### 2. Make the Supabase project (10 minutes)

1. Sign up at [supabase.com](https://supabase.com) (GitHub login is fine) and create a project. Pick the **Mumbai (ap-south-1)** region, the closest to Hyderabad. Save the database password in a password manager.
2. On your laptop, from the repo's `backend/` folder:

```bash
npx supabase login                       # opens the browser once
npx supabase link --project-ref <ref>    # <ref> is the code in your project's URL: https://<ref>.supabase.co
npx supabase db push                     # creates the tables from supabase/migrations/
```

### 3. Deploy the functions and set the secrets

```bash
npx supabase functions deploy ingest
npx supabase functions deploy check-silence

npx supabase secrets set TELEGRAM_BOT_TOKEN=<token from BotFather>
npx supabase secrets set TELEGRAM_CHAT_ID=<your chat id>
npx supabase secrets set CRON_SECRET=$(openssl rand -hex 32)   # note this value for step 5
```

Supabase supplies the project URL and its secret key to the functions by itself. Optional tuning (minutes): `ALERT_OFFLINE_AFTER_MIN` (45), `ALERT_COOLDOWN_MIN` (120), `ALERT_REMIND_MIN` (360, `0` turns reminders off).

### 4. Register the unit and give the pod its key

```bash
deno task key waterhazard-dock-01 "Bench test, T-Works" dock
```

This prints two things. Paste the `#define` lines into `firmware/include/config.h` (git-ignored; copy it from `config.example.h` first, and set `INGEST_URL` to `https://<ref>.supabase.co/functions/v1/ingest`). Run the `insert into devices …` line in the Supabase **SQL editor**. The database only ever sees the hash of the key.

To send one unit's alerts somewhere else (say, the crew lead for that lake): `update devices set alert_chat_id = '<chat id>' where id = 'waterhazard-dock-01';`

### 5. Schedule the 45-minute check

In the Supabase dashboard: **Database → Extensions**, switch on `pg_cron` and `pg_net`. Then open `supabase/snippets/schedule_silence_check.sql`, put in your project URL and the `CRON_SECRET` from step 3, and run it in the SQL editor. Don't commit the filled-in copy.

### 6. Try it with curl (no pod needed)

```bash
URL=https://<ref>.supabase.co/functions/v1/ingest
KEY=<the DEVICE_KEY from step 4>

# A normal reading: expect {"ok":true}
curl -s -X POST "$URL" -H "content-type: application/json" -H "x-device-key: $KEY" \
  -d '{"device":"waterhazard-dock-01","fw":"v1.0.0","uptime_s":3600,"mode":"skim","alerts":[],
       "level_delta_mm":101,"tilt_deg":1.2,"leak":false,"water_c":26.4,"turbidity_v":1.8,
       "tds_ppm":410,"batt_v":26.6,"batt_a":1.4,"pv_w":118,"yield_today_wh":342,
       "charger_state":3,"charger_err":0,"csq":18}'

# A full bag: expect {"ok":true} and a Telegram message on your phone
curl -s -X POST "$URL" -H "content-type: application/json" -H "x-device-key: $KEY" \
  -d '{"device":"waterhazard-dock-01","mode":"hold","alerts":["bag_full"],"level_delta_mm":186,"batt_v":26.1}'

# A wrong key: expect HTTP 401
curl -s -o /dev/null -w "%{http_code}\n" -X POST "$URL" -H "x-device-key: wrong" \
  -d '{"device":"waterhazard-dock-01","mode":"idle"}'

# Log an emptying in the SQL editor, then send the normal reading again: the reply is {"ok":true,"command":"clear"}
#   insert into emptyings (device_id, wet_kg) values ('waterhazard-dock-01', 2.4);
```

Then go back to normal readings and you'll get "🟢 Cleared: Bag full". Stop sending for 45 minutes and you'll get "Stopped reporting".

## Things to know

- **Keys:** one per unit. If one leaks, run `deno task key` again for that unit, update its `key_hash` and re-flash the pod.
- **Row level security** is on for every table with no policies yet, so the public API keys can read nothing. Only the functions (secret key) read and write. Sponsor and dashboard logins come with their own read policies later.
- **Commands can be lost** if the 4G reply drops after the server sent it. The crew can set `pending_command` again; the pod's own logic stays safe either way.
- **Free-tier limits:** a Supabase free project can pause after a week without activity. Regular readings should keep it awake, but check the dashboard during the first quiet week (e.g. before the pod is built). One unit makes about 35,000 rows a year, tiny for Postgres.

## MVP (this) and later

**Now:** store readings and emptyings, send commands, Telegram alerts with de-duplication, the 45-minute silence alert.

**Later:** a crew page (log an emptying with a photo from the phone, which also sends `clear`); sponsor logins that see only their units; WhatsApp alerts via Meta's Cloud API (another `Notifier` in `_shared/telegram.ts`); the sponsor's monthly PDF report; a daily summary message; lake-wide water-quality maps and a paid data feed for lake agencies; Outfall water levels for FloodLight.
