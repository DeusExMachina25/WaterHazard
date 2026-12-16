-- Companion RLS policies, safe RPC, and public view for the WaterHazard Dashboard.
-- Run after backend/supabase/migrations/20261216000000_schema_v1.sql and 20261216000100_ingest_and_alerts.sql.

-- Authenticated operators (signed in via Supabase Auth) can read station metadata
-- WITHOUT ever reading sensitive key_hash or crew alert_chat_id columns.
drop policy if exists "authenticated read devices" on devices;
create policy "authenticated read devices"
  on devices for select
  to authenticated
  using (true);

revoke select (key_hash, alert_chat_id) on devices from anon, authenticated;

-- Remove any broad table-level update policy on devices; operators queue pod commands
-- strictly via the queue_device_command() RPC below.
drop policy if exists "authenticated queue command" on devices;

create or replace function queue_device_command(p_device text, p_command text)
returns void
language plpgsql
security definer
set search_path = public
as $$
begin
  if p_command not in ('hold', 'storm', 'auto', 'clear') then
    raise exception 'invalid command: %', p_command;
  end if;
  update devices set pending_command = p_command where id = p_device;
  if not found then
    raise exception 'unknown device: %', p_device;
  end if;
end;
$$;

revoke all on function queue_device_command(text, text) from public, anon;
grant execute on function queue_device_command(text, text) to authenticated;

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
