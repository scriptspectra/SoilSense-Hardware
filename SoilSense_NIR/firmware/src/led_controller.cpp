#include "led_controller.h"
#include "config.h"

namespace {
    const int kPins[5] = {PIN_LED_740, PIN_LED_850, PIN_LED_890, PIN_LED_940, PIN_LED_WHT};
    const uint16_t kWl[5] = {740, 850, 890, 940, 5500}; // 5500 = Broadband White code
    const float kNomMa[5] = {NOM_MA_740, NOM_MA_850, NOM_MA_890, NOM_MA_940, NOM_MA_WHT};
}

namespace LedController {
    void begin() {
        for (int p : kPins) {
            pinMode(p, OUTPUT);
            digitalWrite(p, LOW);
        }
    }

    void allOff() {
        for (int p : kPins) {
            digitalWrite(p, LOW);
        }
    }

    // Strict hardware interlock: never allow >1 LED energized simultaneously
    void selectSingle(LedChannel ch) {
        allOff();
        if (ch < 5) {
            digitalWrite(kPins[ch], HIGH);
        }
    }

    uint16_t wavelengthNm(LedChannel ch) { return (ch < 5) ? kWl[ch] : 0; }
    float nominalCurrentMa(LedChannel ch) { return (ch < 5) ? kNomMa[ch] : 0.0f; }
}
