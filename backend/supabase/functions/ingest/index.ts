// Supabase Edge Function: POST /functions/v1/ingest
// Receives one reading from a pod. All the logic is in ../_shared/handlers.ts.
//
// The pod has no Supabase login, only its device key, so this function is deployed
// with JWT checking off (see supabase/config.toml) and checks x-device-key itself.

import { settingsFromEnv } from "../_shared/alerts.ts";
import { handleIngest } from "../_shared/handlers.ts";
import { SupabaseStore } from "../_shared/store.ts";
import { LogOnlyNotifier, TelegramNotifier } from "../_shared/telegram.ts";

const deps = {
  store: SupabaseStore.fromEnv(),
  notifier: TelegramNotifier.fromEnv() ?? new LogOnlyNotifier(),
  settings: settingsFromEnv(),
  now: () => new Date(),
};

Deno.serve(async (req) => {
  try {
    return await handleIngest(req, deps);
  } catch (e) {
    console.error("ingest failed:", e);
    return new Response(JSON.stringify({ error: "server error" }), {
      status: 500,
      headers: { "content-type": "application/json" },
    });
  }
});
