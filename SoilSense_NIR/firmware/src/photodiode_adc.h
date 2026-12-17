#pragma once
#include <Arduino.h>

struct TiaReading {
    float mean_mv;
    float std_mv;
    const char* pga_label;
    bool saturated;
};

namespace PhotodiodeAdc {
    bool begin();
    bool verifyGenuine16Bit(); // Detects counterfeit ADS1015 (lower 4 bits always 0)
    TiaReading readDifferentialTia(uint8_t n_samples);
    float readLedCurrentMa(uint8_t n_samples = 4);
    float readHeadTempC();
}
