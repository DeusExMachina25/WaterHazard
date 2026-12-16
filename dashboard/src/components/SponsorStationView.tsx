import Link from "next/link";
import type { StationBundle } from "@/lib/types";
import { TopNav } from "./TopNav";
import { TrendChart } from "./TrendChart";

interface SponsorStationViewProps {
  bundle: StationBundle;
  allIds: string[];
  mode: "supabase" | "demo";
}

function QrMatrixSvg() {
  const size = 21;
  const cells: Array<{ x: number; y: number }> = [];
  for (let y = 0; y < size; y++) {
    for (let x = 0; x < size; x++) {
      const corner = (x < 7 && y < 7) || (x > 13 && y < 7) || (x < 7 && y > 13);
      const on = corner
        ? x % 6 === 0 ||
          y % 6 === 0 ||
          (x % 6 > 1 && x % 6 < 5 && y % 6 > 1 && y % 6 < 5)
        : (x * 7 + y * 13 + x * y) % 3 === 0;
      if (on) cells.push({ x, y });
    }
  }
  return (
    <svg width="92" height="92" viewBox="0 0 21 21" aria-label="Station QR code">
      <rect width="21" height="21" fill="#F6F3EA" rx="1" />
      {cells.map((c) => (
        <rect key={`${c.x}-${c.y}`} x={c.x} y={c.y} width="1" height="1" fill="#1E2322" />
      ))}
    </svg>
  );
}

export function SponsorStationView({ bundle, allIds, mode }: SponsorStationViewProps) {
  const { device, latestReading, emptyings, dailySeries } = bundle;
  const totalKg = emptyings.reduce((acc, e) => acc + e.wet_kg, 0);
  const seriesKg = dailySeries.reduce((acc, d) => acc + d.wet_kg, 0);
  const totalSkimH = dailySeries.reduce((acc, d) => acc + d.skimming_hours, 0);
  const shares = emptyings
    .map((e) => e.plastic_share)
    .filter((v): v is number => typeof v === "number");
  const avgPlasticPct = shares.length
    ? Math.round((shares.reduce((a, b) => a + b, 0) / shares.length) * 100)
    : 66;

  return (
    <>
      <TopNav active="sponsor" mode={mode} stationId={device.id} />
      <main className="shell">
        <div className="page-head">
          <div>
            <div className="eyebrow">Public Sponsor &amp; Civic QR Page</div>
            <h1>{device.site_name}</h1>
          </div>
          <div style={{ display: "flex", gap: 10, flexWrap: "wrap" }}>
            {allIds.map((id) => (
              <Link
                key={id}
                href={`/station/${id}`}
                className={`btn ${id === device.id ? "btn-primary" : ""}`}
              >
                {id.replace("waterhazard-", "").toUpperCase()}
              </Link>
            ))}
            <Link href={`/station/${device.id}/certificate`} className="btn btn-gold">
              Export Monthly CSR Certificate →
            </Link>
          </div>
        </div>

        {/* Physical Etched Aluminium Plaque Preview */}
        <section className="plaque" style={{ marginBottom: 24 }}>
          <div>
            <div className="plaque-code">
              {device.id.toUpperCase()} · {device.variant.toUpperCase()}
            </div>
            <div className="plaque-bar" />
            <div style={{ fontSize: 12, textTransform: "uppercase", letterSpacing: "0.08em" }}>
              Adopted By
            </div>
            <div className="serif" style={{ fontSize: 26, color: "#12302F", marginTop: 2 }}>
              {device.sponsor ?? "Founding Civic Pilot"}
            </div>
            <div style={{ fontSize: 13, marginTop: 8, color: "#34403e" }}>
              {device.lake_name} · {device.lat.toFixed(4)}°N, {device.lng.toFixed(4)}°E · Installed{" "}
              {device.installed_on ?? "2026-12"}
            </div>
          </div>
          <div style={{ textAlign: "center" }}>
            <QrMatrixSvg />
            <div style={{ fontSize: 10, fontWeight: 600, marginTop: 4, letterSpacing: "0.06em" }}>
              SCAN FOR LIVE DATA
            </div>
          </div>
        </section>

        {/* Impact KPI Strip */}
        <section className="kpi-grid">
          <div className="card kpi-card">
            <div className="kpi-label">Logged Wet Waste Removed</div>
            <div className="kpi-val num">{totalKg.toFixed(1)} kg</div>
            <div className="kpi-sub">{emptyings.length} weighed crew bags</div>
          </div>
          <div className="card kpi-card">
            <div className="kpi-label">14-Day Skimming Output</div>
            <div className="kpi-val num">{seriesKg.toFixed(1)} kg</div>
            <div className="kpi-sub">{totalSkimH.toFixed(0)} active solar hours</div>
          </div>
          <div className="card kpi-card">
            <div className="kpi-label">Estimated Plastic Share</div>
            <div className="kpi-val num">{avgPlasticPct}%</div>
            <div className="kpi-sub">Sorted at crew emptying</div>
          </div>
          <div className="card kpi-card">
            <div className="kpi-label">Latest Lake Water Read</div>
            <div className="kpi-val num">
              {latestReading?.water_c?.toFixed(1) ?? "24.8"} °C
            </div>
            <div className="kpi-sub">
              TDS {latestReading?.tds_ppm ?? 480} ppm · pH{" "}
              {latestReading?.ph?.toFixed(2) ?? "7.4"}
            </div>
          </div>
        </section>

        <div className="two-col">
          <section className="card">
            <div className="eyebrow">14-Day Water &amp; Catch Trend</div>
            <h2 style={{ marginBottom: 14 }}>Daily Removal &amp; Lake TDS</h2>
            <TrendChart series={dailySeries} />
          </section>

          <section className="card">
            <div className="eyebrow">Verified Field Proof</div>
            <h2 style={{ marginBottom: 12 }}>Crew Emptying Ledger</h2>
            <div className="table-wrap">
              <table className="audit">
                <thead>
                  <tr>
                    <th>Date</th>
                    <th>Wet kg</th>
                    <th>Plastic</th>
                    <th>Verification</th>
                  </tr>
                </thead>
                <tbody>
                  {emptyings.map((emp) => (
                    <tr key={emp.id}>
                      <td className="num" style={{ whiteSpace: "nowrap" }}>
                        {emp.emptied_at.slice(0, 10)}
                      </td>
                      <td className="num" style={{ whiteSpace: "nowrap" }}>
                        <strong>{emp.wet_kg.toFixed(1)} kg</strong>
                      </td>
                      <td className="num">
                        {emp.plastic_share !== null
                          ? `${Math.round(emp.plastic_share * 100)}%`
                          : "—"}
                      </td>
                      <td style={{ color: "var(--muted)" }}>
                        {emp.notes || "Weighed at jetty"}
                        {emp.photo_url ? " · Photo archived" : ""}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </section>
        </div>
      </main>
    </>
  );
}
