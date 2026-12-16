import Link from "next/link";

interface TopNavProps {
  active: "fleet" | "sponsor" | "certificate";
  mode: "supabase" | "demo";
  stationId?: string;
}

export function TopNav({ active, mode, stationId = "waterhazard-dock-01" }: TopNavProps) {
  return (
    <header className="topnav no-print">
      <div className="topnav-inner">
        <Link href="/" className="brand">
          <span className="brand-mark" aria-hidden="true" />
          <div>
            <div className="brand-title">WaterHazard</div>
            <div className="brand-sub">Civic Water Station · Hyderabad</div>
          </div>
        </Link>

        <nav className="nav-links" aria-label="Primary navigation">
          <Link href="/" className={`nav-pill ${active === "fleet" ? "active" : ""}`}>
            Fleet Operations
          </Link>
          <Link
            href={`/station/${stationId}`}
            className={`nav-pill ${active === "sponsor" ? "active" : ""}`}
          >
            Sponsor QR Page
          </Link>
          <Link
            href={`/station/${stationId}/certificate`}
            className={`nav-pill ${active === "certificate" ? "active" : ""}`}
          >
            CSR Certificate
          </Link>
          <span className="mode-badge" title="Connect Supabase in .env.local for live telemetry">
            <span className={`mode-dot ${mode === "supabase" ? "live" : ""}`} />
            {mode === "supabase" ? "Live Supabase" : "Demo Mode · Supabase Ready"}
          </span>
        </nav>
      </div>
    </header>
  );
}
