-- Smoke test for the migrations, run by CI against a plain Postgres 16.
-- Fails (raises) if logging an emptying doesn't queue "clear" exactly once.
insert into devices (id, variant, site_name, key_hash)
values ('waterhazard-dock-01', 'dock', 'Bench test', repeat('0', 64));

insert into readings (device_id, mode, alerts, level_delta_mm, uptime_s)
values ('waterhazard-dock-01', 'hold', '{bag_full}', 186, 3600);

insert into emptyings (device_id, wet_kg) values ('waterhazard-dock-01', 2.4);

do $$
declare first text; second text;
begin
  first := take_pending_command('waterhazard-dock-01');
  second := take_pending_command('waterhazard-dock-01');
  if first is distinct from 'clear' then raise exception 'expected clear, got %', first; end if;
  if second is not null then raise exception 'command delivered twice: %', second; end if;
end $$;

insert into alert_state (device_id, kind, active, raised_at)
values ('waterhazard-dock-01', 'bag_full', true, now())
on conflict (device_id, kind) do update set active = excluded.active;

select 'sql smoke test passed' as result;
