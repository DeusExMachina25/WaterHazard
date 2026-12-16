-- WaterHazard backend, design v1 (Postgres on Supabase)
-- Apply with the Supabase SQL editor or `supabase db push` once the project exists.

create table if not exists devices (
  id            text primary key,              -- matches DEVICE_ID in firmware config.h
  variant       text not null check (variant in ('lake', 'outfall', 'dock')),
  site_name     text not null,                 -- e.g. 'Yacht Club jetty, Hussain Sagar'
  sponsor       text,                          -- company that adopted the unit, if any
  key_hash      text not null,                 -- sha256 of the device key; never store the key itself
  installed_on  date,
  created_at    timestamptz not null default now()
);

create table if not exists readings (
  id              bigint generated always as identity primary key,
  device_id       text not null references devices(id),
  recorded_at     timestamptz not null default now(),
  fw              text,                        -- firmware version, e.g. 'v1.0.0'
  mode            text check (mode in ('skim', 'aerate', 'hold', 'storm', 'idle')),
  alerts          text[] not null default '{}',-- bag_full, pump_fault, leak, low_battery, tilt, charger_error, mat
  level_delta_mm  real,                        -- how far the water inside sits below the lake (bubbler)
  tilt_deg        real,
  leak            boolean,
  water_c         real,
  turbidity_v     real,                        -- volts until the sensor is calibrated to NTU
  tds_ppm         real,
  ph              real,                        -- empty until the pH bolt-on is fitted
  do_mg_l         real,                        -- empty until the oxygen probe arrives with the pilot units
  batt_v          real,                        -- from the Victron charger over VE.Direct
  batt_a          real,                        -- negative while the battery discharges
  pv_w            integer,
  yield_today_wh  integer,
  charger_state   integer,                     -- 0 off, 3 bulk, 4 absorption, 5 float
  charger_err     integer,
  mat_mm          integer,                     -- bolt-on floating-mat sensor
  csq             integer,                     -- 4G signal, 0-31
  lat             double precision,            -- bolt-on GPS, free-floating sites only
  lng             double precision
);

create index if not exists readings_device_time on readings (device_id, recorded_at desc);
create index if not exists readings_open_alerts on readings (device_id, recorded_at desc) where alerts <> '{}';

-- Emptying log: what the crew removed, for the sponsor's monthly CSR report.
-- The crew weighs each bag; the pod itself can't weigh floating plastic.
create table if not exists emptyings (
  id            bigint generated always as identity primary key,
  device_id     text not null references devices(id),
  emptied_at    timestamptz not null default now(),
  wet_kg        real not null,
  plastic_share real,                          -- 0-1, from a quick sort on site
  notes         text,
  photo_url     text
);

-- Row level security: devices write only through the ingest function (service role);
-- the dashboard reads through signed-in users. Add per-sponsor read policies later.
alter table devices   enable row level security;
alter table readings  enable row level security;
alter table emptyings enable row level security;
