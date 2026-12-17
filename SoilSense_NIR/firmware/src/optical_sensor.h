#pragma once
#include <Arduino.h>

struct As7341Frame {
    uint16_t ch[10]; // F1..F8 (415..680nm), Clear, NIR (~910nm)
    bool valid;
};

namespace OpticalSensor {
    bool begin();
    void configure(uint8_t atime, uint16_t astep, uint8_t gain_idx);
    As7341Frame readAll();
    uint16_t wavelengthForIndex(uint8_t idx);
    const char* nameForIndex(uint8_t idx);
}
