#pragma once
#include <Arduino.h>

// ============================================================================
// SoilSense NIR (Rev 2.0 DIY) — Verified 30-Pin DOIT ESP32 DevKit V1 Pin Map
// ============================================================================
constexpr int PIN_I2C_SDA    = 21;
constexpr int PIN_I2C_SCL    = 22;
constexpr int PIN_AS7341_INT = 16; // RX2 (Optional interrupt)
constexpr int PIN_ADS_RDY    = 17; // TX2 (Optional conversion-ready)

constexpr int PIN_LED_740    = 25; // MTE1074N1-R (130R -> ~20.7 mA)
constexpr int PIN_LED_850    = 26; // TSHG6400    (56R  -> ~50.8 mA)
constexpr int PIN_LED_890    = 27; // TSHF5410    (56R  -> ~50.0 mA)
constexpr int PIN_LED_940    = 32; // TSAL6200    (56R  -> ~50.8 mA)
constexpr int PIN_LED_WHT    = 33; // 158563450   (75R  -> ~20.0 mA, 45-deg)

constexpr int PIN_BTN_SCAN   = 18; // Active LOW to GND (INPUT_PULLUP + 100nF)
constexpr int PIN_STAT_LED   = 19; // Status LED (330R -> Green LED -> GND)

// I2C Addresses
constexpr uint8_t ADDR_AS7341  = 0x39;
constexpr uint8_t ADDR_ADS1115 = 0x48; // ADDR tied to GND

// Nominal LED Currents (mA) for 10R Sense Drift Normalization
constexpr float NOM_MA_740 = 20.7f;
constexpr float NOM_MA_850 = 50.8f;
constexpr float NOM_MA_890 = 50.0f;
constexpr float NOM_MA_940 = 50.8f;
constexpr float NOM_MA_WHT = 20.0f;
constexpr float R_SENSE_OHM = 10.0f;

// NTC Thermistor Parameters (Optical Head on ADS1115 AIN3)
constexpr float V_ANA_NOM      = 3.30f;
constexpr float R_NTC_TOP_OHM  = 10000.0f;
constexpr float NTC_R25_OHM    = 10000.0f;
constexpr float NTC_BETA_K     = 3950.0f; // Set 3977.0f for Vishay NTCLE100E3103JB0

// Configurable Measurement Timing & Gain
constexpr uint16_t LED_STABILIZE_MS  = 25;
constexpr uint16_t LED_COOLDOWN_MS   = 15;
constexpr uint8_t  BPW_REPEATS       = 8;    // Trimmed mean over 8 readings
constexpr uint8_t  AS7341_ATIME_DEF  = 29;   // ~100 ms integration w/ ASTEP=999
constexpr uint16_t AS7341_ASTEP_DEF  = 999;

// Quality Flag Bitmask
constexpr uint8_t QF_OK              = 0x00;
constexpr uint8_t QF_SATURATED       = 0x01;
constexpr uint8_t QF_LOW_SIGNAL      = 0x02;
constexpr uint8_t QF_AMBIENT_LEAK    = 0x04;
constexpr uint8_t QF_LED_CURR_ERR    = 0x08;
constexpr uint8_t QF_HIGH_NOISE      = 0x10;
constexpr uint8_t QF_REF_STALE       = 0x20;
