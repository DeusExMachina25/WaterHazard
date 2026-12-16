// The A7670C 4G modem, driven with AT commands over Serial1.
//
// Two jobs: read the network clock (so the pod knows the local time without an RTC),
// and POST one JSON reading to the ingest function, returning the server's reply.
// Every step has a timeout, so a missing network never hangs the pump logic for long.
#pragma once
#include <Arduino.h>

#if __has_include("config.h")
#include "config.h"
#else
#include "config.example.h"
#endif

class Modem {
 public:
  void begin(HardwareSerial& port) {
    port_ = &port;
    port_->begin(115200, SERIAL_8N1, PIN_MODEM_RX, PIN_MODEM_TX);
  }

  // Wake the modem, set the APN and ask the network to keep the clock in local time.
  bool attach() {
    if (!at("AT", "OK", 2000)) return false;
    at("ATE0", "OK", 1000);                       // no echo
    if (!at("AT+CPIN?", "READY", 5000)) return false;
    at("AT+CTZU=1", "OK", 2000);                  // update the clock from the network
    at(String("AT+CGDCONT=1,\"IP\",\"") + APN + "\"", "OK", 5000);
    at("AT+CGACT=1,1", "OK", 20000);              // may already be active; fine either way
    return at("AT+CGATT?", "+CGATT: 1", 5000);
  }

  // Signal quality, 0-31 (99 = unknown).
  int signal() {
    if (!at("AT+CSQ", "+CSQ:", 2000)) return 99;
    int i = reply_.indexOf("+CSQ:");
    return reply_.substring(i + 5).toInt();
  }

  // Local minutes since midnight from the network clock, or -1 if it isn't set yet.
  int localMinutes() {
    if (!at("AT+CCLK?", "+CCLK:", 2000)) return -1;
    int q = reply_.indexOf('"');            // +CCLK: "yy/MM/dd,hh:mm:ss+zz"
    if (q < 0 || reply_.length() < (unsigned)(q + 18)) return -1;
    int year = reply_.substring(q + 1, q + 3).toInt();
    if (year < 24) return -1;               // the clock is still at its default
    int hh = reply_.substring(q + 10, q + 12).toInt();
    int mm = reply_.substring(q + 13, q + 15).toInt();
    return hh * 60 + mm;
  }

  // POST json to INGEST_URL. Returns the HTTP status (0 on failure) and fills body.
  int post(const String& json, String& body) {
    body = "";
    at("AT+HTTPTERM", "OK", 1000);          // clear any half-finished session
    if (!at("AT+HTTPINIT", "OK", 5000)) return 0;
    at(String("AT+HTTPPARA=\"URL\",\"") + INGEST_URL + "\"", "OK", 2000);
    at("AT+HTTPPARA=\"CONTENT\",\"application/json\"", "OK", 2000);
    at(String("AT+HTTPPARA=\"USERDATA\",\"x-device-key: ") + DEVICE_KEY + "\"", "OK", 2000);
    if (!at(String("AT+HTTPDATA=") + json.length() + ",10000", "DOWNLOAD", 5000)) {
      at("AT+HTTPTERM", "OK", 1000);
      return 0;
    }
    port_->print(json);
    wait("OK", 10000);
    int status = 0, length = 0;
    if (at("AT+HTTPACTION=1", "+HTTPACTION:", 60000)) {
      // +HTTPACTION: 1,<status>,<length>
      int i = reply_.indexOf("+HTTPACTION:");
      int c1 = reply_.indexOf(',', i);
      int c2 = reply_.indexOf(',', c1 + 1);
      status = reply_.substring(c1 + 1, c2).toInt();
      length = reply_.substring(c2 + 1).toInt();
    }
    if (status > 0 && length > 0 && length < 512) {
      if (at(String("AT+HTTPREAD=0,") + length, "+HTTPREAD: 0", 5000)) {
        int start = reply_.indexOf('{');
        int end = reply_.lastIndexOf('}');
        if (start >= 0 && end > start) body = reply_.substring(start, end + 1);
      }
    }
    at("AT+HTTPTERM", "OK", 2000);
    return status;
  }

 private:
  // Send a command and wait for `expect` (true) or ERROR / timeout (false).
  bool at(const String& cmd, const char* expect, unsigned long timeoutMs) {
    while (port_->available()) port_->read();   // drop stale bytes
    port_->print(cmd);
    port_->print("\r\n");
    return wait(expect, timeoutMs);
  }

  bool wait(const char* expect, unsigned long timeoutMs) {
    reply_ = "";
    unsigned long start = millis();
    while (millis() - start < timeoutMs) {
      while (port_->available()) {
        reply_ += char(port_->read());
        if (reply_.length() > 1024) reply_.remove(0, 512);
      }
      if (reply_.indexOf(expect) >= 0) {
        delay(50);                                // let the rest of the line arrive
        while (port_->available()) reply_ += char(port_->read());
        return true;
      }
      if (reply_.indexOf("ERROR") >= 0) return false;
      delay(10);
    }
    return false;
  }

  HardwareSerial* port_ = nullptr;
  String reply_;
};
