// WaterHazard smart pod, firmware for design v1 (Dock)
//
// The pod decides; the cloud only listens (and can ask for Hold or Storm).
//
//   Skim    07:00-18:00 (19:00 if the battery is nearly full): the pump runs and the
//           rim sets itself about 7 mm under.
//   Aerate  03:00-06:00, bolt-on: the air pump runs; the water pump stays off.
//   Hold    pump off until the crew clears it: bag full, pump fault, leak, low battery
//           (about 30%) or a "hold" command from the server.
//   Storm   rough water or a big tilt: pumps off, light on, faster reports.
//   Idle    any other time, such as night: pumps off, sensing and reports carry on.
//
// Every 5 minutes it purges the bubbler and reads how far the water inside sits below
// the lake. Every 15 minutes it posts one JSON reading over 4G.
//
// Status: written for the bench build and not yet run on hardware. CI compiles it.

#include <Arduino.h>
#include <Wire.h>
#include <ArduinoJson.h>

#if __has_include("config.h")
#include "config.h"
#else
#include "config.example.h"   // lets CI build without your private keys
#endif

#include "modem.h"
#include "sensors.h"
#include "vedirect.h"

#define FIRMWARE_VERSION "v1.0.0"

enum class Mode { Idle, Skim, Aerate, Hold, Storm };

// Why the pod is in Hold. Each one also becomes an alert in the next reading.
struct Faults {
  bool bagFull = false;
  bool pumpFault = false;
  bool leak = false;
  bool lowBattery = false;
  bool tilt = false;
  bool chargerError = false;
  bool mat = false;
  bool serverHold = false;
  bool serverStorm = false;
};

AdcBoard adc;
Bubbler bubbler(adc);
WaterSensors water(adc);
Tilt tilt;
I2cGps gps;
VeDirect charger;
Modem modem;

Mode mode = Mode::Idle;
Faults faults;

// Clock: minutes since midnight at the moment of the last network sync.
int clockMinutes = -1;
unsigned long clockSyncedMs = 0;

unsigned long pumpOnSinceMs = 0;
unsigned long pumpFaultAtMs = 0;
unsigned long lastLevelMs = 0;
unsigned long lastReportMs = 0;
unsigned long lastCalmMs = 0;
bool zeroedToday = false;   // the level sensor is zeroed once each morning

float levelDeltaMm = NAN;
int bagFullCount = 0;
int pumpFaultCount = 0;
float tiltNow = NAN, tiltMean = NAN, tiltSway = 0.0f;
int matBaselineMm = -1;

// ---------- time ----------

int minutesNow() {
  if (clockMinutes < 0) return -1;
  unsigned long elapsedMin = (millis() - clockSyncedMs) / 60000UL;
  return int((clockMinutes + elapsedMin) % 1440);
}

void syncClock() {
  int m = modem.localMinutes();
  if (m < 0) return;
  clockMinutes = m;
  clockSyncedMs = millis();
}

bool between(int now, int start, int end) { return now >= start && now < end; }

bool isDaylight() {
  const ChargerData& c = charger.data();
  return c.fresh() && c.panelW >= DAYLIGHT_PV_W;
}

// ---------- outputs ----------

void setOutputs(bool pump, bool air) {
  if (pump && pumpOnSinceMs == 0) pumpOnSinceMs = millis();
  if (!pump) pumpOnSinceMs = 0;
  digitalWrite(PIN_PUMP_EN, pump ? HIGH : LOW);
#if HAS_AERATION
  digitalWrite(PIN_AIR_EN, air ? HIGH : LOW);
#else
  (void)air;
  digitalWrite(PIN_AIR_EN, LOW);
#endif
}

// Slow amber flash after dark, steady in a storm.
void updateLight() {
  bool on;
  if (mode == Mode::Storm) on = true;
  else if (isDaylight()) on = false;
  else on = (millis() % 3000) < 400;
  digitalWrite(PIN_LIGHT_EN, on ? HIGH : LOW);
}

const char* modeName() {
  switch (mode) {
    case Mode::Skim: return "skim";
    case Mode::Aerate: return "aerate";
    case Mode::Hold: return "hold";
    case Mode::Storm: return "storm";
    default: return "idle";
  }
}

// ---------- decisions ----------

void checkBattery() {
  const ChargerData& c = charger.data();
  if (!c.fresh() || isnan(c.batteryV)) return;
  if (c.batteryV < LOW_BATTERY_V) faults.lowBattery = true;
  // Clear only once the charger says the battery is nearly full (absorption or float),
  // because charging voltage alone would restart the pump on a flat battery.
  if (c.state == 4 || c.state == 5) faults.lowBattery = false;
  faults.chargerError = c.error != 0;
}

void checkTilt() {
  tiltNow = tilt.degrees();
  if (isnan(tiltNow)) return;
  // Slow average of the tilt, and how far each reading swings from it.
  tiltMean = isnan(tiltMean) ? tiltNow : tiltMean * 0.98f + tiltNow * 0.02f;
  tiltSway = tiltSway * 0.95f + fabsf(tiltNow - tiltMean) * 0.05f;
  faults.tilt = tiltMean > TILT_ALARM_DEG;
  if (tiltSway < STORM_SWAY_DEG * 0.5f) {
    if (lastCalmMs == 0) lastCalmMs = millis();
  } else {
    lastCalmMs = 0;
  }
}

bool rough() {
  if (faults.serverStorm || faults.tilt) return true;
  if (tiltSway > STORM_SWAY_DEG) return true;
  // Stay in storm mode until it has been calm for STORM_CALM_S.
  if (mode == Mode::Storm) return lastCalmMs == 0 || millis() - lastCalmMs < STORM_CALM_S * 1000UL;
  return false;
}

void readLevel() {
  float kpa = bubbler.purgeAndReadKpa();
  int now = minutesNow();
  bool pumpOff = digitalRead(PIN_PUMP_EN) == LOW;
  // Zero once a day, just before skimming starts, while the inside level matches the lake.
  if (now >= SKIM_END_MIN) zeroedToday = false;
  bool zeroWindow = now >= ZERO_LEVEL_MIN && now < SKIM_START_MIN;
  if (pumpOff && (!bubbler.zeroed() || (zeroWindow && !zeroedToday))) {
    bubbler.zero(kpa);
    zeroedToday = zeroWindow;
  }
  levelDeltaMm = bubbler.deltaMm(kpa);

  bool pumping = !pumpOff && pumpOnSinceMs != 0 && millis() - pumpOnSinceMs > PUMP_SPINUP_S * 1000UL;
  if (!pumping) return;
  bagFullCount = levelDeltaMm >= BAG_FULL_MM ? bagFullCount + 1 : 0;
  pumpFaultCount = levelDeltaMm <= PUMP_FAULT_MM ? pumpFaultCount + 1 : 0;
  if (bagFullCount >= LEVEL_CONFIRM) faults.bagFull = true;
  if (pumpFaultCount >= LEVEL_CONFIRM) {
    faults.pumpFault = true;
    pumpFaultAtMs = millis();
  }
}

void checkMat() {
#if HAS_MAT_SENSOR
  int d = matDistanceMm();
  if (d <= 0) return;
  if (matBaselineMm < 0 || d > matBaselineMm) matBaselineMm = d;   // open water is the farthest
  faults.mat = matBaselineMm - d > MAT_ALERT_MM;
#endif
}

void chooseMode() {
  // A pump fault clears itself after FAULT_RETRY_S, so a passing clog doesn't stop a day.
  if (faults.pumpFault && millis() - pumpFaultAtMs > FAULT_RETRY_S * 1000UL) {
    faults.pumpFault = false;
    pumpFaultCount = 0;
  }
  faults.leak = batteryBayWet();

  Mode next;
  if (rough()) {
    next = Mode::Storm;
  } else if (faults.bagFull || faults.pumpFault || faults.leak || faults.lowBattery || faults.serverHold) {
    next = Mode::Hold;
  } else {
    int now = minutesNow();
    const ChargerData& c = charger.data();
    bool nearlyFull = c.fresh() && c.batteryV >= LATE_SKIM_BATTERY_V;
    int skimEnd = nearlyFull ? SKIM_LATE_END_MIN : SKIM_END_MIN;
    bool skimTime = now >= 0 ? between(now, SKIM_START_MIN, skimEnd) : isDaylight();
    bool aerateTime = HAS_AERATION && now >= 0 && between(now, AERATE_START_MIN, AERATE_END_MIN);
    next = skimTime ? Mode::Skim : aerateTime ? Mode::Aerate : Mode::Idle;
  }
  if (next != mode) {
    mode = next;
    Serial.printf("mode: %s\n", modeName());
  }

  setOutputs(mode == Mode::Skim, mode == Mode::Aerate);
}

// ---------- reports ----------

void addAlerts(JsonArray alerts) {
  if (faults.bagFull) alerts.add("bag_full");
  if (faults.pumpFault) alerts.add("pump_fault");
  if (faults.leak) alerts.add("leak");
  if (faults.lowBattery) alerts.add("low_battery");
  if (faults.tilt) alerts.add("tilt");
  if (faults.chargerError) alerts.add("charger_error");
  if (faults.mat) alerts.add("mat");
}

String buildReading() {
  const ChargerData& c = charger.data();
  float waterC = water.waterC();

  JsonDocument doc;
  doc["device"] = DEVICE_ID;
  doc["fw"] = FIRMWARE_VERSION;
  doc["uptime_s"] = millis() / 1000;
  doc["mode"] = modeName();
  addAlerts(doc["alerts"].to<JsonArray>());
  doc["level_delta_mm"] = levelDeltaMm;
  doc["tilt_deg"] = tiltNow;
  doc["leak"] = faults.leak;
  doc["water_c"] = waterC;
  doc["turbidity_v"] = water.turbidityV();
  doc["tds_ppm"] = water.tdsPpm(waterC);
#if HAS_PH
  doc["ph"] = water.ph();
#endif
  if (c.fresh()) {
    doc["batt_v"] = c.batteryV;
    doc["batt_a"] = c.batteryA;
    doc["pv_w"] = c.panelW;
    doc["yield_today_wh"] = c.yieldTodayWh;
    doc["charger_state"] = c.state;
    doc["charger_err"] = c.error;
  }
#if HAS_MAT_SENSOR
  doc["mat_mm"] = matDistanceMm();
#endif
#if HAS_GPS
  if (gps.valid()) {
    doc["lat"] = gps.lat();
    doc["lng"] = gps.lng();
  }
#endif
  doc["csq"] = modem.signal();

  String json;
  serializeJson(doc, json);
  return json;
}

// The server may answer {"command": "hold" | "storm" | "auto" | "clear"}.
// "clear" is sent after the crew empties the bag or fixes a fault.
void handleReply(const String& body) {
  if (body.length() == 0) return;
  JsonDocument doc;
  if (deserializeJson(doc, body)) return;
  const char* cmd = doc["command"] | "";
  if (strcmp(cmd, "hold") == 0) faults.serverHold = true;
  if (strcmp(cmd, "storm") == 0) faults.serverStorm = true;
  if (strcmp(cmd, "auto") == 0) {
    faults.serverHold = false;
    faults.serverStorm = false;
  }
  if (strcmp(cmd, "clear") == 0) {
    faults = Faults();
    bagFullCount = pumpFaultCount = 0;
  }
}

void report() {
  String json = buildReading();
  Serial.println(json);
  syncClock();
  String body;
  int status = modem.post(json, body);
  Serial.printf("upload: HTTP %d\n", status);
  if (status == 200) handleReply(body);
  if (status == 0) modem.attach();   // try to re-attach before the next report
}

// ---------- setup and loop ----------

void setup() {
  Serial.begin(115200);
  for (int pin : {PIN_PUMP_EN, PIN_AIR_EN, PIN_LIGHT_EN}) {
    pinMode(pin, OUTPUT);
    digitalWrite(pin, LOW);
  }
  pinMode(PIN_LEAK, INPUT);
#if HAS_MAT_SENSOR
  pinMode(PIN_US_TRIG, OUTPUT);
  pinMode(PIN_US_ECHO, INPUT);
#endif

  Wire.begin(PIN_SDA, PIN_SCL);
  if (!adc.begin()) Serial.println("ADS1115 not found: level and water sensors are off");
  if (!tilt.begin()) Serial.println("MPU6050 not found: tilt alerts are off");
  bubbler.begin();
  water.begin();
  charger.begin(Serial2, PIN_VED_RX, PIN_VED_TX);
  modem.begin(Serial1);
  if (modem.attach()) syncClock();
  else Serial.println("4G not attached yet; will retry at the next report");

  Serial.println("WaterHazard pod " FIRMWARE_VERSION " started: " DEVICE_ID);
}

void loop() {
  charger.poll();
  gps.poll();

  // Bench commands over USB: s = force skim for a test, h = hold, c = clear faults, r = report now
  if (Serial.available()) {
    char k = Serial.read();
    if (k == 'h') faults.serverHold = true;
    if (k == 'c') faults = Faults();
    if (k == 'r') lastReportMs = 0;
    if (k == 's') {
      faults = Faults();
      clockMinutes = SKIM_START_MIN;
      clockSyncedMs = millis();
    }
  }

  checkBattery();
  checkTilt();

  if (lastLevelMs == 0 || millis() - lastLevelMs >= LEVEL_EVERY_S * 1000UL) {
    lastLevelMs = millis();
    readLevel();
    checkMat();
  }

  chooseMode();
  updateLight();

  unsigned long every = (mode == Mode::Storm ? STORM_REPORT_EVERY_S : REPORT_EVERY_S) * 1000UL;
  if (lastReportMs == 0 || millis() - lastReportMs >= every) {
    lastReportMs = millis();
    report();
  }

  delay(100);
}
