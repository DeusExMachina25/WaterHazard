// Checks one JSON reading from the pod and turns it into a `readings` row.
//
// The field names match buildReading() in firmware/src/main.cpp. Change both together.
//
// The rule: refuse anything that is the wrong *type* (that means a bug or a stranger),
// but never refuse a reading just because one sensor reads oddly. A pod with a broken
// turbidity probe should still report its bag-full alert.

export const MODES = ["skim", "aerate", "hold", "storm", "idle"] as const;
export type Mode = typeof MODES[number];

// Alert names the firmware v1 knows. Unknown names that look sane are kept, so a newer
// firmware with a new alert isn't rejected by an older server.
export const KNOWN_ALERTS = [
  "bag_full",
  "pump_fault",
  "leak",
  "low_battery",
  "tilt",
  "charger_error",
  "mat",
] as const;

export const MAX_BODY_BYTES = 8 * 1024; // a real reading is about 400 bytes

export interface ReadingRow {
  device_id: string;
  fw: string | null;
  uptime_s: number | null;
  mode: Mode;
  alerts: string[];
  level_delta_mm: number | null;
  tilt_deg: number | null;
  leak: boolean | null;
  water_c: number | null;
  turbidity_v: number | null;
  tds_ppm: number | null;
  ph: number | null;
  do_mg_l: number | null;
  batt_v: number | null;
  batt_a: number | null;
  pv_w: number | null;
  yield_today_wh: number | null;
  charger_state: number | null;
  charger_err: number | null;
  mat_mm: number | null;
  csq: number | null;
  lat: number | null;
  lng: number | null;
}

export type ParseResult =
  | { ok: true; row: ReadingRow }
  | { ok: false; error: string };

const DEVICE_ID = /^[a-z0-9][a-z0-9-]{2,63}$/;
const ALERT_NAME = /^[a-z][a-z0-9_]{1,31}$/;

// ArduinoJson writes NaN as null by default, but a build flag could change that.
// Turn bare NaN / Infinity values into null so one bad float doesn't lose a reading.
export function parseLenientJson(text: string): unknown {
  const cleaned = text.replace(/:\s*-?(NaN|Infinity)\b/g, ":null");
  return JSON.parse(cleaned);
}

export function parseReading(input: unknown): ParseResult {
  if (typeof input !== "object" || input === null || Array.isArray(input)) {
    return { ok: false, error: "body must be a JSON object" };
  }
  const o = input as Record<string, unknown>;
  const errors: string[] = [];

  const device = o.device;
  if (typeof device !== "string" || !DEVICE_ID.test(device)) {
    errors.push("device: lower-case id like 'waterhazard-dock-01'");
  }

  const mode = o.mode;
  if (typeof mode !== "string" || !(MODES as readonly string[]).includes(mode)) {
    errors.push(`mode: one of ${MODES.join(", ")}`);
  }

  let alerts: string[] = [];
  if (o.alerts !== undefined && o.alerts !== null) {
    if (!Array.isArray(o.alerts) || o.alerts.length > 16) {
      errors.push("alerts: array of up to 16 names");
    } else if (!o.alerts.every((a) => typeof a === "string" && ALERT_NAME.test(a))) {
      errors.push("alerts: names like 'bag_full'");
    } else {
      alerts = [...new Set(o.alerts as string[])];
    }
  }

  let fw: string | null = null;
  if (o.fw !== undefined && o.fw !== null) {
    if (typeof o.fw !== "string" || o.fw.length > 32) errors.push("fw: short text");
    else fw = o.fw;
  }

  let leak: boolean | null = null;
  if (o.leak !== undefined && o.leak !== null) {
    if (typeof o.leak !== "boolean") errors.push("leak: true or false");
    else leak = o.leak;
  }

  // Numbers: null or missing is fine (sensor absent or not fitted); text is not.
  const num = (key: string): number | null => {
    const v = o[key];
    if (v === undefined || v === null) return null;
    if (typeof v !== "number" || !Number.isFinite(v)) {
      errors.push(`${key}: number or null`);
      return null;
    }
    return v;
  };
  const int = (key: string): number | null => {
    const v = num(key);
    return v === null ? null : Math.round(v);
  };
  // Outside a physical range: store null rather than nonsense, keep the reading.
  const inRange = (v: number | null, lo: number, hi: number) => v !== null && v >= lo && v <= hi ? v : null;

  const row: ReadingRow = {
    device_id: device as string,
    fw,
    uptime_s: inRange(int("uptime_s"), 0, 1e10),
    mode: mode as Mode,
    alerts,
    level_delta_mm: num("level_delta_mm"),
    tilt_deg: num("tilt_deg"),
    leak,
    water_c: num("water_c"),
    turbidity_v: num("turbidity_v"),
    tds_ppm: num("tds_ppm"),
    ph: inRange(num("ph"), 0, 14),
    do_mg_l: num("do_mg_l"),
    batt_v: num("batt_v"),
    batt_a: num("batt_a"),
    pv_w: int("pv_w"),
    yield_today_wh: int("yield_today_wh"),
    charger_state: int("charger_state"),
    charger_err: int("charger_err"),
    mat_mm: int("mat_mm"),
    csq: int("csq"),
    lat: inRange(num("lat"), -90, 90),
    lng: inRange(num("lng"), -180, 180),
  };

  if (errors.length) return { ok: false, error: errors.join("; ") };
  return { ok: true, row };
}
