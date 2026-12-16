export type DeviceVariant = "dock" | "lake" | "outfall";
export type PodMode = "skim" | "aerate" | "hold" | "storm" | "idle";
export type PodCommand = "hold" | "storm" | "auto" | "clear";

export interface DeviceRecord {
  id: string;
  variant: DeviceVariant;
  site_name: string;
  lake_name: string;
  sponsor: string | null;
  installed_on: string | null;
  last_seen_at: string | null;
  pending_command: PodCommand | null;
  command_sent_at: string | null;
  lat: number;
  lng: number;
  map_x: number;
  map_y: number;
}

export interface ReadingRecord {
  id: number;
  device_id: string;
  recorded_at: string;
  fw: string | null;
  uptime_s: number | null;
  mode: PodMode;
  alerts: string[];
  level_delta_mm: number | null;
  tilt_deg: number | null;
  leak: boolean | null;
  water_c: number | null;
  turbidity_v: number | null;
  tds_ppm: number | null;
  ph: number | null;
  do_mg_l: number | null;
  batt_v: number | null;
  batt_a: number | null;
  pv_w: number | null;
  yield_today_wh: number | null;
  charger_state: number | null;
  charger_err: number | null;
  mat_mm: number | null;
  csq: number | null;
  lat: number | null;
  lng: number | null;
}

export interface EmptyingRecord {
  id: number;
  device_id: string;
  emptied_at: string;
  wet_kg: number;
  plastic_share: number | null;
  notes: string | null;
  photo_url: string | null;
}

export interface DailySeriesPoint {
  date: string;
  label: string;
  wet_kg: number;
  skimming_hours: number;
  water_c: number;
  tds_ppm: number;
  turbidity_v: number;
  pv_wh: number;
}

export interface StationBundle {
  device: DeviceRecord;
  latestReading: ReadingRecord | null;
  readings: ReadingRecord[];
  emptyings: EmptyingRecord[];
  dailySeries: DailySeriesPoint[];
}
