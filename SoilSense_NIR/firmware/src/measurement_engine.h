#pragma once
#include <Arduino.h>
#include "optical_sensor.h"

struct ReferenceStore {
    bool valid;
    uint32_t timestamp_ms;
    float temp_c;
    float bpw_dark_mv;
    float bpw_white_mv[4];
    float bpw_white_ma[4];
    As7341Frame as_dark;
    As7341Frame as_white_vis;
    float wht_led_ma;
};

namespace MeasurementEngine {
    bool selfTest();
    void calibrateDarkAndWhite(ReferenceStore& ref);
    void runSampleScan(const char* sample_id, const char* sample_type, const ReferenceStore& ref, bool is_cuvette = false);
}
