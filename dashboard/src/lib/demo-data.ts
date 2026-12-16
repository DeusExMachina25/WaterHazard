import type {
  DailySeriesPoint,
  DeviceRecord,
  EmptyingRecord,
  ReadingRecord,
  StationBundle,
} from "./types";

// Deterministic anchor so SSR and client hydration always match in Demo Mode.
export const DEMO_NOW_ISO = "2026-12-16T14:00:00.000Z";

export const DEMO_DEVICES: DeviceRecord[] = [
  {
    id: "waterhazard-dock-01",
    variant: "dock",
    site_name: "Yacht Club Jetty, Hussain Sagar",
    lake_name: "Hussain Sagar",
    sponsor: "Nexus Select Trust",
    installed_on: "2026-11-18",
    last_seen_at: "2026-12-16T13:54:00.000Z",
    pending_command: null,
    command_sent_at: null,
    lat: 17.4239,
    lng: 78.4738,
    map_x: 345,
    map_y: 172,
  },
  {
    id: "waterhazard-dock-02",
    variant: "dock",
    site_name: "North Stone Ghat, Durgam Cheruvu",
    lake_name: "Durgam Cheruvu",
    sponsor: "Deccan Water Foundation",
    installed_on: "2026-11-26",
    last_seen_at: "2026-12-16T13:51:00.000Z",
    pending_command: null,
    command_sent_at: null,
    lat: 17.4294,
    lng: 78.3897,
    map_x: 158,
    map_y: 154,
  },
  {
    id: "waterhazard-trap-01",
    variant: "outfall",
    site_name: "Saroornagar East Outfall Pen",
    lake_name: "Saroornagar Lake",
    sponsor: "Founding Civic Pilot",
    installed_on: "2026-12-02",
    last_seen_at: "2026-12-16T13:04:00.000Z",
    pending_command: null,
    command_sent_at: null,
    lat: 17.3547,
    lng: 78.5267,
    map_x: 472,
    map_y: 298,
  },
];

export const DEMO_READINGS: ReadingRecord[] = [
  {
    id: 301,
    device_id: "waterhazard-dock-01",
    recorded_at: "2026-12-16T13:54:00.000Z",
    fw: "v1.0.0",
    uptime_s: 412800,
    mode: "skim",
    alerts: [],
    level_delta_mm: 102,
    tilt_deg: 1.4,
    leak: false,
    water_c: 24.8,
    turbidity_v: 2.34,
    tds_ppm: 482,
    ph: 7.42,
    do_mg_l: 5.8,
    batt_v: 26.8,
    batt_a: 3.1,
    pv_w: 146,
    yield_today_wh: 640,
    charger_state: 4,
    charger_err: 0,
    mat_mm: 240,
    csq: 21,
    lat: 17.4239,
    lng: 78.4738,
  },
  {
    id: 302,
    device_id: "waterhazard-dock-02",
    recorded_at: "2026-12-16T13:51:00.000Z",
    fw: "v1.0.0",
    uptime_s: 284100,
    mode: "hold",
    alerts: ["bag_full"],
    level_delta_mm: 194,
    tilt_deg: 1.8,
    leak: false,
    water_c: 24.3,
    turbidity_v: 2.12,
    tds_ppm: 396,
    ph: 7.55,
    do_mg_l: 6.1,
    batt_v: 26.2,
    batt_a: 4.2,
    pv_w: 122,
    yield_today_wh: 590,
    charger_state: 3,
    charger_err: 0,
    mat_mm: 165,
    csq: 18,
    lat: 17.4294,
    lng: 78.3897,
  },
  {
    id: 303,
    device_id: "waterhazard-trap-01",
    recorded_at: "2026-12-16T13:04:00.000Z",
    fw: "v1.0.0",
    uptime_s: 118400,
    mode: "idle",
    alerts: [],
    level_delta_mm: 18,
    tilt_deg: 2.1,
    leak: false,
    water_c: 25.1,
    turbidity_v: 1.95,
    tds_ppm: 548,
    ph: null,
    do_mg_l: null,
    batt_v: 25.9,
    batt_a: 0.4,
    pv_w: 19,
    yield_today_wh: 110,
    charger_state: 5,
    charger_err: 0,
    mat_mm: null,
    csq: 9,
    lat: 17.3547,
    lng: 78.5267,
  },
];

export const DEMO_EMPTYINGS: EmptyingRecord[] = [
  {
    id: 108,
    device_id: "waterhazard-dock-01",
    emptied_at: "2026-12-15T03:40:00.000Z",
    wet_kg: 4.8,
    plastic_share: 0.68,
    notes: "PET bottles, multilayer snack wrappers, marigold garlands. Turbidity probe wiped clean.",
    photo_url: "https://example.org/logs/wh-01-dec15.jpg",
  },
  {
    id: 107,
    device_id: "waterhazard-dock-01",
    emptied_at: "2026-12-13T03:25:00.000Z",
    wet_kg: 3.9,
    plastic_share: 0.64,
    notes: "Mostly thin film and thermocol fragments from east wind. Crest ring inspected.",
    photo_url: null,
  },
  {
    id: 106,
    device_id: "waterhazard-dock-01",
    emptied_at: "2026-12-10T03:50:00.000Z",
    wet_kg: 5.4,
    plastic_share: 0.71,
    notes: "Heavy morning plastic drift after weekend promenade crowd. Sensors calibrated.",
    photo_url: null,
  },
  {
    id: 105,
    device_id: "waterhazard-dock-01",
    emptied_at: "2026-12-07T03:30:00.000Z",
    wet_kg: 4.2,
    plastic_share: 0.62,
    notes: "Routine 72 h service; 1 mm mesh bag rinsed and reinstalled.",
    photo_url: null,
  },
  {
    id: 104,
    device_id: "waterhazard-dock-02",
    emptied_at: "2026-12-14T04:10:00.000Z",
    wet_kg: 3.6,
    plastic_share: 0.59,
    notes: "Mixed floating leaf litter and wrappers near north stone steps.",
    photo_url: null,
  },
  {
    id: 103,
    device_id: "waterhazard-dock-02",
    emptied_at: "2026-12-11T04:05:00.000Z",
    wet_kg: 4.1,
    plastic_share: 0.66,
    notes: "Routine service; battery bay inspected dry.",
    photo_url: null,
  },
  {
    id: 102,
    device_id: "waterhazard-trap-01",
    emptied_at: "2026-12-14T05:15:00.000Z",
    wet_kg: 6.7,
    plastic_share: 0.74,
    notes: "Passive V-boom outfall trap cleared after storm drain pulse.",
    photo_url: null,
  },
  {
    id: 101,
    device_id: "waterhazard-trap-01",
    emptied_at: "2026-12-10T05:00:00.000Z",
    wet_kg: 5.9,
    plastic_share: 0.70,
    notes: "Outfall boom skirt intact; high PET capture.",
    photo_url: null,
  },
];

function buildSeries(seedOffset: number, baseKg: number, baseTds: number): DailySeriesPoint[] {
  const days = [
    "Dec 03", "Dec 04", "Dec 05", "Dec 06", "Dec 07", "Dec 08", "Dec 09",
    "Dec 10", "Dec 11", "Dec 12", "Dec 13", "Dec 14", "Dec 15", "Dec 16",
  ];
  return days.map((label, i) => {
    const wave = Math.sin((i + seedOffset) * 0.72);
    const kg = Number((baseKg + wave * 0.65 + (i % 3 === 0 ? 0.35 : 0)).toFixed(2));
    return {
      date: `2026-12-${String(i + 3).padStart(2, "0")}`,
      label,
      wet_kg: Math.max(0.8, kg),
      skimming_hours: Number((10.4 + Math.cos(i * 0.5 + seedOffset) * 0.8).toFixed(1)),
      water_c: Number((24.2 + Math.sin(i * 0.4) * 0.7).toFixed(1)),
      tds_ppm: Math.round(baseTds + Math.sin((i + seedOffset) * 0.55) * 18),
      turbidity_v: Number((2.2 + Math.cos((i + seedOffset) * 0.6) * 0.18).toFixed(2)),
      pv_wh: Math.round(620 + Math.sin((i + seedOffset) * 0.8) * 145),
    };
  });
}

const SERIES_BY_ID: Record<string, DailySeriesPoint[]> = {
  "waterhazard-dock-01": buildSeries(0, 1.9, 482),
  "waterhazard-dock-02": buildSeries(2, 1.6, 396),
  "waterhazard-trap-01": buildSeries(4, 2.3, 548),
};

export function getDemoBundles(): StationBundle[] {
  return DEMO_DEVICES.map((device) => {
    const readings = DEMO_READINGS.filter((r) => r.device_id === device.id);
    const emptyings = DEMO_EMPTYINGS.filter((e) => e.device_id === device.id);
    return {
      device,
      latestReading: readings[0] ?? null,
      readings,
      emptyings,
      dailySeries: SERIES_BY_ID[device.id] ?? buildSeries(1, 1.5, 450),
    };
  });
}
