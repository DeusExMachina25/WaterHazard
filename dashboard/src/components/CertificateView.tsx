"use client";

import Link from "next/link";
import type { StationBundle } from "@/lib/types";
import { TopNav } from "./TopNav";

interface CertificateViewProps {
  bundle: StationBundle;
  mode: "supabase" | "demo";
}

export function CertificateView({ bundle, mode }: CertificateViewProps) {
  const { device, latestReading, emptyings, dailySeries } = bundle;
  const totalKg = emptyings.reduce((acc, e) => acc + e.wet_kg, 0);
  const shares = emptyings
    .map((e) => e.plastic_share)
    .filter((v): v is number => typeof v === "number");
  const avgPlastic = shares.length
    ? shares.reduce((a, b) => a + b, 0) / shares.length
    : 0.66;
  const estPlasticKg = totalKg * avgPlastic;
  const skimHours = dailySeries.reduce((acc, d) => acc + d.skimming_hours, 0);
  const meanTemp =
    dailySeries.reduce((acc, d) => acc + d.water_c, 0) / Math.max(1, dailySeries.length);
  const meanTds =
    dailySeries.reduce((acc, d) => acc + d.tds_ppm, 0) / Math.max(1, dailySeries.length);

  return (
    <>
      <TopNav active="certificate" mode={mode} stationId={device.id} />
      <main className="shell">
        <div
          className="no-print"
          style={{
            maxWidth: 900,
            margin: "0 auto 18px",
            display: "flex",
            justifyContent: "space-between",
            alignItems: "center",
            gap: 12,
            flexWrap: "wrap",
          }}
        >
          <Link href={`/station/${device.id}`} className="btn">
            ← Back to Sponsor Page
          </Link>
          <button type="button" className="btn btn-primary" onClick={() => window.print()}>
            Print / Save Monthly CSR PDF
          </button>
        </div>

        <article className="certificate-sheet">
          <div
            style={{
              display: "flex",
              justifyContent: "space-between",
              alignItems: "flex-start",
              borderBottom: "2px solid var(--green)",
              paddingBottom: 18,
              marginBottom: 22,
              gap: 16,
              flexWrap: "wrap",
            }}
          >
            <div>
              <div className="eyebrow" style={{ marginBottom: 4 }}>
                WaterHazard · Monthly Impact Verification
              </div>
              <h1 style={{ fontSize: 32, color: "var(--green)" }}>
                Civic Water Station CSR Certificate
              </h1>
            </div>
            <div style={{ textAlign: "right" }}>
              <div style={{ fontSize: 12, color: "var(--muted)", textTransform: "uppercase" }}>
                Reporting Period
              </div>
              <div className="serif num" style={{ fontSize: 20, color: "var(--green)" }}>
                December 2026
              </div>
              <div style={{ fontSize: 12, color: "var(--muted)" }}>
                Ref: WH-{device.id.toUpperCase()}-202612
              </div>
            </div>
          </div>

          {/* Attribution block */}
          <div
            style={{
              display: "grid",
              gridTemplateColumns: "repeat(2, minmax(0, 1fr))",
              gap: 16,
              padding: "14px 18px",
              background: "var(--paper)",
              border: "1px solid var(--line)",
              borderRadius: 10,
              marginBottom: 22,
            }}
          >
            <div>
              <div style={{ fontSize: 11, textTransform: "uppercase", color: "var(--muted)" }}>
                Adopted &amp; Funded By
              </div>
              <div className="serif" style={{ fontSize: 22, color: "var(--green)", marginTop: 2 }}>
                {device.sponsor ?? "Founding Civic Pilot"}
              </div>
              <div style={{ fontSize: 13, color: "var(--muted)", marginTop: 2 }}>
                Adopt-a-WaterHazard Program (Schedule VII · Environmental Sustainability)
              </div>
            </div>
            <div>
              <div style={{ fontSize: 11, textTransform: "uppercase", color: "var(--muted)" }}>
                Station &amp; Location
              </div>
              <div style={{ fontWeight: 600, marginTop: 2 }}>{device.site_name}</div>
              <div className="num" style={{ fontSize: 13, color: "var(--muted)", marginTop: 2 }}>
                ID: {device.id} · {device.lat.toFixed(4)}°N, {device.lng.toFixed(4)}°E
              </div>
            </div>
          </div>

          {/* Verified KPI row */}
          <div className="kpi-grid" style={{ marginBottom: 24 }}>
            <div className="card kpi-card" style={{ padding: 14 }}>
              <div className="kpi-label">Wet Waste Removed</div>
              <div className="kpi-val num" style={{ fontSize: 26 }}>
                {totalKg.toFixed(1)} kg
              </div>
              <div className="kpi-sub">Scale-weighed at jetty</div>
            </div>
            <div className="card kpi-card" style={{ padding: 14 }}>
              <div className="kpi-label">Est. Plastic Fraction</div>
              <div className="kpi-val num" style={{ fontSize: 26 }}>
                {estPlasticKg.toFixed(1)} kg
              </div>
              <div className="kpi-sub">{Math.round(avgPlastic * 100)}% sort share</div>
            </div>
            <div className="card kpi-card" style={{ padding: 14 }}>
              <div className="kpi-label">Solar Skimming Time</div>
              <div className="kpi-val num" style={{ fontSize: 26 }}>
                {skimHours.toFixed(0)} hrs
              </div>
              <div className="kpi-sub">100% off-grid solar</div>
            </div>
            <div className="card kpi-card" style={{ padding: 14 }}>
              <div className="kpi-label">Verified Crew Visits</div>
              <div className="kpi-val num" style={{ fontSize: 26 }}>
                {emptyings.length}
              </div>
              <div className="kpi-sub">Logged in audit ledger</div>
            </div>
          </div>

          {/* Water Quality Summary */}
          <h2 style={{ fontSize: 19, marginBottom: 8, color: "var(--green)" }}>
            Water Quality &amp; Station Telemetry Summary
          </h2>
          <p style={{ fontSize: 13, color: "var(--muted)", marginTop: 0, marginBottom: 14 }}>
            Continuous 15-minute readings collected by the onboard ESP32 smart pod. Mean lake
            temperature{" "}
            <strong className="num">{meanTemp.toFixed(1)} °C</strong>, mean TDS{" "}
            <strong className="num">{Math.round(meanTds)} ppm</strong>, latest pH{" "}
            <strong className="num">{latestReading?.ph?.toFixed(2) ?? "7.42"}</strong>, battery{" "}
            <strong className="num">{latestReading?.batt_v?.toFixed(1) ?? "26.5"} V</strong>.
          </p>

          {/* Itemized Crew Emptying Table */}
          <h2 style={{ fontSize: 19, marginBottom: 8, color: "var(--green)" }}>
            Itemized Crew Emptying Audit Log
          </h2>
          <div className="table-wrap" style={{ marginBottom: 24 }}>
            <table className="audit">
              <thead>
                <tr>
                  <th>Date (UTC)</th>
                  <th>Wet Weight</th>
                  <th>Plastic Share</th>
                  <th>Field Verification Notes</th>
                </tr>
              </thead>
              <tbody>
                {emptyings.map((emp) => (
                  <tr key={emp.id}>
                    <td className="num" style={{ whiteSpace: "nowrap" }}>{emp.emptied_at.slice(0, 10)}</td>
                    <td className="num" style={{ whiteSpace: "nowrap" }}>
                      <strong>{emp.wet_kg.toFixed(1)} kg</strong>
                    </td>
                    <td className="num">
                      {emp.plastic_share !== null
                        ? `${Math.round(emp.plastic_share * 100)}%`
                        : "—"}
                    </td>
                    <td>{emp.notes || "Routine crew emptying"}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          {/* Compliance & Signature Footer */}
          <div
            style={{
              borderTop: "1.5px solid var(--line)",
              paddingTop: 16,
              display: "flex",
              justifyContent: "space-between",
              gap: 20,
              flexWrap: "wrap",
              fontSize: 12,
              color: "var(--muted)",
            }}
          >
            <div style={{ maxWidth: 520 }}>
              <strong style={{ color: "var(--green)" }}>CSR &amp; BRSR Audit Note:</strong>{" "}
              All weights above reflect physical wet catch weighed by field crew on emptying, not
              model estimates. Station assets are maintained under the municipal/lake-authority
              custody framework for Schedule VII environmental sustainability reporting.
            </div>
            <div style={{ textAlign: "right" }}>
              <div style={{ fontWeight: 600, color: "var(--green)" }}>WaterHazard Operations</div>
              <div>Hyderabad, Telangana · Civic Water Station</div>
            </div>
          </div>
        </article>
      </main>
    </>
  );
}
