#include <Arduino.h>
#include <Wire.h>
#include <WiFi.h>
#include "config.h"
#include "led_controller.h"
#include "photodiode_adc.h"
#include "optical_sensor.h"
#include "measurement_engine.h"
#include "data_logger.h"

static ReferenceStore g_ref{};
static uint32_t g_scan_seq = 1;

static void setStatusLed(bool on) { digitalWrite(PIN_STAT_LED, on ? HIGH : LOW); }

void setup() {
    WiFi.mode(WIFI_OFF); // Keep radio OFF to eliminate rail/ADC noise
    btStop();

    Serial.begin(115200);
    pinMode(PIN_BTN_SCAN, INPUT_PULLUP);
    pinMode(PIN_STAT_LED, OUTPUT);
    setStatusLed(false);

    LedController::begin();
    Wire.begin(PIN_I2C_SDA, PIN_I2C_SCL);
    Wire.setClock(100000);

    bool ok_ads = PhotodiodeAdc::begin();
    bool ok_as  = OpticalSensor::begin();
    bool ok_st  = (ok_ads && ok_as) ? MeasurementEngine::selfTest() : false;

    Serial.printf("# SOILSENSE_NIR_BOOT: ADS1115=%s AS7341=%s SELF_TEST=%s\n",
                  ok_ads ? "OK" : "FAIL", ok_as ? "OK" : "FAIL", ok_st ? "OK" : "WARN");
    Serial.println("# Commands: CAL | SOIL <id> | LEAF <id> | CUVETTE <id> | TEST | HEADER");
    DataLogger::printCsvHeader();
    setStatusLed(ok_ads && ok_as);
}

void loop() {
    // Button handling: Short press (<1.5s) = SOIL scan; Long press (>=1.5s) = CAL
    if (digitalRead(PIN_BTN_SCAN) == LOW) {
        delay(30); // Debounce
        if (digitalRead(PIN_BTN_SCAN) == LOW) {
            uint32_t t0 = millis();
            while (digitalRead(PIN_BTN_SCAN) == LOW && (millis() - t0) < 1600) delay(10);
            if (millis() - t0 >= 1500) {
                setStatusLed(false);
                MeasurementEngine::calibrateDarkAndWhite(g_ref);
                setStatusLed(true);
            } else {
                char sid[24];
                snprintf(sid, sizeof(sid), "FIELD_%04lu", static_cast<unsigned long>(g_scan_seq++));
                setStatusLed(false);
                MeasurementEngine::runSampleScan(sid, "soil", g_ref, false);
                setStatusLed(true);
            }
            while (digitalRead(PIN_BTN_SCAN) == LOW) delay(10);
        }
    }

    // Serial CLI
    if (Serial.available()) {
        String cmd = Serial.readStringUntil('\n');
        cmd.trim();
        if (cmd.equalsIgnoreCase("CAL")) {
            MeasurementEngine::calibrateDarkAndWhite(g_ref);
        } else if (cmd.equalsIgnoreCase("TEST")) {
            MeasurementEngine::selfTest();
        } else if (cmd.equalsIgnoreCase("HEADER")) {
            DataLogger::printCsvHeader();
        } else if (cmd.startsWith("SOIL")) {
            String id = cmd.length() > 5 ? cmd.substring(5) : "SOIL_001";
            id.trim();
            MeasurementEngine::runSampleScan(id.c_str(), "soil", g_ref, false);
        } else if (cmd.startsWith("LEAF")) {
            String id = cmd.length() > 5 ? cmd.substring(5) : "LEAF_001";
            id.trim();
            MeasurementEngine::runSampleScan(id.c_str(), "leaf", g_ref, false);
        } else if (cmd.startsWith("CUVETTE")) {
            String id = cmd.length() > 8 ? cmd.substring(8) : "CUV_001";
            id.trim();
            MeasurementEngine::runSampleScan(id.c_str(), "cuvette", g_ref, true);
        }
    }
}
