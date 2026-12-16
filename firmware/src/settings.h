// Picks the pod's settings file, in one place for every source file.
//
// Your private include/config.h wins; without it (as in CI) the build uses
// include/config.example.h, which has no real keys.
//
// The paths are relative ("../include/...") on purpose: the ESP32 framework ships
// other headers called config.h, and a plain #include "config.h" picked one of
// those up in the first CI build, so none of our pins or thresholds were defined.
#pragma once

#if __has_include("../include/config.h")
#include "../include/config.h"
#else
#include "../include/config.example.h"
#endif
