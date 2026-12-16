"use client";

import { getStationHealth } from "@/lib/data";
import type { StationBundle } from "@/lib/types";

interface FleetMapProps {
  bundles: StationBundle[];
  selectedId: string;
  onSelect: (id: string) => void;
  referenceNowIso: string;
}

const STATUS_COLOR = {
  ok: "#216e54",
  bag_full: "#a63429",
  low_battery: "#b86a12",
  silent: "#b86a12",
  storm: "#a63429",
  algal_bloom_risk: "#b86a12",
};

export function FleetMap({ bundles, selectedId, onSelect, referenceNowIso }: FleetMapProps) {
  return (
    <div style={{ position: "relative" }}>
      <svg
        viewBox="0 0 640 360"
        role="img"
        aria-label="Hyderabad pilot lakes fleet map"
        style={{
          width: "100%",
          height: "auto",
          display: "block",
          borderRadius: 12,
          border: "1px solid var(--line)",
          background: "#eae5d6",
        }}
      >
        <defs>
          <pattern id="grid" width="32" height="32" patternUnits="userSpaceOnUse">
            <path d="M 32 0 L 0 0 0 32" fill="none" stroke="rgba(18,48,47,0.06)" strokeWidth="1" />
          </pattern>
        </defs>
        <rect width="640" height="360" fill="url(#grid)" />

        {/* Musi / Catchment subtle contour lines */}
        <path
          d="M 35 232 C 135 215, 225 238, 325 224 C 425 210, 515 245, 610 226"
          fill="none"
          stroke="rgba(18,48,47,0.16)"
          strokeWidth="2"
          strokeDasharray="5 5"
        />

        {/* Durgam Cheruvu lake silhouette */}
        <path
          d="M 105 130 C 130 105, 192 108, 206 138 C 218 164, 186 196, 148 190 C 110 184, 88 156, 105 130 Z"
          fill="#2d6661"
          fillOpacity="0.22"
          stroke="#12302f"
          strokeOpacity="0.35"
          strokeWidth="1.5"
        />
        <text x="155" y="210" textAnchor="middle" fontSize="11" fill="#4f5a58" fontWeight="600">
          DURGAM CHERUVU
        </text>

        {/* Hussain Sagar lake silhouette */}
        <path
          d="M 288 112 C 330 88, 396 100, 418 142 C 436 178, 405 224, 355 218 C 304 212, 266 174, 288 112 Z"
          fill="#2d6661"
          fillOpacity="0.26"
          stroke="#12302f"
          strokeOpacity="0.4"
          strokeWidth="1.5"
        />
        <text x="355" y="238" textAnchor="middle" fontSize="11" fill="#4f5a58" fontWeight="600">
          HUSSAIN SAGAR
        </text>

        {/* Saroornagar lake silhouette */}
        <path
          d="M 426 270 C 455 250, 514 256, 526 286 C 534 308, 502 332, 462 328 C 424 324, 406 292, 426 270 Z"
          fill="#2d6661"
          fillOpacity="0.22"
          stroke="#12302f"
          strokeOpacity="0.35"
          strokeWidth="1.5"
        />
        <text x="472" y="346" textAnchor="middle" fontSize="11" fill="#4f5a58" fontWeight="600">
          SAROORNAGAR LAKE
        </text>

        {/* Architectural scale & compass */}
        <text x="18" y="28" fontSize="11" fill="#5a6562" fontWeight="600" letterSpacing="1.2">
          HYDERABAD BASIN · 17.4°N 78.5°E
        </text>
        <g transform="translate(596,34)">
          <circle r="14" fill="none" stroke="#12302f" strokeOpacity="0.3" />
          <path d="M0 -10 L3.5 3 L0 0 L-3.5 3 Z" fill="#12302f" />
          <text y="-17" textAnchor="middle" fontSize="9" fill="#12302f" fontWeight="600">
            N
          </text>
        </g>

        {/* Station pins */}
        {bundles.map((b) => {
          const health = getStationHealth(b, referenceNowIso);
          const color = STATUS_COLOR[health.status];
          const isSelected = b.device.id === selectedId;
          const x = b.device.map_x;
          const y = b.device.map_y;
          return (
            <g
              key={b.device.id}
              transform={`translate(${x}, ${y})`}
              onClick={() => onSelect(b.device.id)}
              style={{ cursor: "pointer" }}
              role="button"
              tabIndex={0}
              aria-label={`Select ${b.device.id} (${health.label})`}
              onKeyDown={(e) => {
                if (e.key === "Enter" || e.key === " ") {
                  e.preventDefault();
                  onSelect(b.device.id);
                }
              }}
            >
              {health.status !== "ok" && (
                <circle r="20" fill={color} fillOpacity="0.16" stroke={color} strokeOpacity="0.4" />
              )}
              {isSelected && (
                <circle r="15" fill="none" stroke="#E9A23B" strokeWidth="2.5" />
              )}
              <circle r="9" fill="#F6F3EA" stroke={color} strokeWidth="3" />
              <circle r="3.5" fill={color} />

              <g transform="translate(14, -14)">
                <rect
                  x="0"
                  y="0"
                  width="124"
                  height="30"
                  rx="6"
                  fill={isSelected ? "#12302F" : "rgba(246, 243, 234, 0.94)"}
                  stroke={isSelected ? "#E9A23B" : "#c7bfa9"}
                  strokeWidth="1"
                />
                <text
                  x="8"
                  y="13"
                  fontSize="10"
                  fontWeight="600"
                  fill={isSelected ? "#F6F3EA" : "#1E2322"}
                >
                  {b.device.id.replace("waterhazard-", "").toUpperCase()}
                </text>
                <text
                  x="8"
                  y="24"
                  fontSize="9.5"
                  fill={isSelected ? "#E9A23B" : color}
                  fontWeight="600"
                >
                  {health.label}
                </text>
              </g>
            </g>
          );
        })}
      </svg>

      <div
        style={{
          display: "flex",
          gap: 16,
          flexWrap: "wrap",
          marginTop: 10,
          fontSize: 12,
          color: "var(--muted)",
        }}
      >
        <span>
          <strong style={{ color: "var(--ok)" }}>●</strong> Operational
        </span>
        <span>
          <strong style={{ color: "var(--alert)" }}>●</strong> Bag Full / Fault
        </span>
        <span>
          <strong style={{ color: "var(--warn)" }}>●</strong> Low Battery / Silent &gt;45m
        </span>
        <span>Click any pin to inspect telemetry &amp; queue commands</span>
      </div>
    </div>
  );
}
