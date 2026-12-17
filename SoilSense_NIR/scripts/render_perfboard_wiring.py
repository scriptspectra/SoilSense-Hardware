#!/usr/bin/env python3
"""
SoilSense NIR (Rev 2.0 DIY) — 2.54mm (0.1") Perfboard Hole-by-Hole Color Wiring Guide
Generates:
  1. SoilSense_NIR_Perfboard_Wiring.pdf (2-page A3 Landscape):
       - Page 1: TOP / COMPONENT VIEW (hole grid, part footprints, all colored wires)
       - Page 2: BOTTOM / SOLDER VIEW (Horizontally Mirrored so you solder directly!)
  2. SoilSense_NIR_Perfboard_TopView.png (300 DPI instant preview image)

Asserts mathematically that ZERO component pins share the same perfboard hole.
"""

from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.pagesizes import A3, landscape
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

ROOT = Path(__file__).resolve().parent.parent
OUT_PDF = ROOT / "SoilSense_NIR_Perfboard_Wiring.pdf"
OUT_PNG = ROOT / "SoilSense_NIR_Perfboard_TopView.png"

# Hookup Wire Color Standard (hex strings used identically in ReportLab & Matplotlib)
WIRE_COLORS = {
    "RED":    "#dc2626",  # +5V_USB & LED Anodes
    "AMBER":  "#d97706",  # LED Cathodes & LED_SRC_BUS
    "BLACK":  "#0f172a",  # GND Star Return
    "ORANGE": "#ea580c",  # +3V3_DIG (AS7341 only)
    "PURPLE": "#7c3aed",  # +3V3_ANA (Quiet Analog)
    "YELLOW": "#ca8a04",  # I2C_SCL
    "BLUE":   "#2563eb",  # I2C_SDA
    "GREEN":  "#16a34a",  # TIA_SUM & TIA_OUT_FILT
    "GREY":   "#64748b",  # VREF_BIAS / VREF_RAW
    "BROWN":  "#78350f",  # LED_ISENSE
    "TEAL":   "#0d9488",  # NTC_TEMP
    "CYAN":   "#0891b2",  # ESP32 Gate GPIOs
    "PINK":   "#db2777",  # UI & Interrupts (SW1, STAT, INT, RDY)
}


def define_boards():
    # =========================================================================
    # BOARD A: MAINBOARD (36 cols x 26 rows -> standard 9 x 7 cm perfboard)
    # =========================================================================
    A_COLS, A_ROWS = 36, 26
    A_parts = [
        # ESP32 DevKit V1 (30-pin)
        {"ref": "J1_L (ESP32)", "box": (2.5, 3.5, 3.5, 18.5), "fill": "#eff6ff",
         "pins": [(3, r) for r in range(4, 19)],
         "tags": [(3, 9, "D32"), (3, 10, "D33"), (3, 11, "D25"), (3, 12, "D26"), (3, 13, "D27"), (3, 17, "GND"), (3, 18, "VIN")]},
        {"ref": "J1_R (ESP32)", "box": (12.5, 3.5, 13.5, 18.5), "fill": "#eff6ff",
         "pins": [(13, r) for r in range(4, 19)],
         "tags": [(13, 5, "SCL"), (13, 8, "SDA"), (13, 9, "D19"), (13, 10, "D18"), (13, 12, "D17"), (13, 13, "D16"), (13, 17, "GND"), (13, 18, "3V3")]},

        # Power & MCP1700 Quiet LDO (bottom-left)
        {"ref": "C_BULK 100u", "box": (2.6, 20.5, 4.4, 21.5), "fill": "#fef2f2", "pins": [(3, 21), (4, 21)], "tags": [(3, 21, "+")]},
        {"ref": "C_B2 100n",   "box": (5.6, 20.5, 7.4, 21.5), "fill": "#fef2f2", "pins": [(6, 21), (7, 21)], "tags": []},
        {"ref": "C_IN1 1u",    "box": (8.6, 20.5, 10.4, 21.5), "fill": "#fef2f2", "pins": [(9, 21), (10, 21)], "tags": []},
        {"ref": "U3 MCP1700",  "box": (11.5, 20.4, 14.5, 21.6), "fill": "#fefce8",
         "pins": [(12, 21), (13, 21), (14, 21)], "tags": [(12, 21, "G"), (13, 21, "I"), (14, 21, "O")]},
        {"ref": "C_OUT1 1u",   "box": (14.7, 22.5, 16.3, 23.5), "fill": "#f5f3ff", "pins": [(15, 23), (16, 23)], "tags": []},
        {"ref": "C_OUT2 10u",  "box": (17.6, 22.5, 19.4, 23.5), "fill": "#f5f3ff", "pins": [(18, 23), (19, 23)], "tags": [(18, 23, "+")]},

        # ADS1115 & Field UI (center-right of ESP32)
        {"ref": "U_ADS1115",   "box": (17.4, 2.5, 18.6, 12.5), "fill": "#f5f3ff",
         "pins": [(18, r) for r in range(3, 13)],
         "tags": [(18, 3, "VDD"), (18, 4, "GND"), (18, 5, "SCL"), (18, 6, "SDA"), (18, 7, "ADR"),
                  (18, 8, "ALT"), (18, 9, "A0"), (18, 10, "A1"), (18, 11, "A2"), (18, 12, "A3")]},
        {"ref": "C_ADS1",      "box": (15.5, 2.6, 16.5, 4.4), "fill": "#f5f3ff", "pins": [(16, 3), (16, 4)], "tags": []},
        {"ref": "R_STAT 330R", "box": (14.6, 13.5, 16.4, 14.5), "fill": "#fefce8", "pins": [(15, 14), (16, 14)], "tags": []},
        {"ref": "D_STAT Grn",  "box": (15.6, 15.5, 17.4, 16.5), "fill": "#dcfce7", "pins": [(16, 16), (17, 16)], "tags": [(16, 16, "+")]},
        {"ref": "SW1 BTN",     "box": (14.6, 17.5, 17.4, 18.5), "fill": "#fdf2f8", "pins": [(15, 18), (17, 18)], "tags": []},
        {"ref": "C_DEB 100n",  "box": (14.6, 19.5, 16.4, 20.5), "fill": "#fdf2f8", "pins": [(15, 20), (16, 20)], "tags": []},
    ]

    # 5 LED Drivers matching ESP32 pins D32, D33, D25, D26, D27!
    drv_defs = [
        (4, "R_G4 100", "R_PD4 100k", "Q4", "R_LED4 56R*", 3),
        (5, "R_G5 100", "R_PD5 100k", "Q5", "R_LED5 75R",  7),
        (1, "R_G1 100", "R_PD1 100k", "Q1", "R_LED1 130R", 11),
        (2, "R_G2 100", "R_PD2 100k", "Q2", "R_LED2 56R*", 15),
        (3, "R_G3 100", "R_PD3 100k", "Q3", "R_LED3 56R*", 19),
    ]
    for ch_i, rg, rpd, qn, rl, r0 in drv_defs:
        A_parts.extend([
            {"ref": rg,  "box": (20.6, r0 - 0.5, 23.4, r0 + 0.5), "fill": "#fefce8", "pins": [(21, r0), (23, r0)], "tags": []},
            {"ref": rpd, "box": (22.6, r0 + 0.5, 25.4, r0 + 1.5), "fill": "#fefce8", "pins": [(23, r0 + 1), (25, r0 + 1)], "tags": []},
            {"ref": qn,  "box": (25.6, r0 - 0.5, 28.4, r0 + 0.5), "fill": "#fff7ed",
             "pins": [(26, r0), (27, r0), (28, r0)], "tags": [(26, r0, "G"), (27, r0, "S"), (28, r0, "D")]},
            {"ref": rl,  "box": (28.6, r0 + 0.5, 32.4, r0 + 1.5), "fill": "#fef2f2", "pins": [(29, r0 + 1), (32, r0 + 1)], "tags": []},
        ])

    # Shared 10R Sense + LED Decoupling + Harness Headers
    A_parts.extend([
        {"ref": "C_LED1 10u",  "box": (20.6, 22.5, 22.4, 23.5), "fill": "#fef2f2", "pins": [(21, 23), (22, 23)], "tags": []},
        {"ref": "C_LED2 100n", "box": (23.6, 22.5, 25.4, 23.5), "fill": "#fef2f2", "pins": [(24, 23), (25, 23)], "tags": []},
        {"ref": "R_SENSE 10R", "box": (26.6, 22.5, 30.4, 23.5), "fill": "#fffbeb", "pins": [(27, 23), (30, 23)], "tags": []},
        {"ref": "R_ISF 1k",    "box": (26.6, 24.5, 29.4, 25.5), "fill": "#fefce8", "pins": [(27, 25), (29, 25)], "tags": []},
        {"ref": "C_ISF 100n",  "box": (30.6, 24.5, 32.4, 25.5), "fill": "#fefce8", "pins": [(31, 25), (32, 25)], "tags": []},
        {"ref": "J_LEDS (2x5)", "box": (33.5, 3.5, 35.5, 8.5), "fill": "#fff7ed",
         "pins": [(c, r) for r in range(4, 9) for c in (34, 35)],
         "tags": [(34, 4, "1A"), (35, 4, "1K"), (34, 5, "2A"), (35, 5, "2K"), (34, 6, "3A"), (35, 6, "3K"), (34, 7, "4A"), (35, 7, "4K"), (34, 8, "5A"), (35, 8, "5K")]},
        {"ref": "J_HEAD (2x5)", "box": (33.5, 13.5, 35.5, 18.5), "fill": "#f0fdf4",
         "pins": [(c, r) for r in range(14, 19) for c in (34, 35)],
         "tags": [(34, 14, "3A"), (35, 14, "3D"), (34, 15, "G"), (35, 15, "SD"), (34, 16, "SC"), (35, 16, "IN"), (34, 17, "TI"), (35, 17, "VR"), (34, 18, "NT"), (35, 18, "G")]},
    ])

    # Mainboard Color-Coded Wire Segments [(col, row), ...]
    A_wires = [
        # +5V_USB (RED): ESP32 VIN (3,18) -> row 20 bus -> C_BULK, C_B2, C_IN1, U3 VIN (13,21), C_LED1/2, R_LEDs (col 29)
        ("RED",    [(3, 18), (3, 21)], 2.0),
        ("RED",    [(3, 19.6), (13, 19.6), (13, 21)], 2.0),
        ("RED",    [(6, 19.6), (6, 21)], 1.6),
        ("RED",    [(9, 19.6), (9, 21)], 1.6),
        ("RED",    [(13, 19.6), (20.2, 19.6), (20.2, 23), (21, 23)], 1.8),
        ("RED",    [(20.2, 22.4), (24, 22.4), (24, 23)], 1.6),
        ("RED",    [(28.7, 22.4), (28.7, 4), (29, 4)], 1.8),
        ("RED",    [(20.2, 22.4), (28.7, 22.4)], 1.8),
        ("RED",    [(28.7, 8), (29, 8)], 1.6),
        ("RED",    [(28.7, 12), (29, 12)], 1.6),
        ("RED",    [(28.7, 16), (29, 16)], 1.6),
        ("RED",    [(28.7, 20), (29, 20)], 1.6),

        # +3V3_ANA (PURPLE): U3 VOUT (14,21) -> C_OUT1/2 -> ADS VDD (18,3) + C_ADS1 (16,3) -> J_HEAD(34,14)
        ("PURPLE", [(14, 21), (15, 21), (15, 23)], 1.8),
        ("PURPLE", [(15, 21.8), (18, 21.8), (18, 23)], 1.8),
        ("PURPLE", [(14.4, 21), (14.4, 2.2), (18, 2.2), (18, 3)], 1.6),
        ("PURPLE", [(16, 2.2), (16, 3)], 1.4),
        ("PURPLE", [(18, 2.2), (32.6, 2.2), (32.6, 14), (34, 14)], 1.6),

        # +3V3_DIG (ORANGE): ESP32 3V3 (13,18) -> J_HEAD (35,14)
        ("ORANGE", [(13, 18), (13.6, 18), (13.6, 21.3), (35.8, 21.3), (35.8, 14), (35, 14)], 1.6),

        # STAR GND (BLACK): ESP32 GND (3,17) & (13,17) -> row 24 bus -> all GNDs
        ("BLACK",  [(3, 17), (1.8, 17), (1.8, 24), (32, 24)], 2.2),
        ("BLACK",  [(13, 17), (12.2, 17), (12.2, 24)], 2.0),
        ("BLACK",  [(4, 21), (4, 24)], 1.6),
        ("BLACK",  [(7, 21), (7, 24)], 1.6),
        ("BLACK",  [(10, 21), (10, 24)], 1.6),
        ("BLACK",  [(12, 21), (12, 24)], 1.8),
        ("BLACK",  [(16, 23), (16, 24)], 1.6),
        ("BLACK",  [(19, 23), (19, 24)], 1.6),
        ("BLACK",  [(22, 23), (22, 24)], 1.6),
        ("BLACK",  [(25, 23), (25, 24)], 1.6),
        ("BLACK",  [(30, 23), (30, 24)], 2.0),
        ("BLACK",  [(32, 25), (32, 24)], 1.5),
        # Upper GND links (ADS GND/ADDR, STAT, SW1, R_PDs, J_HEAD GND)
        ("BLACK",  [(16, 4), (18, 4)], 1.4),
        ("BLACK",  [(18, 7), (19.6, 7), (19.6, 24)], 1.5),
        ("BLACK",  [(19.6, 4), (18, 4)], 1.4),
        ("BLACK",  [(17, 16), (19.6, 16)], 1.4),
        ("BLACK",  [(17, 18), (19.6, 18)], 1.4),
        ("BLACK",  [(16, 20), (19.6, 20)], 1.4),
        ("BLACK",  [(25, 4), (25.4, 4), (25.4, 24)], 1.4),
        ("BLACK",  [(25, 8), (25.4, 8)], 1.4),
        ("BLACK",  [(25, 12), (25.4, 12)], 1.4),
        ("BLACK",  [(25, 16), (25.4, 16)], 1.4),
        ("BLACK",  [(25, 20), (25.4, 20)], 1.4),
        ("BLACK",  [(34, 15), (33.2, 15), (33.2, 24), (32, 24)], 1.6),
        ("BLACK",  [(35, 18), (35.4, 18), (35.4, 24), (33.2, 24)], 1.6),

        # ESP32 Gate Control (CYAN): STRAIGHT HORIZONTAL to R_G1..5!
        ("CYAN",   [(3, 9),  (11.5, 9),  (11.5, 2.7), (20.6, 2.7), (20.6, 3),  (21, 3)],  1.5),
        ("CYAN",   [(3, 10), (11.1, 10), (11.1, 6.7), (20.2, 6.7), (20.2, 7),  (21, 7)],  1.5),
        ("CYAN",   [(3, 11), (10.7, 11), (10.7, 10.7),(20.2, 10.7),(20.2, 11), (21, 11)], 1.5),
        ("CYAN",   [(3, 12), (10.3, 12), (10.3, 14.7),(20.2, 14.7),(20.2, 15), (21, 15)], 1.5),
        ("CYAN",   [(3, 13), (9.9, 13),  (9.9, 18.7), (20.2, 18.7),(20.2, 19), (21, 19)], 1.5),
        # R_G -> Q Gate + R_PD top
        ("CYAN",   [(23, 3), (26, 3)], 1.4), ("CYAN", [(23, 3), (23, 4)], 1.2),
        ("CYAN",   [(23, 7), (26, 7)], 1.4), ("CYAN", [(23, 7), (23, 8)], 1.2),
        ("CYAN",   [(23, 11), (26, 11)], 1.4), ("CYAN", [(23, 11), (23, 12)], 1.2),
        ("CYAN",   [(23, 15), (26, 15)], 1.4), ("CYAN", [(23, 15), (23, 16)], 1.2),
        ("CYAN",   [(23, 19), (26, 19)], 1.4), ("CYAN", [(23, 19), (23, 20)], 1.2),

        # LED_SRC_BUS (AMBER): Q1..5 Sources (col 27) -> R_SENSE (27,23) & R_ISF (27,25)
        ("AMBER",  [(27, 3), (27, 25)], 1.8),
        # R_LED -> J_LEDS Anodes (RED) & Q Drain -> J_LEDS Cathodes (AMBER)
        ("RED",    [(32, 4),  (34, 7)], 1.4),   # CH4 (940nm) -> J_LEDS Pin 7
        ("RED",    [(32, 8),  (34, 8)], 1.4),   # CH5 (WHT)   -> J_LEDS Pin 9
        ("RED",    [(32, 12), (32.8, 12), (32.8, 4), (34, 4)], 1.4),  # CH1 (740nm) -> J_LEDS Pin 1
        ("RED",    [(32, 16), (33.1, 16), (33.1, 5), (34, 5)], 1.4),  # CH2 (850nm) -> J_LEDS Pin 3
        ("RED",    [(32, 20), (33.4, 20), (33.4, 6), (34, 6)], 1.4),  # CH3 (890nm) -> J_LEDS Pin 5
        ("AMBER",  [(28, 3),  (36.2, 3),  (36.2, 7), (35, 7)], 1.3),  # CH4 K
        ("AMBER",  [(28, 7),  (36.5, 7),  (36.5, 8), (35, 8)], 1.3),  # CH5 K
        ("AMBER",  [(28, 11), (36.8, 11), (36.8, 4), (35, 4)], 1.3),  # CH1 K
        ("AMBER",  [(28, 15), (37.1, 15), (37.1, 5), (35, 5)], 1.3),  # CH2 K
        ("AMBER",  [(28, 19), (37.4, 19), (37.4, 6), (35, 6)], 1.3),  # CH3 K

        # LED_ISENSE (BROWN): R_ISF (29,25) -> C_ISF (31,25) -> ADS A2 (18,11)
        ("BROWN",  [(29, 25), (31, 25)], 1.5),
        ("BROWN",  [(29, 25), (29, 25.8), (19.1, 25.8), (19.1, 11), (18, 11)], 1.5),

        # J_LEDS -> Off-board Harness B indicators (to Board B J_LEDS_OPT)
        ("AMBER",  [(35, 4), (36.5, 4)], 1.2),
        ("AMBER",  [(35, 5), (36.5, 5)], 1.2),
        ("AMBER",  [(35, 6), (36.5, 6)], 1.2),
        ("AMBER",  [(35, 7), (36.5, 7)], 1.2),
        ("AMBER",  [(35, 8), (36.5, 8)], 1.2),

        # I2C_SCL (YELLOW) & I2C_SDA (BLUE) -> ADS1115 & J_HEAD
        ("YELLOW", [(13, 5), (18, 5)], 1.6),
        ("YELLOW", [(18, 5), (32.3, 5), (32.3, 16), (34, 16)], 1.5),
        ("BLUE",   [(13, 8), (14.8, 8), (14.8, 6), (18, 6)], 1.6),
        ("BLUE",   [(18, 6), (32.0, 6), (32.0, 15), (35, 15)], 1.5),

        # UI & Interrupts (PINK): D19->STAT, D18->SW1, D17->ADS ALRT, D16->J_HEAD INT
        ("PINK",   [(13, 9), (14.2, 9), (14.2, 14), (15, 14)], 1.4),
        ("PINK",   [(16, 14), (16, 16)], 1.4),
        ("PINK",   [(13, 10), (13.8, 10), (13.8, 18), (15, 18)], 1.4),
        ("PINK",   [(15, 18), (15, 20)], 1.3),
        ("PINK",   [(13, 12), (16.5, 12), (16.5, 8), (18, 8)], 1.4),
        ("PINK",   [(13, 13), (14.5, 13), (14.5, 13.1), (35, 13.1), (35, 16)], 1.4),

        # Analog Head Signals into ADS1115 A0, A1, A3
        ("GREEN",  [(18, 9),  (19.9, 9),  (19.9, 17), (34, 17)], 1.5),  # TIA_OUT_FILT -> A0
        ("GREY",   [(18, 10), (19.5, 10), (19.5, 17.3), (35, 17.3), (35, 17)], 1.5),  # VREF_BIAS -> A1
        ("TEAL",   [(18, 12), (19.1, 12), (19.1, 18), (34, 18)], 1.5),  # NTC_TEMP -> A3
    ]

    # =========================================================================
    # BOARD B: OPTICAL HEAD (25 cols x 20 rows -> standard 7 x 5 cm perfboard)
    # =========================================================================
    B_COLS, B_ROWS = 25, 20
    B_parts = [
        {"ref": "J_HEAD_OPT", "box": (1.5, 3.5, 3.5, 8.5), "fill": "#f0fdf4",
         "pins": [(c, r) for r in range(4, 9) for c in (2, 3)],
         "tags": [(2, 4, "3A"), (3, 4, "3D"), (2, 5, "G"), (3, 5, "SD"), (2, 6, "SC"), (3, 6, "IN"), (2, 7, "TI"), (3, 7, "VR"), (2, 8, "NT"), (3, 8, "G")]},
        {"ref": "J_LEDS_OPT", "box": (1.5, 12.5, 3.5, 17.5), "fill": "#fff7ed",
         "pins": [(c, r) for r in range(13, 18) for c in (2, 3)],
         "tags": [(2, 13, "1A"), (3, 13, "1K"), (2, 14, "2A"), (3, 14, "2K"), (2, 15, "3A"), (3, 15, "3K"), (2, 16, "4A"), (3, 16, "4K"), (2, 17, "5A"), (3, 17, "5K")]},

        # BPW34 directly adjacent to U2 Pin 2 (<10 mm!)
        {"ref": "D_PD1 BPW34", "box": (6.5, 7.4, 9.5, 8.6), "fill": "#fefce8",
         "pins": [(7, 8), (9, 8)], "tags": [(7, 8, "1A"), (9, 8, "2K")]},
        {"ref": "U2 MCP6002",  "box": (10.5, 6.5, 14.5, 10.5), "fill": "#fefce8",
         "pins": [(11, r) for r in range(7, 11)] + [(14, r) for r in range(7, 11)],
         "tags": [(11, 7, "1"), (11, 8, "2"), (11, 9, "3"), (11, 10, "4"), (14, 7, "8"), (14, 8, "7"), (14, 9, "6"), (14, 10, "5")]},

        # Dual-Range TIA Feedback above U2 + JP_GAIN
        {"ref": "C_F1B 47p",   "box": (10.6, 1.5, 13.4, 2.5), "fill": "#f0fdf4", "pins": [(11, 2), (13, 2)], "tags": []},
        {"ref": "R_F1B 470k",  "box": (10.6, 2.5, 14.4, 3.5), "fill": "#f0fdf4", "pins": [(11, 3), (14, 3)], "tags": []},
        {"ref": "C_F1A 100p",  "box": (10.6, 3.5, 13.4, 4.5), "fill": "#f0fdf4", "pins": [(11, 4), (13, 4)], "tags": []},
        {"ref": "R_F1A 100k",  "box": (10.6, 4.5, 14.4, 5.5), "fill": "#f0fdf4", "pins": [(11, 5), (14, 5)], "tags": []},
        {"ref": "JP_GAIN",     "box": (15.5, 2.5, 16.5, 5.5), "fill": "#f8fafc",
         "pins": [(16, 3), (16, 4), (16, 5)], "tags": [(16, 3, "B"), (16, 4, "O"), (16, 5, "A")]},

        # Decoupling, VREF Divider, Output Filter below U2
        {"ref": "C_U2A 100n",  "box": (15.5, 6.5, 17.5, 7.5), "fill": "#f5f3ff", "pins": [(16, 7), (17, 7)], "tags": []},
        {"ref": "C_U2B 10u",   "box": (15.5, 8.5, 17.5, 9.5), "fill": "#f5f3ff", "pins": [(16, 9), (17, 9)], "tags": [(16, 9, "+")]},
        {"ref": "R_REF1 120k", "box": (9.6, 12.5, 13.4, 13.5), "fill": "#f5f3ff", "pins": [(10, 13), (13, 13)], "tags": []},
        {"ref": "R_REF2 10k",  "box": (12.6, 13.5, 15.4, 14.5), "fill": "#f8fafc", "pins": [(13, 14), (15, 14)], "tags": []},
        {"ref": "C_REF 100n",  "box": (12.6, 14.6, 14.4, 15.6), "fill": "#f8fafc", "pins": [(13, 15), (14, 15)], "tags": []},
        {"ref": "R_OUT1 1.0k", "box": (7.6, 16.5, 11.4, 17.5), "fill": "#f0fdf4", "pins": [(8, 17), (11, 17)], "tags": []},
        {"ref": "C_OUT3 100n", "box": (10.6, 17.6, 12.4, 18.6), "fill": "#f0fdf4", "pins": [(11, 18), (12, 18)], "tags": []},

        # AS7341 & NTC on Right
        {"ref": "J_AS7341",    "box": (20.4, 3.5, 21.6, 9.5), "fill": "#eff6ff",
         "pins": [(21, r) for r in range(4, 10)],
         "tags": [(21, 4, "VIN"), (21, 5, "GND"), (21, 6, "SCL"), (21, 7, "SDA"), (21, 8, "INT"), (21, 9, "GP")]},
        {"ref": "C_AS1 100n",  "box": (22.5, 3.6, 23.5, 5.4), "fill": "#fff7ed", "pins": [(23, 4), (23, 5)], "tags": []},
        {"ref": "R_NTC_T 10k", "box": (19.6, 12.5, 22.4, 13.5), "fill": "#f5f3ff", "pins": [(20, 13), (22, 13)], "tags": []},
        {"ref": "TH1 NTC 10k", "box": (21.6, 14.5, 23.4, 15.5), "fill": "#f0fdfa", "pins": [(22, 15), (23, 15)], "tags": []},
        {"ref": "C_NTC 100n",  "box": (21.6, 16.5, 23.4, 17.5), "fill": "#f0fdfa", "pins": [(22, 17), (23, 17)], "tags": []},
    ]

    B_wires = [
        # TIA_SUM (GREEN): BPW34 2:K (9,8) -> U2 Pin 2 (11,8) -> Rf/Cf left (col 11)
        ("GREEN",  [(9, 8), (11, 8)], 2.2),
        ("GREEN",  [(10.6, 8), (10.6, 2), (11, 2)], 1.6),
        ("GREEN",  [(10.6, 3), (11, 3)], 1.4),
        ("GREEN",  [(10.6, 4), (11, 4)], 1.4),
        ("GREEN",  [(10.6, 5), (11, 5)], 1.4),
        # Feedback right -> JP_GAIN & U2 Pin 1 OUTA (11,7) -> R_OUT1 (8,17) -> J_HEAD (2,7)
        ("GREEN",  [(13, 2), (14, 2), (14, 3), (16, 3)], 1.4),
        ("GREEN",  [(13, 4), (14, 4), (14, 5), (16, 5)], 1.4),
        ("GREEN",  [(11, 7), (10.2, 7), (10.2, 6), (15.2, 6), (15.2, 4), (16, 4)], 1.5),
        ("GREEN",  [(10.2, 7), (10.2, 11.4), (8, 11.4), (8, 17)], 1.5),
        ("GREEN",  [(11, 17), (11, 18)], 1.4),
        ("GREEN",  [(11, 17), (6.0, 17), (6.0, 7), (2, 7)], 1.6),

        # VREF (GREY): R_REF1 (13,13) -> R_REF2 (13,14) -> C_REF (13,15) -> U2 Pin 5 (14,10)
        # U2 Pin 7 OUTB (14,8) -> Pin 6 INB- (14,9) -> Pin 3 INA+ (11,9) -> J_HEAD (3,7)
        ("GREY",   [(13, 13), (13, 15)], 1.5),
        ("GREY",   [(13, 13), (13.6, 13), (13.6, 10), (14, 10)], 1.5),
        ("GREY",   [(14, 8), (14.8, 8), (14.8, 9), (14, 9)], 1.5),
        ("GREY",   [(14.8, 9), (14.8, 11.2), (11, 11.2), (11, 9)], 1.5),
        ("GREY",   [(11, 11.2), (5.4, 11.2), (5.4, 11.8), (4.2, 11.8), (4.2, 7), (3, 7)], 1.5),

        # +3V3_ANA (PURPLE): J_HEAD (2,4) -> U2 Pin 8 (14,7) + C_U2A/B + R_REF1 (10,13) + R_NTC_T (20,13)
        ("PURPLE", [(2, 4), (2, 2.5), (14.8, 2.5), (14.8, 7), (14, 7)], 1.7),
        ("PURPLE", [(14.8, 7), (16, 7)], 1.5),
        ("PURPLE", [(15.4, 7), (15.4, 9), (16, 9)], 1.5),
        ("PURPLE", [(10, 13), (10, 2.5)], 1.5),
        ("PURPLE", [(15.4, 9), (18.8, 9), (18.8, 13), (20, 13)], 1.5),

        # +3V3_DIG (ORANGE): J_HEAD (3,4) -> J_AS7341 VIN (21,4) + C_AS1 (23,4)
        ("ORANGE", [(3, 4), (4.8, 4), (4.8, 1.0), (23, 1.0), (23, 4)], 1.6),
        ("ORANGE", [(21, 4), (23, 4)], 1.6),

        # I2C (YELLOW SCL, BLUE SDA) & INT (PINK)
        ("YELLOW", [(2, 6), (21, 6)], 1.5),
        ("BLUE",   [(3, 5), (4.2, 5), (4.2, 7.3), (19.4, 7.3), (19.4, 7), (21, 7)], 1.5),
        ("PINK",   [(3, 6), (19.8, 6), (19.8, 8), (21, 8)], 1.5),

        # NTC_TEMP (TEAL): (22,13) -> TH1 (22,15) -> C_NTC (22,17) -> J_HEAD (2,8)
        ("TEAL",   [(22, 13), (22, 17)], 1.6),
        ("TEAL",   [(22, 16), (4.6, 16), (4.6, 8), (2, 8)], 1.5),

        # GND (BLACK): J_HEAD (2,5) & (3,8) -> BPW34 (7,8), U2 (11,10), C_U2A/B, REF, OUT, AS7341, NTC
        ("BLACK",  [(2, 5), (1.0, 5), (1.0, 19.2), (24.0, 19.2), (24.0, 5), (23, 5)], 1.8),
        ("BLACK",  [(21, 5), (23, 5)], 1.5),
        ("BLACK",  [(3, 8), (3.8, 8), (3.8, 19.2)], 1.6),
        ("BLACK",  [(7, 8), (7, 19.2)], 1.6),
        ("BLACK",  [(11, 10), (11.6, 10), (11.6, 19.2)], 1.5),
        ("BLACK",  [(17, 7), (17.8, 7), (17.8, 19.2)], 1.4),
        ("BLACK",  [(17, 9), (17.8, 9)], 1.4),
        ("BLACK",  [(15, 14), (15, 19.2)], 1.4),
        ("BLACK",  [(14, 15), (14, 19.2)], 1.4),
        ("BLACK",  [(12, 18), (12, 19.2)], 1.4),
        ("BLACK",  [(23, 15), (24.0, 15)], 1.4),
        ("BLACK",  [(23, 17), (24.0, 17)], 1.4),

        # J_LEDS_OPT -> 5x Chamber 45-deg LEDs (twisted pairs exiting left/bottom)
        ("RED",    [(2, 13), (5.5, 13)], 1.3), ("AMBER", [(3, 13), (5.5, 13.4)], 1.2),
        ("RED",    [(2, 14), (5.5, 14)], 1.3), ("AMBER", [(3, 14), (5.5, 14.4)], 1.2),
        ("RED",    [(2, 15), (5.5, 15)], 1.3), ("AMBER", [(3, 15), (5.5, 15.4)], 1.2),
        ("RED",    [(2, 16), (5.5, 16)], 1.3), ("AMBER", [(3, 16), (5.5, 16.4)], 1.2),
        ("RED",    [(2, 17), (5.5, 17)], 1.3), ("AMBER", [(3, 17), (5.5, 17.4)], 1.2),
    ]

    return (A_COLS, A_ROWS, A_parts, A_wires), (B_COLS, B_ROWS, B_parts, B_wires)


def check_collisions(name, parts):
    seen = {}
    for p in parts:
        for h in p["pins"]:
            if h in seen:
                raise AssertionError(f"[{name}] HOLE COLLISION at {h}: {seen[h]} vs {p['ref']}")
            seen[h] = p["ref"]
    print(f"[{name}] Verified {len(seen)} unique occupied holes — 0 collisions!")


def draw_board_pdf(c, ox, oy, pitch, cols, rows, parts, wires, title, mirrored=False):
    def px(col):
        cc = (cols + 1 - col) if mirrored else col
        return (ox + cc * pitch) * mm

    def py(row):
        # Row 1 at TOP
        return (oy + (rows + 1 - row) * pitch) * mm

    # Board outline
    c.setFillColor(colors.HexColor("#fffef7"))
    c.setStrokeColor(colors.HexColor("#1e293b"))
    c.setLineWidth(1.2)
    c.rect(ox * mm, oy * mm, (cols + 1) * pitch * mm, (rows + 1) * pitch * mm, fill=1, stroke=1)

    c.setFillColor(colors.HexColor("#0f172a"))
    c.setFont("Helvetica-Bold", 9.0)
    c.drawString(ox * mm, (oy + (rows + 1) * pitch + 3.5) * mm, title)

    # Coordinate labels & 2.54mm copper pads
    c.setFont("Helvetica", 4.6)
    for col in range(1, cols + 1):
        c.setFillColor(colors.HexColor("#64748b"))
        c.drawCentredString(px(col), (oy + (rows + 0.55) * pitch) * mm, str(col))
    for row in range(1, rows + 1):
        c.setFillColor(colors.HexColor("#64748b"))
        c.drawRightString((ox + 0.45 * pitch) * mm, py(row) - 1.2, str(row))

        c.setFillColor(colors.HexColor("#fde68a"))
        for col in range(1, cols + 1):
            for row in range(1, rows + 1):
                c.setStrokeColor(colors.HexColor("#d97706"))
                c.setLineWidth(0.35)
                c.circle(px(col), py(row), 0.75 * mm, fill=1, stroke=1)

    for p in parts:
        x1, y1, x2, y2 = p["box"]
        mx1, mx2 = (cols + 1 - x2, cols + 1 - x1) if mirrored else (x1, x2)
        rx = (ox + mx1 * pitch) * mm
        ry = (oy + (rows + 1 - y2) * pitch) * mm
        rw = (mx2 - mx1) * pitch * mm
        rh = (y2 - y1) * pitch * mm
        c.setFillColor(colors.HexColor(p["fill"]))
        c.setStrokeColor(colors.HexColor("#334155"))
        c.setLineWidth(0.75)
        c.rect(rx, ry, rw, rh, fill=1, stroke=1)

    # Color-coded wire lines first (so component labels sit cleanly above if tall)
    for cname, pts, lw in wires:
        col_hex = WIRE_COLORS[cname]
        c.setStrokeColor(colors.HexColor(col_hex))
        c.setLineWidth(lw)
        path = c.beginPath()
        path.moveTo(px(pts[0][0]), py(pts[0][1]))
        for wx, wy in pts[1:]:
            path.lineTo(px(wx), py(wy))
        c.drawPath(path, stroke=1, fill=0)
        c.setFillColor(colors.HexColor(col_hex))
        for wx, wy in (pts[0], pts[-1]):
            c.circle(px(wx), py(wy), 0.55 * mm, fill=1, stroke=0)

    # Component labels & pins drawn over wires for readability
    for p in parts:
        x1, y1, x2, y2 = p["box"]
        mx1, mx2 = (cols + 1 - x2, cols + 1 - x1) if mirrored else (x1, x2)
        rx = (ox + mx1 * pitch) * mm
        ry = (oy + (rows + 1 - y2) * pitch) * mm
        rw = (mx2 - mx1) * pitch * mm
        rh = (y2 - y1) * pitch * mm
        is_tall = (y2 - y1) > 2.5 * (x2 - x1)
        c.setFillColor(colors.HexColor("#0f172a"))
        c.setFont("Helvetica-Bold", 4.8)
        ly = ry + rh + 1.5 if is_tall else ry + rh / 2 - 1.5
        c.drawCentredString(rx + rw / 2, ly, p["ref"])

        for pc, pr in p["pins"]:
            c.setFillColor(colors.HexColor("#facc15"))
            c.setStrokeColor(colors.HexColor("#0f172a"))
            c.setLineWidth(0.55)
            c.circle(px(pc), py(pr), 0.85 * mm, fill=1, stroke=1)
        for tc, tr, ttxt in p["tags"]:
            c.setFillColor(colors.HexColor("#991b1b"))
            c.setFont("Helvetica-Bold", 3.9)
            c.drawCentredString(px(tc), py(tr) + 1.2 * mm, ttxt)


def render_pdf(boardA, boardB):
    A_COLS, A_ROWS, A_parts, A_wires = boardA
    B_COLS, B_ROWS, B_parts, B_wires = boardB

    W, H = landscape(A3)  # 420 x 297 mm
    c = canvas.Canvas(str(OUT_PDF), pagesize=(W, H))
    c.setTitle("SoilSense NIR — Perfboard Hole-by-Hole Color Wiring Guide")

    pitch = 6.3  # scaled nicely so 36+25 cols fit comfortably on A3 landscape!
    for page_idx, mirrored in enumerate([False, True], start=1):
        view_name = "BOTTOM / SOLDER SIDE (HORIZONTALLY MIRRORED — SOLDER DIRECTLY AS SHOWN!)" if mirrored else "TOP / COMPONENT SIDE (LOOKING DOWN AT PARTS)"
        c.setFillColor(colors.HexColor("#0f172a"))
        c.rect(8 * mm, (297 - 16) * mm, 404 * mm, 10 * mm, fill=1, stroke=0)
        c.setFillColor(colors.white)
        c.setFont("Helvetica-Bold", 10.5)
        c.drawString(12 * mm, (297 - 12.5) * mm, f"SOILSENSE NIR — 2.54mm PERFBOARD COLOR WIRING GUIDE ({view_name})")
        c.setFont("Helvetica", 7.5)
        c.drawRightString(408 * mm, (297 - 12.5) * mm, f"Page {page_idx} of 2  |  Grid numbers = exact 0.1\" (2.54mm) perfboard holes")

        draw_board_pdf(c, 10, 96, pitch, A_COLS, A_ROWS, A_parts, A_wires,
                       f"BOARD A: MAINBOARD (9x7 cm Perfboard, 36x26 holes) — {'MIRRORED' if mirrored else 'TOP'}", mirrored)
        draw_board_pdf(c, 250, 134, pitch, B_COLS, B_ROWS, B_parts, B_wires,
                       f"BOARD B: OPTICAL HEAD (7x5 cm Perfboard, 25x20 holes) — {'MIRRORED' if mirrored else 'TOP'}", mirrored)

        # Bottom Legend & Notes
        c.setFillColor(colors.HexColor("#f8fafc"))
        c.setStrokeColor(colors.HexColor("#334155"))
        c.rect(10 * mm, 10 * mm, 400 * mm, 76 * mm, fill=1, stroke=1)
        c.setFillColor(colors.HexColor("#0f172a"))
        c.setFont("Helvetica-Bold", 8.0)
        c.drawString(14 * mm, 79 * mm, "PERFBOARD WIRE COLOR KEY & CRITICAL SOLDERING NOTES:")

        swatches = [
            ("RED",    "+5V_USB & R_LED->J_LEDS Anodes (22 AWG)"),
            ("AMBER",  "Q1-5 Src Bus->R_SENSE & Drain->J_LEDS K (22 AWG)"),
            ("BLACK",  "Star GND Return Bus (22 AWG power, 24 AWG sig)"),
            ("ORANGE", "+3V3_DIG: ESP32 3V3 -> J_HEAD -> AS7341 VIN"),
            ("PURPLE", "+3V3_ANA: MCP1700 -> ADS1115, U2, VREF, NTC"),
            ("YELLOW", "I2C_SCL: ESP32 D22 -> ADS1115 -> AS7341"),
            ("BLUE",   "I2C_SDA: ESP32 D21 -> ADS1115 -> AS7341"),
            ("GREEN",  "BPW34 TIA_SUM -> U2 -> R_OUT1 -> ADS1115 A0"),
            ("GREY",   "VREF_BIAS (0.254V): U2(7) -> U2(3) -> ADS1115 A1"),
            ("BROWN",  "LED_ISENSE: R_SENSE(10R) -> 1k/100n -> ADS1115 A2"),
            ("TEAL",   "NTC_TEMP: TH1(10k)/10k -> J_HEAD -> ADS1115 A3"),
            ("CYAN",   "ESP32 Gates (D32,33,25,26,27) -> 100R -> Q1-5"),
            ("PINK",   "UI & Ints: D19=STAT, D18=SW1, D17=ALRT, D16=INT"),
        ]
        for idx, (cname, desc) in enumerate(swatches):
            col_i = idx // 5
            row_i = idx % 5
            sx = (14 + col_i * 134) * mm
            sy = (70 - row_i * 10.5) * mm
            c.setStrokeColor(colors.HexColor(WIRE_COLORS[cname]))
            c.setLineWidth(2.6)
            c.line(sx, sy + 1.2 * mm, sx + 9 * mm, sy + 1.2 * mm)
            c.setFillColor(colors.HexColor("#0f172a"))
            c.setFont("Helvetica-Bold", 6.2)
            c.drawString(sx + 11 * mm, sy, f"{cname}: {desc}")

        c.setFillColor(colors.HexColor("#9a3412"))
        c.setFont("Helvetica-Bold", 6.6)
        c.drawString(14 * mm, 14 * mm, "*56R resistors (R_LED2,3,4) and 10R R_SENSE must be 0.5W!  |  Verify physical ESP32 pin-row width (col 3 to col 13 = 10 holes) before soldering!  |  2N2222A swap: use 1.0k instead of 100R gate R.")
        c.showPage()
    c.save()
    print(f"Generated {OUT_PDF.name} ({OUT_PDF.stat().st_size} bytes, 2 pages A3)")


def render_png(boardA, boardB):
    A_COLS, A_ROWS, A_parts, A_wires = boardA
    B_COLS, B_ROWS, B_parts, B_wires = boardB

    fig, (axA, axB) = plt.subplots(1, 2, figsize=(20, 10.5), gridspec_kw={"width_ratios": [36, 25]})
    fig.patch.set_facecolor("#ffffff")
    fig.suptitle("SoilSense NIR — 2.54mm Perfboard Color Wiring Layout (Top / Component View)", fontsize=14, fontweight="bold", y=0.98)

    for ax, cols, rows, parts, wires, title in [
        (axA, A_COLS, A_ROWS, A_parts, A_wires, "BOARD A: MAINBOARD (9x7 cm Perfboard, 36x26 holes)"),
        (axB, B_COLS, B_ROWS, B_parts, B_wires, "BOARD B: OPTICAL HEAD (7x5 cm Perfboard, 25x20 holes)"),
    ]:
        ax.set_xlim(0.2, cols + 0.8)
        ax.set_ylim(rows + 0.8, 0.2)
        ax.set_aspect("equal")
        ax.set_facecolor("#fffef7")
        ax.set_title(title, fontsize=11, fontweight="bold", pad=10)
        ax.set_xticks(range(1, cols + 1))
        ax.set_yticks(range(1, rows + 1))
        ax.tick_params(labelsize=6.5)

        xs = [c for c in range(1, cols + 1) for _ in range(1, rows + 1)]
        ys = [r for _ in range(1, cols + 1) for r in range(1, rows + 1)]
        ax.scatter(xs, ys, s=28, facecolors="#fde68a", edgecolors="#d97706", linewidths=0.5, zorder=1)

        for p in parts:
            x1, y1, x2, y2 = p["box"]
            rect = mpatches.Rectangle((x1, y1), x2 - x1, y2 - y1, facecolor=p["fill"], edgecolor="#334155", linewidth=1.0, alpha=0.88, zorder=2)
            ax.add_patch(rect)
            is_tall = (y2 - y1) > 2.5 * (x2 - x1)
            ax.text((x1 + x2) / 2, y1 - 0.35 if is_tall else (y1 + y2) / 2, p["ref"],
                    ha="center", va="bottom" if is_tall else "center", fontsize=5.8, fontweight="bold", color="#0f172a",
                    bbox=dict(boxstyle="round,pad=0.12", facecolor="white", edgecolor="none", alpha=0.85), zorder=6)
            pxs = [pt[0] for pt in p["pins"]]
            pys = [pt[1] for pt in p["pins"]]
            ax.scatter(pxs, pys, s=46, facecolors="#facc15", edgecolors="#0f172a", linewidths=0.8, zorder=4)

        for cname, pts, lw in wires:
            wx = [pt[0] for pt in pts]
            wy = [pt[1] for pt in pts]
            ax.plot(wx, wy, color=WIRE_COLORS[cname], linewidth=lw * 1.35, solid_capstyle="round", zorder=5)

    axB.text(5.7, 15.0, "To 5x 45°\nChamber LEDs\n(Twisted Pairs)", fontsize=6.0, fontweight="bold", color="#9a3412", va="center",
             bbox=dict(boxstyle="round,pad=0.2", facecolor="#fff7ed", edgecolor="#ea580c"), zorder=6)
    axA.set_xlim(0.2, A_COLS + 1.8)

    # Bottom color legend
    handles = [mpatches.Patch(color=WIRE_COLORS[k], label=k) for k in WIRE_COLORS]
    fig.legend(handles=handles, loc="lower center", ncol=7, fontsize=8.5, frameon=True, bbox_to_anchor=(0.5, 0.01))
    plt.tight_layout(rect=[0, 0.06, 1, 0.95])
    fig.savefig(OUT_PNG, dpi=220)
    plt.close(fig)
    print(f"Generated {OUT_PNG.name} ({OUT_PNG.stat().st_size} bytes)")


def main():
    boardA, boardB = define_boards()
    check_collisions("Board A (Mainboard)", boardA[2])
    check_collisions("Board B (Optical Head)", boardB[2])
    render_pdf(boardA, boardB)
    render_png(boardA, boardB)


if __name__ == "__main__":
    main()
