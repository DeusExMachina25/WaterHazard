// Reads the Victron SmartSolar charger over VE.Direct (text mode, 19200 baud).
//
// The charger sends a block of "<CR><LF>LABEL<TAB>VALUE" lines about once a second,
// ending with "Checksum<TAB>" and one byte that makes the block's bytes add up to 0.
// We keep the latest value of the fields we use, and only accept a block whose
// checksum adds up, so a garbled line never reaches the pump logic.
#pragma once
#include <Arduino.h>

struct ChargerData {
  float batteryV = NAN;     // V   (field "V", millivolts)
  float batteryA = NAN;     // I   (milliamps; negative when the battery discharges)
  float panelV = NAN;       // VPV (millivolts)
  int panelW = -1;          // PPV (watts)
  int state = -1;           // CS  (0 off, 3 bulk, 4 absorption, 5 float)
  int error = 0;            // ERR (0 means no error)
  int yieldTodayWh = -1;    // H20 (units of 0.01 kWh)
  unsigned long updatedMs = 0;
  bool fresh(unsigned long maxAgeMs = 10000) const {
    return updatedMs != 0 && millis() - updatedMs < maxAgeMs;
  }
};

class VeDirect {
 public:
  void begin(HardwareSerial& port, int rxPin, int txPin) {
    port_ = &port;
    port_->begin(19200, SERIAL_8N1, rxPin, txPin);
  }

  // Call often; it never blocks.
  void poll() {
    while (port_ && port_->available()) {
      uint8_t c = port_->read();
      if (inHex_) {                       // ":..." HEX-protocol frames are not in the checksum
        if (c == '\n') inHex_ = false;
        continue;
      }
      if (c == ':' && line_.length() == 0) {
        inHex_ = true;
        continue;
      }
      sum_ += c;
      if (expectChecksum_) {              // this byte is the checksum itself; it can be any value
        if (sum_ == 0) {
          pending_.updatedMs = millis();
          data_ = pending_;
        }
        pending_ = data_;                 // a bad block leaves no trace in the next one
        sum_ = 0;
        expectChecksum_ = false;
        line_ = "";
      } else if (c == '\t' && line_ == "Checksum") {
        expectChecksum_ = true;
      } else if (c == '\n') {
        handleLine();
        line_ = "";
      } else if (c != '\r' && line_.length() < 40) {
        line_ += char(c);
      }
    }
  }

  const ChargerData& data() const { return data_; }

 private:
  void handleLine() {
    int tab = line_.indexOf('\t');
    if (tab < 0) return;
    String label = line_.substring(0, tab);
    String value = line_.substring(tab + 1);
    long v = value.toInt();
    if (label == "V") pending_.batteryV = v / 1000.0f;
    else if (label == "I") pending_.batteryA = v / 1000.0f;
    else if (label == "VPV") pending_.panelV = v / 1000.0f;
    else if (label == "PPV") pending_.panelW = v;
    else if (label == "CS") pending_.state = v;
    else if (label == "ERR") pending_.error = v;
    else if (label == "H20") pending_.yieldTodayWh = v * 10;
  }

  HardwareSerial* port_ = nullptr;
  String line_;
  uint8_t sum_ = 0;
  bool expectChecksum_ = false;
  bool inHex_ = false;
  ChargerData pending_;
  ChargerData data_;
};
