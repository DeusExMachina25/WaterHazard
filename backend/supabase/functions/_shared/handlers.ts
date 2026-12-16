// The two HTTP handlers, written as plain functions of (request, dependencies) so the
// tests can call them with an in-memory database and a fake Telegram.
//
//   POST /functions/v1/ingest         the pod posts one reading every 15 minutes
//   POST /functions/v1/check-silence  pg_cron calls this every 5 minutes

import { keyMatches, timingSafeEqual } from "./auth.ts";
import { type AlertSettings, detailFor, processAlerts } from "./alerts.ts";
import { MAX_BODY_BYTES, parseLenientJson, parseReading } from "./payload.ts";
import type { Store } from "./store.ts";
import type { Notifier } from "./telegram.ts";

export interface Deps {
  store: Store;
  notifier: Notifier;
  settings: AlertSettings;
  now: () => Date;
  cronSecret?: string | null;
}

const json = (status: number, body: Record<string, unknown>) =>
  new Response(JSON.stringify(body), {
    status,
    headers: { "content-type": "application/json" },
  });

async function readBody(req: Request): Promise<string | null> {
  const declared = Number(req.headers.get("content-length") ?? "0");
  if (declared > MAX_BODY_BYTES) return null;
  const text = await req.text();
  return new TextEncoder().encode(text).length > MAX_BODY_BYTES ? null : text;
}

export async function handleIngest(req: Request, deps: Deps): Promise<Response> {
  if (req.method !== "POST") return json(405, { error: "POST only" });

  const text = await readBody(req);
  if (text === null) return json(413, { error: "body too large" });

  let body: unknown;
  try {
    body = parseLenientJson(text);
  } catch {
    return json(400, { error: "body is not JSON" });
  }

  // The device id comes from the body; check the key before saying anything else
  // about the body, so a stranger learns nothing from the error messages.
  const deviceId = (body as { device?: unknown })?.device;
  const device = typeof deviceId === "string" ? await deps.store.getDevice(deviceId) : null;
  const key = req.headers.get("x-device-key");
  if (!(await keyMatches(key, device?.key_hash)) || !device) {
    return json(401, { error: "unknown device or wrong key" });
  }

  const parsed = parseReading(body);
  if (!parsed.ok) return json(400, { error: parsed.error });
  const row = parsed.row;
  const now = deps.now();

  await deps.store.insertReading(row);
  await deps.store.markSeen(device.id, now);
  const command = await deps.store.takePendingCommand(device.id);

  // Alerts must never cost us the reading or the command, so failures are only logged.
  try {
    const current = new Map(row.alerts.map((a) => [a, detailFor(a, row)]));
    await processAlerts({
      store: deps.store,
      notifier: deps.notifier,
      device,
      current,
      inScope: () => true, // a reading also clears "offline"
      reading: row,
      now,
      settings: deps.settings,
    });
  } catch (e) {
    console.error(`alerts failed for ${device.id}:`, e);
  }

  // The firmware's handleReply() reads {"command": "..."} and ignores anything else.
  // Keep this reply under 512 bytes: the modem code drops longer bodies.
  return json(200, command ? { ok: true, command } : { ok: true });
}

export async function handleSilenceCheck(req: Request, deps: Deps): Promise<Response> {
  if (req.method !== "POST") return json(405, { error: "POST only" });
  const secret = deps.cronSecret;
  const given = req.headers.get("x-cron-secret") ?? "";
  if (!secret || !timingSafeEqual(given, secret)) return json(401, { error: "wrong secret" });

  const now = deps.now();
  const limitMs = deps.settings.offlineAfterMin * 60_000;
  const devices = await deps.store.listDevices();
  const silent: string[] = [];

  for (const d of devices) {
    // A unit that has never reported isn't installed yet: nothing to miss.
    if (!d.last_seen_at) continue;
    const quietMs = now.getTime() - new Date(d.last_seen_at).getTime();
    if (quietMs < limitMs) continue;
    silent.push(d.id);
    try {
      const minutes = Math.floor(quietMs / 60_000);
      await processAlerts({
        store: deps.store,
        notifier: deps.notifier,
        device: d,
        current: new Map([["offline", `last report ${minutes} min ago`]]),
        inScope: (kind) => kind === "offline", // other alerts need a reading to change
        reading: null,
        now,
        settings: deps.settings,
      });
    } catch (e) {
      console.error(`silence check failed for ${d.id}:`, e);
    }
  }
  return json(200, { ok: true, checked: devices.length, silent });
}
