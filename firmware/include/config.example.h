// WaterHazard smart pod, design v1 (Dock): settings.
// Copy this file to config.h and fill in your values.
// config.h is in .gitignore, so device keys never reach GitHub.
#pragma once

// ---- Identity and server ----
#define DEVICE_ID        "waterhazard-dock-01"
#define DEVICE_KEY       "replace-with-a-long-random-key"
#define INGEST_URL       "https://YOUR-PROJECT.supabase.co/functions/v1/ingest"
#define APN              "jionet"             // Jio; Airtel IoT SIMs use "airtelgprs.com"

// ---- Bolt-ons: set to 1 once the part is fitted ----
// (#ifndef lets a build flag such as -DHAS_PH=1 switch one on without editing this file;
//  CI's waterhazard-pod-boltons build does that to compile every bolt-on.)
#ifndef HAS_PH
#define HAS_PH           0    // DFRobot pH kit behind its isolator, on ADS1115 A3
#endif
#ifndef HAS_AERATION
#define HAS_AERATION     0    // 12 V air pump and diffuser on AIR_EN
#endif
#ifndef HAS_GPS
#define HAS_GPS          0    // NEO-M8N on the I2C bus (free-floating sites)
#endif
#ifndef HAS_MAT_SENSOR
#define HAS_MAT_SENSOR   0    // JSN-SR04T looking down at the mouth
#endif

// ---- Pins (ESP32 DevKit) ----
#define PIN_MODEM_RX     26   // ESP32 RX <- A7670C TX (Serial1)
#define PIN_MODEM_TX     27   // ESP32 TX -> A7670C RX
#define PIN_VED_RX       16   // ESP32 RX <- Victron VE.Direct TX (Serial2, read only)
#define PIN_VED_TX       17   // not used by VE.Direct text mode; RS-485 TX on production boards
#define PIN_RS485_DE     4    // reserved: RS-485 driver enable for the EPEver charger option
#define PIN_SDA          21   // I2C: ADS1115 (0x48), MPU6050 (0x68), GPS (0x42)
#define PIN_SCL          22
#define PIN_ONEWIRE      13   // DS18B20 water temperature, 4.7k pull-up to 3.3 V
#define PIN_US_TRIG      18   // JSN-SR04T trigger
#define PIN_US_ECHO      19   // JSN-SR04T echo (through a 1k/2k divider: the board is 5 V)
#define PIN_LEAK         34   // battery-bay leak sensor, LOW when wet (input only pin)
#define PIN_PUMP_EN      25   // MOSFET: 24 V supply to the Jebao pump controller
#define PIN_AIR_EN       32   // MOSFET: air pump for aeration (bolt-on)
#define PIN_PURGE_EN     14   // MOSFET: bubbler purge pump
#define PIN_LIGHT_EN     23   // MOSFET: amber marker light
#define PIN_TDS_PWR      33   // powers the TDS probe only while it is read

// ---- ADS1115 channels and input dividers ----
#define ADC_CH_LEVEL     0    // MPX5010DP differential pressure (outside tube on P1, inside on P2)
#define ADC_CH_TURBIDITY 1
#define ADC_CH_TDS       2
#define ADC_CH_PH        3
#define DIV_LEVEL        1.5f // 10k/20k divider: the MPX5010DP runs on 5 V, the ADS1115 on 3.3 V
#define DIV_TURBIDITY    1.5f // same divider on the 5 V turbidity board
#define MPX_SUPPLY_V     5.0f

// ---- Schedule (local time, from the 4G network clock) ----
#define SKIM_START_MIN   (7 * 60)     // 07:00
#define SKIM_END_MIN     (18 * 60)    // 18:00
#define SKIM_LATE_END_MIN (19 * 60)   // 19:00 when the battery is nearly full
#define AERATE_START_MIN (3 * 60)     // 03:00, when dissolved oxygen is lowest
#define AERATE_END_MIN   (6 * 60)     // 06:00
#define ZERO_LEVEL_MIN   (6 * 60 + 45) // re-zero the level sensor at 06:45, pump off

// ---- Timing ----
#define REPORT_EVERY_S       (15UL * 60UL)  // normal upload every 15 minutes
#define STORM_REPORT_EVERY_S (5UL * 60UL)   // faster uploads in storm mode
#define LEVEL_EVERY_S        (5UL * 60UL)   // purge and read the bubbler every 5 minutes
#define PUMP_SPINUP_S        90             // ignore level faults this long after the pump starts
#define PURGE_MS             3000           // purge pump run time
#define PURGE_SETTLE_MS      2500           // wait for the last bubbles before reading
#define FAULT_RETRY_S        (30UL * 60UL)  // retry the pump this long after a pump fault

// ---- Alert thresholds ----
#define BAG_FULL_MM          180.0f  // inside this far below the lake while pumping = bag full
#define PUMP_FAULT_MM        20.0f   // inside within this of the lake while pumping = no flow
#define LEVEL_CONFIRM        3       // readings in a row before a level alert counts
#define TILT_ALARM_DEG       15.0f   // static tilt alarm
#define STORM_SWAY_DEG       6.0f    // average swing from the mean tilt that means rough water
#define STORM_CALM_S         (30UL * 60UL)  // calm time before leaving storm mode
#define LOW_BATTERY_V        25.9f   // 8-cell LiFePO4, about 30% charge: stop the pumps below this
#define LATE_SKIM_BATTERY_V  26.7f   // about 80% charge: skim until SKIM_LATE_END_MIN
                                     // (a low-battery hold clears when the charger reaches absorption or float)
#define DAYLIGHT_PV_W        20      // solar power that counts as daylight when the clock is unknown
#define MAT_ALERT_MM         80      // floating mat this much higher than the open-water baseline
