#pragma once
#include <Arduino.h>

enum LedChannel : uint8_t {
    CH_740NM = 0,
    CH_850NM = 1,
    CH_890NM = 2,
    CH_940NM = 3,
    CH_WHITE = 4,
    CH_NONE  = 255
};

namespace LedController {
    void begin();
    void allOff();
    void selectSingle(LedChannel ch);
    uint16_t wavelengthNm(LedChannel ch);
    float nominalCurrentMa(LedChannel ch);
}
