// Supabase Edge Function: POST /functions/v1/check-silence
// Called every 5 minutes by pg_cron (see supabase/snippets/schedule_silence_check.sql).
// Sends one Telegram alert when a unit has gone quiet for ALERT_OFFLINE_AFTER_MIN
// (45 by default). Protected by the x-cron-secret header, not a Supabase login.

import { settingsFromEnv } from "../_shared/alerts.ts";
import { handleSilenceCheck } from "../_shared/handlers.ts";
import { SupabaseStore } from "../_shared/store.ts";
import { LogOnlyNotifier, TelegramNotifier } from "../_shared/telegram.ts";

const deps = {
  store: SupabaseStore.fromEnv(),
  notifier: TelegramNotifier.fromEnv() ?? new LogOnlyNotifier(),
  settings: settingsFromEnv(),
  now: () => new Date(),
  cronSecret: Deno.env.get("CRON_SECRET") ?? null,
};

Deno.serve(async (req) => {
  try {
    return await handleSilenceCheck(req, deps);
  } catch (e) {
    console.error("check-silence failed:", e);
    return new Response(JSON.stringify({ error: "server error" }), {
      status: 500,
      headers: { "content-type": "application/json" },
    });
  }
});
