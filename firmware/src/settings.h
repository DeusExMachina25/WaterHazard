// Picks the pod's settings file, in one place for every source file.
//
// Your private include/config.h wins; without it (as in CI) the build uses
// include/config.example.h, which has no real keys.
//
// Why the odd path: the ESP32 framework ships other headers called config.h, and
// the compiler searches its folders too. In the first CI builds both
// #include "config.h" and #include "../include/config.h" quietly picked up one of
// those, so none of our pins or thresholds were defined. Naming our own folder
// ("../../firmware/include/") can only match this repo's file.
#pragma once

#if __has_include("../../firmware/include/config.h")
#include "../../firmware/include/config.h"
#else
#include "../../firmware/include/config.example.h"
#endif

// Fail loudly if a wrong settings file was picked up, instead of 100 confusing errors.
#if !defined(PIN_PUMP_EN) || !defined(DEVICE_ID) || !defined(HAS_PH)
#error "settings.h: firmware/include/config.h (or config.example.h) was not loaded"
#endif
