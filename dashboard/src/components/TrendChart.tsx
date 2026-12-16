import type { DailySeriesPoint } from "@/lib/types";

interface TrendChartProps {
  series: DailySeriesPoint[];
}

export function TrendChart({ series }: TrendChartProps) {
  const w = 680;
  const h = 210;
  const padL = 36;
  const padR = 16;
  const padT = 18;
  const padB = 30;
  const innerW = w - padL - padR;
  const innerH = h - padT - padB;

  const maxKg = Math.max(3.5, ...series.map((d) => d.wet_kg));
  const barW = innerW / Math.max(1, series.length);

  const tdsMin = Math.min(...series.map((d) => d.tds_ppm)) - 20;
  const tdsMax = Math.max(...series.map((d) => d.tds_ppm)) + 20;
  const tdsSpan = Math.max(1, tdsMax - tdsMin);

  const linePoints = series
    .map((d, i) => {
      const x = padL + i * barW + barW / 2;
      const y = padT + innerH - ((d.tds_ppm - tdsMin) / tdsSpan) * innerH;
      return `${x.toFixed(1)},${y.toFixed(1)}`;
    })
    .join(" ");

  return (
    <div>
      <svg
        viewBox={`0 0 ${w} ${h}`}
        role="img"
        aria-label="14-day wet catch and water TDS trend"
        style={{ width: "100%", height: "auto", display: "block" }}
      >
        {[0, 0.5, 1].map((frac) => {
          const y = padT + innerH * (1 - frac);
          const kgVal = (maxKg * frac).toFixed(1);
          return (
            <g key={frac}>
              <line x1={padL} y1={y} x2={w - padR} y2={y} stroke="#d8d1bf" strokeDasharray="3 3" />
              <text x={padL - 6} y={y + 4} textAnchor="end" fontSize="10" fill="#5a6562">
                {kgVal}
              </text>
            </g>
          );
        })}

        {series.map((d, i) => {
          const bh = (d.wet_kg / maxKg) * innerH;
          const x = padL + i * barW + barW * 0.2;
          const y = padT + innerH - bh;
          return (
            <g key={d.date}>
              <rect
                x={x}
                y={y}
                width={Math.max(6, barW * 0.6)}
                height={bh}
                rx="3"
                fill="#12302F"
                fillOpacity="0.86"
              />
              {i % 2 === 0 && (
                <text
                  x={padL + i * barW + barW / 2}
                  y={h - 9}
                  textAnchor="middle"
                  fontSize="10"
                  fill="#5a6562"
                >
                  {d.label}
                </text>
              )}
            </g>
          );
        })}

        <polyline
          fill="none"
          stroke="#E9A23B"
          strokeWidth="2.4"
          strokeLinecap="round"
          strokeLinejoin="round"
          points={linePoints}
        />
        {series.map((d, i) => {
          const x = padL + i * barW + barW / 2;
          const y = padT + innerH - ((d.tds_ppm - tdsMin) / tdsSpan) * innerH;
          return <circle key={`pt-${d.date}`} cx={x} cy={y} r="3" fill="#E9A23B" stroke="#fffdf8" strokeWidth="1" />;
        })}
      </svg>

      <div style={{ display: "flex", gap: 18, fontSize: 12, color: "var(--muted)", marginTop: 6 }}>
        <span>
          <strong style={{ color: "var(--green)" }}>■</strong> Daily wet catch (kg)
        </span>
        <span>
          <strong style={{ color: "var(--gold)" }}>●</strong> Lake TDS trend (ppm)
        </span>
      </div>
    </div>
  );
}
