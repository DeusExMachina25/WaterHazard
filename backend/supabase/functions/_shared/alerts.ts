// Decides which alerts to send to the crew lead, without spamming them.
//
// The pod repeats an alert in every reading until the crew clears it (a full bag
// stays full), so sending on every reading would mean a message every 15 minutes.
// Instead each unit has one alert_state row per kind, and:
//
//   * an alert is sent when it switches ON;
//   * if the same kind switched on less than COOLDOWN ago, it is not sent again
//     (a clogged pump retries every 30 minutes and could flap all day);
//   * while it stays on, a reminder goes out every REMIND interval (0 = never);
//   * when it switches OFF, a "cleared" line is sent, but only if the crew was told
//     it was on;
//   * everything for one reading goes out as ONE message;
//   * if Telegram fails, the alert counts as unsent and is retried next reading.

import type { ReadingRow } from "./payload.ts";
import type { AlertState, Device, Store } from "./store.ts";
import type { Notifier } from "./telegram.ts";

export interface AlertSettings {
  offlineAfterMin: number;
  cooldownMin: number;
  remindMin: number;
  defaultChatId: string | null;
}

export const DEFAULT_SETTINGS: AlertSettings = {
  offlineAfterMin: 45, // brief: alert when a unit goes 45 minutes without reporting
  cooldownMin: 120,
  remindMin: 360,
  defaultChatId: null,
};

export function settingsFromEnv(): AlertSettings {
  const n = (name: string, fallback: number) => {
    const v = Number(Deno.env.get(name));
    return Number.isFinite(v) && Deno.env.get(name) !== undefined ? v : fallback;
  };
  return {
    offlineAfterMin: n("ALERT_OFFLINE_AFTER_MIN", DEFAULT_SETTINGS.offlineAfterMin),
    cooldownMin: n("ALERT_COOLDOWN_MIN", DEFAULT_SETTINGS.cooldownMin),
    remindMin: n("ALERT_REMIND_MIN", DEFAULT_SETTINGS.remindMin),
    defaultChatId: Deno.env.get("TELEGRAM_CHAT_ID") ?? null,
  };
}

// What each alert means and what the crew should do. Plain words: this is read on a
// phone at a lake.
export const ALERT_INFO: Record<string, { label: string; action: string }> = {
  bag_full: {
    label: "Bag full",
    action: "Empty the bag, weigh it and log the emptying. Logging it tells the pod to restart.",
  },
  pump_fault: {
    label: "Pump fault",
    action:
      "Pump is on but the level isn't dropping. Check the grille and outlet for a clog. The pod retries by itself after 30 minutes.",
  },
  low_battery: {
    label: "Battery low",
    action:
      "Pump is held until the battery is nearly full again. Check the panels for shade, dirt or droppings.",
  },
  leak: {
    label: "Water in the battery bay",
    action: "Switch off at the isolator and open the hatch today.",
  },
  tilt: {
    label: "Unit tilted over 15°",
    action: "Check the post, sleeve and storm collar, and look for something caught under a pontoon.",
  },
  charger_error: {
    label: "Charger error",
    action: "Check the panel wiring and the Victron app for the error code.",
  },
  mat: {
    label: "Floating mat at the intake",
    action: "Rake the weed grille.",
  },
  offline: {
    label: "Stopped reporting",
    action: "Check the fuse, the isolator and the 4G signal. A storm can also delay reports.",
  },
};

export function describe(kind: string): { label: string; action: string } {
  return ALERT_INFO[kind] ?? { label: kind.replaceAll("_", " "), action: "See the dashboard." };
}

const fmt = (v: number | null, digits = 0) => (v === null ? null : v.toFixed(digits));

/** Short context for each alert, taken from the reading that raised it. */
export function detailFor(kind: string, r: ReadingRow): string | null {
  switch (kind) {
    case "bag_full":
    case "pump_fault":
      return r.level_delta_mm === null ? null : `inside ${fmt(r.level_delta_mm)} mm below the lake`;
    case "low_battery":
      return r.batt_v === null ? null : `battery ${fmt(r.batt_v, 1)} V`;
    case "tilt":
      return r.tilt_deg === null ? null : `${fmt(r.tilt_deg)}°`;
    case "charger_error":
      return r.charger_err === null ? null : `Victron error ${r.charger_err}`;
    default:
      return null;
  }
}

export type LineKind = "new" | "still" | "cleared";
export interface Line {
  kind: LineKind;
  alert: string;
  detail: string | null;
}

const minutesBetween = (a: Date, isoB: string | null) =>
  isoB === null ? Infinity : (a.getTime() - new Date(isoB).getTime()) / 60000;

/**
 * Pure decision step. `current` maps each alert that is on now to its detail.
 * `inScope` says which kinds this check is responsible for: a reading is responsible
 * for every kind (if it arrived, the unit isn't offline); the silence check only for
 * "offline". Returns the lines to send and the updated states (assuming delivery).
 */
export function decide(
  deviceId: string,
  previous: AlertState[],
  current: Map<string, string | null>,
  inScope: (kind: string) => boolean,
  now: Date,
  s: AlertSettings,
): { lines: Line[]; states: AlertState[]; notified: string[] } {
  const byKind = new Map(previous.map((p) => [p.kind, p]));
  const kinds = new Set([...byKind.keys(), ...current.keys()]);
  const lines: Line[] = [];
  const states: AlertState[] = [];
  const notified: string[] = [];
  const iso = now.toISOString();

  for (const kind of [...kinds].sort()) {
    if (!inScope(kind)) continue;
    const prev: AlertState = byKind.get(kind) ?? {
      device_id: deviceId,
      kind,
      active: false,
      raised_at: null,
      cleared_at: null,
      last_notified_at: null,
      notified_this_raise: false,
      detail: null,
    };
    const next = { ...prev };
    const on = current.has(kind);
    const detail = current.get(kind) ?? null;
    const sinceNotified = minutesBetween(now, prev.last_notified_at);

    if (on && !prev.active) {
      next.active = true;
      next.raised_at = iso;
      next.notified_this_raise = false;
      next.detail = detail;
      if (sinceNotified >= s.cooldownMin) {
        lines.push({ kind: "new", alert: kind, detail });
        next.last_notified_at = iso;
        next.notified_this_raise = true;
        notified.push(kind);
      }
    } else if (on && prev.active) {
      next.detail = detail ?? prev.detail;
      if (!prev.notified_this_raise && sinceNotified >= s.cooldownMin) {
        // Held back by the cooldown or a failed send earlier: send it now.
        lines.push({ kind: "new", alert: kind, detail: next.detail });
        next.last_notified_at = iso;
        next.notified_this_raise = true;
        notified.push(kind);
      } else if (prev.notified_this_raise && s.remindMin > 0 && sinceNotified >= s.remindMin) {
        lines.push({ kind: "still", alert: kind, detail: next.detail });
        next.last_notified_at = iso;
        notified.push(kind);
      }
    } else if (!on && prev.active) {
      next.active = false;
      next.cleared_at = iso;
      if (prev.notified_this_raise) lines.push({ kind: "cleared", alert: kind, detail: null });
      next.notified_this_raise = false;
    } else {
      continue; // off and still off: nothing to store
    }
    states.push(next);
  }
  return { lines, states, notified };
}

export function formatMessage(device: Device, lines: Line[], r: ReadingRow | null): string {
  const out = [`WaterHazard · ${device.id}`, device.site_name, ""];
  for (const l of lines) {
    const info = describe(l.alert);
    const extra = l.detail ? ` (${l.detail})` : "";
    if (l.kind === "cleared") {
      out.push(l.alert === "offline" ? "🟢 Reporting again" : `🟢 Cleared: ${info.label}`);
    } else {
      out.push(`${l.kind === "still" ? "🟠 Still on" : "🔴"} ${info.label}${extra}`);
      out.push(`   ${info.action}`);
    }
  }
  if (r) {
    const bits = [`mode ${r.mode}`];
    if (r.batt_v !== null) bits.push(`battery ${r.batt_v.toFixed(1)} V`);
    if (r.csq !== null && r.csq !== 99) bits.push(`signal ${r.csq}/31`);
    out.push("", bits.join(" · "));
  }
  return out.join("\n");
}

/**
 * Runs decide(), sends one message if there is anything to say, and saves the states.
 * If the send fails, alerts that were going to be marked "notified" stay unsent so the
 * next check retries them.
 */
export async function processAlerts(opts: {
  store: Store;
  notifier: Notifier;
  device: Device;
  current: Map<string, string | null>;
  inScope: (kind: string) => boolean;
  reading: ReadingRow | null;
  now: Date;
  settings: AlertSettings;
}): Promise<{ sent: boolean; lines: Line[] }> {
  const { store, notifier, device, now, settings } = opts;
  const previous = await store.getAlertStates(device.id);
  const { lines, states, notified } = decide(
    device.id,
    previous,
    opts.current,
    opts.inScope,
    now,
    settings,
  );

  let sent = false;
  if (lines.length) {
    const chatId = device.alert_chat_id ?? settings.defaultChatId;
    if (chatId) {
      sent = await notifier.send(chatId, formatMessage(device, lines, opts.reading));
    } else {
      console.warn(`alerts for ${device.id} not sent: no TELEGRAM_CHAT_ID or devices.alert_chat_id`);
    }
    if (!sent) {
      const prevByKind = new Map(previous.map((p) => [p.kind, p]));
      for (const st of states) {
        if (!notified.includes(st.kind)) continue;
        const p = prevByKind.get(st.kind);
        st.last_notified_at = p?.last_notified_at ?? null;
        // A brand-new raise stays "not yet told"; a reminder keeps its earlier flag.
        st.notified_this_raise = p?.active ? p.notified_this_raise : false;
      }
    }
  }
  await store.saveAlertStates(states);
  return { sent, lines };
}
