#include "photodiode_adc.h"
#include "config.h"
#include <Adafruit_ADS1X15.h>
#include <algorithm>
#include <cmath>

namespace {
    Adafruit_ADS1115 ads;

    float lsbMvForGain(adsGain_t g) {
        switch (g) {
            case GAIN_TWOTHIRDS: return 0.1875f;
            case GAIN_ONE:       return 0.1250f;
            case GAIN_TWO:       return 0.0625f;
            case GAIN_FOUR:      return 0.03125f;
            case GAIN_EIGHT:     return 0.015625f;
            case GAIN_SIXTEEN:   return 0.0078125f;
            default:             return 0.1250f;
        }
    }

    const char* labelForGain(adsGain_t g) {
        switch (g) {
            case GAIN_ONE:     return "PGA_4.096V";
            case GAIN_TWO:     return "PGA_2.048V";
            case GAIN_FOUR:    return "PGA_1.024V";
            case GAIN_EIGHT:   return "PGA_0.512V";
            case GAIN_SIXTEEN: return "PGA_0.256V";
            default:           return "PGA_6.144V";
        }
    }
}

namespace PhotodiodeAdc {
    bool begin() {
        if (!ads.begin(ADDR_ADS1115)) return false;
        ads.setDataRate(RATE_ADS1115_128SPS);
        return true;
    }

    // Counterfeit check: ADS1015 left-shifts 12-bit result by 4, leaving bits 3:0 == 0
    bool verifyGenuine16Bit() {
        ads.setGain(GAIN_ONE);
        uint16_t or_low_bits = 0;
        for (int i = 0; i < 6; i++) {
            int16_t raw = ads.readADC_SingleEnded(3); // NTC channel has analog thermal/LSB activity
            or_low_bits |= (static_cast<uint16_t>(raw) & 0x000F);
            delay(5);
        }
        return (or_low_bits != 0);
    }

    TiaReading readDifferentialTia(uint8_t n_samples) {
        if (n_samples < 4) n_samples = 4;
        if (n_samples > 16) n_samples = 16;

        // Probe at safe wide range first, then auto-select optimal PGA
        ads.setGain(GAIN_ONE); // +-4.096 V
        float probe_mv = ads.readADC_Differential_0_1() * lsbMvForGain(GAIN_ONE);
        float abs_mv = fabsf(probe_mv);

        adsGain_t g = GAIN_ONE;
        if (abs_mv < 200.0f)       g = GAIN_SIXTEEN; // +-0.256 V (7.81 uV/LSB)
        else if (abs_mv < 420.0f)  g = GAIN_EIGHT;   // +-0.512 V
        else if (abs_mv < 850.0f)  g = GAIN_FOUR;    // +-1.024 V
        else if (abs_mv < 1750.0f) g = GAIN_TWO;     // +-2.048 V

        ads.setGain(g);
        float lsb = lsbMvForGain(g);
        float buf[16];
        bool sat = false;
        for (uint8_t i = 0; i < n_samples; i++) {
            int16_t raw = ads.readADC_Differential_0_1();
            if (raw >= 32700 || raw <= -32700) sat = true;
            buf[i] = raw * lsb;
        }
        std::sort(buf, buf + n_samples);

        // Trimmed mean (drop lowest and highest sample to reject EMI spikes)
        float sum = 0.0f;
        uint8_t cnt = n_samples - 2;
        for (uint8_t i = 1; i < n_samples - 1; i++) sum += buf[i];
        float mean = sum / cnt;

        float var = 0.0f;
        for (uint8_t i = 1; i < n_samples - 1; i++) {
            float d = buf[i] - mean;
            var += d * d;
        }
        float sd = (cnt > 1) ? sqrtf(var / (cnt - 1)) : 0.0f;
        if (mean > 2950.0f) sat = true; // Approaching MCP6002 +3V3_ANA ceiling

        return {mean, sd, labelForGain(g), sat};
    }

    float readLedCurrentMa(uint8_t n_samples) {
        ads.setGain(GAIN_FOUR); // +-1.024 V -> 31.25 uV/LSB (3.125 uA/LSB across 10R)
        float sum_mv = 0.0f;
        for (uint8_t i = 0; i < n_samples; i++) {
            sum_mv += ads.readADC_SingleEnded(2) * lsbMvForGain(GAIN_FOUR);
        }
        float avg_mv = sum_mv / n_samples;
        return avg_mv / R_SENSE_OHM; // mV / Ohm = mA
    }

    float readHeadTempC() {
        ads.setGain(GAIN_ONE);
        float v_mv = ads.readADC_SingleEnded(3) * lsbMvForGain(GAIN_ONE);
        float v = v_mv / 1000.0f;
        if (v <= 0.05f || v >= (V_ANA_NOM - 0.05f)) return -99.9f;
        float r_ntc = R_NTC_TOP_OHM * (v / (V_ANA_NOM - v));
        float inv_t = (1.0f / 298.15f) + (1.0f / NTC_BETA_K) * logf(r_ntc / NTC_R25_OHM);
        return (1.0f / inv_t) - 273.15f;
    }
}
