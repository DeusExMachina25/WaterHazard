-- Run ONCE in the Supabase SQL editor, after deploying the check-silence function.
-- It makes Postgres call check-silence every 5 minutes, so a unit that goes quiet
-- for 45 minutes triggers one Telegram alert.
--
-- Before running:
--   1. Database > Extensions: switch on pg_cron and pg_net.
--   2. Replace the two placeholders below. CRON_SECRET must be the same value you
--      gave `supabase secrets set CRON_SECRET=...`.
-- This file is a template: never commit it with the real values filled in.

-- Keep the URL and secret in Vault (encrypted), not in the job text.
select vault.create_secret('https://YOUR-PROJECT-REF.supabase.co', 'project_url');
select vault.create_secret('REPLACE-WITH-YOUR-CRON-SECRET', 'cron_secret');

select cron.schedule(
  'waterhazard-check-silence',
  '*/5 * * * *',
  $$
  select net.http_post(
    url := (select decrypted_secret from vault.decrypted_secrets where name = 'project_url')
           || '/functions/v1/check-silence',
    headers := jsonb_build_object(
      'content-type', 'application/json',
      'x-cron-secret', (select decrypted_secret from vault.decrypted_secrets where name = 'cron_secret')
    ),
    body := '{}'::jsonb
  );
  $$
);

-- To check it ran:   select * from cron.job_run_details order by start_time desc limit 5;
-- To stop it:        select cron.unschedule('waterhazard-check-silence');
