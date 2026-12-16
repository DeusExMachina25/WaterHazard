// Byte-stream test for the VE.Direct reader (src/vedirect.h), run on a laptop or in CI:
//
//   g++ -std=c++17 -Wall -Wextra -I firmware/test/host -I firmware/src
//       firmware/test/host/test_vedirect.cpp -o /tmp/test_vedirect && /tmp/test_vedirect
//   (one line; split here for reading)
//
// It builds charger blocks the way a Victron SmartSolar sends them, with a correct
// checksum byte, and checks that good blocks are read, bad ones are dropped, and HEX
// frames mixed into the stream are ignored.
#include <cstdio>
#include <string>
#include "vedirect.h"

static int failures = 0;
#define CHECK(cond)                                              \
  do {                                                           \
    if (!(cond)) {                                               \
      std::printf("FAIL line %d: %s\n", __LINE__, #cond);        \
      failures++;                                                \
    }                                                            \
  } while (0)

// One text-mode block, ending with "Checksum<TAB>" and the byte that makes the sum 0.
static std::string block(const std::string& fields, bool corrupt = false) {
  std::string b = fields + "\r\nChecksum\t";
  uint8_t sum = 0;
  for (unsigned char c : b) sum += c;
  b += char(uint8_t(256 - sum) + (corrupt ? 1 : 0));
  return b;
}

int main() {
  const std::string good =
      "\r\nPID\t0xA075\r\nV\t26540\r\nI\t-1230\r\nVPV\t38120\r\nPPV\t142"
      "\r\nCS\t3\r\nERR\t0\r\nH20\t57";

  // 1. A good block is read.
  {
    HardwareSerial port;
    VeDirect v;
    v.begin(port, 16, 17);
    port.load(block(good));
    v.poll();
    const ChargerData& d = v.data();
    CHECK(std::fabs(d.batteryV - 26.54f) < 0.001f);
    CHECK(std::fabs(d.batteryA + 1.23f) < 0.001f);
    CHECK(std::fabs(d.panelV - 38.12f) < 0.001f);
    CHECK(d.panelW == 142);
    CHECK(d.state == 3);
    CHECK(d.error == 0);
    CHECK(d.yieldTodayWh == 570);
    CHECK(d.fresh());
  }

  // 2. A block with a wrong checksum is dropped, and leaves no trace in the next block.
  {
    HardwareSerial port;
    VeDirect v;
    v.begin(port, 16, 17);
    port.load(block("\r\nV\t11000\r\nCS\t5", /*corrupt=*/true));
    v.poll();
    CHECK(std::isnan(v.data().batteryV));
    CHECK(!v.data().fresh());
    port.load(block("\r\nPPV\t10"));
    v.poll();
    CHECK(v.data().panelW == 10);
    CHECK(std::isnan(v.data().batteryV));   // the 11 V from the bad block never landed
    CHECK(v.data().state == -1);
  }

  // 3. HEX-protocol frames between blocks are skipped.
  {
    HardwareSerial port;
    VeDirect v;
    v.begin(port, 16, 17);
    port.load(":A0102000543\n" + block(good) + ":7F0ED0071\n");
    v.poll();
    CHECK(v.data().panelW == 142);
    CHECK(v.data().state == 3);
  }

  // 4. Bytes split across many polls still make one good block.
  {
    HardwareSerial port;
    VeDirect v;
    v.begin(port, 16, 17);
    std::string b = block(good);
    for (char c : b) {
      port.load(std::string(1, c));
      v.poll();
    }
    CHECK(std::fabs(v.data().batteryV - 26.54f) < 0.001f);
  }

  // 5. Charger error and float state come through (used by the low-battery logic).
  {
    HardwareSerial port;
    VeDirect v;
    v.begin(port, 16, 17);
    port.load(block("\r\nV\t27100\r\nCS\t5\r\nERR\t17"));
    v.poll();
    CHECK(v.data().state == 5);
    CHECK(v.data().error == 17);
  }

  if (failures) {
    std::printf("%d check(s) failed\n", failures);
    return 1;
  }
  std::printf("vedirect: all checks passed\n");
  return 0;
}
