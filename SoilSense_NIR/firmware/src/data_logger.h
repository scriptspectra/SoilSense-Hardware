#pragma once
#include <Arduino.h>

namespace DataLogger {
    void printCsvHeader();
    void logRow(const char* sample_id, const char* sample_type, const char* detector, uint16_t wl_nm,
                float dark_raw, float white_raw, float sample_raw, float norm_resp,
                const char* gain_str, uint16_t integ_ms, float led_ma, float temp_c, uint8_t qflags);
}
