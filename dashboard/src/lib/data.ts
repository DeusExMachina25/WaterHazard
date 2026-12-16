import { createClient, type SupabaseClient } from "@supabase/supabase-js";
import { DEMO_NOW_ISO, getDemoBundles } from "./demo-data";
import type {
  DeviceRecord,
  EmptyingRecord,
  PodCommand,
  ReadingRecord,
  StationBundle,
} from "./types";

const SUPABASE_URL = process.env.NEXT_PUBLIC_SUPABASE_URL;
const SUPABASE_ANON_KEY = process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY;

export function isSupabaseConfigured(): boolean {
  return Boolean(
    SUPABASE_URL &&
      SUPABASE_ANON_KEY &&
      !SUPABASE_URL.includes("YOUR-PROJECT-REF") &&
      !SUPABASE_ANON_KEY.includes("YOUR-SUPABASE"),
  );
}

export function getSupabaseClient(): SupabaseClient | null {
  if (!isSupabaseConfigured()) return null;
  return createClient(SUPABASE_URL!, SUPABASE_ANON_KEY!);
}

export interface FleetDataResult {
  mode: "supabase" | "demo";
  referenceNowIso: string;
  bundles: StationBundle[];
}

const DEFAULT_COORDS: Record<string, { lake: string; lat: number; lng: number; x: number; y: number }> = {
  "waterhazard-dock-01": { lake: "Hussain Sagar", lat: 17.4239, lng: 78.4738, x: 345, y: 172 },
  "waterhazard-dock-02": { lake: "Durgam Cheruvu", lat: 17.4294, lng: 78.3897, x: 158, y: 154 },
  "waterhazard-trap-01": { lake: "Saroornagar Lake", lat: 17.3547, lng: 78.5267, x: 472, y: 298 },
};

export async function loadFleetData(): Promise<FleetDataResult> {
  const client = getSupabaseClient();
  if (!client) {
    return {
      mode: "demo",
      referenceNowIso: DEMO_NOW_ISO,
      bundles: getDemoBundles(),
    };
  }

  try {
    const [{ data: devices, error: devErr }, { data: readings, error: readErr }, { data: emptyings, error: empErr }] =
      await Promise.all([
        client
          .from("devices")
          .select("id, variant, site_name, sponsor, installed_on, last_seen_at, pending_command, command_sent_at")
          .order("id"),
        client.from("readings").select("*").order("recorded_at", { ascending: false }).limit(200),
        client.from("emptyings").select("*").order("emptied_at", { ascending: false }).limit(100),
      ]);

    if (devErr || !devices || devices.length === 0) {
      return { mode: "demo", referenceNowIso: DEMO_NOW_ISO, bundles: getDemoBundles() };
    }
    if (readErr) console.warn("Supabase readings fallback:", readErr.message);
    if (empErr) console.warn("Supabase emptyings fallback:", empErr.message);

    const allReadings = (readings ?? []) as ReadingRecord[];
    const allEmptyings = (emptyings ?? []) as EmptyingRecord[];
    const demoFallback = getDemoBundles();

    const bundles: StationBundle[] = devices.map((raw, idx) => {
      const defaults = DEFAULT_COORDS[raw.id] ?? {
        lake: "Hyderabad Lake",
        lat: 17.41 + idx * 0.02,
        lng: 78.45 + idx * 0.02,
        x: 240 + idx * 90,
        y: 190 + idx * 35,
      };
      const devReadings = allReadings.filter((r) => r.device_id === raw.id);
      const latest = devReadings[0] ?? null;
      const devEmptyings = allEmptyings.filter((e) => e.device_id === raw.id);
      const demoMatch = demoFallback.find((b) => b.device.id === raw.id) ?? demoFallback[0];

      const device: DeviceRecord = {
        id: raw.id,
        variant: raw.variant,
        site_name: raw.site_name,
        lake_name: defaults.lake,
        sponsor: raw.sponsor,
        installed_on: raw.installed_on,
        last_seen_at: raw.last_seen_at,
        pending_command: raw.pending_command,
        command_sent_at: raw.command_sent_at,
        lat: latest?.lat ?? defaults.lat,
        lng: latest?.lng ?? defaults.lng,
        map_x: defaults.x,
        map_y: defaults.y,
      };

      return {
        device,
        latestReading: latest,
        readings: devReadings,
        emptyings: devEmptyings,
        dailySeries: demoMatch.dailySeries,
      };
    });

    return {
      mode: "supabase",
      referenceNowIso: new Date().toISOString(),
      bundles,
    };
  } catch {
    return { mode: "demo", referenceNowIso: DEMO_NOW_ISO, bundles: getDemoBundles() };
  }
}

export async function loadStationById(id: string): Promise<{
  mode: "supabase" | "demo";
  referenceNowIso: string;
  bundle: StationBundle | null;
  allIds: string[];
}> {
  const fleet = await loadFleetData();
  const bundle = fleet.bundles.find((b) => b.device.id === id) ?? fleet.bundles[0] ?? null;
  return {
    mode: fleet.mode,
    referenceNowIso: fleet.referenceNowIso,
    bundle,
    allIds: fleet.bundles.map((b) => b.device.id),
  };
}

export type StationHealth =
  | "ok"
  | "bag_full"
  | "low_battery"
  | "silent"
  | "storm"
  | "algal_bloom_risk";

export function hasAlgalBloomRisk(reading: ReadingRecord | null): boolean {
  if (!reading) return false;
  if (reading.alerts.includes("algal_bloom_risk")) return true;
  const highTurbidity = reading.turbidity_v !== null && reading.turbidity_v < 1.8;
  const phSpike = reading.ph !== null && reading.ph > 8.6;
  const lowDo = reading.do_mg_l !== null && reading.do_mg_l < 4.0;
  return highTurbidity && (phSpike || lowDo);
}

export function getStationHealth(bundle: StationBundle, referenceNowIso: string): {
  status: StationHealth;
  label: string;
  minutesQuiet: number;
} {
  const { device, latestReading } = bundle;
  const lastSeen = device.last_seen_at ?? latestReading?.recorded_at ?? null;
  const minutesQuiet = lastSeen
    ? Math.max(0, Math.round((new Date(referenceNowIso).getTime() - new Date(lastSeen).getTime()) / 60_000))
    : 999;

  const alerts = latestReading?.alerts ?? [];
  if (alerts.includes("leak") || alerts.includes("pump_fault") || alerts.includes("bag_full")) {
    return {
      status: "bag_full",
      label: alerts.includes("leak")
        ? "Bay Leak"
        : alerts.includes("pump_fault")
          ? "Pump Fault"
          : "Bag Full",
      minutesQuiet,
    };
  }
  if (alerts.includes("low_battery")) {
    return { status: "low_battery", label: "Low Battery", minutesQuiet };
  }
  if (latestReading?.mode === "storm" || alerts.includes("tilt")) {
    return { status: "storm", label: "Storm Hold", minutesQuiet };
  }
  if (minutesQuiet > 45) {
    return { status: "silent", label: `Silent ${minutesQuiet}m`, minutesQuiet };
  }
  if (hasAlgalBloomRisk(latestReading)) {
    return { status: "algal_bloom_risk", label: "Algal Bloom Risk", minutesQuiet };
  }
  return { status: "ok", label: "Operational", minutesQuiet };
}

export async function submitEmptyingToSupabase(input: {
  device_id: string;
  wet_kg: number;
  plastic_share: number | null;
  notes: string;
  photo_url: string | null;
}): Promise<{ ok: boolean; error?: string }> {
  const client = getSupabaseClient();
  if (!client) return { ok: true };
  const { error } = await client.from("emptyings").insert({
    device_id: input.device_id,
    wet_kg: input.wet_kg,
    plastic_share: input.plastic_share,
    notes: input.notes || null,
    photo_url: input.photo_url || null,
  });
  return error ? { ok: false, error: error.message } : { ok: true };
}

export async function queueCommandToSupabase(
  deviceId: string,
  command: PodCommand,
): Promise<{ ok: boolean; error?: string }> {
  const client = getSupabaseClient();
  if (!client) return { ok: true };
  const { error } = await client.rpc("queue_device_command", {
    p_device: deviceId,
    p_command: command,
  });
  return error ? { ok: false, error: error.message } : { ok: true };
}
