// Minimal stand-in for the Arduino core, just enough to compile vedirect.h on a laptop
// or in CI and feed it bytes. Not used by the real ESP32 build.
#pragma once
#include <cmath>
#include <cstdint>
#include <cstdlib>
#include <string>

inline unsigned long g_fakeMillis = 1000;
inline unsigned long millis() { return g_fakeMillis; }

#define SERIAL_8N1 0x800001c

class String {
 public:
  String() = default;
  String(const char* s) : s_(s) {}
  String(const std::string& s) : s_(s) {}
  unsigned int length() const { return s_.size(); }
  int indexOf(char c) const { auto p = s_.find(c); return p == std::string::npos ? -1 : int(p); }
  String substring(unsigned int from) const { return from >= s_.size() ? String() : String(s_.substr(from)); }
  String substring(unsigned int from, unsigned int to) const { return String(s_.substr(from, to - from)); }
  long toInt() const { return std::strtol(s_.c_str(), nullptr, 10); }
  String& operator+=(char c) { s_ += c; return *this; }
  bool operator==(const char* o) const { return s_ == o; }
  bool operator==(const String& o) const { return s_ == o.s_; }
 private:
  std::string s_;
};

// A fake UART: the test loads bytes into it, and VeDirect::poll() reads them.
class HardwareSerial {
 public:
  void begin(unsigned long, uint32_t, int, int) {}
  void load(const std::string& bytes) { buf_ += bytes; }
  int available() { return int(buf_.size() - pos_); }
  int read() { return pos_ < buf_.size() ? (uint8_t)buf_[pos_++] : -1; }
 private:
  std::string buf_;
  size_t pos_ = 0;
};
