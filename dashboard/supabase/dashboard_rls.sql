-- Companion RLS policies and safe public view for the WaterHazard Dashboard.
-- Run after backend/supabase/migrations/20261216000000_schema_v1.sql and 20261216000100_ingest_and_alerts.sql.

-- Authenticated operators (signed in via Supabase Auth) can read telemetry, log emptyings,
-- and queue pod commands (hold / storm / auto / clear).
drop policy if exists "authenticated read devices" on devices;
create policy "authenticated read devices"
  on devices for select
  to authenticated
  using (true);

drop policy if exists "authenticated queue command" on devices;
create policy "authenticated queue command"
  on devices for update
  to authenticated
  using (true)
  with check (true);

drop policy if exists "authenticated read readings" on readings;
create policy "authenticated read readings"
  on readings for select
  to authenticated
  using (true);

drop policy if exists "authenticated read emptyings" on emptyings;
create policy "authenticated read emptyings"
  on emptyings for select
  to authenticated
  using (true);

drop policy if exists "authenticated insert emptyings" on emptyings;
create policy "authenticated insert emptyings"
  on emptyings for insert
  to authenticated
  with check (true);

-- Public QR Sponsor Impact view: omits sensitive key_hash and alert_chat_id.
create or replace view public_station_summary as
select
  id,
  variant,
  site_name,
  sponsor,
  installed_on,
  last_seen_at
from devices;

grant select on public_station_summary to anon, authenticated;
