"use client";

import Link from "next/link";
import { useMemo, useState } from "react";
import {
  getStationHealth,
  hasAlgalBloomRisk,
  queueCommandToSupabase,
  submitEmptyingToSupabase,
} from "@/lib/data";
import type { PodCommand, StationBundle } from "@/lib/types";
import { FleetMap } from "./FleetMap";
import { TopNav } from "./TopNav";

interface OperatorDashboardProps {
  initialBundles: StationBundle[];
  mode: "supabase" | "demo";
  referenceNowIso: string;
}

const CHARGER_STATES: Record<number, string> = {
  0: "Off",
  3: "Bulk",
  4: "Absorption",
  5: "Float",
};

function fmtTime(iso: string | null): string {
  if (!iso) return "—";
  const d = new Date(iso);
  return d.toISOString().slice(0, 16).replace("T", " ") + " UTC";
}

export function OperatorDashboard({
  initialBundles,
  mode,
  referenceNowIso,
}: OperatorDashboardProps) {
  const [bundles, setBundles] = useState<StationBundle[]>(initialBundles);
  const [selectedId, setSelectedId] = useState<string>(
    initialBundles.find((b) => (b.latestReading?.alerts.length ?? 0) > 0)?.device.id ??
      initialBundles[0]?.device.id ??
      "waterhazard-dock-01",
  );

  // Emptying form state
  const [formDeviceId, setFormDeviceId] = useState<string>(selectedId);
  const [wetKg, setWetKg] = useState<string>("4.5");
  const [plasticPct, setPlasticPct] = useState<string>("68");
  const [probesWiped, setProbesWiped] = useState<boolean>(true);
  const [notes, setNotes] = useState<string>("");
  const [photoUrl, setPhotoUrl] = useState<string>("");
  const [feedback, setFeedback] = useState<string | null>(null);
  const [busy, setBusy] = useState<boolean>(false);

  const selected = useMemo(
    () => bundles.find((b) => b.device.id === selectedId) ?? bundles[0],
    [bundles, selectedId],
  );

  const kpis = useMemo(() => {
    const totalKg = bundles.reduce(
      (acc, b) => acc + b.emptyings.reduce((s, e) => s + e.wet_kg, 0),
      0,
    );
    const openAlerts = bundles.filter(
      (b) => getStationHealth(b, referenceNowIso).status !== "ok",
    ).length;
    const batts = bundles
      .map((b) => b.latestReading?.batt_v)
      .filter((v): v is number => typeof v === "number");
    const avgBatt = batts.length ? batts.reduce((a, b) => a + b, 0) / batts.length : 0;
    return {
      totalUnits: bundles.length,
      totalKg,
      openAlerts,
      avgBatt,
    };
  }, [bundles, referenceNowIso]);

  function handleSelectStation(id: string) {
    setSelectedId(id);
    setFormDeviceId(id);
    setFeedback(null);
  }

  async function handleQueueCommand(cmd: PodCommand) {
    if (!selected) return;
    setBusy(true);
    const res = await queueCommandToSupabase(selected.device.id, cmd);
    setBusy(false);
    if (!res.ok) {
      setFeedback(`Error queuing command: ${res.error}`);
      return;
    }
    setBundles((prev) =>
      prev.map((b) =>
        b.device.id === selected.device.id
          ? {
              ...b,
              device: { ...b.device, pending_command: cmd },
            }
          : b,
      ),
    );
    setFeedback(`Queued "${cmd}" for ${selected.device.id} (delivered on next 15-min report).`);
  }

  async function handleSubmitEmptying(e: React.FormEvent) {
    e.preventDefault();
    const kg = Number(wetKg);
    const pct = Number(plasticPct);
    if (!Number.isFinite(kg) || kg <= 0) {
      setFeedback("Enter a valid wet weight in kg (> 0).");
      return;
    }
    const share = Number.isFinite(pct) && pct >= 0 && pct <= 100 ? pct / 100 : null;
    const trimmedNotes = notes.trim();
    const formattedNotes =
      trimmedNotes && !/[.!?]$/.test(trimmedNotes) ? `${trimmedNotes}.` : trimmedNotes;
    const noteText = [
      formattedNotes,
      probesWiped ? "Probes wiped & checked." : "",
    ]
      .filter(Boolean)
      .join(" ");

    setBusy(true);
    const res = await submitEmptyingToSupabase({
      device_id: formDeviceId,
      wet_kg: kg,
      plastic_share: share,
      notes: noteText,
      photo_url: photoUrl.trim() || null,
    });
    setBusy(false);

    if (!res.ok) {
      setFeedback(`Failed to log emptying: ${res.error}`);
      return;
    }

    const newEntry = {
      id: Date.now(),
      device_id: formDeviceId,
      emptied_at: referenceNowIso,
      wet_kg: kg,
      plastic_share: share,
      notes: noteText || "Routine bag emptying logged.",
      photo_url: photoUrl.trim() || null,
    };

    // Mirrors Supabase trigger emptying_queues_clear(): clears Hold/bag_full & queues "clear".
    setBundles((prev) =>
      prev.map((b) => {
        if (b.device.id !== formDeviceId) return b;
        const clearedLatest = b.latestReading
          ? {
              ...b.latestReading,
              mode: "skim" as const,
              alerts: b.latestReading.alerts.filter((a) => a !== "bag_full"),
              level_delta_mm: 98,
            }
          : null;
        return {
          ...b,
          device: { ...b.device, pending_command: "clear" },
          latestReading: clearedLatest,
          emptyings: [newEntry, ...b.emptyings],
        };
      }),
    );

    setSelectedId(formDeviceId);
    setNotes("");
    setPhotoUrl("");
    setFeedback(
      `Logged ${kg.toFixed(1)} kg emptying for ${formDeviceId}. Bag-full hold cleared & "clear" command queued.`,
    );
  }

  const health = selected ? getStationHealth(selected, referenceNowIso) : null;
  const latest = selected?.latestReading ?? null;

  return (
    <>
      <TopNav active="fleet" mode={mode} stationId={selected?.device.id} />
      <main className="shell">
        <div className="page-head">
          <div>
            <div className="eyebrow">Operations Command</div>
            <h1>Hyderabad Civic Skimmer Fleet</h1>
          </div>
          {selected && (
            <div style={{ display: "flex", gap: 10, flexWrap: "wrap" }}>
              <Link href={`/station/${selected.device.id}`} className="btn">
                Open Sponsor QR Page →
              </Link>
              <Link href={`/station/${selected.device.id}/certificate`} className="btn btn-gold">
                CSR Monthly Certificate
              </Link>
            </div>
          )}
        </div>

        {/* KPI Strip */}
        <section className="kpi-grid" aria-label="Fleet summary">
          <div className="card kpi-card">
            <div className="kpi-label">Active Stations</div>
            <div className="kpi-val num">{kpis.totalUnits}</div>
            <div className="kpi-sub">Hussain Sagar · Durgam · Saroornagar</div>
          </div>
          <div className="card kpi-card">
            <div className="kpi-label">Logged Wet Catch</div>
            <div className="kpi-val num">{kpis.totalKg.toFixed(1)} kg</div>
            <div className="kpi-sub">Weighed at crew emptying</div>
          </div>
          <div className="card kpi-card">
            <div className="kpi-label">Attention Needed</div>
            <div
              className="kpi-val num"
              style={{ color: kpis.openAlerts > 0 ? "var(--alert)" : "var(--ok)" }}
            >
              {kpis.openAlerts}
            </div>
            <div className="kpi-sub">Bag full, fault, or silent &gt;45 min</div>
          </div>
          <div className="card kpi-card">
            <div className="kpi-label">Fleet Mean Battery</div>
            <div className="kpi-val num">{kpis.avgBatt.toFixed(1)} V</div>
            <div className="kpi-sub">24 V LiFePO4 · SmartSolar MPPT</div>
          </div>
        </section>

        {feedback && (
          <div
            role="status"
            style={{
              marginBottom: 20,
              padding: "12px 16px",
              borderRadius: 10,
              border: "1px solid var(--green)",
              background: "rgba(18, 48, 47, 0.08)",
              color: "var(--green)",
              fontWeight: 500,
            }}
          >
            {feedback}
          </div>
        )}

        <div className="two-col">
          {/* Left column: Fleet Map + Audit Log */}
          <div className="stack">
            <section className="card">
              <div
                style={{
                  display: "flex",
                  justifyContent: "space-between",
                  alignItems: "baseline",
                  marginBottom: 12,
                }}
              >
                <h2>Station Map</h2>
                <span style={{ fontSize: 12, color: "var(--muted)" }}>
                  15-min telemetry · 45-min silence watch
                </span>
              </div>
              <FleetMap
                bundles={bundles}
                selectedId={selected?.device.id ?? ""}
                onSelect={handleSelectStation}
                referenceNowIso={referenceNowIso}
              />
            </section>

            <section className="card">
              <div
                style={{
                  display: "flex",
                  justifyContent: "space-between",
                  alignItems: "baseline",
                  marginBottom: 10,
                }}
              >
                <h2>Recent Crew Emptying Audit</h2>
                <span style={{ fontSize: 12, color: "var(--muted)" }}>
                  {selected?.device.id}
                </span>
              </div>
              <div className="table-wrap">
                <table className="audit">
                  <thead>
                    <tr>
                      <th>Date</th>
                      <th>Wet Weight</th>
                      <th>Plastic</th>
                      <th>Field Notes</th>
                    </tr>
                  </thead>
                  <tbody>
                    {(selected?.emptyings ?? []).map((emp) => (
                      <tr key={emp.id}>
                        <td className="num" style={{ whiteSpace: "nowrap" }}>
                          {emp.emptied_at.slice(0, 10)}
                        </td>
                        <td className="num">
                          <strong>{emp.wet_kg.toFixed(1)} kg</strong>
                        </td>
                        <td className="num">
                          {emp.plastic_share !== null
                            ? `${Math.round(emp.plastic_share * 100)}%`
                            : "—"}
                        </td>
                        <td style={{ color: "var(--muted)" }}>{emp.notes || "—"}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </section>
          </div>

          {/* Right column: Selected Station Telemetry + Log Emptying Form */}
          <div className="stack">
            {selected && health && (
              <section className="card">
                <div
                  style={{
                    display: "flex",
                    justifyContent: "space-between",
                    alignItems: "flex-start",
                    gap: 12,
                  }}
                >
                  <div>
                    <div className="eyebrow">{selected.device.lake_name}</div>
                    <h2>{selected.device.id}</h2>
                    <div style={{ fontSize: 13, color: "var(--muted)", marginTop: 2 }}>
                      {selected.device.site_name}
                    </div>
                  </div>
                  <span
                    className={`badge ${
                      health.status === "ok"
                        ? "badge-ok"
                        : health.status === "bag_full" || health.status === "storm"
                          ? "badge-alert"
                          : "badge-warn"
                    }`}
                  >
                    {health.label}
                  </span>
                </div>

                <div
                  style={{
                    display: "flex",
                    gap: 8,
                    flexWrap: "wrap",
                    alignItems: "center",
                    marginTop: 12,
                    fontSize: 12,
                    color: "var(--muted)",
                  }}
                >
                  <span className="badge badge-neutral">
                    Mode: {latest?.mode.toUpperCase() ?? "—"}
                  </span>
                  <span>Sponsor: {selected.device.sponsor ?? "Pilot"}</span>
                  <span>Last report: {fmtTime(selected.device.last_seen_at)}</span>
                </div>

                {hasAlgalBloomRisk(latest) && (
                  <div
                    style={{
                      marginTop: 10,
                      fontSize: 12,
                      padding: "8px 10px",
                      borderRadius: 8,
                      border: "1px solid rgba(184, 106, 18, 0.35)",
                      background: "var(--warn-bg)",
                      color: "var(--warn)",
                      fontWeight: 500,
                    }}
                  >
                    <strong>Algal Bloom Risk:</strong> High turbidity (turbidity_v &lt; 1.8 V) with{" "}
                    {latest?.ph !== null && latest?.ph !== undefined && latest.ph > 8.6
                      ? `elevated daytime pH (${latest.ph.toFixed(2)} > 8.6)`
                      : `low DO (${latest?.do_mg_l?.toFixed(1) ?? "—"} < 4.0 mg/L)`}
                    . Verify 03:00–06:00 aeration &amp; wipe probes on next visit.
                  </div>
                )}

                {selected.device.pending_command && (
                  <div
                    style={{
                      marginTop: 10,
                      fontSize: 12,
                      padding: "7px 10px",
                      borderRadius: 8,
                      background: "var(--gold-soft)",
                      color: "var(--warn)",
                      fontWeight: 600,
                    }}
                  >
                    Pending server command: {selected.device.pending_command.toUpperCase()}
                  </div>
                )}

                <div className="tel-grid">
                  <div className="tel-cell">
                    <small>Inside Drop</small>
                    <b className="num">
                      {latest?.level_delta_mm !== null && latest?.level_delta_mm !== undefined
                        ? `${latest.level_delta_mm} mm`
                        : "—"}
                    </b>
                  </div>
                  <div className="tel-cell">
                    <small>Battery / PV</small>
                    <b className="num">
                      {latest?.batt_v?.toFixed(1) ?? "—"} V · {latest?.pv_w ?? "—"} W
                    </b>
                  </div>
                  <div className="tel-cell">
                    <small>Solar Yield</small>
                    <b className="num">
                      {latest?.yield_today_wh ?? "—"} Wh (
                      {latest?.charger_state !== null && latest?.charger_state !== undefined
                        ? CHARGER_STATES[latest.charger_state] ?? latest.charger_state
                        : "—"}
                      )
                    </b>
                  </div>
                  <div className="tel-cell">
                    <small>Water Temp / TDS</small>
                    <b className="num">
                      {latest?.water_c?.toFixed(1) ?? "—"} °C · {latest?.tds_ppm ?? "—"} ppm
                    </b>
                  </div>
                  <div className="tel-cell">
                    <small>Turbidity / pH</small>
                    <b className="num">
                      {latest?.turbidity_v?.toFixed(2) ?? "—"} V · {latest?.ph?.toFixed(2) ?? "—"}
                    </b>
                  </div>
                  <div className="tel-cell">
                    <small>4G Signal / Tilt</small>
                    <b className="num">
                      {latest?.csq ?? "—"}/31 · {latest?.tilt_deg?.toFixed(1) ?? "—"}°
                    </b>
                  </div>
                </div>

                <div
                  style={{
                    marginTop: 14,
                    paddingTop: 14,
                    borderTop: "1px solid var(--line)",
                    display: "flex",
                    alignItems: "center",
                    justifyContent: "space-between",
                    gap: 8,
                    flexWrap: "wrap",
                  }}
                >
                  <span style={{ fontSize: 12, fontWeight: 600, color: "var(--muted)" }}>
                    POD COMMAND:
                  </span>
                  <div style={{ display: "flex", gap: 6, flexWrap: "wrap" }}>
                    {(["auto", "hold", "storm", "clear"] as PodCommand[]).map((cmd) => (
                      <button
                        key={cmd}
                        type="button"
                        className="btn"
                        disabled={busy}
                        onClick={() => handleQueueCommand(cmd)}
                        style={{ padding: "5px 10px", fontSize: 12 }}
                      >
                        {cmd}
                      </button>
                    ))}
                  </div>
                </div>
              </section>
            )}

            <section className="card">
              <div className="eyebrow">Crew Field Form</div>
              <h2 style={{ marginBottom: 12 }}>Log Bag Emptying</h2>
              <form onSubmit={handleSubmitEmptying} className="form-grid">
                <div className="field full">
                  <label htmlFor="emp-device">Station</label>
                  <select
                    id="emp-device"
                    value={formDeviceId}
                    onChange={(e) => setFormDeviceId(e.target.value)}
                  >
                    {bundles.map((b) => (
                      <option key={b.device.id} value={b.device.id}>
                        {b.device.id} — {b.device.lake_name}
                      </option>
                    ))}
                  </select>
                </div>

                <div className="field">
                  <label htmlFor="emp-kg">Wet Weight (kg)</label>
                  <input
                    id="emp-kg"
                    type="number"
                    step="0.1"
                    min="0.1"
                    required
                    value={wetKg}
                    onChange={(e) => setWetKg(e.target.value)}
                  />
                </div>

                <div className="field">
                  <label htmlFor="emp-plastic">Plastic Share (%)</label>
                  <input
                    id="emp-plastic"
                    type="number"
                    step="1"
                    min="0"
                    max="100"
                    value={plasticPct}
                    onChange={(e) => setPlasticPct(e.target.value)}
                  />
                </div>

                <div className="field full">
                  <label htmlFor="emp-photo">Photo URL (optional)</label>
                  <input
                    id="emp-photo"
                    type="url"
                    placeholder="https://..."
                    value={photoUrl}
                    onChange={(e) => setPhotoUrl(e.target.value)}
                  />
                </div>

                <div className="field full">
                  <label htmlFor="emp-notes">Catch &amp; Maintenance Notes</label>
                  <textarea
                    id="emp-notes"
                    rows={2}
                    placeholder="Waste composition, mesh rinse, battery bay check..."
                    value={notes}
                    onChange={(e) => setNotes(e.target.value)}
                  />
                </div>

                <div className="field full">
                  <label
                    style={{
                      display: "flex",
                      alignItems: "center",
                      gap: 8,
                      textTransform: "none",
                      letterSpacing: 0,
                      fontSize: 13,
                      color: "var(--ink)",
                    }}
                  >
                    <input
                      type="checkbox"
                      checked={probesWiped}
                      onChange={(e) => setProbesWiped(e.target.checked)}
                      style={{ width: "auto" }}
                    />
                    Turbidity, TDS &amp; pH probes wiped clean during visit
                  </label>
                </div>

                <div className="field full">
                  <button type="submit" className="btn btn-primary" disabled={busy}>
                    Save Emptying &amp; Clear Pod Hold
                  </button>
                </div>
              </form>
            </section>
          </div>
        </div>
      </main>
    </>
  );
}
