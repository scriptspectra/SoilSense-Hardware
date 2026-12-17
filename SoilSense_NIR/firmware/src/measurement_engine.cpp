#include "measurement_engine.h"
#include "config.h"
#include "led_controller.h"
#include "photodiode_adc.h"
#include "data_logger.h"
#include <cmath>

namespace MeasurementEngine {
    bool selfTest() {
        LedController::allOff();
        delay(20);
        float leak_ma = PhotodiodeAdc::readLedCurrentMa(4);
        float t_c = PhotodiodeAdc::readHeadTempC();
        bool adc16 = PhotodiodeAdc::verifyGenuine16Bit();
        Serial.printf("# SELF_TEST: leak_ma=%.2f head_temp_C=%.2f genuine_16bit=%s\n",
                      leak_ma, t_c, adc16 ? "YES" : "WARN_MAYBE_ADS1015");
        return (leak_ma < 0.5f) && (t_c > -20.0f && t_c < 85.0f);
    }

    void calibrateDarkAndWhite(ReferenceStore& ref) {
        LedController::allOff();
        delay(25);
        TiaReading d = PhotodiodeAdc::readDifferentialTia(BPW_REPEATS);
        ref.bpw_dark_mv = d.mean_mv;
        ref.as_dark = OpticalSensor::readAll();

        for (uint8_t ch = 0; ch < 4; ch++) {
            LedChannel lc = static_cast<LedChannel>(ch);
            LedController::selectSingle(lc);
            delay(LED_STABILIZE_MS);
            TiaReading w = PhotodiodeAdc::readDifferentialTia(BPW_REPEATS);
            ref.bpw_white_mv[ch] = w.mean_mv;
            ref.bpw_white_ma[ch] = PhotodiodeAdc::readLedCurrentMa(4);
            LedController::allOff();
            delay(LED_COOLDOWN_MS);
        }

        LedController::selectSingle(CH_WHITE);
        delay(LED_STABILIZE_MS);
        ref.as_white_vis = OpticalSensor::readAll();
        ref.wht_led_ma = PhotodiodeAdc::readLedCurrentMa(4);
        LedController::allOff();

        ref.temp_c = PhotodiodeAdc::readHeadTempC();
        ref.timestamp_ms = millis();
        ref.valid = true;
        Serial.printf("# CALIBRATION_OK: dark=%.2fmV temp=%.2fC\n", ref.bpw_dark_mv, ref.temp_c);
    }

    void runSampleScan(const char* sample_id, const char* sample_type, const ReferenceStore& ref, bool is_cuvette) {
        LedController::allOff();
        delay(20);
        float t_now = PhotodiodeAdc::readHeadTempC();
        TiaReading d_now = PhotodiodeAdc::readDifferentialTia(BPW_REPEATS);
        As7341Frame as_d = OpticalSensor::readAll();

        uint8_t base_flags = QF_OK;
        if (fabsf(d_now.mean_mv) > 5.0f || as_d.ch[8] > 500) base_flags |= QF_AMBIENT_LEAK;
        if (!ref.valid || (millis() - ref.timestamp_ms > 900000UL) || fabsf(t_now - ref.temp_c) > 3.0f) {
            base_flags |= QF_REF_STALE;
        }

        // 1. Sequential 4 NIR LEDs -> BPW34 (and AS7341 NIR channel)
        for (uint8_t ch = 0; ch < 4; ch++) {
            LedChannel lc = static_cast<LedChannel>(ch);
            LedController::selectSingle(lc);
            delay(LED_STABILIZE_MS);

            TiaReading s = PhotodiodeAdc::readDifferentialTia(BPW_REPEATS);
            float i_ma = PhotodiodeAdc::readLedCurrentMa(4);
            LedController::allOff();
            delay(LED_COOLDOWN_MS);

            float nom_ma = LedController::nominalCurrentMa(lc);
            uint8_t qf = base_flags;
            if (s.saturated) qf |= QF_SATURATED;
            if ((s.mean_mv - d_now.mean_mv) < 2.0f) qf |= QF_LOW_SIGNAL;
            if (i_ma < 2.0f || fabsf(i_ma - nom_ma) > 0.20f * nom_ma) qf |= QF_LED_CURR_ERR;
            if (s.mean_mv > 5.0f && (s.std_mv / s.mean_mv) > 0.03f) qf |= QF_HIGH_NOISE;

            float norm = NAN;
            if (ref.valid && ref.bpw_white_ma[ch] > 2.0f && i_ma > 2.0f) {
                float s_corr = (s.mean_mv - d_now.mean_mv) * (nom_ma / i_ma);
                float w_corr = (ref.bpw_white_mv[ch] - ref.bpw_dark_mv) * (nom_ma / ref.bpw_white_ma[ch]);
                if (w_corr > 1.0f) {
                    float ratio = s_corr / w_corr;
                    norm = is_cuvette ? -log10f(fmaxf(ratio, 1e-4f)) : ratio;
                }
            }
            DataLogger::logRow(sample_id, sample_type, "BPW34_ADS1115", LedController::wavelengthNm(lc),
                               d_now.mean_mv, ref.valid ? ref.bpw_white_mv[ch] : NAN, s.mean_mv,
                               norm, s.pga_label, LED_STABILIZE_MS, i_ma, t_now, qf);
        }

        // 2. 45-deg High-CRI White LED -> AS7341 8 VIS + Clear + NIR
        LedController::selectSingle(CH_WHITE);
        delay(LED_STABILIZE_MS);
        As7341Frame as_s = OpticalSensor::readAll();
        float wht_ma = PhotodiodeAdc::readLedCurrentMa(4);
        LedController::allOff();

        for (uint8_t k = 0; k < 10; k++) {
            uint8_t qf = base_flags;
            if (as_s.ch[k] >= 65000) qf |= QF_SATURATED;
            if (as_s.ch[k] < as_d.ch[k] + 50) qf |= QF_LOW_SIGNAL;
            if (wht_ma < 2.0f || fabsf(wht_ma - NOM_MA_WHT) > 0.20f * NOM_MA_WHT) qf |= QF_LED_CURR_ERR;

            float norm = NAN;
            if (ref.valid && ref.wht_led_ma > 2.0f && wht_ma > 2.0f) {
                float s_corr = static_cast<float>(static_cast<int32_t>(as_s.ch[k]) - static_cast<int32_t>(as_d.ch[k])) * (NOM_MA_WHT / wht_ma);
                float w_corr = static_cast<float>(static_cast<int32_t>(ref.as_white_vis.ch[k]) - static_cast<int32_t>(ref.as_dark.ch[k])) * (NOM_MA_WHT / ref.wht_led_ma);
                if (w_corr > 10.0f) norm = s_corr / w_corr;
            }
            DataLogger::logRow(sample_id, sample_type, OpticalSensor::nameForIndex(k), OpticalSensor::wavelengthForIndex(k),
                               static_cast<float>(as_d.ch[k]), ref.valid ? static_cast<float>(ref.as_white_vis.ch[k]) : NAN,
                               static_cast<float>(as_s.ch[k]), norm, "AGAIN_16x", 100, wht_ma, t_now, qf);
        }
    }
}
