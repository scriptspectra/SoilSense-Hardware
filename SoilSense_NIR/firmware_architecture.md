# SoilSense NIR — Firmware Architecture

## 1. Module Breakdown (`SoilSense_NIR/firmware/src/`)
| Module | Responsibility |
| :--- | :--- |
| `config.h` | 30-pin DevKit V1 GPIO map, I²C addresses (`0x39`, `0x48`), nominal LED currents, NTC Beta constants, quality bitmask |
| `led_controller` | Hardware interlock guaranteeing $\le 1$ LED active at any instant (`selectSingle()` calls `allOff()` first) |
| `photodiode_adc` | `ADS1115` differential `AIN0-AIN1` auto-PGA, trimmed-mean oversampling, **genuine 16-bit vs counterfeit ADS1015 LSB check**, `AIN2` 10 Ω `LED_ISENSE`, `AIN3` NTC Beta temp |
| `optical_sensor` | `AS7341` init (forces onboard 0° white LED OFF), configurable `ATIME`/`ASTEP`/`AGAIN`, 10-channel readout |
| `measurement_engine` | `SELF_TEST` → `DARK` → `WHITE_REF` → `SAMPLE` (`soil` / `leaf` / `cuvette`), LED-current drift normalization, automated quality flags |
| `data_logger` | Streams non-destructive raw + normalized CSV records over 115200-baud USB Serial |
| `main` | Disables Wi-Fi/BLE during measurement, handles `BTN_SCAN` (`GPIO18`) & `STAT_LED` (`GPIO19`), runs Serial CLI |

## 2. State Machine & Serial Commands
- **Startup**: `WiFi.mode(WIFI_OFF)` → `btStop()` → `I2C (100 kHz)` → `ADS1115 + AS7341 init` → `selfTest()` → print CSV header.
- **Button (`GPIO18`)**: Short press (`<1.5 s`) runs a `soil` scan; long press (`>=1.5 s`) runs `CAL` (dark + white PTFE reference).
- **Serial Commands**: `CAL`, `SOIL <id>`, `LEAF <id>`, `CUVETTE <id>`, `TEST`, `HEADER`.
