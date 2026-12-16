// An in-memory stand-in for the database, so tests need no Supabase project.
// It mirrors SupabaseStore and the SQL in migrations/ (including take_pending_command).

import type { ReadingRow } from "../_shared/payload.ts";
import type { AlertState, Command, Device, Store } from "../_shared/store.ts";

export interface MemDevice extends Device {
  pending_command: Command | null;
}

export class MemoryStore implements Store {
  devices = new Map<string, MemDevice>();
  readings: ReadingRow[] = [];
  alerts = new Map<string, AlertState>();

  addDevice(d: Partial<MemDevice> & { id: string; key_hash: string }) {
    this.devices.set(d.id, {
      site_name: "Test jetty",
      last_seen_at: null,
      alert_chat_id: null,
      pending_command: null,
      ...d,
    });
  }

  getDevice(id: string) {
    const d = this.devices.get(id);
    return Promise.resolve(d ? { ...d } : null);
  }
  insertReading(row: ReadingRow) {
    this.readings.push(structuredClone(row));
    return Promise.resolve();
  }
  markSeen(deviceId: string, at: Date) {
    const d = this.devices.get(deviceId);
    if (d) d.last_seen_at = at.toISOString();
    return Promise.resolve();
  }
  takePendingCommand(deviceId: string) {
    const d = this.devices.get(deviceId);
    const cmd = d?.pending_command ?? null;
    if (d) d.pending_command = null;
    return Promise.resolve(cmd);
  }
  listDevices() {
    return Promise.resolve([...this.devices.values()].map((d) => ({ ...d })));
  }
  getAlertStates(deviceId: string) {
    return Promise.resolve(
      [...this.alerts.values()].filter((a) => a.device_id === deviceId).map((a) => ({ ...a })),
    );
  }
  saveAlertStates(states: AlertState[]) {
    for (const s of states) this.alerts.set(`${s.device_id}/${s.kind}`, { ...s });
    return Promise.resolve();
  }
}

/** A fake Telegram that records messages. Set `fail = true` to simulate an outage. */
export class FakeNotifier {
  sent: { chatId: string; text: string }[] = [];
  fail = false;
  send(chatId: string, text: string) {
    if (this.fail) return Promise.resolve(false);
    this.sent.push({ chatId, text });
    return Promise.resolve(true);
  }
}
