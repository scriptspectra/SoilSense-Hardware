#include "optical_sensor.h"
#include "config.h"
#include <Adafruit_AS7341.h>

namespace {
    Adafruit_AS7341 as7341;
    const uint16_t kWl[10] = {415, 445, 480, 515, 555, 590, 630, 680, 0, 910};
    const char* kNames[10] = {"AS_F1", "AS_F2", "AS_F3", "AS_F4", "AS_F5", "AS_F6", "AS_F7", "AS_F8", "AS_CLR", "AS_NIR"};
}

namespace OpticalSensor {
    bool begin() {
        if (!as7341.begin(ADDR_AS7341)) return false;
        as7341.enableLED(false); // CRITICAL: Keep 0-deg onboard white LED OFF
        configure(AS7341_ATIME_DEF, AS7341_ASTEP_DEF, 5); // 16x default gain
        return true;
    }

    void configure(uint8_t atime, uint16_t astep, uint8_t gain_idx) {
        as7341.setATIME(atime);
        as7341.setASTEP(astep);
        as7341.setGain(static_cast<as7341_gain_t>(gain_idx));
    }

    As7341Frame readAll() {
        As7341Frame f{};
        uint16_t raw[12]{};
        f.valid = as7341.readAllChannels(raw);
        if (f.valid) {
            for (int i = 0; i < 8; i++) f.ch[i] = raw[i];
            f.ch[8] = raw[10]; // Clear
            f.ch[9] = raw[11]; // NIR (~910 nm)
        }
        return f;
    }

    uint16_t wavelengthForIndex(uint8_t idx) { return (idx < 10) ? kWl[idx] : 0; }
    const char* nameForIndex(uint8_t idx) { return (idx < 10) ? kNames[idx] : "UNK"; }
}
