// Everything the pod measures, apart from the charger (vedirect.h).
//
//   Level    two air tubes, one inside the barrel and one in the lake, both tips at the
//            same height. A small pump purges them, then the MPX5010DP reads the pressure
//            difference: that is how far the water inside sits below the lake, in mm.
//   Water    temperature (DS18B20), turbidity and TDS, and pH when the bolt-on is fitted.
//   Safety   tilt from the MPU6050, the battery-bay leak sensor.
//   Bolt-ons GPS over I2C, the ultrasonic floating-mat sensor.
#pragma once
#include <Arduino.h>
#include <Wire.h>
#include <Adafruit_ADS1X15.h>
#include <OneWire.h>
#include <DallasTemperature.h>
#include <TinyGPSPlus.h>

#include "settings.h"   // config.h, or config.example.h in CI

// ---------- analog board (ADS1115, 16-bit) ----------

class AdcBoard {
 public:
  bool begin() {
    ok_ = ads_.begin(0x48);
    if (ok_) ads_.setGain(GAIN_ONE);   // +/-4.096 V range, 0.125 mV a step
    return ok_;
  }
  // Average of n readings, in volts at the ADS1115 pin.
  float volts(uint8_t channel, int n = 8) {
    if (!ok_) return NAN;
    int32_t raw = 0;
    for (int i = 0; i < n; i++) raw += ads_.readADC_SingleEnded(channel);
    return ads_.computeVolts(raw / n);
  }
  bool ok() const { return ok_; }

 private:
  Adafruit_ADS1115 ads_;
  bool ok_ = false;
};

// ---------- level: the bubbler ----------

class Bubbler {
 public:
  explicit Bubbler(AdcBoard& adc) : adc_(adc) {}

  void begin() {
    pinMode(PIN_PURGE_EN, OUTPUT);
    digitalWrite(PIN_PURGE_EN, LOW);
  }

  // Purge both tubes, wait for the bubbles to stop, then read. Blocks for about 5.5 s,
  // so the main loop calls it only every LEVEL_EVERY_S.
  float purgeAndReadKpa() {
    digitalWrite(PIN_PURGE_EN, HIGH);
    delay(PURGE_MS);
    digitalWrite(PIN_PURGE_EN, LOW);
    delay(PURGE_SETTLE_MS);
    float v = adc_.volts(ADC_CH_LEVEL, 16) * DIV_LEVEL;
    // MPX5010DP: Vout = Vs * (0.09 * P + 0.04), P in kPa
    return (v / MPX_SUPPLY_V - 0.04f) / 0.09f;
  }

  // Call with the pump off and the inside level equal to the lake (every morning).
  void zero(float kpa) { zeroKpa_ = kpa; zeroed_ = true; }

  // How far the inside water sits below the lake, in mm. 1 kPa of water is 102 mm.
  float deltaMm(float kpa) const { return (kpa - zeroKpa_) * 101.97f; }

  bool zeroed() const { return zeroed_; }
  float zeroKpa() const { return zeroKpa_; }

 private:
  AdcBoard& adc_;
  float zeroKpa_ = 0.0f;
  bool zeroed_ = false;
};

// ---------- water quality ----------

class WaterSensors {
 public:
  explicit WaterSensors(AdcBoard& adc) : adc_(adc), wire_(PIN_ONEWIRE), temp_(&wire_) {}

  void begin() {
    temp_.begin();
    pinMode(PIN_TDS_PWR, OUTPUT);
    digitalWrite(PIN_TDS_PWR, LOW);
  }

  float waterC() {
    temp_.requestTemperatures();
    float c = temp_.getTempCByIndex(0);
    return c == DEVICE_DISCONNECTED_C ? NAN : c;
  }

  // Volts for now; map to NTU against formazin or a lab sample during calibration.
  float turbidityV() { return adc_.volts(ADC_CH_TURBIDITY) * DIV_TURBIDITY; }

  // The TDS probe is powered only while it is read, so it doesn't disturb the pH probe.
  float tdsPpm(float waterC) {
    digitalWrite(PIN_TDS_PWR, HIGH);
    delay(600);
    float v = adc_.volts(ADC_CH_TDS);
    digitalWrite(PIN_TDS_PWR, LOW);
    if (isnan(v)) return NAN;
    float t = isnan(waterC) ? 25.0f : waterC;
    v = v / (1.0f + 0.02f * (t - 25.0f));   // temperature compensation
    return (133.42f * v * v * v - 255.86f * v * v + 857.39f * v) * 0.5f;
  }

  float ph() {
#if HAS_PH
    // Two-point calibration with pH 7 and pH 4 buffers; replace with your bench values.
    const float v7 = 1.50f, v4 = 2.03f;
    float v = adc_.volts(ADC_CH_PH, 16);
    return 7.0f + (v - v7) * (7.0f - 4.0f) / (v7 - v4);
#else
    return NAN;
#endif
  }

 private:
  AdcBoard& adc_;
  OneWire wire_;
  DallasTemperature temp_;
};

// ---------- tilt (MPU6050, read directly over I2C) ----------

class Tilt {
 public:
  bool begin() {
    Wire.beginTransmission(0x68);
    Wire.write(0x6B);   // PWR_MGMT_1
    Wire.write(0x00);   // wake up
    ok_ = Wire.endTransmission() == 0;
    return ok_;
  }

  // Angle between the unit's "up" and gravity, in degrees. NAN if the sensor is missing.
  // (Not called degrees(): Arduino.h defines a degrees() macro that would swallow it.)
  float angleDeg() {
    if (!ok_) return NAN;
    Wire.beginTransmission(0x68);
    Wire.write(0x3B);   // ACCEL_XOUT_H
    if (Wire.endTransmission(false) != 0) return NAN;
    if (Wire.requestFrom(0x68, 6) != 6) return NAN;
    int16_t ax = (Wire.read() << 8) | Wire.read();
    int16_t ay = (Wire.read() << 8) | Wire.read();
    int16_t az = (Wire.read() << 8) | Wire.read();
    float horiz = sqrtf(float(ax) * ax + float(ay) * ay);
    return atan2f(horiz, fabsf(float(az))) * 180.0f / PI;
  }

 private:
  bool ok_ = false;
};

// ---------- leak ----------

inline bool batteryBayWet() { return digitalRead(PIN_LEAK) == LOW; }

// ---------- bolt-on: floating-mat sensor (JSN-SR04T) ----------

inline int matDistanceMm() {
#if HAS_MAT_SENSOR
  digitalWrite(PIN_US_TRIG, LOW);
  delayMicroseconds(5);
  digitalWrite(PIN_US_TRIG, HIGH);
  delayMicroseconds(20);
  digitalWrite(PIN_US_TRIG, LOW);
  unsigned long us = pulseIn(PIN_US_ECHO, HIGH, 30000);
  return us == 0 ? -1 : int(us * 0.343f / 2.0f);
#else
  return -1;
#endif
}

// ---------- bolt-on: GPS over I2C (u-blox DDC, address 0x42) ----------

class I2cGps {
 public:
  void poll() {
#if HAS_GPS
    if (Wire.requestFrom(0x42, 32) == 0) return;
    while (Wire.available()) {
      uint8_t c = Wire.read();
      if (c != 0xFF) gps_.encode(c);   // 0xFF means "no data yet"
    }
#endif
  }
  bool valid() { return gps_.location.isValid() && gps_.location.age() < 60000; }
  double lat() { return gps_.location.lat(); }
  double lng() { return gps_.location.lng(); }

 private:
  TinyGPSPlus gps_;
};
