// Everything the functions need from the database, behind one small interface.
//
// SupabaseStore talks to the real database. The tests use MemoryStore
// (functions/tests/memory_store.ts) so they run offline with no Supabase project.

import { createClient, type SupabaseClient } from "npm:@supabase/supabase-js@2";
import type { ReadingRow } from "./payload.ts";

export type Command = "hold" | "storm" | "auto" | "clear";

export interface Device {
  id: string;
  site_name: string;
  key_hash: string;
  last_seen_at: string | null;
  alert_chat_id: string | null;
}

export interface AlertState {
  device_id: string;
  kind: string;
  active: boolean;
  raised_at: string | null;
  cleared_at: string | null;
  last_notified_at: string | null;
  notified_this_raise: boolean;
  detail: string | null;
}

export interface Store {
  getDevice(id: string): Promise<Device | null>;
  insertReading(row: ReadingRow): Promise<void>;
  markSeen(deviceId: string, at: Date): Promise<void>;
  /** Returns the waiting command and empties it, or null. */
  takePendingCommand(deviceId: string): Promise<Command | null>;
  listDevices(): Promise<Device[]>;
  getAlertStates(deviceId: string): Promise<AlertState[]>;
  saveAlertStates(states: AlertState[]): Promise<void>;
}

export class SupabaseStore implements Store {
  private db: SupabaseClient;

  constructor(url: string, serviceRoleKey: string) {
    // The service role key bypasses row level security. It lives only in the
    // function's environment, never on a device or in the browser.
    this.db = createClient(url, serviceRoleKey, { auth: { persistSession: false } });
  }

  static fromEnv(): SupabaseStore {
    const url = Deno.env.get("SUPABASE_URL");
    const key = pickSecretKey(
      Deno.env.get("SUPABASE_SECRET_KEYS"),
      Deno.env.get("SUPABASE_SERVICE_ROLE_KEY"),
    );
    if (!url || !key) throw new Error("SUPABASE_URL and a secret key must be set (Supabase sets both)");
    return new SupabaseStore(url, key);
  }

  async getDevice(id: string): Promise<Device | null> {
    const { data, error } = await this.db
      .from("devices")
      .select("id, site_name, key_hash, last_seen_at, alert_chat_id")
      .eq("id", id)
      .maybeSingle();
    if (error) throw error;
    return data as Device | null;
  }

  async insertReading(row: ReadingRow): Promise<void> {
    const { error } = await this.db.from("readings").insert(row);
    if (error) throw error;
  }

  async markSeen(deviceId: string, at: Date): Promise<void> {
    const { error } = await this.db
      .from("devices")
      .update({ last_seen_at: at.toISOString() })
      .eq("id", deviceId);
    if (error) throw error;
  }

  async takePendingCommand(deviceId: string): Promise<Command | null> {
    const { data, error } = await this.db.rpc("take_pending_command", { p_device: deviceId });
    if (error) throw error;
    return (data as Command | null) ?? null;
  }

  async listDevices(): Promise<Device[]> {
    const { data, error } = await this.db
      .from("devices")
      .select("id, site_name, key_hash, last_seen_at, alert_chat_id");
    if (error) throw error;
    return (data ?? []) as Device[];
  }

  async getAlertStates(deviceId: string): Promise<AlertState[]> {
    const { data, error } = await this.db.from("alert_state").select("*").eq("device_id", deviceId);
    if (error) throw error;
    return (data ?? []) as AlertState[];
  }

  async saveAlertStates(states: AlertState[]): Promise<void> {
    if (!states.length) return;
    const { error } = await this.db.from("alert_state").upsert(states, {
      onConflict: "device_id,kind",
    });
    if (error) throw error;
  }
}

/**
 * Supabase gives Edge Functions their secret key automatically. Newer projects provide
 * SUPABASE_SECRET_KEYS (JSON, e.g. {"default": "sb_secret_..."}); older ones provide the
 * legacy SUPABASE_SERVICE_ROLE_KEY. Use the new one when it is there.
 */
export function pickSecretKey(secretKeysJson?: string, legacyServiceRole?: string): string | null {
  if (secretKeysJson) {
    try {
      const keys = JSON.parse(secretKeysJson) as Record<string, string>;
      if (typeof keys.default === "string" && keys.default) return keys.default;
    } catch {
      // fall through to the legacy key
    }
  }
  return legacyServiceRole || null;
}
