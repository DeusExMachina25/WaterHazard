// Run from backend/:  deno test --allow-env supabase/functions/tests/
//
// These are the acceptance tests for the backend:
//   * a valid key inserts a reading; a bad key returns 401
//   * a bag-full reading sends one Telegram message (to a fake sender), not one per reading
//   * 45 minutes of silence sends one "stopped reporting" message
//   * a waiting command (e.g. "clear" after an emptying) reaches the pod exactly once

import { assert, assertEquals, assertMatch, assertStringIncludes } from "jsr:@std/assert@1";
import { DEFAULT_SETTINGS } from "../_shared/alerts.ts";
import { sha256Hex } from "../_shared/auth.ts";
import { type Deps, handleIngest, handleSilenceCheck } from "../_shared/handlers.ts";
import { pickSecretKey } from "../_shared/store.ts";
import { TelegramNotifier } from "../_shared/telegram.ts";
import { FakeNotifier, MemoryStore } from "./memory_store.ts";

const DEVICE = "waterhazard-dock-01";
const KEY = "test-key-0123456789abcdef0123456789abcdef";
const CHAT = "123456789";

// What firmware v1 buildReading() sends, field for field (see firmware/src/main.cpp).
function reading(over: Record<string, unknown> = {}) {
  return {
    device: DEVICE,
    fw: "v1.0.0",
    uptime_s: 3600,
    mode: "skim",
    alerts: [],
    level_delta_mm: 101.5,
    tilt_deg: 1.2,
    leak: false,
    water_c: 26.4,
    turbidity_v: 1.83,
    tds_ppm: 412,
    batt_v: 26.6,
    batt_a: 1.4,
    pv_w: 118,
    yield_today_wh: 342,
    charger_state: 3,
    charger_err: 0,
    csq: 18,
    ...over,
  };
}

async function setup() {
  const store = new MemoryStore();
  store.addDevice({ id: DEVICE, key_hash: await sha256Hex(KEY), site_name: "Yacht Club jetty" });
  const notifier = new FakeNotifier();
  let clock = new Date("2027-02-15T04:30:00Z"); // 10:00 IST
  const deps: Deps = {
    store,
    notifier,
    settings: { ...DEFAULT_SETTINGS, defaultChatId: CHAT },
    now: () => clock,
    cronSecret: "cron-secret-for-tests",
  };
  const advance = (min: number) => (clock = new Date(clock.getTime() + min * 60_000));
  return { store, notifier, deps, advance };
}

const post = (body: unknown, key: string | null = KEY) =>
  new Request("http://localhost/functions/v1/ingest", {
    method: "POST",
    headers: { "content-type": "application/json", ...(key ? { "x-device-key": key } : {}) },
    body: typeof body === "string" ? body : JSON.stringify(body),
  });

const cron = (secret = "cron-secret-for-tests") =>
  new Request("http://localhost/functions/v1/check-silence", {
    method: "POST",
    headers: { "x-cron-secret": secret },
  });

// ---------- keys ----------

Deno.test("valid key inserts a reading and replies ok", async () => {
  const { store, deps } = await setup();
  const res = await handleIngest(post(reading()), deps);
  assertEquals(res.status, 200);
  assertEquals(await res.json(), { ok: true });
  assertEquals(store.readings.length, 1);
  assertEquals(store.readings[0].device_id, DEVICE);
  assertEquals(store.readings[0].batt_v, 26.6);
  assertEquals(store.readings[0].ph, null); // pH bolt-on not fitted
  assert(store.devices.get(DEVICE)!.last_seen_at);
});

Deno.test("wrong key returns 401 and stores nothing", async () => {
  const { store, deps } = await setup();
  const res = await handleIngest(post(reading(), "not-the-key"), deps);
  assertEquals(res.status, 401);
  assertEquals(store.readings.length, 0);
});

Deno.test("missing key returns 401", async () => {
  const { store, deps } = await setup();
  assertEquals((await handleIngest(post(reading(), null), deps)).status, 401);
  assertEquals(store.readings.length, 0);
});

Deno.test("unknown device returns the same 401 as a wrong key", async () => {
  const { deps } = await setup();
  const res = await handleIngest(post(reading({ device: "waterhazard-dock-99" })), deps);
  assertEquals(res.status, 401);
  assertEquals(await res.json(), { error: "unknown device or wrong key" });
});

// ---------- payload ----------

Deno.test("bad payload from a known device returns 400", async () => {
  const { store, deps } = await setup();
  const res = await handleIngest(post(reading({ mode: "dance", batt_v: "26.6" })), deps);
  assertEquals(res.status, 400);
  const { error } = await res.json();
  assertStringIncludes(error, "mode");
  assertStringIncludes(error, "batt_v");
  assertEquals(store.readings.length, 0);
});

Deno.test("non-JSON body returns 400, GET returns 405", async () => {
  const { deps } = await setup();
  assertEquals((await handleIngest(post("hello"), deps)).status, 400);
  const get = new Request("http://localhost/functions/v1/ingest");
  assertEquals((await handleIngest(get, deps)).status, 405);
});

Deno.test("a missing sensor (null) or a bare NaN keeps the reading", async () => {
  const { store, deps } = await setup();
  const body = JSON.stringify(reading({ water_c: null })).replace('"tilt_deg":1.2', '"tilt_deg":NaN');
  const res = await handleIngest(post(body), deps);
  assertEquals(res.status, 200);
  assertEquals(store.readings[0].water_c, null);
  assertEquals(store.readings[0].tilt_deg, null);
});

Deno.test("an impossible pH is stored as null, not refused", async () => {
  const { store, deps } = await setup();
  assertEquals((await handleIngest(post(reading({ ph: 42 })), deps)).status, 200);
  assertEquals(store.readings[0].ph, null);
});

Deno.test("an oversized body returns 413", async () => {
  const { deps } = await setup();
  const res = await handleIngest(post(reading({ fw: "x".repeat(9000) })), deps);
  assertEquals(res.status, 413);
});

// ---------- commands ----------

Deno.test("a waiting command is delivered once, then the reply is plain ok", async () => {
  const { store, deps } = await setup();
  store.devices.get(DEVICE)!.pending_command = "clear"; // what logging an emptying does
  const first = await handleIngest(post(reading({ mode: "hold" })), deps);
  assertEquals(await first.json(), { ok: true, command: "clear" });
  const second = await handleIngest(post(reading()), deps);
  assertEquals(await second.json(), { ok: true });
});

Deno.test("the reply stays under the firmware's 512-byte limit", async () => {
  const { store, deps } = await setup();
  store.devices.get(DEVICE)!.pending_command = "storm";
  const text = await (await handleIngest(post(reading()), deps)).text();
  assert(text.length < 512);
  assertMatch(text, /^\{.*\}$/);
});

// ---------- alerts ----------

Deno.test("bag full sends one Telegram message, repeats stay quiet", async () => {
  const { notifier, deps, advance } = await setup();
  await handleIngest(post(reading({ mode: "hold", alerts: ["bag_full"], level_delta_mm: 186 })), deps);
  assertEquals(notifier.sent.length, 1);
  assertEquals(notifier.sent[0].chatId, CHAT);
  assertStringIncludes(notifier.sent[0].text, "Bag full (inside 186 mm below the lake)");
  assertStringIncludes(notifier.sent[0].text, "Yacht Club jetty");

  for (let i = 0; i < 8; i++) {
    advance(15);
    await handleIngest(post(reading({ mode: "hold", alerts: ["bag_full"], level_delta_mm: 186 })), deps);
  }
  assertEquals(notifier.sent.length, 1, "two hours of the same alert must not send again");
});

Deno.test("a long-running alert gets a reminder every 6 hours", async () => {
  const { notifier, deps, advance } = await setup();
  const full = reading({ mode: "hold", alerts: ["bag_full"], level_delta_mm: 190 });
  await handleIngest(post(full), deps);
  for (let i = 0; i < 24; i++) {
    advance(15);
    await handleIngest(post(full), deps);
  }
  assertEquals(notifier.sent.length, 2);
  assertStringIncludes(notifier.sent[1].text, "Still on Bag full");
});

Deno.test("each of the six fault alerts is sent", async () => {
  const kinds = ["bag_full", "pump_fault", "low_battery", "leak", "tilt", "charger_error"];
  const { notifier, deps } = await setup();
  await handleIngest(post(reading({ mode: "hold", alerts: kinds, charger_err: 17 })), deps);
  assertEquals(notifier.sent.length, 1, "one message carries them all");
  const text = notifier.sent[0].text;
  for (
    const label of [
      "Bag full",
      "Pump fault",
      "Battery low",
      "Water in the battery bay",
      "tilted",
      "Charger error (Victron error 17)",
    ]
  ) {
    assertStringIncludes(text, label);
  }
});

Deno.test("clearing tells the crew, and a flapping pump fault is held back", async () => {
  const { notifier, deps, advance } = await setup();
  const fault = reading({ alerts: ["pump_fault"], level_delta_mm: 8 });
  await handleIngest(post(fault), deps); // t=0: sent
  advance(30);
  await handleIngest(post(reading()), deps); // the pod retried and the pump works
  assertEquals(notifier.sent.length, 2);
  assertStringIncludes(notifier.sent[1].text, "Cleared: Pump fault");
  advance(15);
  await handleIngest(post(fault), deps); // t=45: within the 2-hour cooldown
  assertEquals(notifier.sent.length, 2);
  advance(15);
  await handleIngest(post(reading()), deps); // clears again, crew never heard: stay quiet
  assertEquals(notifier.sent.length, 2);
});

Deno.test("if Telegram is down, the alert is retried on the next reading", async () => {
  const { store, notifier, deps, advance } = await setup();
  notifier.fail = true;
  const res = await handleIngest(post(reading({ alerts: ["leak"], leak: true })), deps);
  assertEquals(res.status, 200, "the reading is never lost because of Telegram");
  assertEquals(store.readings.length, 1);
  notifier.fail = false;
  advance(15);
  await handleIngest(post(reading({ alerts: ["leak"], leak: true })), deps);
  assertEquals(notifier.sent.length, 1);
  assertStringIncludes(notifier.sent[0].text, "Water in the battery bay");
});

Deno.test("devices.alert_chat_id overrides the default chat", async () => {
  const { store, notifier, deps } = await setup();
  store.devices.get(DEVICE)!.alert_chat_id = "-100777";
  await handleIngest(post(reading({ alerts: ["tilt"], tilt_deg: 22 })), deps);
  assertEquals(notifier.sent[0].chatId, "-100777");
});

// ---------- silence ----------

Deno.test("45 minutes without a report sends one message; the next reading says it's back", async () => {
  const { notifier, deps, advance } = await setup();
  await handleIngest(post(reading()), deps);

  advance(30);
  let res = await handleSilenceCheck(cron(), deps);
  assertEquals((await res.json()).silent, []);
  assertEquals(notifier.sent.length, 0);

  advance(16); // 46 minutes quiet
  res = await handleSilenceCheck(cron(), deps);
  assertEquals((await res.json()).silent, [DEVICE]);
  assertEquals(notifier.sent.length, 1);
  assertStringIncludes(notifier.sent[0].text, "Stopped reporting (last report 46 min ago)");

  for (let i = 0; i < 6; i++) {
    advance(5);
    await handleSilenceCheck(cron(), deps);
  }
  assertEquals(notifier.sent.length, 1, "no repeat every 5 minutes");

  await handleIngest(post(reading()), deps);
  assertEquals(notifier.sent.length, 2);
  assertStringIncludes(notifier.sent[1].text, "Reporting again");
});

Deno.test("a unit that has never reported is not called silent", async () => {
  const { store, notifier, deps } = await setup();
  store.addDevice({ id: "waterhazard-dock-02", key_hash: "ab".repeat(32) });
  await handleSilenceCheck(cron(), deps);
  assertEquals(notifier.sent.length, 0);
});

Deno.test("check-silence refuses a wrong or missing secret", async () => {
  const { deps } = await setup();
  assertEquals((await handleSilenceCheck(cron("nope"), deps)).status, 401);
  assertEquals((await handleSilenceCheck(cron(), { ...deps, cronSecret: null })).status, 401);
});

// ---------- pieces ----------

Deno.test("sha256Hex matches a known value", async () => {
  // sha256("abc"), from the FIPS 180-2 test vectors
  assertEquals(
    await sha256Hex("abc"),
    "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad",
  );
});

Deno.test("TelegramNotifier posts to the Bot API without parse mode", async () => {
  let url = "";
  let sentBody: Record<string, unknown> = {};
  const fakeFetch = (input: string | URL | Request, init?: RequestInit) => {
    url = String(input);
    sentBody = JSON.parse(String(init?.body));
    return Promise.resolve(new Response('{"ok":true}', { status: 200 }));
  };
  const t = new TelegramNotifier("123:ABC", fakeFetch as typeof fetch);
  assert(await t.send("42", "hello"));
  assertEquals(url, "https://api.telegram.org/bot123:ABC/sendMessage");
  assertEquals(sentBody, { chat_id: "42", text: "hello", disable_web_page_preview: true });

  const failing = new TelegramNotifier(
    "t",
    (() => Promise.resolve(new Response("", { status: 403 }))) as typeof fetch,
  );
  assertEquals(await failing.send("42", "x"), false);
});

Deno.test("pickSecretKey prefers the new secret keys, falls back to the legacy key", () => {
  assertEquals(pickSecretKey('{"default":"sb_secret_new"}', "legacy"), "sb_secret_new");
  assertEquals(pickSecretKey(undefined, "legacy"), "legacy");
  assertEquals(pickSecretKey("not json", "legacy"), "legacy");
  assertEquals(pickSecretKey(undefined, undefined), null);
});
