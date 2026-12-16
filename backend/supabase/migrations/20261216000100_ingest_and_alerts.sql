-- Ingest and alerts (backend v1).
--
-- Adds what the ingest Edge Function and the alert checks need:
--   * readings.uptime_s       the firmware sends it; a drop to near zero means the pod rebooted
--   * devices.last_seen_at    when the last reading arrived, for the 45-minute silence alert
--   * devices.pending_command one command waiting for the pod (hold / storm / auto / clear);
--                             the next reading's reply carries it and the column empties
--   * devices.alert_chat_id   optional Telegram chat for this unit's crew lead; empty means
--                             the project-wide TELEGRAM_CHAT_ID secret
--   * alert_state             one row per unit and alert kind, so each alert is sent once
--                             instead of every 15 minutes

alter table readings add column if not exists uptime_s bigint;

alter table devices
  add column if not exists last_seen_at    timestamptz,
  add column if not exists pending_command text check (pending_command in ('hold', 'storm', 'auto', 'clear')),
  add column if not exists command_sent_at timestamptz,
  add column if not exists alert_chat_id   text;

create table if not exists alert_state (
  device_id          text not null references devices(id) on delete cascade,
  kind               text not null,                  -- bag_full, pump_fault, ..., offline
  active             boolean not null default false,
  raised_at          timestamptz,                     -- when it last switched on
  cleared_at         timestamptz,                     -- when it last switched off
  last_notified_at   timestamptz,                     -- when Telegram last heard about it
  notified_this_raise boolean not null default false, -- so a "cleared" note only follows a sent alert
  detail             text,                            -- short context, e.g. 'inside 186 mm below lake'
  primary key (device_id, kind)
);

alter table alert_state enable row level security;

-- Hand the waiting command to the pod exactly once. Locks the row so two readings
-- arriving together can't both receive it.
create or replace function take_pending_command(p_device text)
returns text
language plpgsql
security definer
set search_path = public
as $$
declare
  cmd text;
begin
  select pending_command into cmd from devices where id = p_device for update;
  if cmd is not null then
    update devices set pending_command = null, command_sent_at = now() where id = p_device;
  end if;
  return cmd;
end;
$$;

-- Only the ingest function (service role) may call it, never the public API keys.
revoke all on function take_pending_command(text) from public, anon, authenticated;
grant execute on function take_pending_command(text) to service_role;

-- Logging an emptying means the crew has emptied the bag, so queue "clear":
-- the pod drops its Hold and restarts skimming on its next report.
create or replace function queue_clear_after_emptying()
returns trigger
language plpgsql
security definer
set search_path = public
as $$
begin
  update devices set pending_command = 'clear' where id = new.device_id;
  return new;
end;
$$;

drop trigger if exists emptying_queues_clear on emptyings;
create trigger emptying_queues_clear
  after insert on emptyings
  for each row execute function queue_clear_after_emptying();
