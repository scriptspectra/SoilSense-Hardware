#include "data_logger.h"

namespace DataLogger {
    void printCsvHeader() {
        Serial.println("sample_id,sample_type,uptime_ms,detector,wavelength_nm,dark_raw,white_raw,sample_raw,norm_response,sensor_gain,integ_ms,led_ma,temp_c,quality_flags");
    }

    void logRow(const char* sample_id, const char* sample_type, const char* detector, uint16_t wl_nm,
                float dark_raw, float white_raw, float sample_raw, float norm_resp,
                const char* gain_str, uint16_t integ_ms, float led_ma, float temp_c, uint8_t qflags) {
        Serial.printf("%s,%s,%lu,%s,%u,%.3f,%.3f,%.3f,%.5f,%s,%u,%.2f,%.2f,0x%02X\n",
                      sample_id, sample_type, millis(), detector, wl_nm,
                      dark_raw, white_raw, sample_raw, norm_resp,
                      gain_str, integ_ms, led_ma, temp_c, qflags);
    }
}
