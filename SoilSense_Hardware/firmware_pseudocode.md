# SoilSense — Firmware Pin Map & Sequential Measurement Pseudocode

## 1. Firmware Pin Map (`ESP32-DEVKITC-32E`)
```cpp
// I2C Bus (Adafruit AS7341 @ 0x39 — onboard 10k pull-ups)
constexpr int PIN_I2C_SDA    = 21;
constexpr int PIN_I2C_SCL    = 22;
constexpr int PIN_AS7341_INT = 19; // Optional, INPUT_PULLUP

// 5x Low-Side MOSFET LED Drivers (Active HIGH, STRICTLY 1 ON AT A TIME)
constexpr int PIN_LED_740    = 25; // MTE1074N1-R (20 mA)
constexpr int PIN_LED_850    = 26; // TSHG6400    (50 mA)
constexpr int PIN_LED_890    = 27; // TSHF5410    (50 mA)
constexpr int PIN_LED_940    = 32; // TSAL6200    (50 mA)
constexpr int PIN_LED_WHT    = 33; // 158563450   (20 mA, 45-deg White)

// BPW34 + MCP6002 TIA Analog Output (Input-Only ADC1_CH6)
constexpr int PIN_TIA_ADC    = 34; // ADC1_CH6, 11 dB attenuation (150-2450 mV linear)
```

## 2. Sequential Measurement Algorithm (Safe Interlock + Oversampling)
```cpp
const int NIR_PINS[4] = {PIN_LED_740, PIN_LED_850, PIN_LED_890, PIN_LED_940};

void allLEDsOff() {
    for (int p : NIR_PINS) digitalWrite(p, LOW);
    digitalWrite(PIN_LED_WHT, LOW);
    // Also ensure AS7341 onboard 0-deg white LED is OFF:
    // as7341.enableLED(false);
}

// Oversample ESP32 ADC1 (64x) with calibrated millivolts (esp_adc_cal)
float readTIA_mV() {
    uint32_t sum_mV = 0;
    for (int i = 0; i < 64; i++) {
        sum_mV += analogReadMilliVolts(PIN_TIA_ADC);
        delayMicroseconds(200);
    }
    return sum_mV / 64.0f;
}

void runFullScan(ScanResult &out) {
    // CRITICAL: Keep Wi-Fi and Bluetooth OFF during scan to prevent ADC/rail noise
    allLEDsOff();
    delay(20);

    // 1. DARK MEASUREMENT (All LEDs OFF)
    out.bpw_dark_mV = readTIA_mV();
    as7341_readAllChannels(out.as_dark); // 8 VIS + Clear + NIR

    // 2. SEQUENTIAL 4-BAND NIR SCAN (BPW34 TIA)
    for (int ch = 0; ch < 4; ch++) {
        allLEDsOff();
        digitalWrite(NIR_PINS[ch], HIGH);
        delay(15); // Wait >> 0.92ms RC filter settling + LED thermal stabilization
        out.bpw_nir_mV[ch] = readTIA_mV();
        digitalWrite(NIR_PINS[ch], LOW);
        delay(10); // Cool-down gap
    }

    // 3. VISIBLE MULTISPECTRAL SCAN (45-deg High-CRI White LED + AS7341)
    allLEDsOff();
    digitalWrite(PIN_LED_WHT, HIGH);
    delay(15);
    as7341_readAllChannels(out.as_white_illum);
    digitalWrite(PIN_LED_WHT, LOW);

    // 4. SANITY / SATURATION CHECKS
    // Flag if bpw_dark_mV < 180 mV or > 400 mV (ambient light leak or VREF fault)
    // Flag if any bpw_nir_mV[ch] > 2350 mV (approaching ESP32 ADC1 nonlinearity -> lower Rf)
}
```

## 3. Target Scan Time
- Dark capture (~120 ms) + 4 NIR bands (~100 ms) + 1 AS7341 visible integration (~150 ms) = **< 0.5 seconds per scan** (5 replicates + white reference takes **< 60 seconds total**, well under the 5-minute field target).
